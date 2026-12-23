"""Piloto DES de U-45-COM con turnos, manutención y liberación de auditorías."""

from __future__ import annotations

import argparse
import json
import math
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from functools import partial
from itertools import pairwise

import numpy as np

import almacen_datos as datos
import modelo_rechazo_produccion as rechazo
from catalogar_fases_atencion import leer_catalogo
from contrastar_continuidad_fabricacion import _recuperacion
from contrastar_disponibilidad_estocastica import (
    ESCENARIOS_DISPONIBILIDAD,
    HORAS_ANUALES,
    parques_comerciales_dedicados,
    rutas_comerciales_dedicadas,
)
from contrastar_fases_atencion import adaptar_fases
from contrastar_manutencion_comercial_iu import (
    ENFRIAMIENTO_BASE_S,
    TOLERANCIA_BANDA_PIEZAS,
)
from contrastar_personal_estocastico import _politica_u45_disponibilidad
from motor_manutencion import MotorManutencion, Tramo, subir_pico
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    MAX_EVENTOS,
    MAX_PIEZAS,
    MAX_REPLICAS,
    RELOJ_OPERATIVO,
    FalloExplicito,
    Politica,
)
from simulacion_estocastica.motor import AVERIADA
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.resultados import estimar
from simular_cobertura_turno_u45 import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    METODO_SUP03,
    SOLAPE_RELEVO_S,
    TURNO_S,
    VELOCIDAD_PEATON_M_S,
)
from simular_cobertura_turno_u45 import (
    DESTINO as COBERTURA_TURNO,
)
from simular_reparto_local_culata import (
    PIEZAS_CUNA,
    PLAZAS_EXTREMO,
    _tiempos_enlace_desde_distancias,
)

SEMILLA = 20261130
CASOS_ALEATORIOS = ESCENARIOS_DISPONIBILIDAD[1:3]
BLOQUE = 180
CICLO_H = 21 * 8
CIERRE_AGOSTO_H = 21 * 24
HORAS_RETORNO = 24
MUESTRA_DESTRUCTIVA_CIG_CADA = 1000
LOTE_LIBERACION = {"CUL": 20, "TAP": 4, "CIG": 20}
COLA_MAX_ABIERTAS = {
    "lavadora_culata": 12,
    "banco_tapa": 12,
    "centro_taladrado_OP60_110": 12,
}


@dataclass(frozen=True)
class Auditoria:
    """Frecuencia y duraciones del ensayo en equipo y con atención técnica."""

    equipo: str
    cada: int
    equipo_s: float
    tecnico_s: float


@dataclass(frozen=True)
class RetornoCalidad:
    """Regla de retorno y segunda pasada en ruta sin duplicar la reserva estadística."""

    familia: str
    paso_deteccion: int
    paso_destino: int
    cada: int
    cuarentena_s: float
    tiempo_extra_s: float = 0.0
    por_lote: bool = False


# Orden en que cada petición de mantenimiento prueba los técnicos libres. ``cualquiera``
# empieza por ``elec``: con reparto mecánico del 100 % queda ocioso frente a las averías
# y ``poli`` respalda a ``mec``.
ORDEN_TECNICOS = {
    "mec": ("mec", "poli"),
    "elec": ("elec", "poli"),
    "cualquiera": ("elec", "mec", "poli"),
    "bloque_preventivo": ("poli", "mec", "elec"),
}
ROL_TECNICO = {
    "mec": "mant_mecanico",
    "elec": "mant_electrico_cnc",
    "poli": "mant_polivalente",
}
# Nodos cuya ocupación se mide aunque no tengan capacidad limitada.
NODOS_CULATA = {"CUL-01-BRUTO:entrada", "CUL-01-CIERRES:salida", "CUL-02:salida"}
LUGARES_WIP = (
    "formando",
    "cola_recurso",
    "en_maquina_ocupada",
    "en_maquina_bloqueada",
    "en_maquina_averiada",
    "cola_transporte",
    "en_vuelo",
)
LUGAR_EN_MAQUINA = {
    det.OCUPADA: "en_maquina_ocupada",
    det.BLOQUEADA: "en_maquina_bloqueada",
    AVERIADA: "en_maquina_averiada",
}


class MotorPiloto(MotorManutencion):
    """Extiende la manutención comercial con turnos, mantenimiento, laboratorio y calidad."""

    def __init__(
        self,
        *args,
        desplazamientos,
        auditorias,
        retencion_max=None,
        agrupacion_traslado_lab=1,
        tiempo_traslado_grupo_lab_s=0.0,
        atencion_cierre_lab_s=0.0,
        calibracion_cmm_cada_s=None,
        calibracion_cmm_duracion_s=0.0,
        averia_cmm_inicio_s=None,
        averia_cmm_duracion_s=0.0,
        tasa_repeticion_lab=0.0,
        retornos_calidad=(),
        desecho_cada=None,
        recarga_flota_pct=None,
        duracion_recarga_s=600.0,
        interrupcion_suministro=None,
        pausa_calendario=None,
        rng_lab=None,
        cobertura_mantenimiento=None,
        bajas_turnos=(),
        paradas_fijadas=(),
        **kwargs,
    ):
        """Prepara el calendario, el estado del laboratorio, retenciones y calidad."""
        super().__init__(*args, registrar_traza=False, **kwargs)
        # Calendario, suministro y flota.
        self.interrupcion_suministro = dict(interrupcion_suministro or {})
        for cortes in self.interrupcion_suministro.values():
            if list(cortes) != sorted(cortes):
                raise ValueError("Los cortes de suministro deben ir ordenados por inicio")
        # Intervalo de cierre en el que la planta se vacía y no admite piezas.
        self.pausa_calendario = pausa_calendario
        self._en_pausa = False
        self._total_pre_pausa = Counter()
        self.fin_vaciado_pausa_s = self.fin_vaciado_s = None
        self.recarga_flota_pct = dict(recarga_flota_pct or {})
        self.duracion_recarga_s = duracion_recarga_s
        self._trabajo_desde_recarga = dict.fromkeys(self.flota, 0.0)
        self.recargas_flota = Counter()
        self.tiempo_recarga_flota_s = Counter()

        # Personal: ausencias, posición de cada persona y relevos.
        self.bajas_turnos = bajas_turnos
        self.bajas = {}
        self.presentes = self.dotacion
        self.desplazamientos = desplazamientos
        self._viaje_hacia = {
            destino: {o: self._tiempo_viaje(o, destino) for o in self.recursos}
            for destino in self.recursos
        }
        self._ubic_grupo = {g: [None] * n for g, n in self.dotacion.items()}
        self._entrante_grupo = {}
        self.solape_activo = False
        self.relevos = 0
        self.caminata_s = 0.0
        self.caminata_por_grupo = Counter()

        # Mantenimiento. ``paradas_fijadas`` son ``(recurso, unidad, inicio_s,
        # duracion_s[, preventivo])`` añadidas a las averías de la ley.
        self.cobertura_mantenimiento = dict(cobertura_mantenimiento or {})
        self._rng_mant = np.random.default_rng(
            self.cobertura_mantenimiento.get("semilla_mant", SEMILLA + 91)
        )
        self._mant_libres = dict(self.cobertura_mantenimiento.get("especialidades", {}))
        self._mant_correctivos = deque()
        self._mant_preventivos = deque()
        self._mant_bloques = deque()
        self._fin_preventivo_s = self._calcular_fin_preventivo()
        self.preventivo_ejecutado_s = 0.0
        self.fallos_por_especialidad = Counter()
        self.espera_mant_por_especialidad_s = Counter()
        self.fin_reparaciones = []
        self.paradas_fijadas = paradas_fijadas
        self.paradas_hechas = []
        self._parada_activa = {}
        self._paradas_en_espera = defaultdict(deque)

        # Laboratorio.
        self.auditorias = auditorias
        self.agrupacion_traslado_lab = agrupacion_traslado_lab
        self.tiempo_traslado_grupo_lab_s = tiempo_traslado_grupo_lab_s
        self.atencion_cierre_lab_s = atencion_cierre_lab_s
        self.calibracion_cmm_cada_s = calibracion_cmm_cada_s
        self.calibracion_cmm_duracion_s = calibracion_cmm_duracion_s
        self.averia_cmm_inicio_s = averia_cmm_inicio_s
        self.averia_cmm_duracion_s = averia_cmm_duracion_s
        self.tasa_repeticion_lab = tasa_repeticion_lab
        self.rng_lab = rng_lab or np.random.default_rng(SEMILLA + 77)
        self.equipos_lab = set()
        self.tecnico_ocupado = False
        self.cola_lab = []
        self._lab_por_equipo = Counter()
        self.bolsa_traslado_lab = []
        self.traslados_lab_en_curso = 0
        self.viajes_lab = 0
        self.traslado_lab_s = 0.0
        self.espera_agrupacion_lab_s = []
        self.espera_lab_s = []
        self.tiempo_liberacion_lote_s = []
        self.ocupacion_equipo_lab_s = Counter()
        self.trabajo_tecnico_lab_s = 0.0
        self.calibraciones_cmm = 0
        self._cmm_calibraciones_pendientes = 0
        self._cmm_averia_pendiente = 0.0
        self.conteo_auditorias = Counter()
        self.lotes_inicio_s = {}
        self.lotes_en_ensayo = {}
        self.lotes_repetidos = set()

        # Retención de fin de línea a la espera de auditoría.
        self.retencion_max = dict(retencion_max or {})
        self.auditorias_pendientes = defaultdict(set)
        self.retenidas = set()
        self._retenidas_por_familia = Counter()
        self._bloqueos_retencion = []
        self.bloqueos_retencion_eventos = Counter()
        self.bloqueo_retencion_s = dict.fromkeys(det.FAMILIAS, 0.0)

        # Calidad: retornos, cuarentena y desecho.
        self.retornos_calidad = defaultdict(list)
        for ret in retornos_calidad:
            self.retornos_calidad[ret.familia, ret.paso_deteccion].append(ret)
        self.conteo_calidad_puerta = Counter()
        self.en_cuarentena = set()
        self.cola_retrabajo = defaultdict(deque)
        self.retrabajo_hecho = set()
        self.retrabajos_por_puerta = Counter()
        self.desecho_cada = dict(desecho_cada or {})
        self._conteo_salidas_calidad = Counter()
        self.desechadas_por_familia = Counter()
        self.desechadas_al_corte = Counter()

        # Caudales por etapa, picos y estado en los cortes.
        self.entradas_etapa = Counter()
        self.salidas_etapa = Counter()
        self.liberadas_directas = Counter()
        self.liberadas_desde_retencion = Counter()
        self.fines_proceso = defaultdict(list)
        self.ocupacion_culata = Counter()
        self.pico_nodos_culata = Counter()
        self.pico_wip = dict.fromkeys(det.FAMILIAS, 0)
        self.pico_retencion = dict.fromkeys(det.FAMILIAS, 0)
        self.pico_cola_recurso = Counter()
        self.pico_cola_personal = Counter()
        self.pico_cola_transporte = Counter()
        self.pico_cola_mantenimiento = 0
        self.pico_lab = 0
        self.pico_lab_por_equipo = Counter()
        self.pico_cuarentena = 0
        self.cola_en_corte = {}

    # Entradas, salidas y picos de las colas.

    def _crear(self, familia, identificador, instante):
        """Crea la pieza y actualiza el pico de WIP de la familia."""
        super()._crear(familia, identificador, instante)
        wip = self.creadas_por_familia[familia] - self.terminadas[familia]
        subir_pico(self.pico_wip, familia, wip)

    def _encolar_tramo(self, clave, identificador, instante):
        """Encola una pieza en manutención y actualiza su pico."""
        super()._encolar_tramo(clave, identificador, instante)
        subir_pico(self.pico_cola_transporte, clave, len(self.colas[clave]))

    def _actualizar_pico_recurso(self, nombre):
        """Actualiza el pico de cola del recurso tras una llegada que tuvo que esperar."""
        esperando = self.recursos[nombre].esperando()
        if esperando:
            subir_pico(self.pico_cola_recurso, nombre, esperando)

    def _reservar(self, nodo, cantidad):
        """Reserva plazas y sigue la ocupación de los nodos de culata."""
        super()._reservar(nodo, cantidad)
        if nodo in NODOS_CULATA:
            self.ocupacion_culata[nodo] += cantidad
            subir_pico(self.pico_nodos_culata, nodo, self.ocupacion_culata[nodo])

    def _liberar(self, nodo, cantidad):
        """Libera plazas y descuenta la ocupación de los nodos de culata."""
        super()._liberar(nodo, cantidad)
        if nodo in NODOS_CULATA:
            self.ocupacion_culata[nodo] -= cantidad

    def _entrar_reservado(self, familia, identificador, paso):
        """Registra la entrada en la etapa y el pico del recurso destino."""
        self.entradas_etapa[familia, paso] += 1
        super()._entrar_reservado(familia, identificador, paso)
        self._actualizar_pico_recurso(self.rutas[familia][paso].recurso)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Desvía retornos de calidad, solicita auditorías y retiene salidas."""
        en_transporte = self._transfiriendo == (familia, paso)
        retorno = self._retorno_de_calidad(familia, paso, (identificador,), False)
        if retorno is not None:
            if en_transporte:
                self._liberar(self.cadenas[familia, paso][0].origen, 1)
            self._poner_en_cuarentena(retorno, (identificador,))
            return
        pieza = (familia, identificador)
        self._auditar(pieza, paso)
        fin_de_ruta = paso == len(self.rutas[familia])
        if fin_de_ruta:
            self.fines_proceso[familia].append(self.ahora)
            if pieza in self.auditorias_pendientes:
                self.retenidas.add(pieza)
                self._retenidas_por_familia[familia] += 1
                subir_pico(
                    self.pico_retencion, familia, self._retenidas_por_familia[familia]
                )
                return
            self.liberadas_directas[familia] += 1
            self._clasificar_salida(familia)
        elif not en_transporte:
            self.entradas_etapa[familia, paso] += 1
        super()._entrar(familia, identificador, paso, lista_desde)
        if not fin_de_ruta and not en_transporte:
            self._actualizar_pico_recurso(self.rutas[familia][paso].recurso)

    def _terminar(self, nombre, indice):
        """Aplica los retornos por lote y el límite de retención antes de descargar."""
        self._pausar_reloj_operativo(nombre, indice)
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _ = unidad.trabajo
        ids = [identificador for identificador, _ in piezas]
        retorno = self._retorno_de_calidad(familia, paso + 1, ids, True)
        if retorno is not None:
            self._poner_en_cuarentena(retorno, ids)
            self.salidas_etapa[familia, paso] += len(ids)
            unidad.trabajo = None
            self._soltar_unidad(nombre, indice)
            self._arrancar(nombre)
            return
        if paso + 1 == len(self.rutas[familia]) and not self._cabe_retencion(
            familia, ids
        ):
            unidad.estado = det.BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            self._bloqueos_retencion.append((nombre, indice))
            self.bloqueos_retencion_eventos[familia] += 1
            return
        super()._terminar(nombre, indice)
        if unidad.estado != det.BLOQUEADA:
            self.salidas_etapa[familia, paso] += len(ids)

    def _tiempo_retornar_extra(self, tramo):
        """Aplica recarga de oportunidad por umbral de trabajo sobre el grupo de flota."""
        grupo = tramo.grupo
        pct = self.recarga_flota_pct.get(grupo, 0.0)
        if pct <= 0.0:
            return 0.0
        medios = self.flota[grupo] or 1
        umbral = medios * self.duracion_recarga_s * (1.0 - pct) / pct
        self._trabajo_desde_recarga[grupo] += (
            tramo.recogida_s + tramo.ida_s + tramo.deposito_s + tramo.retorno_s
        )
        if self._trabajo_desde_recarga[grupo] < umbral:
            return 0.0
        self._trabajo_desde_recarga[grupo] -= umbral
        self.recargas_flota[grupo] += 1
        self.tiempo_recarga_flota_s[grupo] += self.duracion_recarga_s
        return self.duracion_recarga_s

    # Personal directo.

    def _grupo_espacial(self, nombre):
        """Concilia las tres bahías con la matriz publicada salvo que vengan desagregadas."""
        if nombre in self.desplazamientos.get("distancias_entre_recursos_m", {}):
            return nombre
        return "centro_culata" if nombre.startswith("CUL-01-") else nombre

    def _tiempo_viaje(self, origen, destino):
        """Tiempo a pie entre dos recursos, o entre puestos si es el mismo."""
        zona = self._grupo_espacial(destino)
        if origen == destino:
            intra = self.desplazamientos.get("tiempos_intra_celda_s", {})
            en_culata = destino.startswith("CUL-01-")
            return intra.get(zona, intra.get("centro_culata", 0.0) if en_culata else 0.0)
        distancias = self.desplazamientos.get("distancias_entre_recursos_m", {})
        metros = distancias.get(self._grupo_espacial(origen), {}).get(zona, 0.0)
        return metros / VELOCIDAD_PEATON_M_S

    def _solicitar(self, nombre, indice):
        """Registra petición de personal y actualiza su pico por grupo."""
        super()._solicitar(nombre, indice)
        grupo = self.grupo_por_recurso[nombre]
        subir_pico(self.pico_cola_personal, grupo, len(self.peticiones[grupo]))

    def _seleccionar_persona(self, grupo, nombre, indice):
        """Minimiza el viaje respetando la dotación presente en el turno."""
        ubicaciones = self._ubic_grupo[grupo]
        viaje_desde = self._viaje_hacia[nombre]
        presentes = self.presentes[grupo]
        objetivo = (nombre, indice)
        mejor = None
        for persona in self.libres[grupo]:
            if persona < presentes:
                anterior = ubicaciones[persona]
                quieta = anterior is None or anterior == objetivo
                opcion = (0.0 if quieta else viaje_desde[anterior[0]], persona)
                if mejor is None or opcion < mejor:
                    mejor = opcion
        if mejor is None:
            return None
        viaje_s, persona = mejor
        if self.solape_activo:
            self._entrante_grupo[grupo][persona] = objetivo
        return persona, viaje_s

    def _liberar_persona(self, grupo, nombre, indice, unidad):
        """Cierra el viaje y conserva la posición si la persona llegó al equipo."""
        viaje_s = min(self.ahora, unidad.fase_inicio) - unidad.asignada_desde
        self.caminata_s += viaje_s
        self.caminata_por_grupo[grupo] += viaje_s
        self._ubic_grupo[grupo][unidad.persona_actual] = (
            (nombre, indice) if self.ahora >= unidad.fase_inicio else None
        )
        super()._liberar_persona(grupo, nombre, indice, unidad)

    def _cancelar_peticion(self, grupo, nombre, indice):
        """Revisa la siguiente petición si una avería retira la que esperaba."""
        super()._cancelar_peticion(grupo, nombre, indice)
        self._despachar_personal(grupo)

    def _despertar_grupos(self):
        """Revisa las peticiones pendientes al cambiar la disponibilidad de personal."""
        for grupo in self.libres:
            self._despachar_personal(grupo)

    def _iniciar_solape(self):
        """Transfiere la posición de cada puesto de trabajo al personal entrante."""
        self.solape_activo = True
        self._entrante_grupo = {g: list(u) for g, u in self._ubic_grupo.items()}
        for nombre, recurso in self.recursos.items():
            entrantes = self._entrante_grupo[self.grupo_por_recurso[nombre]]
            for indice, unidad in enumerate(recurso.parque):
                if unidad.persona_actual is not None:
                    entrantes[unidad.persona_actual] = (nombre, indice)

    def _relevar(self):
        """Intercambia las dotaciones sin asignar dos operadores a un puesto."""
        self.relevos += 1
        self.solape_activo = False
        self._ubic_grupo = self._entrante_grupo
        self._despertar_grupos()

    def _aplicar_bajas(self, comienzo):
        """Conserva el trabajo en curso y limita las nuevas asignaciones del turno."""
        if self._en_cierre(comienzo):
            return  # La última dotación termina el vaciado.
        reloj = comienzo
        if self.pausa_calendario and comienzo >= self.pausa_calendario[1]:
            reloj -= self.pausa_calendario[1] - self.pausa_calendario[0]
        turno = int(reloj // TURNO_S)
        if turno >= len(self.bajas_turnos):
            return  # Fuera de plazo solo se termina de vaciar con el último turno.
        bajas = self.bajas_turnos[turno]["bajas_con_polivalencia"]
        self.presentes = {g: n - bajas.get(g, 0) for g, n in self.dotacion.items()}
        for especialidad, rol in ROL_TECNICO.items():
            # Un saldo negativo impide otra asignación hasta terminar la intervención.
            self._mant_libres[especialidad] += self.bajas.get(rol, 0) - bajas.get(rol, 0)
        self.bajas = bajas
        self._despachar_mantenedores()

    def _programar_turno(self, comienzo):
        """Programa los hitos del relevo y el mantenimiento preventivo del turno."""
        self._revisar_pausa()
        if comienzo >= max(self.ventana[1], self._fin_preventivo_s) and (
            self.fin_vaciado_s is not None or not self.eventos
        ):
            return
        if self.bajas_turnos:
            self._aplicar_bajas(comienzo)
        if comienzo:
            self._relevar()
        self._programar_preventivo(comienzo)
        cambio = comienzo + TURNO_S
        self.programar_hito(cambio - SOLAPE_RELEVO_S, det.CIERRE, self._iniciar_solape)
        self.programar_hito(cambio, det.CIERRE, self._programar_turno, (cambio,))

    # Mantenimiento.

    def _calcular_fin_preventivo(self):
        """Reloj hasta el que se programa preventivo.

        Por defecto termina con las admisiones. Con ``preventivo_hasta_h``
        sigue hasta completar esas horas productivas, sin contar la pausa.
        """
        horas = self.cobertura_mantenimiento.get("preventivo_hasta_h")
        if horas is None:
            return self.ventana[1]
        fin = horas * 3600.0
        if self.pausa_calendario is not None and fin > self.pausa_calendario[0]:
            fin += self.pausa_calendario[1] - self.pausa_calendario[0]
        return fin

    def _programar_preventivo(self, comienzo):
        """Reparte los bloques preventivos del turno, salvo durante la pausa."""
        horas_lv = self.cobertura_mantenimiento.get("preventivo_lv_h", 0.0)
        if horas_lv <= 0.0 or self._en_cierre(comienzo):
            return
        horas_anuales = self.cobertura_mantenimiento.get("horas_anuales", HORAS_ANUALES)
        bloques = self.cobertura_mantenimiento.get("bloques_turno", 4)
        duracion_s = horas_lv * 3600.0 / ((horas_anuales / 8.0) * bloques)
        for j in range(bloques):
            instante = comienzo + (j + 0.5) * (TURNO_S / bloques)
            if instante < self._fin_preventivo_s:
                self.programar_hito(
                    instante, det.CIERRE, self._encolar_preventivo, (duracion_s,), j
                )

    def _encolar_preventivo(self, duracion_s):
        """Encola un bloque preventivo en turno L-V sin desplazar correctivos urgentes."""
        self._mant_bloques.append(duracion_s)
        self._despachar_mantenedores()

    def _fin_preventivo(self, tecnico, duracion_s):
        """Libera al mantenedor tras un bloque preventivo y atiende colas pendientes."""
        self._mant_libres[tecnico] += 1
        self.preventivo_ejecutado_s += duracion_s
        self._despachar_mantenedores()

    def _elegir_tecnico_libre(self, especialidad):
        """Devuelve el primer técnico libre compatible con la petición."""
        return next(
            (t for t in ORDEN_TECNICOS[especialidad] if self._mant_libres.get(t, 0) > 0),
            None,
        )

    def _unidades_sin_tecnico(self):
        """Cuenta las unidades paradas que esperan mantenedor."""
        return sum(
            map(len, (self.cola_mant, self._mant_correctivos, self._mant_preventivos))
        )

    def _pedir_mantenimiento(self, nombre, indice):
        """Encola la unidad por tipo de parada y especialidad, y despacha."""
        parada = self._parada_activa.get((nombre, indice))
        preventivo = parada is not None and parada[2]
        if self.cobertura_mantenimiento or preventivo:
            unidad = self.recursos[nombre].parque[indice]
            unidad.espera_desde = self.ahora
            if parada is not None:
                unidad.mant_especialidad = "cualquiera"  # Sin sorteo: no altera las averías.
            else:
                reparto_mec = self.cobertura_mantenimiento.get("reparto_mec", 0.70)
                es_mecanica = self._rng_mant.random() < reparto_mec
                unidad.mant_especialidad = "mec" if es_mecanica else "elec"
                self.fallos_por_especialidad[unidad.mant_especialidad] += 1
            cola = self._mant_preventivos if preventivo else self._mant_correctivos
            cola.append((nombre, indice))
            self._despachar_mantenedores()
            en_espera = self._unidades_sin_tecnico()
        else:
            super()._pedir_mantenimiento(nombre, indice)
            en_espera = len(self.cola_mant)
        self.pico_cola_mantenimiento = max(self.pico_cola_mantenimiento, en_espera)

    def _despachar_mantenedores(self):
        """Atiende primero correctivos compatibles y luego preventivos compartidos."""
        if not self.cobertura_mantenimiento:
            super()._despachar_mantenedores()
            while (
                self._mant_preventivos
                and self.mantenedores_ocupados < self.politica.mantenedores
            ):
                self._iniciar_reparacion(*self._mant_preventivos.popleft())
            return
        for cola in (self._mant_correctivos, self._mant_preventivos):
            for nombre, indice in list(cola):
                unidad = self.recursos[nombre].parque[indice]
                tecnico = self._elegir_tecnico_libre(unidad.mant_especialidad)
                if tecnico is not None:
                    cola.remove((nombre, indice))
                    self._mant_libres[tecnico] -= 1
                    unidad.mant_asignado = tecnico
                    self._iniciar_reparacion(nombre, indice)
        while self._mant_bloques and (
            tecnico := self._elegir_tecnico_libre("bloque_preventivo")
        ):
            duracion_s = self._mant_bloques.popleft()
            self._mant_libres[tecnico] -= 1
            self.programar_hito(
                self.ahora + duracion_s,
                det.APERTURA,
                self._fin_preventivo,
                (tecnico, duracion_s),
            )

    def _iniciar_reparacion(self, nombre, indice):
        """Imputa desplazamiento del mantenedor salvo que el MTTR ya lo integre."""
        unidad = self.recursos[nombre].parque[indice]
        if self.cobertura_mantenimiento and unidad.mant_especialidad is not None:
            self.espera_mant_por_especialidad_s[unidad.mant_especialidad] += (
                self.ahora - unidad.espera_desde
            )
        en_mttr = self.cobertura_mantenimiento.get("incluir_desp_en_mttr", False)
        if (nombre, indice) not in self._parada_activa and not en_mttr:
            unidad.reparacion_prevista += self.desplazamientos[
                "tiempo_desplazamiento_mantenedor_ida_vuelta_s"
            ]
        super()._iniciar_reparacion(nombre, indice)

    def _fin_reparacion(self, nombre, indice, duracion_rep):
        """Libera la especialidad asignada y anota la reincorporación efectiva."""
        unidad = self.recursos[nombre].parque[indice]
        if unidad.mant_asignado is not None:
            self._mant_libres[unidad.mant_asignado] += 1
            unidad.mant_asignado = None
        self.fin_reparaciones.append(self.ahora)
        if self._paradas_en_espera.get((nombre, indice)):
            self._encadenar_parada(nombre, indice, duracion_rep)
            return
        super()._fin_reparacion(nombre, indice, duracion_rep)
        self._anotar_parada((nombre, indice), duracion_rep)

    def _anotar_parada(self, clave, duracion_rep):
        """Cierra la parada fijada activa: ``(recurso, unidad, pedida_s, fin_s, duracion_s)``."""
        parada = self._parada_activa.pop(clave, None)
        if parada is not None:
            self.paradas_hechas.append((*clave, parada[0], self.ahora, duracion_rep))

    def _encadenar_parada(self, nombre, indice, duracion_rep):
        """Pasa a la siguiente parada fijada sin reanudar ni cargar la máquina entre ambas."""
        self.mantenedores_ocupados -= 1
        unidad = self.recursos[nombre].parque[indice]
        self._imputar_reparacion(nombre, unidad, duracion_rep)
        ley = self._ley_de(nombre)
        if ley is not None and ley.reloj == RELOJ_OPERATIVO:
            self._preparar_fallo_operativo(nombre, indice)
        clave = (nombre, indice)
        self._anotar_parada(clave, duracion_rep)
        self._despachar_mantenedores()
        # La unidad sigue averiada: conserva su pieza interrumpida y el reloj ya preparado.
        pedida_s, duracion_s, preventivo = self._paradas_en_espera[clave].popleft()
        self._activar_parada(clave, pedida_s, preventivo)
        unidad.reparacion_prevista = duracion_s
        self._pedir_mantenimiento(nombre, indice)

    def _activar_parada(self, clave, pedida_s, preventivo):
        """Guarda la parada en curso y la avería ya sorteada que debe sobrevivirla."""
        nombre, indice = clave
        unidad = self.recursos[nombre].parque[indice]
        reloj = (unidad.ttf_operativo_restante, unidad.reparacion_siguiente)
        self._parada_activa[clave] = (pedida_s, reloj, preventivo)

    def _parar(self, nombre, indice, duracion_s, preventivo=False):
        """Para una unidad ``duracion_s`` desde que tiene técnico; si ya está averiada, después."""
        clave = (nombre, indice)
        unidad = self.recursos[nombre].parque[indice]
        if (
            clave in self._parada_activa
            or unidad.estado == AVERIADA
            or unidad.fallo_al_soltar
        ):
            self._paradas_en_espera[clave].append((self.ahora, duracion_s, preventivo))
            return
        self._pausar_reloj_operativo(nombre, indice)
        self._activar_parada(clave, self.ahora, preventivo)
        self._fallar(nombre, indice, duracion_s)
        # No es una avería de la ley: no cuenta como fallo ni consume su tope.
        unidad.cuenta_fallos -= 1
        self.fallos -= 1
        self.fallos_por_recurso[nombre] -= 1

    def _preparar_fallo_operativo(self, nombre, indice):
        """Tras una parada fijada conserva la avería ya sorteada, sin extraer otra."""
        parada = self._parada_activa.get((nombre, indice))
        if parada is None:
            super()._preparar_fallo_operativo(nombre, indice)
        else:
            self._fijar_fallo_operativo(nombre, indice, *parada[1])

    # Laboratorio y retención.

    def _auditar(self, pieza, paso):
        """Asigna la pieza a los lotes de auditoría de su etapa y toma la muestra del primero."""
        familia, _ = pieza
        for auditoria in self.auditorias.get((familia, paso), ()):
            ordinal, resto = divmod(
                self.conteo_auditorias[familia, auditoria], auditoria.cada
            )
            self.conteo_auditorias[familia, auditoria] += 1
            lote = (familia, auditoria, ordinal)
            if resto == 0:
                self.lotes_inicio_s[lote] = self.ahora
                self.lotes_en_ensayo[lote] = set()
                if self.agrupacion_traslado_lab > 1 or self.tiempo_traslado_grupo_lab_s:
                    self.bolsa_traslado_lab.append((self.ahora, lote))
                    self._despachar_traslado_lab()
                else:
                    self._encolar_lab(lote)
            # El resto del lote comparte el resultado mientras dure el ensayo.
            if lote in self.lotes_en_ensayo:
                self.lotes_en_ensayo[lote].add(pieza)
                self.auditorias_pendientes[pieza].add(lote)

    def _despachar_traslado_lab(self, *, forzar=False):
        """Agrupa muestras en bolsa de traslado y programa el viaje hacia SUP-03."""
        tam = self.agrupacion_traslado_lab
        while len(self.bolsa_traslado_lab) >= tam or (
            forzar and self.bolsa_traslado_lab
        ):
            muestras = self.bolsa_traslado_lab[:tam]
            del self.bolsa_traslado_lab[:tam]
            self.espera_agrupacion_lab_s += [self.ahora - t for t, _ in muestras]
            self.viajes_lab += 1
            self.traslado_lab_s += self.tiempo_traslado_grupo_lab_s
            self.traslados_lab_en_curso += 1
            if self.tiempo_traslado_grupo_lab_s > 0.0:
                self.programar_hito(
                    self.ahora + self.tiempo_traslado_grupo_lab_s,
                    det.LLEGADA,
                    self._entregar_muestras,
                    (muestras,),
                )
            else:
                self._entregar_muestras(muestras)

    def _entregar_muestras(self, muestras):
        """Pasa a la cola del laboratorio las muestras de un traslado."""
        self.traslados_lab_en_curso -= 1
        for _, lote in muestras:
            self._encolar_lab(lote)

    def _encolar_lab(self, lote):
        """Encola una muestra de laboratorio y actualiza los picos."""
        self.cola_lab.append((self.ahora, lote))
        self.pico_lab = max(self.pico_lab, len(self.cola_lab))
        equipo = lote[1].equipo
        self._lab_por_equipo[equipo] += 1
        subir_pico(self.pico_lab_por_equipo, equipo, self._lab_por_equipo[equipo])

    def _pedir_calibracion_cmm(self):
        """Deja pendiente una calibración de la CMM."""
        self._cmm_calibraciones_pendientes += 1

    def _averiar_cmm(self):
        """Deja pendiente la avería fijada de la CMM."""
        self._cmm_averia_pendiente += self.averia_cmm_duracion_s

    def _despachar_lab(self):
        """Asigna al técnico incidencias CMM o la petición más antigua con equipo libre."""
        if "CMM" not in self.equipos_lab:
            if self._cmm_averia_pendiente > 0.0:
                self._detener_cmm(self._cmm_averia_pendiente)
                self._cmm_averia_pendiente = 0.0
                return
            if self._cmm_calibraciones_pendientes:
                self._cmm_calibraciones_pendientes -= 1
                self.calibraciones_cmm += 1
                self.trabajo_tecnico_lab_s += self.calibracion_cmm_duracion_s
                self._detener_cmm(self.calibracion_cmm_duracion_s)
                return
        peticion = next(
            (p for p in self.cola_lab if p[1][1].equipo not in self.equipos_lab), None
        )
        if peticion is None:
            return
        self.cola_lab.remove(peticion)
        solicitud, lote = peticion
        familia, auditoria, ordinal = lote
        self._lab_por_equipo[auditoria.equipo] -= 1
        self.tecnico_ocupado = True
        self.equipos_lab.add(auditoria.equipo)
        self.espera_lab_s.append(self.ahora - solicitud)
        atencion_s = max(0.0, auditoria.tecnico_s - self.atencion_cierre_lab_s)
        self.trabajo_tecnico_lab_s += atencion_s
        for instante, accion, args in (
            (self.ahora + atencion_s, self._fin_atencion_lab, ()),
            (
                self.ahora + auditoria.equipo_s + self.atencion_cierre_lab_s,
                self._fin_ensayo_lab,
                (lote,),
            ),
        ):
            self.programar(instante, det.FIN, familia, ordinal, 0, accion, args)

    def _detener_cmm(self, duracion_s):
        """Ocupa la CMM y al técnico con una avería o una calibración."""
        self.tecnico_ocupado = True
        self.equipos_lab.add("CMM")
        self.ocupacion_equipo_lab_s["CMM"] += duracion_s
        self.programar_hito(self.ahora + duracion_s, det.FIN, self._reponer_cmm)

    def _reponer_cmm(self):
        """Devuelve la CMM y su técnico al servicio."""
        self.equipos_lab.remove("CMM")
        self.tecnico_ocupado = False

    def _fin_atencion_lab(self):
        """Libera al técnico para que atienda a otro equipo."""
        self.tecnico_ocupado = False

    def _fin_ensayo_lab(self, lote):
        """Libera el equipo y las piezas cuyo último ensayo acaba con conformidad."""
        familia, auditoria, _ = lote
        self.equipos_lab.remove(auditoria.equipo)
        self.ocupacion_equipo_lab_s[auditoria.equipo] += auditoria.equipo_s
        self.trabajo_tecnico_lab_s += self.atencion_cierre_lab_s
        if (
            auditoria.equipo == "CMM"
            and self.tasa_repeticion_lab > 0.0
            and lote not in self.lotes_repetidos
            and self.rng_lab.random() < self.tasa_repeticion_lab
        ):
            self.lotes_repetidos.add(lote)
            self._encolar_lab(lote)
            return
        self.tiempo_liberacion_lote_s.append(self.ahora - self.lotes_inicio_s.pop(lote))
        for pieza in sorted(self.lotes_en_ensayo.pop(lote)):
            self.auditorias_pendientes[pieza].remove(lote)
            if self.auditorias_pendientes[pieza]:
                continue
            del self.auditorias_pendientes[pieza]
            if pieza in self.retenidas:
                self.retenidas.remove(pieza)
                self._retenidas_por_familia[familia] -= 1
                self.liberadas_desde_retencion[familia] += 1
                self._clasificar_salida(familia)
                super()._entrar(*pieza, len(self.rutas[familia]), self.ahora)
        self._soltar_bloqueos_retencion(familia)

    def _cabe_retencion(self, familia, ids):
        """Incluye las auditorías que se crean al descargar la última máquina."""
        limite = self.retencion_max.get(familia)
        if limite is None:
            return True
        finales = self.auditorias.get((familia, len(self.rutas[familia])), ())

        def quedara_retenida(posicion, identificador):
            if (familia, identificador) in self.auditorias_pendientes:
                return True
            for auditoria in finales:
                contador = self.conteo_auditorias[familia, auditoria]
                ordinal = (contador + posicion) // auditoria.cada
                abre_lote = ordinal * auditoria.cada >= contador
                if abre_lote or (familia, auditoria, ordinal) in self.lotes_en_ensayo:
                    return True
            return False

        nuevas = sum(quedara_retenida(i, ident) for i, ident in enumerate(ids))
        return self._retenidas_por_familia[familia] + nuevas <= limite

    def _soltar_bloqueos_retencion(self, familia):
        """Desbloquea puestos finales detenidos si se liberó espacio en retención."""
        for bloqueo in list(self._bloqueos_retencion):
            nombre, indice = bloqueo
            bloqueada, _, piezas, _ = self.recursos[nombre].parque[indice].trabajo
            if bloqueada == familia and self._cabe_retencion(
                familia, [identificador for identificador, _ in piezas]
            ):
                self._bloqueos_retencion.remove(bloqueo)
                self.bloqueo_retencion_s[familia] += self._desbloquear(nombre, indice)

    # Calidad.

    def _retorno_de_calidad(self, familia, paso, ids, por_lote):
        """Cuenta la pieza o el lote en su puerta y devuelve la regla que lo hace volver."""
        for retorno in self.retornos_calidad.get((familia, paso), ()):
            if retorno.por_lote != por_lote or any(
                (familia, i, paso) in self.retrabajo_hecho for i in ids
            ):
                continue
            self.conteo_calidad_puerta[familia, paso] += 1
            if self.conteo_calidad_puerta[familia, paso] % retorno.cada == 0:
                return retorno
        return None

    def _poner_en_cuarentena(self, retorno, ids):
        """Aparta las piezas y programa su reingreso en el paso de destino."""
        familia, paso = retorno.familia, retorno.paso_deteccion
        self.retrabajo_hecho.update((familia, i, paso) for i in ids)
        self.en_cuarentena.update((familia, i) for i in ids)
        self.pico_cuarentena = max(self.pico_cuarentena, len(self.en_cuarentena))
        sufijo = "(lote)" if retorno.por_lote else ""
        puerta = f"{familia}:{paso}->{retorno.paso_destino}{sufijo}"
        self.retrabajos_por_puerta[puerta] += len(ids)
        self.programar(
            self.ahora + (retorno.cuarentena_s + retorno.tiempo_extra_s),
            det.LLEGADA,
            familia,
            ids[0],
            retorno.paso_destino,
            self._salir_de_cuarentena,
            (familia, retorno.paso_destino, ids),
        )

    def _salir_de_cuarentena(self, familia, paso, ids):
        """Pone las piezas a la espera de sitio en la estación de destino."""
        self.cola_retrabajo[familia, paso].extend(ids)
        self._despachar_retrabajos()

    def _despachar_retrabajos(self):
        """Reintroduce piezas tras cuarentena cuando la estación destino admite carga."""
        for (familia, paso), cola in list(self.cola_retrabajo.items()):
            recurso = self.rutas[familia][paso].recurso
            while cola and self._admite_recurso(recurso, 1):
                identificador = cola.popleft()
                self._revisar_vaciado()
                self.en_cuarentena.remove((familia, identificador))
                self.entradas_etapa[familia, paso] += 1
                super()._entrar(familia, identificador, paso, self.ahora)
                self._actualizar_pico_recurso(recurso)
            if not cola:
                del self.cola_retrabajo[familia, paso]

    def _clasificar_salida(self, familia):
        """El balance físico incluye desechos, la entrega conforme los excluye."""
        cada = self.desecho_cada.get(familia, 0)
        self._conteo_salidas_calidad[familia] += 1
        if cada and self._conteo_salidas_calidad[familia] % cada == 0:
            self.desechadas_por_familia[familia] += 1
            if self.ahora <= self.ventana[1]:
                self.desechadas_al_corte[familia] += 1

    # Bucle de eventos y calendario.

    def _activar(self):
        """Actualiza manutención, laboratorio y cierre de vaciado después de cada evento."""
        if self._por_clasificar:
            super()._activar()
        if self.cola_retrabajo:
            self._despachar_retrabajos()
            if self._por_clasificar:
                self._fijar_esperas(self._clasificar())
        tras_ventana = self.ahora >= self.ventana[1]
        if self.bolsa_traslado_lab and (
            tras_ventana
            or self._bloqueos_retencion
            or (
                self._en_pausa
                and all(map(self._admitida_hasta_la_pausa, self.rutas))
            )
        ):
            self._despachar_traslado_lab(forzar=True)
        if not self.tecnico_ocupado and (
            self.cola_lab
            or self._cmm_averia_pendiente
            or self._cmm_calibraciones_pendientes
        ):
            self._despachar_lab()
        if (
            self._en_pausa
            and self.fin_vaciado_pausa_s is None
            and self._planta_vacia()
        ):
            self.fin_vaciado_pausa_s = self.ahora
        if tras_ventana and self.fin_vaciado_s is None and self._planta_vacia():
            self.fin_vaciado_s = self.ahora

    def _en_cierre(self, instante):
        """Indica si el instante cae en la pausa de calendario."""
        pausa = self.pausa_calendario
        return pausa is not None and pausa[0] <= instante < pausa[1]

    def _revisar_pausa(self):
        """Al empezar o acabar la pausa rehace las familias en vaciado y sus esperas."""
        if self._en_cierre(self.ahora) == self._en_pausa:
            return
        self._reclasificar()
        self._en_pausa = not self._en_pausa
        if self._en_pausa:
            self._vaciar_agr()
        if self.permitir_ultima_carga_parcial:
            self._familias_completas = set(filter(self._admision_completa, self.rutas))
        if not self._familias_completas:
            for clave, cola in self.colas.items():
                if 0 < len(cola) < self.tramos[clave].carga:
                    self._agr_desde.setdefault(clave, self.ahora)
        self._fijar_esperas(self._clasificar())

    def _admitida_hasta_la_pausa(self, familia):
        """Indica si ya entraron todas las piezas de la familia previas a la pausa."""
        return self.creadas_por_familia[familia] >= self._total_pre_pausa[familia]

    def _planta_vacia(self):
        """Indica si no quedan piezas en curso ni medios de transporte en marcha."""
        return self.creadas == sum(self.terminadas.values()) and not any(
            self.medios.values()
        )

    def _hay_piezas_antes(self, familia, paso, indice=None):
        """Las piezas en cola de retrabajo siguen en cuarentena hasta su reentrada."""
        return super()._hay_piezas_antes(familia, paso, indice) or any(
            f == familia for f, _ in self.en_cuarentena
        )

    def _objetivo_llegadas_actual(self, familia):
        """Considera la meta pre-agosto durante el vaciado del cierre de agosto."""
        if self._en_pausa:
            return self._total_pre_pausa[familia]
        return super()._objetivo_llegadas_actual(familia)

    def _instante_llegada(self, llegada, ordinal):
        """Aplica los cortes de suministro y después la pausa de calendario."""
        cortes = self.interrupcion_suministro.get(llegada.familia, ())
        instante = super()._instante_llegada(llegada, ordinal)
        return _aplicar_pausa(
            instante_con_cortes(instante, cortes), self.pausa_calendario
        )

    def correr(self, llegadas, *args, **kwargs):
        """Inicia calendario, incidencias CMM y bucle de eventos."""
        fin = self.ventana[1]
        if self.pausa_calendario is not None:
            for llegada in llegadas:
                # Los cortes pueden agrupar llegadas, pero conservan su orden.
                self._total_pre_pausa[llegada.familia] += bisect_left(
                    range(llegada.piezas),
                    self.pausa_calendario[0],
                    key=partial(self._instante_llegada, llegada),
                )
        self._programar_turno(0)
        for nombre, indice, inicio_s, *detalle in self.paradas_fijadas:
            self.programar_hito(
                inicio_s, det.CIERRE, self._parar, (nombre, indice, *detalle), indice
            )
        # Dentro de la ventana, un relevo que coincide con la pausa ya la revisa. Tras
        # el cierre no se garantiza que se programe el turno de reapertura.
        hitos = [
            hito
            for hito in self.pausa_calendario or ()
            if hito < self.horizonte_s
            and hito != fin
            and not (0 < hito < fin and hito % TURNO_S == 0)
        ]
        for hito in (*hitos, fin):
            self.programar_hito(hito, det.CIERRE, self._revisar_pausa)
        if self.calibracion_cmm_cada_s and self.calibracion_cmm_duracion_s > 0:
            instante = self.calibracion_cmm_cada_s
            while instante < fin:
                self.programar_hito(instante, det.CIERRE, self._pedir_calibracion_cmm)
                instante += self.calibracion_cmm_cada_s
        if self.averia_cmm_inicio_s is not None:
            self.programar_hito(self.averia_cmm_inicio_s, det.CIERRE, self._averiar_cmm)
        return super().correr(llegadas, *args, **kwargs)

    # Balance de material y cortes.

    def _existencias(self):
        """Recorre el material en recursos y traslados: ``(familia, paso, lugar, ids)``."""
        for (familia, paso), ids in self.en_vuelo.items():
            yield familia, paso, "en_vuelo", ids
        for recurso in self.recursos.values():
            grupos = [(*c, "formando", lote) for c, lote in recurso.formando.items()]
            grupos += [(f, p, "cola_recurso", lote) for f, p, lote in recurso.cola]
            grupos += [
                (*u.trabajo[:2], LUGAR_EN_MAQUINA[u.estado], u.trabajo[2])
                for u in recurso.parque
                if u.trabajo is not None
            ]
            for familia, paso, lugar, lote in grupos:
                yield familia, paso, lugar, [identificador for identificador, _ in lote]

    def _conservacion(self):
        """Concilia identidades físicas por familia, incluidas retenidas y cuarentena."""
        presentes = Counter([*self.en_transito, *self.retenidas, *self.en_cuarentena])
        for familia, _, _, ids in self._existencias():
            presentes.update((familia, identificador) for identificador in ids)
        if any(
            n != 1 or self.piezas[pieza]["fin"] is not None
            for pieza, n in presentes.items()
        ):
            raise RuntimeError(
                "Pieza duplicada o contabilizada a la vez como salida y WIP"
            )
        por_familia = Counter(familia for familia, _ in presentes)
        for familia, n in self.creadas_por_familia.items():
            if por_familia[familia] + self.terminadas[familia] != n:
                raise RuntimeError(f"Balance físico incumplido en {familia}")
        self._comprobar_nodos()

    def _resumen_wip_etapas(self):
        """Descompone las existencias en curso y caudales acumulados por familia y etapa."""
        wip = Counter()
        for familia, paso, lugar, ids in self._existencias():
            wip[familia, paso, lugar] += len(ids)
        for (familia, paso, _), cola in self.colas.items():
            wip[familia, paso, "cola_transporte"] += len(cola)
        for (familia, paso, _), n in self._vuelo_tramo.items():
            wip[familia, paso, "en_vuelo"] += n
        en_cuarentena = Counter(familia for familia, _ in self.en_cuarentena)
        return {
            familia: {
                "etapas": [
                    {
                        "paso": paso + 1,
                        "recurso": definicion.recurso,
                        "entradas": self.entradas_etapa[familia, paso],
                        "salidas": self.salidas_etapa[familia, paso],
                        **{lugar: wip[familia, paso, lugar] for lugar in LUGARES_WIP},
                        "wip_total": sum(
                            wip[familia, paso, lugar] for lugar in LUGARES_WIP
                        ),
                    }
                    for paso, definicion in enumerate(ruta)
                ],
                "retenidas_fin_linea": self._retenidas_por_familia[familia],
                "liberadas_directas": self.liberadas_directas[familia],
                "liberadas_retencion": self.liberadas_desde_retencion[familia],
                "cuarentena": en_cuarentena[familia],
            }
            for familia, ruta in self.rutas.items()
        }

    def _capturar_corte(self, instante_s):
        """Concilia el material y registra la ocupación a la izquierda del corte."""
        self._conservacion()
        super()._capturar_corte(instante_s)
        self.cola_en_corte[instante_s] = {
            "recurso": {n: recurso.esperando() for n, recurso in self.recursos.items()},
            "personal": {g: len(cola) for g, cola in self.peticiones.items()},
            "mantenimiento": self._unidades_sin_tecnico(),
            "laboratorio": len(self.cola_lab),
            "retenidas": {f: n for f, n in self._retenidas_por_familia.items() if n > 0},
            "plazas_reservadas": dict(self.ocupacion),
            "relevos": self.relevos,
            "wip_etapas": self._resumen_wip_etapas(),
        }


DESTINO_PILOTO = "data/fabricacion/resultados/piloto-integrado-u45.json"
ENCAJE_INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
RETENCION_MAX_BASE = {"CUL": 63, "TAP": 72, "CIG": 62}
SOPORTES_LOCALES_CUL01 = 2


# Caso comercial completo de U-45 para las opciones de ``_entradas``.
CASO_U45 = {
    "lavado_dedicado": True,
    "enlaces_cul01_completos": True,
    "flota_cul01_pool": True,
    "con_retencion_max": True,
    "agrupacion_traslado_lab": 4,
    "permitir_ultima_carga_parcial": True,
}


def _entradas(
    *,
    lavado_dedicado=False,
    enlaces_cul01_completos=False,
    flota_cul01_pool=False,
    con_retencion_max=False,
    retencion_q_tap_bastidores=None,
    cola_max_extra=None,
    plazas_extra=None,
    agrupacion_traslado_lab=1,
    sin_desplazamientos=False,
    parque_extra=None,
    dotacion_extra=None,
    **opciones_motor,
):
    """Carga el caso comercial; ``opciones_motor`` pasa tal cual a ``MotorPiloto``."""
    caso = det.construir_referencia()
    rutas = rutas_comerciales_dedicadas(caso)
    parque = dict(parques_comerciales_dedicados(caso)["U45_COM"])
    for recurso, unidades in (parque_extra or {}).items():
        parque[recurso] = parque.get(recurso, 0) + unidades
    id_perfil = datos.load(
        COBERTURA_TURNO,
        pointer="/resumen_plantilla_turno/perfil_operativo_recomendado/id",
    )
    dotacion = dict(
        datos.load(
            COBERTURA_TURNO,
            pointer=f"/simulaciones_directos/{id_perfil}/dotacion_por_grupo",
        )
    )
    for grupo, personas in (dotacion_extra or {}).items():
        dotacion[grupo] = dotacion.get(grupo, 0) + personas
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos["recepcion"] = "recepcion_comun"
    if lavado_dedicado:
        # Dos personas de la misma dotación cubren el lavado. El parque y las plazas no cambian.
        dotacion["CUL"] -= 2
        dotacion["lavado_culata"] = 2
        grupos["lavadora_culata"] = "lavado_culata"

    manut = datos.load(CONTRASTE_MANUT, pointer="/layouts/U-45")
    cadenas = {}
    for clave, cadena in manut["cadenas"].items():
        familia, paso = clave.split("/")
        cadenas[familia, int(paso)] = tuple(
            Tramo(**{k: v for k, v in t.items() if k not in {"id_od", "distancia_ida_m"}})
            for t in cadena
        )
    termico, *resto = cadenas["CIG", 6]
    cadenas["CIG", 6] = (replace(termico, espera_destino_s=ENFRIAMIENTO_BASE_S), *resto)
    plazas = dict(manut["ensayos"]["base"]["capacidad_piezas"])
    flota = dict(manut["flota_base_85"])
    _enlazar_cul01(
        cadenas,
        plazas,
        flota,
        parque,
        caso["intervalo_s"],
        completos=enlaces_cul01_completos,
        pool=enlaces_cul01_completos and flota_cul01_pool,
    )
    plazas.update(plazas_extra or {})

    desplazamientos = dict(datos.load(COBERTURA_TURNO, pointer="/desplazamientos_u45"))
    if sin_desplazamientos:
        desplazamientos["tiempos_intra_celda_s"] = dict.fromkeys(
            desplazamientos["tiempos_intra_celda_s"], 0.0
        )
        desplazamientos["distancias_entre_recursos_m"] = {
            r: dict.fromkeys(d, 0.0)
            for r, d in desplazamientos["distancias_entre_recursos_m"].items()
        }

    retencion_max = None
    if con_retencion_max or retencion_q_tap_bastidores is not None:
        q_tap = datos.load(ENCAJE_COMERCIAL, pointer="/retencion_q_tap")
        bastidores = retencion_q_tap_bastidores
        if bastidores is None:
            bastidores = q_tap["capacidad_bastidores"]
        retencion_max = {
            **RETENCION_MAX_BASE,
            "TAP": int(bastidores) * int(q_tap["piezas_por_bastidor"]),
        }

    traslado_lab_s = 0.0
    if agrupacion_traslado_lab > 1:
        reconc = datos.load(
            ENCAJE_INTRALOGISTICA,
            pointer="/operacion_tripulada_residual/reconciliacion_calidad_sup03",
        )
        muestras = sum(f["muestras_anuales_sup03"] for f in reconc["detalle_flujos_qs"])
        traslado_lab_s = round(
            reconc["horas_transporte_1_a_1_cota_superior"] * 3600.0 / muestras, 3
        )

    return (
        rutas,
        parque,
        caso["intervalo_s"],
        {
            "dotacion": dotacion,
            "fases": adaptar_fases(leer_catalogo(), rutas),
            "grupo_por_recurso": grupos,
            "desplazamientos": desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": {**COLA_MAX_ABIERTAS, **(cola_max_extra or {})},
            "auditorias": _auditorias(rutas),
            "retencion_max": retencion_max,
            "agrupacion_traslado_lab": agrupacion_traslado_lab,
            "tiempo_traslado_grupo_lab_s": traslado_lab_s,
            **opciones_motor,
        },
    )


def _enlazar_cul01(cadenas, plazas, flota, parque, takt, *, completos, pool):
    """Añade los dos enlaces internos de CUL-01, solos o con sus traspasos a máquina.

    Con ``pool`` una flota común de la celda hace todos los tramos; sin ella, cada tramo
    tiene su propio medio.
    """
    encaje = datos.load(ENCAJE_COMERCIAL, pointer="/layouts/U-45")
    distancias = encaje["geometria_local_cul01"]["distancias_traspaso"]
    utilizacion = encaje["revalidacion_local_cul01"]["utilizacion_reparto_local_pct"]
    enlaces = distancias["L1_BRUTO_A"], distancias["L2_A_CIERRES"]
    if pool:
        flota["CUL01_CELDA"] = 6
    else:
        flota.update((enlace["origen"], 1) for enlace in enlaces)

    def tramo_local(origen, destino, medio, recogida, deposito):
        ciclo = utilizacion[medio] / 100.0 * PIEZAS_CUNA * takt
        ida = max(2.0, ciclo - recogida - deposito) / 2.0
        if pool:
            medio = "CUL01_CELDA"
        else:
            flota[medio] = 1
        return Tramo(origen, destino, medio, PIEZAS_CUNA, ida, ida, recogida, deposito)

    if completos:
        plazas.update(
            (f"{maquina}:{lado}", SOPORTES_LOCALES_CUL01 * parque[maquina])
            for maquina, lado in (
                ("CUL-01-BRUTO", "salida"),
                ("CUL-01-A", "entrada"),
                ("CUL-01-A", "salida"),
                ("CUL-01-CIERRES", "entrada"),
            )
        )
    for paso, previa, siguiente, enlace, (recogida, entrega), retorno in zip(
        (2, 3),
        ("BRUTO", "A"),
        ("A", "CIERRES"),
        enlaces,
        *_tiempos_enlace_desde_distancias(distancias),
        strict=True,
    ):
        origen, destino = enlace["origen"], enlace["destino"]
        plazas.update(dict.fromkeys((origen, destino), PLAZAS_EXTREMO * PIEZAS_CUNA))
        cadena = (
            Tramo(
                origen,
                destino,
                "CUL01_CELDA" if pool else origen,
                PIEZAS_CUNA,
                entrega - recogida,
                math.fsum(retorno),
                recogida,
                0.0,
            ),
        )
        if completos:
            acopio = f"CUL-{previa}_a_{origen}"
            reparto = f"{destino}_a_CUL-{siguiente}"
            cadena = (
                tramo_local(f"CUL-01-{previa}:salida", origen, acopio, 60.0, 15.0),
                *cadena,
                tramo_local(destino, f"CUL-01-{siguiente}:entrada", reparto, 15.0, 60.0),
            )
        cadenas["CUL", paso] = cadena


def _auditorias(rutas):
    """Lee las auditorías de SUP-03 que siguen a cada paso de la ruta."""
    laboratorio = datos.load(METODO_SUP03, pointer="/laboratorio_sup03")
    margen = (
        1
        + laboratorio["carga_humana_total"]["margen_blancos_arranques_calibracion_pct"]
        / 100
    )
    auditorias = defaultdict(list)
    for fila in laboratorio["auditorias"]:
        familia = fila["familia"]
        origen = fila["operacion_origen"].split("/")[-1]
        paso = next(
            i + 1
            for i, p in enumerate(rutas[familia])
            if any(s.id == origen for s in p.suboperaciones)
        )
        cada = re.search(r"(?:cada|de) (\d[\d.]*)", fila["frecuencia"])[1]
        auditorias[familia, paso].append(
            Auditoria(
                fila["equipo"],
                int(cada.replace(".", "")),
                fila["ocupacion_equipo_s_muestra"],
                fila["atencion_humana_s_muestra"] * margen,
            )
        )
    return dict(auditorias)


def _flujos_crn(rutas, parque, rng):
    """Deriva un flujo CRN por (familia, recurso) y otro por (recurso, unidad)."""
    if rng is None:
        return None, None
    claves = (
        sorted({(f, p.recurso) for f, ruta in rutas.items() for p in ruta}),
        sorted((r, i) for r, unidades in parque.items() for i in range(unidades)),
    )
    return tuple(
        {
            clave: np.random.default_rng(hijo)
            for clave, hijo in zip(
                grupo, flujo.bit_generator.seed_seq.spawn(len(grupo)), strict=True
            )
        }
        for grupo, flujo in zip(claves, rng[:2], strict=True)
    )


def _inicio_regimen(horas, horas_llegadas):
    """Hora de inicio del último ciclo semanal completo de cortes, tras dos turnos de arranque."""
    ultimo = max(h for h in horas if h <= horas_llegadas + 1e-9)
    return 16 + max(0, (ultimo - 160) // CICLO_H) * CICLO_H


def _horas(segundos, decimales=3):
    """Pasa a horas redondeadas un tiempo o cada valor de un diccionario de tiempos."""
    if isinstance(segundos, dict):
        return {k: _horas(v, decimales) for k, v in segundos.items()}
    return round(segundos / 3600.0, decimales)


def _media(valores):
    """Media de una lista, cero si está vacía."""
    return sum(valores) / len(valores) if valores else 0.0


def _resumen_regimen_ventana(instantaneas, horas_llegadas, parque, opciones, horas_caminata):
    """Resume horas y utilización reales en la ventana de régimen para alimentar costes (Bloque 7)."""
    cortes_turno = [
        s
        for s in instantaneas
        if math.isclose(s.instante_s / TURNO_S, round(s.instante_s / TURNO_S), abs_tol=1e-6)
    ]
    por_hora = {round(s.instante_s / 3600): s for s in cortes_turno}
    if not por_hora:
        return None
    inicio_h = _inicio_regimen(por_hora, horas_llegadas)
    fin_h = inicio_h + 144
    if inicio_h in por_hora and fin_h in por_hora:
        s_ini, s_fin = por_hora[inicio_h], por_hora[fin_h]
    else:
        if len(cortes_turno) >= 3:
            n_turnos = max(2, ((len(cortes_turno) - 3) // 2) * 2)
            s_ini, s_fin = cortes_turno[-(n_turnos + 1)], cortes_turno[-1]
        else:
            s_ini, s_fin = instantaneas[0], instantaneas[-1]
        inicio_h, fin_h = s_ini.instante_s / 3600, s_fin.instante_s / 3600
    dur_s = s_fin.instante_s - s_ini.instante_s
    dur_h = dur_s / 3600.0
    if dur_h <= 0:
        return None

    def en_ventana(campo, recurso):
        return getattr(s_fin, campo).get(recurso, 0.0) - getattr(s_ini, campo).get(
            recurso, 0.0
        )

    dotacion = opciones["dotacion"]
    por_grupo = {
        g: {"dotacion": n, "horas_reserva_manual_h": 0.0, "horas_espera_h": 0.0}
        for g, n in dotacion.items()
    }
    totales = Counter()
    por_recurso = {}
    for rec, uds in parque.items():
        tiempos = {
            "proceso": en_ventana("proceso_s", rec),
            "preparacion": en_ventana("preparacion_s", rec),
            "bloqueo": en_ventana("bloqueo_s", rec),
            "reparacion": en_ventana("reparacion_por_recurso_s", rec),
            "espera_mantenimiento": en_ventana("espera_mantenimiento_por_recurso_s", rec),
        }
        for nombre, segundos in tiempos.items():
            totales[nombre] += segundos
        grupo = por_grupo[opciones["grupo_por_recurso"][rec]]
        grupo["horas_reserva_manual_h"] += en_ventana("reserva_personal_s", rec) / 3600.0
        grupo["horas_espera_h"] += en_ventana("espera_personal_s", rec) / 3600.0
        trabajo = tiempos["proceso"] + tiempos["preparacion"]
        averia = tiempos["reparacion"] + tiempos["espera_mantenimiento"]
        por_recurso[rec] = {
            "unidades": uds,
            "horas_trabajo_h": _horas(trabajo),
            "horas_bloqueo_h": _horas(tiempos["bloqueo"]),
            "horas_reparacion_h": _horas(tiempos["reparacion"]),
            "horas_espera_mant_h": _horas(tiempos["espera_mantenimiento"]),
            "utilizacion_reloj_pct": round(100.0 * trabajo / (uds * dur_s), 2),
            "disponibilidad_vdi3423_pct": round(100.0 * trabajo / (trabajo + averia), 3)
            if trabajo + averia > 0
            else 100.0,
        }

    for d in por_grupo.values():
        d["horas_reserva_manual_h"] = round(d["horas_reserva_manual_h"], 3)
        d["horas_espera_h"] = round(d["horas_espera_h"], 3)
        d["utilizacion_manual_sobre_turno_pct"] = round(
            100.0 * d["horas_reserva_manual_h"] / (d["dotacion"] * dur_h), 2
        )

    directos = sum(dotacion.values())
    manual_h = sum(d["horas_reserva_manual_h"] for d in por_grupo.values())
    marcha_h = horas_caminata * (dur_h / max(1e-9, horas_llegadas))
    return {
        "ventana_inicio_h": round(inicio_h, 3),
        "ventana_fin_h": round(fin_h, 3),
        "duracion_h": round(dur_h, 3),
        "salidas_ventana": {
            f: s_fin.terminadas_por_familia[f] - s_ini.terminadas_por_familia[f]
            for f in det.FAMILIAS
        },
        "maquinas": {
            **{f"{nombre}_total_h": _horas(s) for nombre, s in totales.items()},
            "fallos_total": sum(en_ventana("fallos_por_recurso", rec) for rec in parque),
            "por_recurso": por_recurso,
        },
        "personal": {
            "directos_por_turno": directos,
            "horas_reserva_manual_h_persona": round(manual_h, 3),
            "horas_espera_h_persona": round(
                sum(d["horas_espera_h"] for d in por_grupo.values()), 3
            ),
            "horas_desplazamiento_est_h_persona": round(marcha_h, 3),
            "utilizacion_manual_directos_pct": round(
                100.0 * manual_h / (directos * dur_h), 2
            ),
            "utilizacion_con_desplazamiento_pct": round(
                100.0 * (manual_h + marcha_h) / (directos * dur_h), 2
            ),
            "por_grupo": por_grupo,
        },
    }


def instante_con_cortes(instante, cortes):
    """Instante de una admisión tras los cortes ``(inicio_s, duración_s, desplaza)``, en reloj productivo.

    Los cortes van ordenados y cada uno se aplica sobre el instante ya desplazado por los anteriores.
    Con ``desplaza`` las admisiones posteriores se retrasan la duración del corte; sin él, las
    que caen dentro se admiten al terminar.
    """
    for t_ini, dur, desplaza in cortes:
        if desplaza:
            if instante >= t_ini:
                instante += dur
        elif t_ini <= instante < t_ini + dur:
            instante = t_ini + dur
    return instante


def _aplicar_pausa(instante, pausa):
    """Traslada al calendario el tiempo productivo desde el inicio de la pausa."""
    if pausa is not None and instante >= pausa[0]:
        return instante + (pausa[1] - pausa[0])
    return instante


def _correr(
    entradas,
    piezas,
    politica,
    rng=None,
    *,
    comprobar=False,
    corte_eval_s=None,
    interrupcion_suministro=None,
    pausa_calendario=None,
    limite_eventos=None,
):
    """Ejecuta una trayectoria, verifica su balance y resume las ventanas."""
    rutas, parque, takt, opciones = entradas
    if not isinstance(piezas, dict):
        piezas = dict.fromkeys(det.FAMILIAS, piezas)
    piezas = {f: int(piezas[f]) for f in det.FAMILIAS}
    max_piezas = max(piezas.values())
    fin_llegadas = max_piezas * takt
    if interrupcion_suministro:
        fin_llegadas += max(
            sum(dur for _, dur, desplaza in cortes if desplaza)
            for cortes in interrupcion_suministro.values()
        )
    fin_llegadas = _aplicar_pausa(fin_llegadas, pausa_calendario)
    corte_s = fin_llegadas if corte_eval_s is None else float(corte_eval_s)
    fin = max(fin_llegadas, corte_s)
    paso_bloque = max(1, max_piezas // 400 // BLOQUE) * BLOQUE
    bloques = {0, *piezas.values(), *range(paso_bloque, max_piezas, paso_bloque)}
    cortes_s = sorted(
        {
            *(_aplicar_pausa(i * takt, pausa_calendario) for i in bloques),
            *(i * TURNO_S for i in range(1, math.floor(fin / TURNO_S) + 1)),
            *(pausa_calendario or ()),
            fin_llegadas,
            corte_s,
        }
    )
    cortes_s = [t for t in cortes_s if t <= fin + 1e-9]
    rng_ciclos, rng_fallos = rng[:2] if rng else (None, None)
    rng_ciclos_por_clave, rng_fallos_por_unidad = _flujos_crn(rutas, parque, rng)
    motor = MotorPiloto(
        rutas,
        parque,
        politica,
        ventana=(0, corte_s),
        cortes_s=cortes_s,
        conservar_intervalos=False,
        rng_ciclos=rng_ciclos,
        rng_fallos=rng_fallos,
        rng_ciclos_por_clave=rng_ciclos_por_clave,
        rng_fallos_por_unidad=rng_fallos_por_unidad,
        interrupcion_suministro=interrupcion_suministro,
        pausa_calendario=pausa_calendario,
        **opciones,
    )
    if limite_eventos is None:
        limite_eventos = max(MAX_EVENTOS, 120 * sum(piezas.values()))
    res = motor.correr(
        [det.Llegadas(f, piezas[f], takt) for f in det.FAMILIAS],
        comprobar=comprobar,
        limite_eventos=int(limite_eventos),
    )
    motor._conservacion()
    pendiente = {
        "en curso": res.base.en_curso,
        "plazas": sum(motor.ocupacion.values()),
        "medios": sum(motor.medios.values()),
        "lotes en ensayo": len(motor.lotes_en_ensayo),
        "cola de laboratorio": len(motor.cola_lab),
        "muestras sin agrupar": len(motor.bolsa_traslado_lab),
        "traslados de laboratorio": motor.traslados_lab_en_curso,
        "cuarentena": len(motor.en_cuarentena),
        "cola de mantenimiento": motor._unidades_sin_tecnico(),
        "tope de fallos": res.tope_fallos_alcanzado,
    }
    if any(pendiente.values()):
        raise RuntimeError(
            "La corrida no vació el sistema o alcanzó un tope: "
            f"{ {k: v for k, v in pendiente.items() if v} }. "
            f"Terminadas: {res.base.terminadas}; retenidas: {len(motor.retenidas)}; colas: "
            f"{ {r: rec.esperando() for r, rec in motor.recursos.items() if rec.esperando()} }."
        )
    fines = {
        f: sorted(fin_p for _, _, fin_p in res.salidas_piezas[f]) for f in det.FAMILIAS
    }
    if any(len(fines[f]) != n for f, n in piezas.items()):
        raise RuntimeError("El vaciado no liberó todos los identificadores por familia")

    def instantanea(instante):
        return next(s for s in res.instantaneas_cortes if abs(s.instante_s - instante) <= 1e-6)

    corte_fin = next(
        s for s in reversed(res.instantaneas_cortes) if abs(s.instante_s - corte_s) <= 1e-6
    )
    if corte_s >= fin_llegadas - 1e-6 and corte_fin.entradas_por_familia != piezas:
        raise RuntimeError("El último corte no contiene todas las entradas")
    series = [
        {
            "hora": s.instante_s / 3600,
            "entradas": s.entradas_por_familia,
            "salidas": s.terminadas_por_familia,
            "wip": s.wip_por_familia,
            "fallos": s.fallos,
            "espera_mantenimiento_s": s.espera_mantenimiento_s,
            "colas": motor.cola_en_corte[s.instante_s],
        }
        for s in res.instantaneas_cortes
    ]
    for a, b in pairwise(series):
        for f in det.FAMILIAS:
            if b["wip"][f] - a["wip"][f] != (
                b["entradas"][f] - a["entradas"][f] - b["salidas"][f] + a["salidas"][f]
            ):
                raise RuntimeError(
                    "No se concilian entradas, WIP y salidas entre cortes"
                )
    subida = {
        f: {
            "primera_salida_h": fines[f][0] / 3600,
            "salidas_24h": sum(t < HORAS_RETORNO * 3600 for t in fines[f]),
            "salidas_vaciado": n - corte_fin.terminadas_por_familia[f],
            "vaciado_desde_corte_h": max(
                0.0, fines[f][-1] - _aplicar_pausa(n * takt, pausa_calendario)
            )
            / 3600,
        }
        for f, n in piezas.items()
    }
    manutencion = motor.resumen_manutencion()
    manutencion["tramos"] = {
        "/".join(map(str, k)): v for k, v in manutencion["tramos"].items()
    }
    regimen = _resumen_regimen_ventana(
        res.instantaneas_cortes,
        fin_llegadas / 3600,
        parque,
        opciones,
        motor.caminata_s / 3600,
    )
    if regimen is not None:
        regimen["manutencion_flota_utilizacion_pct"] = {
            g: None if u is None else round(100.0 * u, 2)
            for g, u in manutencion["flota_utilizacion"].items()
        }
    cola_eval = motor.cola_en_corte[corte_fin.instante_s]
    agosto = None
    if pausa_calendario is not None:
        cierre, reapertura = pausa_calendario
        al_cierre, al_reabrir = map(instantanea, pausa_calendario)
        vaciado = motor.fin_vaciado_pausa_s
        agosto = {
            "cierre_agosto_h": _horas(cierre),
            "reapertura_agosto_h": _horas(reapertura),
            "horas_cierre": _horas(reapertura - cierre),
            "entradas_pre_agosto": al_cierre.entradas_por_familia,
            "salidas_al_cierre_agosto": al_cierre.terminadas_por_familia,
            "wip_al_cierre_agosto": al_cierre.wip_por_familia,
            "wip_etapas_al_cierre_agosto": motor.cola_en_corte[al_cierre.instante_s][
                "wip_etapas"
            ],
            "wip_al_reabrir_agosto": al_reabrir.wip_por_familia,
            "duracion_vaciado_agosto_h": (
                None if vaciado is None else _horas(vaciado - cierre, 4)
            ),
        }
    ultima_salida_s = max(t[-1] for t in fines.values())
    fin_vaciado_s = motor.fin_vaciado_s
    resumen = {
        "regimen_pausas": "cobertura_continua",
        "paradas_fijadas_hechas": motor.paradas_hechas,
        "horas_llegadas": fin_llegadas / 3600,
        "hora_corte_evaluacion": corte_s / 3600,
        "entradas_por_familia": corte_fin.entradas_por_familia,
        "salidas_al_corte": corte_fin.terminadas_por_familia,
        "conformes_al_corte": {
            f: n - motor.desechadas_al_corte[f]
            for f, n in corte_fin.terminadas_por_familia.items()
        },
        "wip_al_corte": corte_fin.wip_por_familia,
        "wip_etapas_al_corte": cola_eval["wip_etapas"],
        "transicion_agosto": agosto,
        "retenidas_al_corte": cola_eval["retenidas"],
        "mantenimiento_detalle": {
            "preventivo_ejecutado_h": _horas(motor.preventivo_ejecutado_s),
            "fallos_por_especialidad": dict(motor.fallos_por_especialidad),
            "espera_mant_por_especialidad_h": _horas(motor.espera_mant_por_especialidad_s),
            "reparacion_por_recurso_h": _horas(res.reparacion_por_recurso_s),
            "espera_mant_por_recurso_h": _horas(res.espera_mantenimiento_por_recurso_s),
            "fallos_por_recurso": dict(res.fallos_por_recurso),
            "bloqueo_por_recurso_h": _horas(corte_fin.bloqueo_s),
            "espera_personal_por_recurso_h": _horas(corte_fin.espera_personal_s),
        },
        "salidas_tras_vaciado": res.base.terminadas,
        "relevos_durante_llegadas": cola_eval["relevos"],
        "horas_hasta_ultima_salida": ultima_salida_s / 3600,
        "horas_hasta_vaciado_operativo": (
            ultima_salida_s if fin_vaciado_s is None else fin_vaciado_s
        )
        / 3600,
        "arranque_y_vaciado": subida,
        "fallos_antes_corte": corte_fin.fallos,
        "fallos_incluido_vaciado": res.fallos,
        "reparaciones_finalizadas_h": [t / 3600 for t in motor.fin_reparaciones],
        "espera_mantenimiento_total_h": res.espera_mantenimiento_s / 3600,
        "espera_personal_h": sum(res.espera_personal_s.values()) / 3600,
        "desplazamientos_personal_h": motor.caminata_s / 3600,
        # Trayectoria completa, vaciado incluido.
        "personal_por_grupo": {
            g: {
                "dotacion": n,
                "manual_h": sum(
                    t
                    for r, t in res.reserva_personal_s.items()
                    if opciones["grupo_por_recurso"][r] == g
                )
                / 3600,
                "marcha_h": motor.caminata_por_grupo[g] / 3600,
            }
            for g, n in opciones["dotacion"].items()
        },
        "manutencion": manutencion,
        "recarga_flota": {
            "recargas": dict(motor.recargas_flota),
            "tiempo_total_h": _horas(motor.tiempo_recarga_flota_s),
        },
        "picos": {
            "nodos_culata_piezas": dict(motor.pico_nodos_culata),
            "wip_familia_piezas": motor.pico_wip,
            "cola_recurso_piezas": dict(motor.pico_cola_recurso),
            "cola_personal_peticiones": dict(motor.pico_cola_personal),
            "cola_transporte_piezas": {
                "/".join(map(str, k)): n for k, n in motor.pico_cola_transporte.items()
            },
            "cola_mantenimiento_unidades": motor.pico_cola_mantenimiento,
            "cola_lab_muestras": motor.pico_lab,
            "cola_laboratorio_por_equipo": dict(motor.pico_lab_por_equipo),
            "retencion_auditoria_piezas": motor.pico_retencion,
            "retencion_auditoria_bastidores": {
                f: math.ceil(n / 12) for f, n in motor.pico_retencion.items()
            },
            "bloqueo_retencion_eventos": dict(motor.bloqueos_retencion_eventos),
            "bloqueo_retencion_h": _horas(motor.bloqueo_retencion_s, 4),
        },
        "laboratorio": {
            "auditorias_completadas": len(motor.espera_lab_s),
            "espera_cola_media_s": _media(motor.espera_lab_s),
            "espera_maxima_s": max(motor.espera_lab_s, default=0),
            "agrupacion_traslado": motor.agrupacion_traslado_lab,
            "viajes_muestras": motor.viajes_lab,
            "traslado_muestras_h": _horas(motor.traslado_lab_s, 4),
            "espera_agrupacion_media_s": _media(motor.espera_agrupacion_lab_s),
            "espera_agrupacion_max_s": max(motor.espera_agrupacion_lab_s, default=0.0),
            "tiempo_liberacion_lote_media_s": _media(motor.tiempo_liberacion_lote_s),
            "tiempo_liberacion_lote_max_s": max(
                motor.tiempo_liberacion_lote_s, default=0.0
            ),
            "calibraciones_cmm": motor.calibraciones_cmm,
            "lotes_repetidos": len(motor.lotes_repetidos),
            "ocupacion_equipo_h": _horas(motor.ocupacion_equipo_lab_s, 4),
            "trabajo_tecnico_h": _horas(motor.trabajo_tecnico_lab_s, 4),
        },
        "calidad": {
            "retrabajos_por_puerta": dict(motor.retrabajos_por_puerta),
            "cuarentena_max_piezas": motor.pico_cuarentena,
            "desechadas_por_familia": dict(motor.desechadas_por_familia),
        },
        "regimen_39_2": regimen,
        "cortes": series,
    }
    fines_proceso = {f: sorted(motor.fines_proceso[f]) for f in det.FAMILIAS}
    return resumen, fines, fines_proceso


def _tramos(resumen):
    """Mide dos mitades del ciclo de régimen (16/88/160 h o 184/256/328 h) y la pendiente OLS del WIP."""
    cortes_turno = [s for s in resumen["cortes"] if (s["hora"] / 8).is_integer()]
    por_hora = {round(s["hora"]): s for s in cortes_turno}
    inicio_h = _inicio_regimen(por_hora, resumen["horas_llegadas"])
    limites = [por_hora.get(inicio_h + h) for h in (0, 72, 144)]
    if None in limites:
        medio_ciclo = (len(cortes_turno) - 3) // 2
        limites = [cortes_turno[-(i * medio_ciclo + 1)] for i in (2, 1, 0)]
    inicio, medio, fin = limites
    ventana = [
        s
        for s in cortes_turno
        if inicio["hora"] - 1e-9 <= s["hora"] <= fin["hora"] + 1e-9
    ]
    horas = [s["hora"] for s in ventana]
    n = len(horas)
    sh = math.fsum(horas)
    denom = n * math.fsum(h * h for h in horas) - sh * sh

    def pendiente_wip(familia):
        if n < 2 or denom == 0:
            return 0.0
        w = [s["wip"][familia] for s in ventana]
        shw = math.fsum(h * wi for h, wi in zip(horas, w, strict=True))
        return (n * shw - sh * math.fsum(w)) / denom

    return {
        f: {
            "tramos": [
                {
                    "inicio_h": a["hora"],
                    "fin_h": b["hora"],
                    "caudal_pz_h": (b["salidas"][f] - a["salidas"][f])
                    / (b["hora"] - a["hora"]),
                    "wip_inicio": a["wip"][f],
                    "wip_fin": b["wip"][f],
                }
                for a, b in ((inicio, medio), (medio, fin))
            ],
            "pendiente_wip_pz_h": pendiente_wip(f),
        }
        for f in det.FAMILIAS
    }


VENTANA_PERMANENCIA_S = 2 * 3600


def _absorcion_banda(
    fines_nominal,
    fines_paro,
    inicio_paro,
    reparacion,
    cierre,
    takt,
    lote=1,
    ventana_permanencia_s=VENTANA_PERMANENCIA_S,
):
    """Mide retorno sostenido a la banda de 4 pz tras el pico y saldo al corte."""
    saldo_corte = bisect_right(fines_nominal, cierre) - bisect_right(fines_paro, cierre)
    if saldo_corte > TOLERANCIA_BANDA_PIEZAS:
        return None, saldo_corte
    indices = range(lote - 1, min(len(fines_nominal), len(fines_paro)), lote)
    puntos = [
        (fines_nominal[i], (fines_paro[i] - fines_nominal[i]) / takt)
        for i in indices
        if inicio_paro <= fines_nominal[i] < cierre
    ]
    if len(puntos) < 2:
        return None, saldo_corte
    idx_pico = max(range(len(puntos)), key=lambda i: puntos[i][1])
    if puntos[idx_pico][1] <= TOLERANCIA_BANDA_PIEZAS:
        return 0.0, saldo_corte
    # Al recorrer hacia atrás basta conocer la primera salida de banda posterior.
    # Cada ventana válida sustituye a la anterior hasta hallar la más temprana.
    siguiente_exceso = math.inf
    candidato = None
    for idx in range(len(puntos) - 1, idx_pico, -1):
        t_ini, lag = puntos[idx]
        if t_ini < reparacion:
            break
        if lag > TOLERANCIA_BANDA_PIEZAS:
            siguiente_exceso = t_ini
            continue
        t_fin = min(cierre, t_ini + ventana_permanencia_s) + 1e-9
        if idx + 1 < len(puntos) and puntos[idx + 1][0] <= t_fin < siguiente_exceso:
            candidato = t_ini - reparacion
    return candidato, saldo_corte


def _recuperacion_por_familia(fallos, piezas, takt, nominal, paro, *, en_horas=False):
    """Recuperación y absorción de las paradas ``fallos`` frente al mismo nominal."""
    resumen, liberadas_paro, proceso_paro = paro
    _, liberadas_nominal, proceso_nominal = nominal
    inicio_paro = min(f.inicio_s for f in fallos)
    fin_reparacion = max(resumen["reparaciones_finalizadas_h"]) * 3600
    cierre = piezas * takt
    recuperacion = {}
    for f in det.FAMILIAS:
        r = recuperacion[f] = _recuperacion(
            liberadas_nominal[f],
            liberadas_paro[f],
            intervalo=takt,
            cortes=[*range(0, piezas, round(15 * 60 / takt)), piezas],
            inicio_fallo=inicio_paro,
            fin_reparacion=fin_reparacion,
        )
        for absorcion, saldo, antes, despues, lote in (
            ("proceso", "proceso", proceso_nominal, proceso_paro, 1),
            ("liberada", "liberado", liberadas_nominal, liberadas_paro, LOTE_LIBERACION[f]),
        ):
            tiempo, falta = _absorcion_banda(
                antes[f], despues[f], inicio_paro, fin_reparacion, cierre, takt, lote
            )
            if en_horas:
                r[f"absorcion_{absorcion}_h"] = None if tiempo is None else _horas(tiempo)
            else:
                r[f"absorcion_{absorcion}_s"] = tiempo
            r[f"saldo_{saldo}_al_corte"] = falta
    return recuperacion


def _parada_puntual(entradas, piezas, nominal, recurso):
    """Compara la parada aislada de una unidad con el mismo nominal."""
    fallo = FalloExplicito(recurso, 0, 4 * TURNO_S, 45 * 60)
    paro = _correr(entradas, piezas, Politica(fallos=(fallo,)))
    puntual = paro[0]
    puntual["fallo"] = asdict(fallo)
    puntual["recuperacion"] = _recuperacion_por_familia(
        (fallo,), piezas, entradas[2], nominal, paro
    )
    return puntual


def muestras_destructivas(familia, entradas):
    """Piezas que consume la metalografía del cigüeñal para un número de entradas."""
    if familia != "CIG":
        return 0
    return math.ceil(entradas / MUESTRA_DESTRUCTIVA_CIG_CADA)


def _perdida_transicion(nominal, reinicio, takt):
    """Piezas que faltan frente al takt al vaciar y reabrir 24 h, por familia."""
    return {
        f: (nominal["arranque_y_vaciado"][f]["vaciado_desde_corte_h"] + HORAS_RETORNO)
        * 3600
        / takt
        - nominal["arranque_y_vaciado"][f]["salidas_vaciado"]
        - reinicio["arranque_y_vaciado"][f]["salidas_24h"]
        for f in det.FAMILIAS
    }


def _corrida_medida(tarea):
    """Ejecuta ``(entradas, piezas, politica, rng, opciones)`` y mide las mitades del régimen."""
    entradas, piezas, politica, rng, opciones = tarea
    corrida = _correr(entradas, piezas, politica, rng, **opciones)
    corrida[0]["estabilidad"] = _tramos(corrida[0])
    return corrida


def _mapear(funcion, tareas, procesos):
    """Aplica la función a cada tarea, en paralelo si se pide más de un proceso."""
    procesos = min(procesos, len(tareas))
    if procesos <= 1:
        return list(map(funcion, tareas))
    with ProcessPoolExecutor(max_workers=procesos) as executor:
        return list(executor.map(funcion, tareas))


def _estadistica_caudal(corridas):
    """Aplica el IC entre réplicas a cada mitad, a la ventana y a la pendiente OLS del WIP."""
    por_familia = {}
    for familia in det.FAMILIAS:
        caudales = [
            [
                tramo["caudal_pz_h"]
                for tramo in corrida["estabilidad"][familia]["tramos"]
            ]
            for corrida in corridas
        ]
        pendientes = [
            corrida["estabilidad"][familia]["pendiente_wip_pz_h"]
            for corrida in corridas
        ]
        por_familia[familia] = {
            "mitades": [
                asdict(estimar(list(mitad))) for mitad in zip(*caudales, strict=True)
            ],
            "ventana": asdict(estimar([(a + b) / 2 for a, b in caudales])),
            "pendiente_wip_pz_h": asdict(estimar(pendientes)),
        }
    return por_familia


def calcular(
    *,
    piezas=9000,
    replicas=4,
    procesos=1,
    comprobar=False,
    lavado="base",
    solo_nominal=False,
    solo_paradas_lavado=False,
):
    """Contrasta el nominal con paradas, rearranque y sensibilidades de avería."""
    entradas = _entradas(lavado_dedicado=lavado == "dedicado")
    rutas, parque, takt, opciones = entradas
    if not 1800 <= piezas <= MAX_PIEZAS // len(det.FAMILIAS) or any(
        piezas % n
        for n in (
            BLOQUE,
            *(p.piezas_ciclo for r in rutas.values() for p in r),
            *(t.carga for c in opciones["cadenas"].values() for t in c),
        )
    ):
        raise ValueError(
            "La campaña necesita al menos 1.800 entradas y cargas completas"
        )
    corrida_nominal = _corrida_medida(
        (entradas, piezas, Politica(), None, {"comprobar": comprobar})
    )
    nominal = corrida_nominal[0]
    informe = {
        "objetivo_pz_h": 3600 / takt,
        "entradas_pz_h": 3600 / takt,
        "lavado": lavado,
        "horas_calendario_anual": HORAS_ANUALES,
        "semilla": SEMILLA,
        "nominal": nominal,
    }
    if solo_nominal:
        return informe
    parada = partial(_parada_puntual, entradas, piezas, corrida_nominal)
    if solo_paradas_lavado:
        recursos = ("lavadora_culata", "lavadora_tapa")
        paradas = _mapear(parada, recursos, procesos)
        return {**informe, "paradas_lavado": dict(zip(recursos, paradas, strict=True))}
    puntual = parada("torno_pistas_OP20")

    # Se cierra tras liberar el último lote y devolver el último medio.
    # El turno tras el cierre parte con otro motor y arranca sobre su propio reloj.
    reinicio, _, _ = _correr(entradas, 1800, Politica())
    vacio = nominal["horas_hasta_vaciado_operativo"]
    calidad = rechazo.calcular()
    eta = calidad["calidad_estimada"]
    p_u = calidad["rechazo_limite_superior"]
    reserva = calidad["entradas_planificadas_por_familia"]
    por_familia = {}
    for f, deficit in _perdida_transicion(nominal, reinicio, takt).items():
        brutas = math.floor(HORAS_ANUALES * 3600 / takt - deficit)
        buenas = math.floor(brutas * eta)
        muestras = muestras_destructivas(f, brutas)
        vaciado = nominal["arranque_y_vaciado"][f]
        arranque = reinicio["arranque_y_vaciado"][f]
        por_familia[f] = {
            "vaciado_desde_corte_h": vaciado["vaciado_desde_corte_h"],
            "salidas_en_vaciado": vaciado["salidas_vaciado"],
            "primera_salida_tras_reabrir_h": arranque["primera_salida_h"],
            "salidas_primeras_24h_tras_reabrir": arranque["salidas_24h"],
            "deficit_frente_al_takt_en_transicion_piezas": deficit,
            "brutas_calendario_menos_transicion_floor": brutas,
            "buenas_esperadas_eta_floor": buenas,
            "muestras_destructivas_anuales": muestras,
            "entregables_tras_muestras_eta_floor": buenas - muestras,
            "brutas_pendientes_sobre_reserva": reserva - brutas,
        }
    rearranque = {
        "corte_llegadas_h": nominal["horas_llegadas"],
        "vaciado_previo_h": vacio,
        "fin_cierre_horas_sobre_reloj_civil": vacio + CIERRE_AGOSTO_H,
        "horas_cerrado_calendario": CIERRE_AGOSTO_H,
        "regla_entera": "floor",
        "calidad_referencia": {
            "eta_puntual": eta,
            "p_U_cota_superior": p_u,
            "rendimiento_cota_1_menos_p_U": 1 - p_u,
            "entradas_reserva_anual_por_familia": reserva,
            "muestras_destructivas_metalografia_cig": muestras_destructivas(
                "CIG", reserva
            ),
        },
        "por_familia": por_familia,
    }

    casos = [
        (esc["id"], (entradas, piezas, _politica_u45_disponibilidad(parque, esc), rng, {}))
        for esc in CASOS_ALEATORIOS
        for rng in flujos(SEMILLA, replicas)
    ]
    grupos = defaultdict(list)
    corridas = _mapear(_corrida_medida, [tarea for _, tarea in casos], procesos)
    for (nombre, _), (resumen, _, _) in zip(casos, corridas, strict=True):
        grupos[nombre].append(resumen)
    return {
        **informe,
        "parada_op20": puntual,
        "rearranque_nominal": rearranque,
        "variabilidad": dict(grupos),
        "estadistica_caudal": {
            nombre: _estadistica_caudal(corridas) for nombre, corridas in grupos.items()
        },
    }


def _caudal_regimen(resumen, familia):
    """Caudal medio de las dos mitades del régimen."""
    tramos = resumen["estabilidad"][familia]["tramos"]
    return round(sum(t["caudal_pz_h"] for t in tramos) / 2, 3)


def ensayar_riesgos_p2(*, piezas=3600, replicas_q_tap=4, procesos=1):
    """Ejecuta los ensayos integrados de los riesgos P2 (06, 09, 10, 11, 12, 16, 17, 18)."""
    if piezas < 1800 or piezas % BLOQUE:
        raise ValueError("piezas debe ser >= 1800 y múltiplo de 180")
    dedicado = partial(_entradas, lavado_dedicado=True)
    base = dedicado()
    _, parque, takt, _ = base
    pol_996, pol_980 = (_politica_u45_disponibilidad(parque, e) for e in CASOS_ALEATORIOS)
    rng_comun = next(flujos(SEMILLA, 1))
    tareas = {}

    def ensayar(riesgo, caso, entradas=base, politica=pol_996, rng=rng_comun, **opciones):
        tareas[riesgo, caso] = entradas, piezas, politica, rng, opciones

    # 1. Riesgo 06: Q-TAP a 6 bastidores (72 pz) vs 5 bastidores (60 pz) en A996 y A980
    for bast in (6, 5):
        entradas = dedicado(retencion_q_tap_bastidores=bast)
        for esc, politica in (("A996_base", pol_996), ("A980_ZF", pol_980)):
            for i, rng in enumerate(flujos(SEMILLA, replicas_q_tap)):
                ensayar("qtap", (bast, esc, i), entradas, politica, rng)

    # 2. Riesgo 09: CUL-02 a +4% variando cota de cola, dotación, desplazamientos y puestos
    cota = {"cola_max_extra": {"banco_culata": 32}}
    for caso, opciones in (
        ("abierta_mas4", {}),
        ("acotada_32_mas4", cota),
        ("acotada_32_mas2_op_cul", {**cota, "dotacion_extra": {"CUL": 2}}),
        ("acotada_32_sin_desplaz", {**cota, "sin_desplazamientos": True}),
        ("acotada_32_mas1_cul02", {**cota, "parque_extra": {"banco_culata": 1}}),
    ):
        rutas, maquinas, _, resto = dedicado(**opciones)
        ensayar("cul02", caso, (rutas, maquinas, takt / 1.04, resto))

    # 3. Riesgo 11: Interrupción de suministro (con recuperación y desplazando cola)
    t_corte = min(40 * 3600.0, 0.45 * piezas * takt)
    for caso, desplaza, opciones in (
        ("bache_4h_recuperable", False, {}),
        ("retraso_4h_no_recuperado", True, {"corte_eval_s": piezas * takt}),
    ):
        cortes = {f: [(t_corte, 4 * 3600.0, desplaza)] for f in ("CUL", "CIG")}
        ensayar(
            "suministro",
            caso,
            politica=Politica(),
            rng=None,
            interrupcion_suministro=cortes,
            **opciones,
        )

    # 4. Riesgo 12: Retornos de calidad (segunda pasada + cuarentena + desecho sin duplicar reserva)
    entradas = dedicado(
        retornos_calidad=(
            RetornoCalidad("TAP", 3, 2, 100, 1800.0),
            RetornoCalidad("TAP", 4, 3, 40, 1800.0, por_lote=True),
            RetornoCalidad("CIG", 7, 6, 100, 1800.0, tiempo_extra_s=40.0),
            RetornoCalidad("CIG", 10, 9, 150, 1800.0),
        ),
        desecho_cada={"CUL": 106, "TAP": 106, "CIG": 106},
    )
    ensayar("calidad", "nominal_retornos", entradas, Politica(), None)
    ensayar("calidad", "a996_retornos", entradas)

    # 5. Riesgos 16 & 17: Laboratorio CMM + traslado agrupado de 4 + calibración/avería/repetición
    agrupado = {
        "con_retencion_max": True,
        "agrupacion_traslado_lab": 4,
        "atencion_cierre_lab_s": 15.0,
    }
    incidencias = {
        "calibracion_cmm_cada_s": TURNO_S,
        "calibracion_cmm_duracion_s": 600.0,
        "averia_cmm_inicio_s": 32 * 3600.0,
        "averia_cmm_duracion_s": 2700.0,
        "tasa_repeticion_lab": 0.02,
    }
    ensayar("lab", "base_inmediato")
    ensayar("lab", "agrupado_4", dedicado(**agrupado))
    ensayar("lab", "agrupado_4_incidencias", dedicado(**agrupado, **incidencias))

    # 6. Riesgo 18: 6 enlaces de culata (dedicado vs pool 6) con recarga 10%
    ensayar("cul01_6", "2_enlaces_previo")
    for caso, pool in (
        ("6_enlaces_dedicados_recarga", False),
        ("6_enlaces_pool6_recarga", True),
    ):
        entradas = dedicado(enlaces_cul01_completos=True, flota_cul01_pool=pool)
        entradas[3]["recarga_flota_pct"] = dict.fromkeys(entradas[3]["flota"], 0.10)
        ensayar("cul01_6", caso, entradas)

    # 7. Riesgo 10: Paradas múltiples/próximas, cambio de turno y lotes pendientes
    paradas = {
        "proximas_op20_y_cul03": (
            FalloExplicito("torno_pistas_OP20", 0, 4 * TURNO_S, 45 * 60),
            FalloExplicito("lavadora_culata", 0, 4 * TURNO_S + 2 * 3600, 45 * 60),
        ),
        "cruce_relevo_cul03": (
            FalloExplicito("lavadora_culata", 0, 4 * TURNO_S - 15 * 60, 45 * 60),
        ),
        "tardia_lotes_pendientes_op20": (
            FalloExplicito(
                "torno_pistas_OP20", 0, max(1.0, piezas * takt - 8 * 3600), 45 * 60
            ),
        ),
    }
    for caso, fallos in (("nominal", ()), *paradas.items()):
        ensayar("paradas", caso, politica=Politica(fallos=fallos), rng=None)

    corridas = defaultdict(dict)
    resultados = _mapear(_corrida_medida, list(tareas.values()), procesos)
    for (riesgo, caso), corrida in zip(tareas, resultados, strict=True):
        corridas[riesgo][caso] = corrida

    def resumir(riesgo, campos):
        return {caso: campos(resumen) for caso, (resumen, _, _) in corridas[riesgo].items()}

    def resumir_qtap(bast, esc):
        replicas = [corridas["qtap"][bast, esc, i][0] for i in range(replicas_q_tap)]
        picos = [res["picos"] for res in replicas]
        bloqueo_h = sum(p["bloqueo_retencion_h"].get("TAP", 0.0) for p in picos)
        salidas = sum(res["salidas_al_corte"]["TAP"] for res in replicas)
        return {
            "pico_retencion_tap_pz": max(
                p["retencion_auditoria_piezas"]["TAP"] for p in picos
            ),
            "bloqueos_retencion_tap_eventos": sum(
                p["bloqueo_retencion_eventos"].get("TAP", 0) for p in picos
            ),
            "bloqueo_retencion_tap_h_media": round(bloqueo_h / replicas_q_tap, 4),
            "salidas_tap_al_corte_media": round(salidas / replicas_q_tap, 2),
        }

    paradas_compuestas = []
    for caso, fallos in paradas.items():
        resumen = corridas["paradas"][caso][0]
        recuperacion = _recuperacion_por_familia(
            fallos,
            piezas,
            takt,
            corridas["paradas"]["nominal"],
            corridas["paradas"][caso],
            en_horas=True,
        )
        for f, fila in recuperacion.items():
            fila["vaciado_desde_corte_h"] = round(
                resumen["arranque_y_vaciado"][f]["vaciado_desde_corte_h"], 3
            )
        paradas_compuestas.append(
            {
                "escenario": caso,
                "fallos": [asdict(f) for f in fallos],
                "horas_hasta_vaciado_operativo": round(
                    resumen["horas_hasta_vaciado_operativo"], 3
                ),
                "recuperacion": recuperacion,
            }
        )

    return {
        "piezas_ensayo": piezas,
        "riesgo_06_qtap_retencion": {
            f"{bast}_bastidores_{bast * 12}_pz": {
                esc: resumir_qtap(bast, esc) for esc in ("A996_base", "A980_ZF")
            }
            for bast in (6, 5)
        },
        "riesgo_09_cul02_acotada": resumir(
            "cul02",
            lambda res: {
                "caudal_cul_pz_h": _caudal_regimen(res, "CUL"),
                "pico_cola_cul02_pz": res["picos"]["cola_recurso_piezas"].get(
                    "banco_culata", 0
                ),
                "pico_cola_cul01_cierres_pz": res["picos"]["cola_recurso_piezas"].get(
                    "CUL-01-CIERRES", 0
                ),
                "salidas_cul_al_corte": res["salidas_al_corte"]["CUL"],
            },
        ),
        "riesgo_10_paradas_multiples": paradas_compuestas,
        "riesgo_11_calendario_y_suministro": {
            "horas_civiles_ano": 8760.0,
            "horas_cierre_agosto_civiles": float(CIERRE_AGOSTO_H),
            "horas_no_productivas_turnos_festivos": 8760.0 - CIERRE_AGOSTO_H - HORAS_ANUALES,
            "horas_productivas_base": float(HORAS_ANUALES),
            "estado_almacenes_inicial_final": "Ensayo arranca vacío con preformas disponibles; vaciado operativo completo al final.",
            "escenarios": resumir(
                "suministro",
                lambda res: {
                    "entradas_al_corte": res["entradas_por_familia"],
                    "salidas_al_corte": res["salidas_al_corte"],
                    "wip_al_corte": res["wip_al_corte"],
                    "horas_hasta_vaciado_operativo": round(
                        res["horas_hasta_vaciado_operativo"], 3
                    ),
                },
            ),
        },
        "riesgo_12_calidad_retornos": resumir(
            "calidad",
            lambda res: {
                "salidas_al_corte": res["salidas_al_corte"],
                "conformes_al_corte": res["conformes_al_corte"],
                "retrabajos_por_puerta": res["calidad"]["retrabajos_por_puerta"],
                "cuarentena_max_piezas": res["calidad"]["cuarentena_max_piezas"],
                "desechadas_en_ruta": res["calidad"]["desechadas_por_familia"],
                "caudal_regimen_pz_h": {f: _caudal_regimen(res, f) for f in det.FAMILIAS},
            },
        ),
        "riesgos_16_17_laboratorio_agrupado": resumir(
            "lab",
            lambda res: {
                "laboratorio": res["laboratorio"],
                "pico_retencion_piezas": res["picos"]["retencion_auditoria_piezas"],
                "pico_retencion_bastidores": res["picos"]["retencion_auditoria_bastidores"],
                "salidas_al_corte": res["salidas_al_corte"],
            },
        ),
        "riesgo_18_cul01_seis_enlaces": resumir(
            "cul01_6",
            lambda res: {
                "caudal_cul_pz_h": _caudal_regimen(res, "CUL"),
                "salidas_cul_al_corte": res["salidas_al_corte"]["CUL"],
                "vaciado_cul_h": round(
                    res["arranque_y_vaciado"]["CUL"]["vaciado_desde_corte_h"], 3
                ),
                "flota_utilizacion_pct": {
                    g: round(100.0 * u, 2)
                    for g, u in res["manutencion"]["flota_utilizacion"].items()
                    if u is not None
                },
                "recargas_flota": res["recarga_flota"],
                "bloqueo_maquinas_h": _horas(sum(res["manutencion"]["bloqueo_s"].values())),
            },
        ),
    }


def main():
    """Emite el informe en la salida estándar y opcionalmente publica en SQLite."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--piezas", default=9000, type=int)
    p.add_argument("--replicas", default=4, type=int)
    p.add_argument("--procesos", default=1, type=int)
    p.add_argument(
        "--lavado",
        choices=("base", "dedicado"),
        default="base",
        help="dedicado pasa dos personas de culata al lavado, sin cambiar parque ni takt",
    )
    modo = p.add_mutually_exclusive_group()
    modo.add_argument(
        "--nominal",
        action="store_true",
        help="emite solo la trayectoria nominal",
    )
    modo.add_argument(
        "--solo-paradas-lavado",
        action="store_true",
        help="contrasta el nominal con paradas aisladas de CUL-03 y TAP-03",
    )
    modo.add_argument(
        "--riesgos-p2",
        action="store_true",
        help="ejecuta solo la batería integrada de riesgos P2",
    )
    p.add_argument(
        "--incluir-p2",
        action="store_true",
        help="añade los ensayos P2 al informe completo y publica en SQLite",
    )
    p.add_argument(
        "--publicar",
        action="store_true",
        help="guarda el resultado en SQLite (piloto-integrado-u45.json)",
    )
    p.add_argument(
        "--comprobar",
        action="store_true",
        help="verifica el balance nominal en cada evento",
    )
    a = p.parse_args()
    if not 0 <= a.replicas <= MAX_REPLICAS or a.procesos < 1:
        p.error(f"se requieren de 0 a {MAX_REPLICAS} réplicas y al menos un proceso")
    if a.riesgos_p2:
        informe = ensayar_riesgos_p2(piezas=a.piezas, procesos=a.procesos)
    else:
        informe = calcular(
            piezas=a.piezas,
            replicas=a.replicas,
            procesos=a.procesos,
            comprobar=a.comprobar,
            lavado=a.lavado,
            solo_nominal=a.nominal,
            solo_paradas_lavado=a.solo_paradas_lavado,
        )
        if a.incluir_p2 and not a.nominal and not a.solo_paradas_lavado:
            informe["riesgos_p2"] = ensayar_riesgos_p2(
                piezas=min(3600, a.piezas), procesos=a.procesos
            )
    if a.publicar or a.incluir_p2:
        datos.save(DESTINO_PILOTO, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
