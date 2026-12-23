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
from motor_manutencion import MotorManutencion, Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    MAX_EVENTOS,
    MAX_PIEZAS,
    MAX_REPLICAS,
    RELOJ_OPERATIVO,
    FalloExplicito,
    Politica,
)
from simulacion_estocastica.motor import AVERIADA, MotorEstocastico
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


class MotorPiloto(MotorManutencion):
    """Extiende la manutención comercial con turnos, manutención, calidad y auditorías."""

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
        self.bajas_turnos = bajas_turnos
        # ``(recurso, unidad, inicio_s, duracion_s[, preventivo])`` añadidas a las averías de la ley.
        self.paradas_fijadas = tuple(paradas_fijadas)
        self.paradas_hechas = []
        self._parada_activa = {}
        self._paradas_en_espera = defaultdict(deque)
        self.bajas = {}
        self.presentes = self.dotacion
        self.nodos_culata = {"CUL-01-BRUTO:entrada", "CUL-01-CIERRES:salida", "CUL-02:salida"}
        self.ocupacion_culata = Counter()
        self.pico_nodos_culata = Counter()
        self.desplazamientos = desplazamientos
        self.auditorias = auditorias
        self.retencion_max = dict(retencion_max) if retencion_max is not None else None
        self.agrupacion_traslado_lab = max(1, int(agrupacion_traslado_lab))
        self.tiempo_traslado_grupo_lab_s = float(tiempo_traslado_grupo_lab_s)
        self.atencion_cierre_lab_s = float(atencion_cierre_lab_s)
        self.calibracion_cmm_cada_s = calibracion_cmm_cada_s
        self.calibracion_cmm_duracion_s = float(calibracion_cmm_duracion_s)
        self.averia_cmm_inicio_s = averia_cmm_inicio_s
        self.averia_cmm_duracion_s = float(averia_cmm_duracion_s)
        self.tasa_repeticion_lab = float(tasa_repeticion_lab)
        self.retornos_calidad = defaultdict(list)
        for ret in retornos_calidad:
            self.retornos_calidad[ret.familia, ret.paso_deteccion].append(ret)
        self.desecho_cada = dict(desecho_cada) if desecho_cada is not None else {}
        self.recarga_flota_pct = (
            dict(recarga_flota_pct) if recarga_flota_pct is not None else {}
        )
        self.duracion_recarga_s = float(duracion_recarga_s)
        self.interrupcion_suministro = (
            {f: tuple(map(tuple, cortes)) for f, cortes in interrupcion_suministro.items()}
            if interrupcion_suministro is not None
            else None
        )
        for cortes in (self.interrupcion_suministro or {}).values():
            if list(cortes) != sorted(cortes):
                raise ValueError("Los cortes de suministro deben ir ordenados por inicio")
        self.pausa_calendario = (
            (float(pausa_calendario[0]), float(pausa_calendario[1]))
            if pausa_calendario is not None
            else None
        )
        self._pausa_ventana = self.pausa_calendario
        self._total_pre_pausa = {}
        self.fin_vaciado_pausa_s = None
        self.rng_lab = rng_lab or np.random.default_rng(SEMILLA + 77)

        self._ubic_grupo = (
            {g: [None] * n for g, n in self.dotacion.items()}
            if self.dotacion is not None
            else {}
        )
        self._entrante_grupo = {}
        for rec in self.recursos.values():
            for u in rec.parque:
                u._caminando_desde = 0.0
        self.caminata_s = 0.0
        self.caminata_por_grupo = Counter()
        self.relevos = 0
        self.fin_vaciado_s = None
        self.solape_activo = False
        self.equipos_lab = set()
        self.tecnico_ocupado = False
        self.cola_lab = []
        self._lab_por_equipo = Counter()
        self.bolsa_traslado_lab = []
        self.traslados_lab_en_curso = 0
        self.viajes_lab = 0
        self.traslado_lab_s = 0.0
        self.espera_agrupacion_lab_s = []
        self.tiempo_liberacion_lote_s = []
        self.lotes_inicio_s = {}
        self.lotes_repetidos = 0
        self.calibraciones_cmm = 0
        self.conteo_auditorias = Counter()
        self.auditorias_pendientes = defaultdict(set)
        self.lotes_en_ensayo = defaultdict(set)
        self.retenidas = set()
        self._retenidas_por_familia = Counter()
        self._bloqueos_retencion = []
        self.bloqueos_retencion_eventos = Counter()
        self.bloqueo_retencion_s = dict.fromkeys(det.FAMILIAS, 0.0)
        self.pico_retencion = dict.fromkeys(det.FAMILIAS, 0)
        self.pico_lab = 0
        self.pico_lab_por_equipo = Counter()
        self.espera_lab_s = []
        self.ocupacion_equipo_lab_s = Counter()
        self.trabajo_tecnico_lab_s = 0.0

        self.conteo_calidad_puerta = Counter()
        self._conteo_salidas_calidad = Counter()
        self._cmm_calibraciones_pendientes = 0
        self._cmm_averia_pendiente = 0.0
        self.lotes_repetidos_set = set()
        self.en_cuarentena = set()
        self.cola_retrabajo = defaultdict(deque)
        self.retrabajo_hecho = set()
        self.retrabajos_por_puerta = Counter()
        self.pico_cuarentena = 0
        self.desechadas_por_familia = Counter()
        self.desechadas_al_corte = Counter()

        self._trabajo_desde_recarga = dict.fromkeys(self.flota, 0.0)
        self.recargas_flota = Counter()
        self.tiempo_recarga_flota_s = Counter()

        self.pico_cola_recurso = Counter()
        self.pico_cola_personal = Counter()
        self.pico_cola_transporte = Counter()
        self.pico_cola_mantenimiento = 0
        self.pico_wip = dict.fromkeys(det.FAMILIAS, 0)
        self.fines_proceso = defaultdict(list)
        self.fin_reparaciones = []
        self.cola_en_corte = {}

        self.entradas_etapa = Counter()
        self.salidas_etapa = Counter()
        self.liberadas_directas = Counter()
        self.liberadas_desde_retencion = Counter()

        self.cobertura_mantenimiento = (
            dict(cobertura_mantenimiento) if cobertura_mantenimiento is not None else None
        )
        self._rng_mant = np.random.default_rng(
            self.cobertura_mantenimiento.get("semilla_mant", SEMILLA + 91)
            if self.cobertura_mantenimiento is not None
            else SEMILLA + 91
        )
        self._mant_libres = (
            dict(self.cobertura_mantenimiento["especialidades"])
            if self.cobertura_mantenimiento is not None
            else {}
        )
        self._mant_cola_correctivo = deque()
        self._mant_cola_preventivo_maquina = deque()
        self._mant_cola_preventivo = deque()
        self.preventivo_ejecutado_s = 0.0
        self.fallos_por_especialidad = Counter()
        self.espera_mant_por_especialidad_s = Counter()
        espacial = {r: self._grupo_espacial(r) for r in self.recursos}
        self._espacial_de = espacial
        dists = desplazamientos.get("distancias_entre_recursos_m", {})
        intra = desplazamientos.get("tiempos_intra_celda_s", {})
        self._viaje_hacia = {
            r2: {
                r1: (
                    intra.get(
                        espacial[r2],
                        intra.get("centro_culata", 0.0)
                        if r2.startswith("CUL-01-")
                        else 0.0,
                    )
                    if r1 == r2
                    else dists.get(espacial[r1], {}).get(espacial[r2], 0.0)
                    / VELOCIDAD_PEATON_M_S
                )
                for r1 in self.recursos
            }
            for r2 in self.recursos
        }

    def _encolar_lab(self, instante, lote):
        """Encola una muestra de laboratorio y actualiza picos en O(1)."""
        self.cola_lab.append((instante, lote))
        self.pico_lab = max(self.pico_lab, len(self.cola_lab))
        equipo = lote[1].equipo
        self._lab_por_equipo[equipo] += 1
        self.pico_lab_por_equipo[equipo] = max(
            self.pico_lab_por_equipo[equipo], self._lab_por_equipo[equipo]
        )

    def _crear(self, familia, identificador, instante):
        """Crea la pieza y actualiza el pico de WIP de la familia en O(1)."""
        super()._crear(familia, identificador, instante)
        wip = self.creadas_por_familia[familia] - self.terminadas[familia]
        self.pico_wip[familia] = max(self.pico_wip[familia], wip)

    def _encolar_tramo(self, clave, identificador, instante):
        """Encola una pieza en manutención y actualiza su pico en O(1)."""
        super()._encolar_tramo(clave, identificador, instante)
        self.pico_cola_transporte[clave] = max(
            self.pico_cola_transporte[clave], len(self.colas[clave])
        )

    def _actualizar_pico_recurso(self, nombre):
        """Actualiza el pico de cola/formación del recurso indicado tras una llegada."""
        recurso = self.recursos[nombre]
        if recurso.esperando():
            self.pico_cola_recurso[nombre] = max(
                self.pico_cola_recurso[nombre], recurso.esperando()
            )

    def _reservar(self, nodo, cantidad):
        super()._reservar(nodo, cantidad)
        if nodo in self.nodos_culata:
            self.ocupacion_culata[nodo] += cantidad
            self.pico_nodos_culata[nodo] = max(
                self.pico_nodos_culata[nodo], self.ocupacion_culata[nodo]
            )

    def _liberar(self, nodo, cantidad):
        super()._liberar(nodo, cantidad)
        if nodo in self.nodos_culata:
            self.ocupacion_culata[nodo] -= cantidad

    def _entrar_reservado(self, familia, identificador, paso):
        """Registra entrada efectiva en etapa y actualiza pico de recurso destino."""
        self.entradas_etapa[familia, paso] += 1
        if familia == "CUL" and self.rutas[familia][paso].recurso == "CUL-01-BRUTO":
            self.en_entrada[familia, identificador] = "CUL-01-BRUTO:entrada"
        super()._entrar_reservado(familia, identificador, paso)
        self._actualizar_pico_recurso(self.rutas[familia][paso].recurso)

    def _solicitar(self, nombre, indice):
        """Registra petición de personal y actualiza su pico por grupo en O(1)."""
        super()._solicitar(nombre, indice)
        grupo = self.grupo_por_recurso[nombre]
        self.pico_cola_personal[grupo] = max(
            self.pico_cola_personal[grupo], len(self.peticiones[grupo])
        )

    def _grupo_espacial(self, nombre):
        """Concilia las tres bahías con la matriz publicada salvo que vengan desagregadas."""
        if nombre in self.desplazamientos.get("distancias_entre_recursos_m", {}):
            return nombre
        return "centro_culata" if nombre.startswith("CUL-01-") else nombre

    def _seleccionar_persona(self, grupo, nombre, indice):
        """Minimiza el viaje respetando la dotación presente en el turno."""
        ahora = self.ahora
        ubic_g = self._ubic_grupo[grupo]
        viaje_hacia = self._viaje_hacia[nombre]
        objetivo = (nombre, indice)
        mejor_v = math.inf
        mejor_p = -1
        presentes = self.presentes[grupo]
        for persona in self.libres[grupo]:
            if persona >= presentes:
                continue
            anterior = ubic_g[persona]
            viaje_s = (
                0.0
                if anterior is None or anterior == objetivo
                else viaje_hacia[anterior[0]]
            )
            if viaje_s < mejor_v or (viaje_s == mejor_v and persona < mejor_p):
                mejor_v = viaje_s
                mejor_p = persona
        if mejor_p < 0:
            return None
        self.recursos[nombre].parque[indice]._caminando_desde = ahora
        if self.solape_activo:
            self._entrante_grupo[grupo][mejor_p] = objetivo
        return mejor_p, mejor_v

    def _tiempo_retornar_extra(self, tramo):
        """Aplica recarga de oportunidad por umbral de trabajo sobre el grupo de flota."""
        pct = self.recarga_flota_pct.get(tramo.grupo, 0.0)
        if pct <= 0.0:
            return 0.0
        n_medios = self.flota.get(tramo.grupo) or 1
        umbral = n_medios * self.duracion_recarga_s * (1.0 - pct) / pct
        dur_mision = (
            tramo.recogida_s + tramo.ida_s + tramo.deposito_s + tramo.retorno_s
        )
        self._trabajo_desde_recarga[tramo.grupo] += dur_mision
        if self._trabajo_desde_recarga[tramo.grupo] >= umbral:
            self._trabajo_desde_recarga[tramo.grupo] -= umbral
            self.recargas_flota[tramo.grupo] += 1
            self.tiempo_recarga_flota_s[tramo.grupo] += self.duracion_recarga_s
            return self.duracion_recarga_s
        return 0.0

    def _terminar(self, nombre, indice):
        """Congela la exposición y verifica límite físico de retención post-línea."""
        self._pausar_reloj_operativo(nombre, indice)
        unidad = self.recursos[nombre].parque[indice]
        familia, paso, piezas, _ = unidad.trabajo
        for ret in self.retornos_calidad.get((familia, paso + 1), ()):
            if not ret.por_lote:
                continue
            if any((familia, ident, paso + 1) in self.retrabajo_hecho for ident, _ in piezas):
                continue
            self.conteo_calidad_puerta[familia, paso + 1] += 1
            if self.conteo_calidad_puerta[familia, paso + 1] % ret.cada == 0:
                for ident, _ in piezas:
                    self.retrabajo_hecho.add((familia, ident, paso + 1))
                    self.en_cuarentena.add((familia, ident))
                self.retrabajos_por_puerta[
                    f"{familia}:{paso + 1}->{ret.paso_destino}(lote)"
                ] += len(piezas)
                self.pico_cuarentena = max(self.pico_cuarentena, len(self.en_cuarentena))
                unidad.trabajo = None
                self.salidas_etapa[familia, paso] += len(piezas)
                self._soltar_unidad(nombre, indice)
                self._arrancar(nombre)
                self._soltar_bloqueos(nombre)
                demora = ret.cuarentena_s + ret.tiempo_extra_s
                ids_lote = [ident for ident, _ in piezas]
                self.programar(
                    self.ahora + demora,
                    det.LLEGADA,
                    familia,
                    ids_lote[0],
                    ret.paso_destino,
                    lambda f=familia, ids=ids_lote, pd=ret.paso_destino: (
                        self.cola_retrabajo[f, pd].extend(ids),
                        self._despachar_retrabajos(),
                    ),
                )
                return
        if (
            self.retencion_max is not None
            and paso + 1 == len(self.rutas[familia])
            and not self._cabe_retencion(familia, piezas)
        ):
            unidad.estado = det.BLOQUEADA
            unidad.bloqueo_desde = self.ahora
            self._bloqueos_retencion.append((nombre, indice, familia))
            self.bloqueos_retencion_eventos[familia] += 1
            return
        super()._terminar(nombre, indice)
        if unidad.estado != det.BLOQUEADA:
            self.salidas_etapa[familia, paso] += len(piezas)

    def _cabe_retencion(self, familia, piezas):
        """Incluye las auditorías que se crean al descargar la última máquina."""
        limite = self.retencion_max.get(familia)
        if limite is None:
            return True
        finales = self.auditorias.get((familia, len(self.rutas[familia])), ())
        requeridas = 0
        for i, (ident, _) in enumerate(piezas):
            pendiente = (familia, ident) in self.auditorias_pendientes
            for aud in finales:
                contador = self.conteo_auditorias[familia, aud]
                ordinal = (contador + i) // aud.cada
                if ordinal * aud.cada >= contador or (familia, aud, ordinal) in self.lotes_en_ensayo:
                    pendiente = True
                    break
            requeridas += pendiente
        return self._retenidas_por_familia[familia] + requeridas <= limite

    def _soltar_bloqueos_retencion(self, familia):
        """Desbloquea puestos finales detenidos si se liberó espacio en retención."""
        if not self._bloqueos_retencion:
            return
        pendientes = []
        for nombre, indice, fam_bloq in self._bloqueos_retencion:
            if fam_bloq != familia:
                pendientes.append((nombre, indice, fam_bloq))
                continue
            unidad = self.recursos[nombre].parque[indice]
            _, _, piezas, _ = unidad.trabajo
            if not self._cabe_retencion(familia, piezas):
                pendientes.append((nombre, indice, fam_bloq))
                continue
            espera = self.ahora - unidad.bloqueo_desde
            self.recursos[nombre].bloqueo_s += espera
            self.bloqueo_retencion_s[familia] += espera
            for ident, _ in piezas:
                self.piezas[(familia, ident)]["sobre_recurso"] += espera
            unidad.estado = det.OCUPADA
            self._terminar(nombre, indice)
        self._bloqueos_retencion = pendientes

    def _liberar_persona(self, grupo, nombre, indice, unidad):
        """Cierra el viaje y conserva la posición si la persona llegó al equipo."""
        viaje_s = min(self.ahora, unidad.fase_inicio) - unidad._caminando_desde
        self.caminata_s += viaje_s
        self.caminata_por_grupo[grupo] += viaje_s
        self._ubic_grupo[grupo][unidad.persona_actual] = (
            (nombre, indice) if self.ahora >= unidad.fase_inicio else None
        )
        super()._liberar_persona(grupo, nombre, indice, unidad)

    def _despertar_grupos(self):
        """Revisa las peticiones pendientes al cambiar la disponibilidad de personal."""
        for grupo in self.libres:
            self._despachar_personal(grupo)

    def _iniciar_solape(self):
        """Transfiere la posición de cada puesto de trabajo al personal entrante."""
        self.solape_activo = True
        self._entrante_grupo = {g: list(u) for g, u in self._ubic_grupo.items()}
        for nombre, recurso in self.recursos.items():
            entrante_g = self._entrante_grupo[self.grupo_por_recurso[nombre]]
            for indice, unidad in enumerate(recurso.parque):
                if unidad.persona_actual is not None:
                    entrante_g[unidad.persona_actual] = (nombre, indice)

    def _relevar(self):
        """Intercambia las dotaciones sin asignar dos operadores a un puesto."""
        self.relevos += 1
        self.solape_activo = False
        self._ubic_grupo = self._entrante_grupo
        self._entrante_grupo = {}
        self._despertar_grupos()

    def _fin_preventivo_s(self):
        """Reloj hasta el que se programa preventivo.

        Por defecto termina con las admisiones. Con ``preventivo_hasta_h``
        sigue hasta completar esas horas productivas, sin contar la pausa.
        """
        horas = (self.cobertura_mantenimiento or {}).get("preventivo_hasta_h")
        if horas is None:
            return self.ventana[1]
        fin = horas * 3600.0
        if self.pausa_calendario is not None and fin > self.pausa_calendario[0]:
            fin += self.pausa_calendario[1] - self.pausa_calendario[0]
        return fin

    def _aplicar_bajas(self, comienzo):
        """Conserva el trabajo en curso y limita las nuevas asignaciones del turno."""
        reloj = comienzo
        if self.pausa_calendario:
            inicio, fin = self.pausa_calendario
            if inicio <= comienzo < fin:
                return  # La última dotación termina el vaciado.
            if comienzo >= fin:
                reloj -= fin - inicio
        i = int(reloj // TURNO_S)
        if i >= len(self.bajas_turnos):
            return  # Fuera de plazo solo se termina de vaciar con el último turno.
        fila = self.bajas_turnos[i]
        bajas = fila["bajas_con_polivalencia"]
        self.presentes = {g: n - bajas.get(g, 0) for g, n in self.dotacion.items()}
        for esp, rol in (("mec", "mant_mecanico"), ("elec", "mant_electrico_cnc"),
                         ("poli", "mant_polivalente")):
            # Un saldo negativo impide otra asignación hasta terminar la intervención.
            self._mant_libres[esp] += self.bajas.get(rol, 0) - bajas.get(rol, 0)
        self.bajas = bajas
        self._despachar_mantenedores()

    def _programar_turno(self, comienzo):
        """Programa los hitos del relevo y el mantenimiento preventivo del turno."""
        fin_preventivo = self._fin_preventivo_s()
        if (
            comienzo >= self.ventana[1]
            and comienzo >= fin_preventivo
            and (self.fin_vaciado_s is not None or not self.eventos)
        ):
            return
        if self.bajas_turnos:
            self._aplicar_bajas(comienzo)
        if comienzo:
            self._relevar()
        if self.cobertura_mantenimiento is not None:
            prev_lv_h = self.cobertura_mantenimiento.get("preventivo_lv_h", 0.0)
            horas_an = self.cobertura_mantenimiento.get("horas_anuales", HORAS_ANUALES)
            bloques = int(self.cobertura_mantenimiento.get("bloques_turno", 4))
            if (
                prev_lv_h > 0.0
                and bloques > 0
                and comienzo < fin_preventivo
                and not (
                    self.pausa_calendario is not None
                    and self.pausa_calendario[0] <= comienzo < self.pausa_calendario[1]
                )
            ):
                    dur_b = prev_lv_h * 3600.0 / ((horas_an / 8.0) * bloques)
                    for j in range(bloques):
                        t_prev = comienzo + (j + 0.5) * (TURNO_S / bloques)
                        if t_prev < fin_preventivo:
                            self.programar(
                                t_prev,
                                det.CIERRE,
                                "",
                                -1,
                                j,
                                lambda d=dur_b: self._encolar_preventivo(d),
                            )
        cambio = comienzo + TURNO_S
        self.programar(
            cambio - SOLAPE_RELEVO_S, det.CIERRE, "", -1, 0, self._iniciar_solape
        )
        self.programar(
            cambio, det.CIERRE, "", -1, 0, lambda: self._programar_turno(cambio)
        )

    def _cancelar_peticion(self, grupo, nombre, indice):
        """Revisa la siguiente petición si una avería retira la que esperaba."""
        super()._cancelar_peticion(grupo, nombre, indice)
        self._despachar_personal(grupo)

    def _elegir_tecnico_libre(self, especialidad):
        """Devuelve especialidad compatible libre o polivalente si está disponible."""
        if especialidad == "cualquiera":
            # Prioriza ``elec`` antes que ``mec`` y ``poli``: con reparto mecánico 100 %,
            # ``elec`` queda ocioso frente a averías estocásticas y ``poli`` respalda a ``mec``.
            return next(
                (t for t in ("elec", "mec", "poli") if self._mant_libres.get(t, 0) > 0),
                None,
            )
        if self._mant_libres.get(especialidad, 0) > 0:
            return especialidad
        if self._mant_libres.get("poli", 0) > 0:
            return "poli"
        return None

    def _encolar_preventivo(self, duracion_s):
        """Encola un bloque preventivo en turno L-V sin desplazar correctivos urgentes."""
        if self.ahora >= self._fin_preventivo_s():
            return
        self._mant_cola_preventivo.append(duracion_s)
        self._despachar_mantenedores()

    def _fin_preventivo(self, tecnico, duracion_s):
        """Libera al mantenedor tras un bloque preventivo y atiende colas pendientes."""
        self._mant_libres[tecnico] += 1
        self.preventivo_ejecutado_s += duracion_s
        self._despachar_mantenedores()

    def _pedir_mantenimiento(self, nombre, indice):
        """Solicita mantenedor por especialidad cuando hay cobertura efectiva o común."""
        parada = self._parada_activa.get((nombre, indice))
        es_preventivo = bool(parada and parada[2])
        if self.cobertura_mantenimiento is None:
            if not es_preventivo:
                super()._pedir_mantenimiento(nombre, indice)
                self.pico_cola_mantenimiento = max(
                    self.pico_cola_mantenimiento, len(self.cola_mant)
                )
                return
            unidad = self.recursos[nombre].parque[indice]
            unidad.espera_desde = self.ahora
            self._mant_cola_preventivo_maquina.append((nombre, indice, "cualquiera"))
            self._despachar_mantenedores()
            self.pico_cola_mantenimiento = max(
                self.pico_cola_mantenimiento,
                len(self.cola_mant) + len(self._mant_cola_preventivo_maquina),
            )
            return
        unidad = self.recursos[nombre].parque[indice]
        unidad.espera_desde = self.ahora
        if parada is not None:
            esp = "cualquiera"  # Sin sorteo: no desplaza los de las averías.
        else:
            reparto_mec = float(self.cobertura_mantenimiento.get("reparto_mec", 0.70))
            esp = "mec" if self._rng_mant.random() < reparto_mec else "elec"
            self.fallos_por_especialidad[esp] += 1
        unidad.mant_especialidad = esp
        if es_preventivo:
            unidad.mant_asignado = None
            self._mant_cola_preventivo_maquina.append((nombre, indice, esp))
            self.cola_mant.append((nombre, indice))
            self._despachar_mantenedores()
            self.pico_cola_mantenimiento = max(
                self.pico_cola_mantenimiento, len(self.cola_mant)
            )
            return
        tec = self._elegir_tecnico_libre(esp)
        if tec is not None:
            self._mant_libres[tec] -= 1
            unidad.mant_asignado = tec
            self._iniciar_reparacion(nombre, indice)
            return
        unidad.mant_asignado = None
        self._mant_cola_correctivo.append((nombre, indice, esp))
        self.cola_mant.append((nombre, indice))
        self.pico_cola_mantenimiento = max(
            self.pico_cola_mantenimiento, len(self.cola_mant)
        )

    def _despachar_mantenedores(self):
        """Atiende primero correctivos compatibles y luego preventivos compartidos."""
        if self.cobertura_mantenimiento is None:
            super()._despachar_mantenedores()
            while (
                self._mant_cola_preventivo_maquina
                and self.mantenedores_ocupados < self.politica.mantenedores
            ):
                nombre, indice, _ = self._mant_cola_preventivo_maquina.popleft()
                self._iniciar_reparacion(nombre, indice)
            return
        for cola in (self._mant_cola_correctivo, self._mant_cola_preventivo_maquina):
            restantes = deque()
            while cola:
                nombre, indice, esp = cola.popleft()
                tec = self._elegir_tecnico_libre(esp)
                if tec is None:
                    restantes.append((nombre, indice, esp))
                    continue
                self._mant_libres[tec] -= 1
                self.cola_mant.remove((nombre, indice))
                unidad = self.recursos[nombre].parque[indice]
                unidad.mant_asignado = tec
                self._iniciar_reparacion(nombre, indice)
            cola.extend(restantes)
        while self._mant_cola_preventivo:
            tec = next(
                (t for t in ("poli", "mec", "elec") if self._mant_libres.get(t, 0) > 0),
                None,
            )
            if tec is None:
                break
            dur = self._mant_cola_preventivo.popleft()
            self._mant_libres[tec] -= 1
            self.programar(
                self.ahora + dur,
                det.APERTURA,
                "",
                -1,
                0,
                lambda t=tec, d=dur: self._fin_preventivo(t, d),
            )

    def _iniciar_reparacion(self, nombre, indice):
        """Imputa desplazamiento del mantenedor salvo que el MTTR ya lo integre."""
        unidad = self.recursos[nombre].parque[indice]
        if self.cobertura_mantenimiento is not None:
            esp = getattr(unidad, "mant_especialidad", None)
            if esp is not None and unidad.espera_desde is not None:
                self.espera_mant_por_especialidad_s[esp] += (
                    self.ahora - unidad.espera_desde
                )
        if (nombre, indice) not in self._parada_activa and not (
            self.cobertura_mantenimiento is not None
            and self.cobertura_mantenimiento.get("incluir_desp_en_mttr", False)
        ):
            unidad.reparacion_prevista += self.desplazamientos[
                "tiempo_desplazamiento_mantenedor_ida_vuelta_s"
            ]
        super()._iniciar_reparacion(nombre, indice)

    def _fin_reparacion(self, nombre, indice, duracion_rep):
        """Libera la especialidad asignada y anota la reincorporación efectiva."""
        unidad = self.recursos[nombre].parque[indice]
        if (
            self.cobertura_mantenimiento is not None
            and getattr(unidad, "mant_asignado", None) is not None
        ):
            self._mant_libres[unidad.mant_asignado] += 1
            unidad.mant_asignado = None
        self.fin_reparaciones.append(self.ahora)
        clave = (nombre, indice)
        if self._paradas_en_espera.get(clave):
            self._encadenar_parada(nombre, indice, duracion_rep)
            return
        super()._fin_reparacion(nombre, indice, duracion_rep)
        self._anotar_parada(clave, duracion_rep)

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
        self._parada_activa[clave] = (
            pedida_s,
            (unidad.ttf_operativo_restante, unidad.reparacion_siguiente),
            preventivo,
        )
        unidad.reparacion_prevista = duracion_s
        self._pedir_mantenimiento(nombre, indice)

    def _parar(self, nombre, indice, duracion_s, preventivo=False):
        """Para una unidad ``duracion_s`` desde que tiene técnico; si ya está averiada, después."""
        clave = (nombre, indice)
        unidad = self.recursos[nombre].parque[indice]
        if clave in self._parada_activa or unidad.estado == AVERIADA or unidad.fallo_al_soltar:
            self._paradas_en_espera[clave].append((self.ahora, duracion_s, preventivo))
            return
        self._pausar_reloj_operativo(nombre, indice)
        reloj = (unidad.ttf_operativo_restante, unidad.reparacion_siguiente)
        self._parada_activa[clave] = (self.ahora, reloj, preventivo)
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
            return
        self._fijar_fallo_operativo(nombre, indice, *parada[1])

    def _despachar_traslado_lab(self, *, forzar=False):
        """Agrupa muestras en bolsa de traslado y programa el viaje hacia SUP-03."""
        tam = self.agrupacion_traslado_lab
        while len(self.bolsa_traslado_lab) >= tam or (forzar and self.bolsa_traslado_lab):
            n = min(tam, len(self.bolsa_traslado_lab))
            grupo = self.bolsa_traslado_lab[:n]
            del self.bolsa_traslado_lab[:n]
            for t_gen, _ in grupo:
                self.espera_agrupacion_lab_s.append(self.ahora - t_gen)
            self.viajes_lab += 1
            self.traslado_lab_s += self.tiempo_traslado_grupo_lab_s
            self.traslados_lab_en_curso += 1

            def entregar(grupo=grupo):
                self.traslados_lab_en_curso -= 1
                for _, lote in grupo:
                    self._encolar_lab(self.ahora, lote)

            if self.tiempo_traslado_grupo_lab_s > 0.0:
                self.programar(
                    self.ahora + self.tiempo_traslado_grupo_lab_s,
                    det.LLEGADA,
                    "",
                    -1,
                    0,
                    entregar,
                )
            else:
                entregar()

    def _despachar_retrabajos(self):
        """Reintroduce piezas tras cuarentena cuando la estación destino admite carga."""
        if not self.cola_retrabajo:
            return
        for (familia, paso_dest), cola in list(self.cola_retrabajo.items()):
            recurso_dest = self.rutas[familia][paso_dest].recurso
            while cola and self._admite_recurso(recurso_dest, 1):
                identificador = cola.popleft()
                if recurso_dest in self.cola_max_recurso or self._familias_completas:
                    self._contar()
                    self._contar_dirty = True
                self.en_cuarentena.remove((familia, identificador))
                if familia in self._familias_completas:
                    self._manut_dirty = True
                self.entradas_etapa[familia, paso_dest] += 1
                MotorEstocastico._entrar(
                    self, familia, identificador, paso_dest, self.ahora
                )
                self._actualizar_pico_recurso(recurso_dest)
            if not cola:
                self.cola_retrabajo.pop((familia, paso_dest), None)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Solicita auditorías en origen, desvía retornos de calidad y retiene salidas."""
        pieza = (familia, identificador)
        for ret in self.retornos_calidad.get((familia, paso), ()):
            if ret.por_lote:
                continue
            clave_ret = (familia, identificador, paso)
            if clave_ret in self.retrabajo_hecho:
                continue
            self.conteo_calidad_puerta[familia, paso] += 1
            if self.conteo_calidad_puerta[familia, paso] % ret.cada == 0:
                self.retrabajo_hecho.add(clave_ret)
                self.retrabajos_por_puerta[f"{familia}:{paso}->{ret.paso_destino}"] += 1
                if self._transfiriendo == (familia, paso):
                    self._liberar(self.cadenas[familia, paso][0].origen, 1)
                self.en_cuarentena.add(pieza)
                self.pico_cuarentena = max(self.pico_cuarentena, len(self.en_cuarentena))
                demora = ret.cuarentena_s + ret.tiempo_extra_s
                self.programar(
                    self.ahora + demora,
                    det.LLEGADA,
                    familia,
                    identificador,
                    ret.paso_destino,
                    lambda f=familia, i=identificador, pd=ret.paso_destino: (
                        self.cola_retrabajo[f, pd].append(i),
                        self._despachar_retrabajos(),
                    ),
                )
                return
        for auditoria in self.auditorias.get((familia, paso), ()):
            contador = self.conteo_auditorias[familia, auditoria]
            self.conteo_auditorias[familia, auditoria] += 1
            lote = (familia, auditoria, contador // auditoria.cada)
            # El primer miembro inicia la auditoría. El resto comparte su resultado.
            if contador % auditoria.cada == 0:
                self.lotes_inicio_s[lote] = self.ahora
                self.lotes_en_ensayo[lote] = set()
                if (
                    self.agrupacion_traslado_lab <= 1
                    and self.tiempo_traslado_grupo_lab_s <= 0.0
                ):
                    self._encolar_lab(self.ahora, lote)
                else:
                    self.bolsa_traslado_lab.append((self.ahora, lote))
                    if len(self.bolsa_traslado_lab) >= self.agrupacion_traslado_lab:
                        self._despachar_traslado_lab()
            if lote in self.lotes_en_ensayo:
                self.lotes_en_ensayo[lote].add(pieza)
                self.auditorias_pendientes[pieza].add(lote)
        if paso == len(self.rutas[familia]):
            self.fines_proceso[familia].append(self.ahora)
            if pieza in self.auditorias_pendientes:
                self.retenidas.add(pieza)
                self._retenidas_por_familia[familia] += 1
                self.pico_retencion[familia] = max(
                    self.pico_retencion[familia], self._retenidas_por_familia[familia]
                )
                return
            self.liberadas_directas[familia] += 1
            self._clasificar_salida(familia)
        else:
            if self._transfiriendo != (familia, paso):
                self.entradas_etapa[familia, paso] += 1
        super()._entrar(familia, identificador, paso, lista_desde)
        if paso < len(self.rutas[familia]) and self._transfiriendo != (familia, paso):
            self._actualizar_pico_recurso(self.rutas[familia][paso].recurso)

    def _clasificar_salida(self, familia):
        """El balance físico incluye desechos, la entrega conforme los excluye."""
        cada = self.desecho_cada.get(familia, 0)
        self._conteo_salidas_calidad[familia] += 1
        if cada and self._conteo_salidas_calidad[familia] % cada == 0:
            self.desechadas_por_familia[familia] += 1
            if self.ahora <= self.ventana[1]:
                self.desechadas_al_corte[familia] += 1

    def _fin_atencion_lab(self):
        """Libera al técnico para que atienda a otro equipo."""
        self.tecnico_ocupado = False

    def _fin_ensayo_lab(self, lote):
        """Libera el equipo y las piezas cuyo último ensayo acaba con conformidad."""
        familia_lote, auditoria, _ = lote
        self.equipos_lab.remove(auditoria.equipo)
        self.ocupacion_equipo_lab_s[auditoria.equipo] += auditoria.equipo_s
        if self.atencion_cierre_lab_s > 0.0:
            self.trabajo_tecnico_lab_s += self.atencion_cierre_lab_s
        if (
            auditoria.equipo == "CMM"
            and self.tasa_repeticion_lab > 0.0
            and lote not in self.lotes_repetidos_set
            and self.rng_lab.random() < self.tasa_repeticion_lab
        ):
            self.lotes_repetidos_set.add(lote)
            self.lotes_repetidos += 1
            self._encolar_lab(self.ahora, lote)
            return
        t_ini = self.lotes_inicio_s.pop(lote, self.ahora)
        self.tiempo_liberacion_lote_s.append(self.ahora - t_ini)
        for pieza in sorted(self.lotes_en_ensayo.pop(lote)):
            faltan = self.auditorias_pendientes[pieza]
            faltan.remove(lote)
            if not faltan:
                del self.auditorias_pendientes[pieza]
                if pieza in self.retenidas:
                    self.retenidas.remove(pieza)
                    familia, identificador = pieza
                    self._retenidas_por_familia[familia] -= 1
                    self.liberadas_desde_retencion[familia] += 1
                    self._clasificar_salida(familia)
                    super()._entrar(
                        familia, identificador, len(self.rutas[familia]), self.ahora
                    )
        self._soltar_bloqueos_retencion(familia_lote)

    def _despachar_lab(self):
        """Asigna al técnico incidencias CMM o la petición más antigua con equipo libre."""
        if self.tecnico_ocupado:
            return
        if "CMM" not in self.equipos_lab:
            if getattr(self, "_cmm_averia_pendiente", 0.0) > 0.0:
                dur = self._cmm_averia_pendiente
                self._cmm_averia_pendiente = 0.0
                self.tecnico_ocupado = True
                self.equipos_lab.add("CMM")
                self.ocupacion_equipo_lab_s["CMM"] += dur
                self.programar(
                    self.ahora + dur,
                    det.FIN,
                    "",
                    -1,
                    0,
                    lambda: (
                        self.equipos_lab.remove("CMM"),
                        setattr(self, "tecnico_ocupado", False),
                    ),
                )
                return
            if getattr(self, "_cmm_calibraciones_pendientes", 0) > 0:
                self._cmm_calibraciones_pendientes -= 1
                self.calibraciones_cmm += 1
                dur = self.calibracion_cmm_duracion_s
                self.tecnico_ocupado = True
                self.equipos_lab.add("CMM")
                self.ocupacion_equipo_lab_s["CMM"] += dur
                self.trabajo_tecnico_lab_s += dur
                self.programar(
                    self.ahora + dur,
                    det.FIN,
                    "",
                    -1,
                    0,
                    lambda: (
                        self.equipos_lab.remove("CMM"),
                        setattr(self, "tecnico_ocupado", False),
                    ),
                )
                return
        for i, (solicitud, lote) in enumerate(self.cola_lab):
            familia, auditoria, ordinal = lote
            if auditoria.equipo in self.equipos_lab:
                continue
            self.cola_lab.pop(i)
            self._lab_por_equipo[auditoria.equipo] -= 1
            self.tecnico_ocupado = True
            self.equipos_lab.add(auditoria.equipo)
            self.espera_lab_s.append(self.ahora - solicitud)
            t_tec = max(0.0, auditoria.tecnico_s - self.atencion_cierre_lab_s)
            self.trabajo_tecnico_lab_s += t_tec
            self.programar(
                self.ahora + t_tec,
                det.FIN,
                familia,
                ordinal,
                0,
                self._fin_atencion_lab,
            )
            self.programar(
                self.ahora + auditoria.equipo_s + self.atencion_cierre_lab_s,
                det.FIN,
                familia,
                ordinal,
                0,
                lambda lote=lote: self._fin_ensayo_lab(lote),
            )
            return

    def _activar(self):
        """Actualiza manutención, laboratorio y cierre de vaciado después de cada evento."""
        pausa = self.pausa_calendario
        if pausa is not None and (pausa[0] <= self.ahora < pausa[1]) != self._en_pausa:
            self._sincronizar_pausa()
        if (self._manut_dirty or self._contar_dirty) and not self._despachando:
            super()._activar()
        if self.cola_retrabajo:
            self._despachar_retrabajos()
        if self.bolsa_traslado_lab and (
            self.ahora >= self.ventana[1]
            or self._bloqueos_retencion
            or (
                pausa is not None
                and pausa[0] <= self.ahora < pausa[1]
                and self.creadas_por_familia
                and all(
                    self.creadas_por_familia.get(f, 0) >= self._total_pre_pausa.get(f, 0)
                    for f in self.rutas
                )
            )
        ):
            self._despachar_traslado_lab(forzar=True)
        if not self.tecnico_ocupado and (
            self.cola_lab
            or self._cmm_averia_pendiente > 0.0
            or self._cmm_calibraciones_pendientes > 0
        ):
            self._despachar_lab()
        if (
            pausa is not None
            and self.fin_vaciado_pausa_s is None
            and pausa[0] <= self.ahora < pausa[1]
            and self.creadas == sum(self.terminadas.values())
            and not any(self.medios.values())
        ):
            self.fin_vaciado_pausa_s = self.ahora
        if (
            self.ahora >= self.ventana[1]
            and self.fin_vaciado_s is None
            and self.creadas == sum(self.terminadas.values())
            and not any(self.medios.values())
        ):
            self.fin_vaciado_s = self.ahora

    def _conservacion(self):
        """Concilia identidades físicas por familia, incluidas retenidas y cuarentena."""
        presentes = Counter(self.en_transito.keys())
        presentes.update(self.retenidas)
        presentes.update(self.en_cuarentena)
        for (familia, _), ids in self.en_vuelo.items():
            presentes.update((familia, ident) for ident in ids)
        for recurso in self.recursos.values():
            for (familia, _), piezas in recurso.formando.items():
                presentes.update((familia, ident) for ident, _ in piezas)
            for familia, _, piezas in recurso.cola:
                presentes.update((familia, ident) for ident, _ in piezas)
            for unidad in recurso.parque:
                trabajo = unidad.trabajo or unidad.retenida
                if trabajo is not None:
                    familia, _, piezas, *_ = trabajo
                    presentes.update((familia, ident) for ident, _ in piezas)
        if any(
            n != 1 or self.piezas[pieza]["fin"] is not None
            for pieza, n in presentes.items()
        ):
            raise RuntimeError(
                "Pieza duplicada o contabilizada a la vez como salida y WIP"
            )
        por_familia = Counter(familia for familia, _ in presentes)
        for familia, n in self.creadas_por_familia.items():
            if por_familia[familia] + self.terminadas.get(familia, 0) != n:
                raise RuntimeError(f"Balance físico incumplido en {familia}")
        for nodo, capacidad in self.plazas.items():
            if not 0 <= self.entregado[nodo] <= self.ocupacion[nodo] <= capacidad:
                raise RuntimeError(f"Ocupación incoherente en {nodo}")

    def _resumen_wip_etapas(self):
        """Descompone las existencias en curso y caudales acumulados por familia y etapa."""
        por_etapa = {}
        for fam, ruta in self.rutas.items():
            for paso_idx, paso_def in enumerate(ruta):
                por_etapa[fam, paso_idx] = {
                    "recurso": paso_def.recurso,
                    "entradas": self.entradas_etapa[fam, paso_idx],
                    "salidas": self.salidas_etapa[fam, paso_idx],
                    "formando": 0,
                    "cola_recurso": 0,
                    "en_maquina_ocupada": 0,
                    "en_maquina_bloqueada": 0,
                    "en_maquina_averiada": 0,
                    "cola_transporte": 0,
                    "en_vuelo": 0,
                }
        for clave, ids in self.en_vuelo.items():
            por_etapa[clave]["en_vuelo"] += len(ids)
        for rec in self.recursos.values():
            for clave, pcs in rec.formando.items():
                por_etapa[clave]["formando"] += len(pcs)
            for f_c, p_c, pcs in rec.cola:
                por_etapa[f_c, p_c]["cola_recurso"] += len(pcs)
            for u in rec.parque:
                tr = u.trabajo if u.trabajo is not None else u.retenida
                if tr is None:
                    continue
                f_u, p_u, pcs, *_ = tr
                if u.estado == det.BLOQUEADA:
                    por_etapa[f_u, p_u]["en_maquina_bloqueada"] += len(pcs)
                elif u.estado == 4:
                    por_etapa[f_u, p_u]["en_maquina_averiada"] += len(pcs)
                else:
                    por_etapa[f_u, p_u]["en_maquina_ocupada"] += len(pcs)
        for (fam, paso_idx, _idx), cola in self.colas.items():
            if cola:
                por_etapa[fam, paso_idx]["cola_transporte"] += len(cola)
        for (fam, paso_idx, _idx), n_vuelo in self._vuelo_tramo.items():
            if n_vuelo:
                por_etapa[fam, paso_idx]["en_vuelo"] += n_vuelo
        resumen = {}
        for fam, ruta in self.rutas.items():
            etapas = []
            for paso_idx in range(len(ruta)):
                d = por_etapa[fam, paso_idx]
                wip_total = (
                    d["formando"]
                    + d["cola_recurso"]
                    + d["en_maquina_ocupada"]
                    + d["en_maquina_bloqueada"]
                    + d["en_maquina_averiada"]
                    + d["cola_transporte"]
                    + d["en_vuelo"]
                )
                etapas.append({"paso": paso_idx + 1, **d, "wip_total": wip_total})
            resumen[fam] = {
                "etapas": etapas,
                "retenidas_fin_linea": self._retenidas_por_familia.get(fam, 0),
                "liberadas_directas": self.liberadas_directas.get(fam, 0),
                "liberadas_retencion": self.liberadas_desde_retencion.get(fam, 0),
                "cuarentena": sum(1 for f_q, _ in self.en_cuarentena if f_q == fam),
            }
        return resumen

    def _capturar_corte(self, instante_s):
        """Concilia el material y registra la ocupación a la izquierda del corte."""
        self._conservacion()
        super()._capturar_corte(instante_s)
        self.cola_en_corte[instante_s] = {
            "recurso": {r: recurso.esperando() for r, recurso in self.recursos.items()},
            "personal": {g: len(c) for g, c in self.peticiones.items()},
            "mantenimiento": (
                len(self.cola_mant) + len(self._mant_cola_preventivo_maquina)
                if self.cobertura_mantenimiento is None
                else len(self.cola_mant)
            ),
            "laboratorio": len(self.cola_lab),
            "retenidas": {
                f: n for f, n in self._retenidas_por_familia.items() if n > 0
            },
            "plazas_reservadas": dict(self.ocupacion),
            "relevos": self.relevos,
            "wip_etapas": self._resumen_wip_etapas(),
        }

    def _hay_piezas_antes(self, familia, paso, indice=None):
        """Las piezas en cola de retrabajo siguen en cuarentena hasta su reentrada."""
        return super()._hay_piezas_antes(familia, paso, indice) or any(
            f == familia for f, _ in self.en_cuarentena
        )

    def _objetivo_llegadas_actual(self, familia):
        """Considera la meta pre-agosto durante el vaciado del cierre de agosto."""
        pausa = self.pausa_calendario
        if pausa is not None and pausa[0] <= self.ahora < pausa[1]:
            return self._total_pre_pausa.get(familia, 0)
        return super()._objetivo_llegadas_actual(familia)

    def _instante_con_corte(self, llegada, ordinal):
        """Instante de llegada tras aplicar la interrupción de suministro, sin la pausa."""
        instante = llegada.inicio_s + ordinal * llegada.intervalo_s
        if self.interrupcion_suministro:
            instante = instante_con_cortes(instante, self.interrupcion_suministro.get(llegada.familia, ()))
        return instante

    def _programar_llegada(self, llegada, ordinal):
        """Aplica pausa estacional de agosto y eventual interrupción/desplazamiento."""
        tienepausa = self.pausa_calendario is not None
        tieneint = bool(self.interrupcion_suministro and llegada.familia in self.interrupcion_suministro)
        if not tienepausa and not tieneint:
            return super()._programar_llegada(llegada, ordinal)
        if ordinal >= llegada.piezas:
            return
        instante = _aplicar_pausa(
            self._instante_con_corte(llegada, ordinal), self.pausa_calendario
        )
        if self.horizonte_s is not None and instante >= self.horizonte_s:
            return

        self.programar(
            instante,
            det.LLEGADA,
            llegada.familia,
            ordinal,
            0,
            self._ejecutar_llegada,
            (llegada, ordinal, instante),
        )

    def correr(self, llegadas, *args, **kwargs):
        """Inicia calendario, incidencias CMM y bucle de eventos."""
        if self.pausa_calendario is not None:
            t_ci = self.pausa_calendario[0]
            self._total_pre_pausa = Counter()
            # Los cortes pueden agrupar llegadas, pero conservan su orden.
            for llegada in llegadas:
                self._total_pre_pausa[llegada.familia] += bisect_left(
                    range(llegada.piezas),
                    t_ci,
                    key=lambda k, serie=llegada: self._instante_con_corte(serie, k),
                )
        self._conteo_salidas_calidad = Counter()
        self._cmm_calibraciones_pendientes = 0
        self._cmm_averia_pendiente = 0.0
        self.lotes_repetidos_set = set()
        self._programar_turno(0)
        for parada in self.paradas_fijadas:
            nombre, indice, inicio_s, duracion_s = parada[:4]
            preventivo = bool(parada[4]) if len(parada) > 4 else False
            self.programar(
                inicio_s,
                det.CIERRE,
                "",
                -1,
                indice,
                self._parar,
                (nombre, indice, duracion_s, preventivo),
            )
        # Dentro de la ventana cada relevo activa los despachos. Tras el cierre
        # ya no se garantiza que se programe el turno de reapertura.
        for hito in self.pausa_calendario or ():
            if hito == self.ventana[1] or (0 < hito < self.ventana[1] and hito % TURNO_S == 0):
                continue
            if self.horizonte_s is None or hito < self.horizonte_s:
                self.programar(hito, det.CIERRE, "", -1, 0, lambda: None)
        self.programar(self.ventana[1], det.CIERRE, "", -1, 0, lambda: None)
        if self.calibracion_cmm_cada_s and self.calibracion_cmm_duracion_s > 0:
            t_cal = self.calibracion_cmm_cada_s
            while t_cal < self.ventana[1]:
                self.programar(
                    t_cal,
                    det.CIERRE,
                    "",
                    -1,
                    0,
                    lambda: setattr(
                        self,
                        "_cmm_calibraciones_pendientes",
                        self._cmm_calibraciones_pendientes + 1,
                    ),
                )
                t_cal += self.calibracion_cmm_cada_s
        if self.averia_cmm_inicio_s is not None and self.averia_cmm_duracion_s > 0:
            self.programar(
                self.averia_cmm_inicio_s,
                det.CIERRE,
                "",
                -1,
                0,
                lambda: setattr(
                    self,
                    "_cmm_averia_pendiente",
                    self._cmm_averia_pendiente + self.averia_cmm_duracion_s,
                ),
            )
        return super().correr(llegadas, *args, **kwargs)


DESTINO_PILOTO = "data/fabricacion/resultados/piloto-integrado-u45.json"
ENCAJE_INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
RETENCION_MAX_BASE = {"CUL": 63, "TAP": 72, "CIG": 62}
SOPORTES_LOCALES_CUL01 = 2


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
    tiempo_traslado_grupo_lab_s=None,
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
    sin_desplazamientos=False,
    parque_extra=None,
    dotacion_extra=None,
    permitir_ultima_carga_parcial=False,
    cobertura_mantenimiento=None,
):
    """Carga las rutas, el personal, la flota, la retención y la calidad del caso comercial."""
    caso = det.construir_referencia()
    rutas = rutas_comerciales_dedicadas(caso)
    parque = dict(parques_comerciales_dedicados(caso)["U45_COM"])
    if parque_extra:
        for k, v in parque_extra.items():
            parque[k] = parque.get(k, 0) + v
    fases = adaptar_fases(leer_catalogo(), rutas)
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
    if dotacion_extra:
        for k, v in dotacion_extra.items():
            dotacion[k] = dotacion.get(k, 0) + v
    grupos = {paso.recurso: f for f, ruta in rutas.items() for paso in ruta}
    grupos["recepcion"] = "recepcion_comun"
    manut = datos.load(CONTRASTE_MANUT, pointer="/layouts/U-45")
    cadenas = {
        (clave.split("/")[0], int(clave.split("/")[1])): tuple(
            Tramo(
                **{
                    k: v
                    for k, v in tramo.items()
                    if k not in {"id_od", "distancia_ida_m"}
                }
            )
            for tramo in cadena
        )
        for clave, cadena in manut["cadenas"].items()
    }
    termico = cadenas["CIG", 6]
    cadenas["CIG", 6] = (
        replace(termico[0], espera_destino_s=ENFRIAMIENTO_BASE_S),
        *termico[1:],
    )
    plazas = dict(manut["ensayos"]["base"]["capacidad_piezas"])
    flota = dict(manut["flota_base_85"])
    if lavado_dedicado:
        # Dos personas de la misma dotación cubren el lavado. El parque y las plazas no cambian.
        dotacion["CUL"] -= 2
        dotacion["lavado_culata"] = 2
        grupos["lavadora_culata"] = "lavado_culata"

    encaje_u45 = datos.load(ENCAJE_COMERCIAL, pointer="/layouts/U-45")
    distancias = encaje_u45["geometria_local_cul01"]["distancias_traspaso"]
    llenas, vacias = _tiempos_enlace_desde_distancias(distancias)
    if not enlaces_cul01_completos:
        for enlace, paso, (recogida, entrega), retorno in zip(
            (distancias[k] for k in ("L1_BRUTO_A", "L2_A_CIERRES")),
            (2, 3),
            llenas,
            vacias,
            strict=True,
        ):
            origen, destino = enlace["origen"], enlace["destino"]
            cadenas["CUL", paso] = (
                Tramo(
                    origen,
                    destino,
                    origen,
                    PIEZAS_CUNA,
                    entrega - recogida,
                    math.fsum(retorno),
                    recogida,
                    0.0,
                ),
            )
            plazas.update(
                dict.fromkeys((origen, destino), PLAZAS_EXTREMO * PIEZAS_CUNA)
            )
            flota[origen] = 1
    else:
        util_loc = encaje_u45["revalidacion_local_cul01"][
            "utilizacion_reparto_local_pct"
        ]
        grupo_pool = "CUL01_CELDA"
        if flota_cul01_pool:
            flota[grupo_pool] = 6

        def _tramo_local(origen, destino, clave_util, *, recoge_maquina):
            ciclo_4 = (util_loc[clave_util] / 100.0) * PIEZAS_CUNA * caso["intervalo_s"]
            recogida = 60.0 if recoge_maquina else 15.0
            deposito = 15.0 if recoge_maquina else 60.0
            viaje = max(2.0, ciclo_4 - recogida - deposito)
            grupo = grupo_pool if flota_cul01_pool else clave_util
            if not flota_cul01_pool:
                flota[grupo] = 1
            return Tramo(
                origen,
                destino,
                grupo,
                PIEZAS_CUNA,
                viaje / 2.0,
                viaje / 2.0,
                recogida,
                deposito,
            )

        plazas.update(
            {
                "CUL-01-BRUTO:salida": SOPORTES_LOCALES_CUL01 * parque["CUL-01-BRUTO"],
                "CUL-01-A:entrada": SOPORTES_LOCALES_CUL01 * parque["CUL-01-A"],
                "CUL-01-A:salida": SOPORTES_LOCALES_CUL01 * parque["CUL-01-A"],
                "CUL-01-CIERRES:entrada": SOPORTES_LOCALES_CUL01
                * parque["CUL-01-CIERRES"],
                "ESP-CUL-B-OUT": PLAZAS_EXTREMO * PIEZAS_CUNA,
                "ESP-CUL-A-IN": PLAZAS_EXTREMO * PIEZAS_CUNA,
                "ESP-CUL-A-OUT": PLAZAS_EXTREMO * PIEZAS_CUNA,
                "ESP-CUL-C-IN": PLAZAS_EXTREMO * PIEZAS_CUNA,
            }
        )
        l1 = distancias["L1_BRUTO_A"]
        l2 = distancias["L2_A_CIERRES"]
        g_l1 = grupo_pool if flota_cul01_pool else l1["origen"]
        g_l2 = grupo_pool if flota_cul01_pool else l2["origen"]
        if not flota_cul01_pool:
            flota[g_l1] = 1
            flota[g_l2] = 1
        cadenas["CUL", 2] = (
            _tramo_local(
                "CUL-01-BRUTO:salida",
                l1["origen"],
                "CUL-BRUTO_a_ESP-CUL-B-OUT",
                recoge_maquina=True,
            ),
            Tramo(
                l1["origen"],
                l1["destino"],
                g_l1,
                PIEZAS_CUNA,
                llenas[0][1] - llenas[0][0],
                math.fsum(vacias[0]),
                llenas[0][0],
                0.0,
            ),
            _tramo_local(
                l1["destino"],
                "CUL-01-A:entrada",
                "ESP-CUL-A-IN_a_CUL-A",
                recoge_maquina=False,
            ),
        )
        cadenas["CUL", 3] = (
            _tramo_local(
                "CUL-01-A:salida",
                l2["origen"],
                "CUL-A_a_ESP-CUL-A-OUT",
                recoge_maquina=True,
            ),
            Tramo(
                l2["origen"],
                l2["destino"],
                g_l2,
                PIEZAS_CUNA,
                llenas[1][1] - llenas[1][0],
                math.fsum(vacias[1]),
                llenas[1][0],
                0.0,
            ),
            _tramo_local(
                l2["destino"],
                "CUL-01-CIERRES:entrada",
                "ESP-CUL-C-IN_a_CUL-CIERRES",
                recoge_maquina=False,
            ),
        )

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
        cada = int(
            re.search(r"(?:cada|de) (\d[\d.]*)", fila["frecuencia"])[1].replace(".", "")
        )
        auditorias[familia, paso].append(
            Auditoria(
                fila["equipo"],
                cada,
                fila["ocupacion_equipo_s_muestra"],
                fila["atencion_humana_s_muestra"] * margen,
            )
        )

    cola_max = dict(COLA_MAX_ABIERTAS)
    if plazas_extra:
        plazas.update(plazas_extra)
    if cola_max_extra:
        cola_max.update(cola_max_extra)

    desplazamientos = dict(datos.load(COBERTURA_TURNO, pointer="/desplazamientos_u45"))
    if sin_desplazamientos:
        desplazamientos = {
            **desplazamientos,
            "tiempos_intra_celda_s": dict.fromkeys(
                desplazamientos["tiempos_intra_celda_s"], 0.0
            ),
            "distancias_entre_recursos_m": {
                r: dict.fromkeys(d, 0.0)
                for r, d in desplazamientos["distancias_entre_recursos_m"].items()
            },
        }

    retencion_max = None
    if con_retencion_max or retencion_q_tap_bastidores is not None:
        q_tap = datos.load(ENCAJE_COMERCIAL, pointer="/retencion_q_tap")
        pz_bast = int(q_tap["piezas_por_bastidor"])
        bast = (
            int(q_tap["capacidad_bastidores"])
            if retencion_q_tap_bastidores is None
            else int(retencion_q_tap_bastidores)
        )
        retencion_max = {**RETENCION_MAX_BASE, "TAP": bast * pz_bast}

    t_grupo_lab = tiempo_traslado_grupo_lab_s
    if t_grupo_lab is None:
        if agrupacion_traslado_lab > 1:
            reconc = datos.load(
                ENCAJE_INTRALOGISTICA,
                pointer="/operacion_tripulada_residual/reconciliacion_calidad_sup03",
            )
            total_muestras = sum(
                f["muestras_anuales_sup03"] for f in reconc["detalle_flujos_qs"]
            )
            t_1_a_1 = reconc["horas_transporte_1_a_1_cota_superior"] * 3600.0 / total_muestras
            t_grupo_lab = round(t_1_a_1, 3)
        else:
            t_grupo_lab = 0.0

    return (
        rutas,
        parque,
        caso["intervalo_s"],
        {
            "dotacion": dotacion,
            "fases": fases,
            "grupo_por_recurso": grupos,
            "desplazamientos": desplazamientos,
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": cola_max,
            "auditorias": dict(auditorias),
            "retencion_max": retencion_max,
            "agrupacion_traslado_lab": agrupacion_traslado_lab,
            "tiempo_traslado_grupo_lab_s": t_grupo_lab,
            "atencion_cierre_lab_s": atencion_cierre_lab_s,
            "calibracion_cmm_cada_s": calibracion_cmm_cada_s,
            "calibracion_cmm_duracion_s": calibracion_cmm_duracion_s,
            "averia_cmm_inicio_s": averia_cmm_inicio_s,
            "averia_cmm_duracion_s": averia_cmm_duracion_s,
            "tasa_repeticion_lab": tasa_repeticion_lab,
            "retornos_calidad": tuple(retornos_calidad),
            "desecho_cada": desecho_cada,
            "recarga_flota_pct": recarga_flota_pct,
            "duracion_recarga_s": duracion_recarga_s,
            "permitir_ultima_carga_parcial": permitir_ultima_carga_parcial,
            "cobertura_mantenimiento": cobertura_mantenimiento,
        },
    )


def _flujos_crn(rutas, parque, rng):
    """Deriva flujos CRN independientes por (familia, recurso) y (recurso, unidad)."""
    if rng is None:
        return None, None
    rng_ciclos, rng_fallos = rng[0], rng[1]
    ciclos_por_clave = None
    fallos_por_unidad = None
    seq_c = getattr(getattr(rng_ciclos, "bit_generator", None), "seed_seq", None)
    if seq_c is not None:
        claves_c = sorted(
            {(f, p.recurso) for f, ruta in rutas.items() for p in ruta}
        )
        hijos_c = seq_c.spawn(len(claves_c))
        ciclos_por_clave = {
            clave: np.random.default_rng(hijo)
            for clave, hijo in zip(claves_c, hijos_c, strict=True)
        }
    seq_f = getattr(getattr(rng_fallos, "bit_generator", None), "seed_seq", None)
    if seq_f is not None:
        claves_f = sorted(
            (r, i) for r, u in parque.items() for i in range(u)
        )
        hijos_f = seq_f.spawn(len(claves_f))
        fallos_por_unidad = {
            clave: np.random.default_rng(hijo)
            for clave, hijo in zip(claves_f, hijos_f, strict=True)
        }
    return ciclos_por_clave, fallos_por_unidad


def _resumen_regimen_ventana(instantaneas, horas_llegadas, parque, opciones, *, horas_caminata_tot=0.0):
    """Resume horas y utilización reales en la ventana de régimen para alimentar costes (Bloque 7)."""
    cortes_turno = [s for s in instantaneas if (s.instante_s / TURNO_S).is_integer() or math.isclose(s.instante_s / TURNO_S, round(s.instante_s / TURNO_S), abs_tol=1e-6)]
    por_hora = {round(s.instante_s / 3600): s for s in cortes_turno}
    if not por_hora:
        return None
    ultimo = max(h for h in por_hora if h <= horas_llegadas + 1e-9)
    k = 0
    while 160 + (k + 1) * CICLO_H <= ultimo + 1e-9:
        k += 1
    inicio_h, fin_h = 16 + k * CICLO_H, 160 + k * CICLO_H
    if inicio_h in por_hora and fin_h in por_hora:
        s_ini, s_fin = por_hora[inicio_h], por_hora[fin_h]
    elif len(cortes_turno) >= 3:
        n_turnos = max(2, ((len(cortes_turno) - 3) // 2) * 2)
        s_ini, s_fin = cortes_turno[-(n_turnos + 1)], cortes_turno[-1]
        inicio_h = s_ini.instante_s / 3600
        fin_h = s_fin.instante_s / 3600
    else:
        s_ini, s_fin = instantaneas[0], instantaneas[-1]
        inicio_h = s_ini.instante_s / 3600
        fin_h = s_fin.instante_s / 3600
    dur_s = s_fin.instante_s - s_ini.instante_s
    dur_h = dur_s / 3600.0
    if dur_h <= 0:
        return None

    grupos_rec = opciones["grupo_por_recurso"]
    dotacion = opciones["dotacion"]
    por_recurso = {}
    res_grupos = {
        g: {"dotacion": n, "horas_reserva_manual_h": 0.0, "horas_espera_h": 0.0}
        for g, n in dotacion.items()
    }
    proc_tot = prep_tot = bloq_tot = rep_tot = esp_mant_tot = 0.0
    fallos_tot = 0
    for rec, uds in parque.items():
        p_s = s_fin.proceso_s[rec] - s_ini.proceso_s[rec]
        pr_s = s_fin.preparacion_s[rec] - s_ini.preparacion_s[rec]
        b_s = s_fin.bloqueo_s[rec] - s_ini.bloqueo_s[rec]
        r_s = s_fin.reparacion_por_recurso_s[rec] - s_ini.reparacion_por_recurso_s[rec]
        em_s = s_fin.espera_mantenimiento_por_recurso_s[rec] - s_ini.espera_mantenimiento_por_recurso_s[rec]
        f_n = s_fin.fallos_por_recurso[rec] - s_ini.fallos_por_recurso[rec]
        res_man_s = s_fin.reserva_personal_s.get(rec, 0.0) - s_ini.reserva_personal_s.get(rec, 0.0)
        esp_pers_s = s_fin.espera_personal_s.get(rec, 0.0) - s_ini.espera_personal_s.get(rec, 0.0)

        t_op_s = p_s + pr_s
        proc_tot += p_s
        prep_tot += pr_s
        bloq_tot += b_s
        rep_tot += r_s
        esp_mant_tot += em_s
        fallos_tot += f_n
        g = grupos_rec[rec]
        res_grupos[g]["horas_reserva_manual_h"] += res_man_s / 3600.0
        res_grupos[g]["horas_espera_h"] += esp_pers_s / 3600.0
        t_av = r_s + em_s
        por_recurso[rec] = {
            "unidades": uds,
            "horas_trabajo_h": round(t_op_s / 3600.0, 3),
            "horas_bloqueo_h": round(b_s / 3600.0, 3),
            "horas_reparacion_h": round(r_s / 3600.0, 3),
            "horas_espera_mant_h": round(em_s / 3600.0, 3),
            "utilizacion_reloj_pct": round(100.0 * t_op_s / (uds * dur_s), 2),
            "disponibilidad_vdi3423_pct": round(
                100.0 * t_op_s / (t_op_s + t_av), 3
            )
            if (t_op_s + t_av) > 0
            else 100.0,
        }

    for d in res_grupos.values():
        d["horas_reserva_manual_h"] = round(d["horas_reserva_manual_h"], 3)
        d["horas_espera_h"] = round(d["horas_espera_h"], 3)
        d["utilizacion_manual_sobre_turno_pct"] = round(
            100.0 * d["horas_reserva_manual_h"] / (d["dotacion"] * dur_h), 2
        )

    tot_pers = sum(dotacion.values())
    tot_man_h = sum(d["horas_reserva_manual_h"] for d in res_grupos.values())
    tot_esp_h = sum(d["horas_espera_h"] for d in res_grupos.values())
    cam_reg_h = horas_caminata_tot * (dur_h / max(1e-9, horas_llegadas))
    return {
        "ventana_inicio_h": round(inicio_h, 3),
        "ventana_fin_h": round(fin_h, 3),
        "duracion_h": round(dur_h, 3),
        "salidas_ventana": {
            f: s_fin.terminadas_por_familia[f] - s_ini.terminadas_por_familia[f]
            for f in det.FAMILIAS
        },
        "maquinas": {
            "proceso_total_h": round(proc_tot / 3600.0, 3),
            "preparacion_total_h": round(prep_tot / 3600.0, 3),
            "bloqueo_total_h": round(bloq_tot / 3600.0, 3),
            "reparacion_total_h": round(rep_tot / 3600.0, 3),
            "espera_mantenimiento_total_h": round(esp_mant_tot / 3600.0, 3),
            "fallos_total": fallos_tot,
            "por_recurso": por_recurso,
        },
        "personal": {
            "directos_por_turno": tot_pers,
            "horas_reserva_manual_h_persona": round(tot_man_h, 3),
            "horas_espera_h_persona": round(tot_esp_h, 3),
            "horas_desplazamiento_est_h_persona": round(cam_reg_h, 3),
            "utilizacion_manual_directos_pct": round(
                100.0 * tot_man_h / (tot_pers * dur_h), 2
            ),
            "utilizacion_con_desplazamiento_pct": round(
                100.0 * (tot_man_h + cam_reg_h) / (tot_pers * dur_h), 2
            ),
            "por_grupo": res_grupos,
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
    if isinstance(piezas, dict):
        piezas_fam = {f: int(piezas[f]) for f in det.FAMILIAS}
    else:
        piezas_fam = dict.fromkeys(det.FAMILIAS, int(piezas))
    max_piezas = max(piezas_fam.values())
    fin_llegadas = max_piezas * takt
    if interrupcion_suministro:
        max_shift = max(
            (sum(dur for _t0, dur, desp in cortes if desp) for cortes in interrupcion_suministro.values()),
            default=0.0,
        )
        fin_llegadas += max_shift
    fin_llegadas = _aplicar_pausa(fin_llegadas, pausa_calendario)
    fin = fin_llegadas if corte_eval_s is None else max(fin_llegadas, float(corte_eval_s))
    corte_s = fin_llegadas if corte_eval_s is None else float(corte_eval_s)
    cortes_extra = set(pausa_calendario) if pausa_calendario is not None else set()
    paso_bloque = max(1, max_piezas // 400 // BLOQUE) * BLOQUE
    bloques = {0, *piezas_fam.values(), *range(paso_bloque, max_piezas, paso_bloque)}
    cortes_s = sorted(
        {
            *(_aplicar_pausa(i * takt, pausa_calendario) for i in bloques),
            *(i * TURNO_S for i in range(1, math.floor(fin / TURNO_S) + 1)),
            *cortes_extra,
            fin_llegadas,
            corte_s,
        }
    )
    cortes_s = [t for t in cortes_s if t <= fin + 1e-9]
    rng_ciclos_por_clave, rng_fallos_por_unidad = _flujos_crn(rutas, parque, rng)
    motor = MotorPiloto(
        rutas,
        parque,
        politica,
        ventana=(0, corte_s),
        cortes_s=cortes_s,
        conservar_intervalos=False,
        rng_ciclos=None if rng is None else rng[0],
        rng_fallos=None if rng is None else rng[1],
        rng_ciclos_por_clave=rng_ciclos_por_clave,
        rng_fallos_por_unidad=rng_fallos_por_unidad,
        interrupcion_suministro=interrupcion_suministro,
        pausa_calendario=pausa_calendario,
        **opciones,
    )
    limite_ev = (
        int(limite_eventos)
        if limite_eventos is not None
        else max(MAX_EVENTOS, 120 * sum(piezas_fam.values()))
    )
    res = motor.correr(
        [det.Llegadas(f, piezas_fam[f], takt) for f in det.FAMILIAS],
        comprobar=comprobar,
        limite_eventos=limite_ev,
    )
    motor._conservacion()
    if (
        res.base.en_curso
        or any(motor.ocupacion.values())
        or any(motor.medios.values())
        or motor.lotes_en_ensayo
        or motor.cola_lab
        or motor.bolsa_traslado_lab
        or motor.traslados_lab_en_curso
        or motor.en_cuarentena
        or motor.cola_mant
        or res.tope_fallos_alcanzado
    ):
        raise RuntimeError(
            f"La corrida no vació el sistema o alcanzó un tope: {res.base.terminadas}. "
            f"Plazas: {motor.ocupacion}; colas: "
            f"{ {r: rec.esperando() for r, rec in motor.recursos.items() if rec.esperando()} }; "
            f"retenidas={len(motor.retenidas)}, lotes_en_ensayo={len(motor.lotes_en_ensayo)}, "
            f"cola_lab={len(motor.cola_lab)}, muestras_sin_agrupar={len(motor.bolsa_traslado_lab)}, "
            f"traslados_lab={motor.traslados_lab_en_curso}, cuarentena={len(motor.en_cuarentena)}, "
            f"cola_mantenimiento={len(motor.cola_mant)}, medios={motor.medios}, "
            f"en_curso={res.base.en_curso}, tope_fallos={res.tope_fallos_alcanzado}; "
            f"estados={ {r: Counter(u.estado for u in rec.parque) for r, rec in motor.recursos.items() if any(u.estado != det.LIBRE for u in rec.parque)} }."
        )
    fines = {
        f: sorted(fin_p for _, _, fin_p in res.salidas_piezas[f]) for f in det.FAMILIAS
    }
    if any(len(salidas) != piezas_fam[f] for f, salidas in fines.items()):
        raise RuntimeError("El vaciado no liberó todos los identificadores por familia")
    corte_fin = next(
        s for s in reversed(res.instantaneas_cortes) if abs(s.instante_s - corte_s) <= 1e-6
    )
    if corte_s >= fin_llegadas - 1e-6 and corte_fin.entradas_por_familia != piezas_fam:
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
            "salidas_vaciado": piezas_fam[f] - corte_fin.terminadas_por_familia[f],
            "vaciado_desde_corte_h": max(
                0.0,
                fines[f][-1] - _aplicar_pausa(piezas_fam[f] * takt, pausa_calendario),
            )
            / 3600,
        }
        for f in det.FAMILIAS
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
        horas_caminata_tot=motor.caminata_s / 3600,
    )
    if regimen is not None:
        regimen["manutencion_flota_utilizacion_pct"] = {
            g: (round(100.0 * u, 2) if u is not None else None)
            for g, u in manutencion["flota_utilizacion"].items()
        }
    cola_eval = motor.cola_en_corte[corte_fin.instante_s]
    agosto_info = None
    if pausa_calendario is not None:
        t_ci, t_re = pausa_calendario
        s_ci = next(s for s in res.instantaneas_cortes if abs(s.instante_s - t_ci) <= 1e-6)
        s_re = next(s for s in res.instantaneas_cortes if abs(s.instante_s - t_re) <= 1e-6)
        agosto_info = {
            "cierre_agosto_h": round(t_ci / 3600.0, 3),
            "reapertura_agosto_h": round(t_re / 3600.0, 3),
            "horas_cierre": round((t_re - t_ci) / 3600.0, 3),
            "entradas_pre_agosto": s_ci.entradas_por_familia,
            "salidas_al_cierre_agosto": s_ci.terminadas_por_familia,
            "wip_al_cierre_agosto": s_ci.wip_por_familia,
            "wip_etapas_al_cierre_agosto": motor.cola_en_corte[s_ci.instante_s]["wip_etapas"],
            "wip_al_reabrir_agosto": s_re.wip_por_familia,
            "duracion_vaciado_agosto_h": (
                round((motor.fin_vaciado_pausa_s - t_ci) / 3600.0, 4)
                if motor.fin_vaciado_pausa_s is not None
                else None
            ),
        }
    mantenimiento_eff = {
        "preventivo_ejecutado_h": round(motor.preventivo_ejecutado_s / 3600.0, 3),
        "fallos_por_especialidad": dict(motor.fallos_por_especialidad),
        "espera_mant_por_especialidad_h": {
            k: round(v / 3600.0, 3) for k, v in motor.espera_mant_por_especialidad_s.items()
        },
        "reparacion_por_recurso_h": {
            k: round(v / 3600.0, 3) for k, v in res.reparacion_por_recurso_s.items()
        },
        "espera_mant_por_recurso_h": {
            k: round(v / 3600.0, 3) for k, v in res.espera_mantenimiento_por_recurso_s.items()
        },
        "fallos_por_recurso": dict(res.fallos_por_recurso),
        "bloqueo_por_recurso_h": {
            k: round(t / 3600.0, 3) for k, t in corte_fin.bloqueo_s.items()
        },
        "espera_personal_por_recurso_h": {
            k: round(t / 3600.0, 3) for k, t in corte_fin.espera_personal_s.items()
        },
    }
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
        "transicion_agosto": agosto_info,
        "retenidas_al_corte": cola_eval["retenidas"],
        "mantenimiento_detalle": mantenimiento_eff,
        "salidas_tras_vaciado": res.base.terminadas,
        "relevos_durante_llegadas": cola_eval["relevos"],
        "horas_hasta_ultima_salida": max(t[-1] for t in fines.values()) / 3600,
        "horas_hasta_vaciado_operativo": (
            motor.fin_vaciado_s / 3600
            if motor.fin_vaciado_s is not None
            else max(t[-1] for t in fines.values()) / 3600
        ),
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
            "tiempo_total_h": {
                g: round(t / 3600.0, 3) for g, t in motor.tiempo_recarga_flota_s.items()
            },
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
            "bloqueo_retencion_h": {
                f: round(t / 3600.0, 4) for f, t in motor.bloqueo_retencion_s.items()
            },
        },
        "laboratorio": {
            "auditorias_completadas": len(motor.espera_lab_s),
            "espera_cola_media_s": (
                sum(motor.espera_lab_s) / len(motor.espera_lab_s)
                if motor.espera_lab_s
                else 0.0
            ),
            "espera_maxima_s": max(motor.espera_lab_s, default=0),
            "agrupacion_traslado": motor.agrupacion_traslado_lab,
            "viajes_muestras": motor.viajes_lab,
            "traslado_muestras_h": round(motor.traslado_lab_s / 3600.0, 4),
            "espera_agrupacion_media_s": (
                sum(motor.espera_agrupacion_lab_s) / len(motor.espera_agrupacion_lab_s)
                if motor.espera_agrupacion_lab_s
                else 0.0
            ),
            "espera_agrupacion_max_s": max(motor.espera_agrupacion_lab_s, default=0.0),
            "tiempo_liberacion_lote_media_s": (
                sum(motor.tiempo_liberacion_lote_s) / len(motor.tiempo_liberacion_lote_s)
                if motor.tiempo_liberacion_lote_s
                else 0.0
            ),
            "tiempo_liberacion_lote_max_s": max(
                motor.tiempo_liberacion_lote_s, default=0.0
            ),
            "calibraciones_cmm": motor.calibraciones_cmm,
            "lotes_repetidos": motor.lotes_repetidos,
            "ocupacion_equipo_h": {
                eq: round(t / 3600.0, 4) for eq, t in motor.ocupacion_equipo_lab_s.items()
            },
            "trabajo_tecnico_h": round(motor.trabajo_tecnico_lab_s / 3600.0, 4),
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
    ultimo = max(h for h in por_hora if h <= resumen["horas_llegadas"] + 1e-9)
    k = 0
    while 160 + (k + 1) * CICLO_H <= ultimo + 1e-9:
        k += 1
    inicio_h, medio_h, fin_h = (
        16 + k * CICLO_H,
        88 + k * CICLO_H,
        160 + k * CICLO_H,
    )
    if inicio_h in por_hora and medio_h in por_hora and fin_h in por_hora:
        inicio, medio, fin = por_hora[inicio_h], por_hora[medio_h], por_hora[fin_h]
    else:
        n_turnos = ((len(cortes_turno) - 3) // 2) * 2
        inicio, medio, fin = (
            cortes_turno[i] for i in (-(n_turnos + 1), -(n_turnos // 2 + 1), -1)
        )
    cortes_ventana = [
        s
        for s in cortes_turno
        if inicio["hora"] - 1e-9 <= s["hora"] <= fin["hora"] + 1e-9
    ]
    horas = [s["hora"] for s in cortes_ventana]
    n = len(horas)
    sh = math.fsum(horas)
    sh2 = math.fsum(h * h for h in horas)
    denom = n * sh2 - sh * sh

    def _pendiente_wip(familia):
        w = [s["wip"][familia] for s in cortes_ventana]
        if n < 2 or denom == 0:
            return 0.0
        sw = math.fsum(w)
        shw = math.fsum(h * wi for h, wi in zip(horas, w, strict=True))
        return (n * shw - sh * sw) / denom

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
            "pendiente_wip_pz_h": _pendiente_wip(f),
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
    lote=None,
    ventana_permanencia_s=VENTANA_PERMANENCIA_S,
):
    """Mide retorno sostenido a la banda de 4 pz tras el pico y saldo al corte."""
    saldo_corte = bisect_right(fines_nominal, cierre) - bisect_right(fines_paro, cierre)
    if saldo_corte > TOLERANCIA_BANDA_PIEZAS:
        return None, saldo_corte
    n_comun = min(len(fines_nominal), len(fines_paro))
    if lote is None:
        indices = range(n_comun)
    else:
        indices = range(lote - 1, n_comun, lote)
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


def _parada_puntual(
    entradas, piezas, fines_nominal, fines_proceso_nominal, recurso
):
    """Compara la parada aislada de una unidad con el mismo nominal."""
    takt = entradas[2]
    inicio_paro = 4 * TURNO_S
    fallo = FalloExplicito(recurso, 0, inicio_paro, 45 * 60)
    puntual, fines_paro, fines_proceso_paro = _correr(
        entradas, piezas, Politica(fallos=(fallo,))
    )
    (fin_reparacion_h,) = puntual["reparaciones_finalizadas_h"]
    fin_reparacion = fin_reparacion_h * 3600
    puntual["fallo"] = asdict(fallo)
    cortes = [*range(0, piezas, round(15 * 60 / takt)), piezas]
    puntual["recuperacion"] = {
        f: _recuperacion(
            fines_nominal[f],
            fines_paro[f],
            intervalo=takt,
            cortes=cortes,
            inicio_fallo=inicio_paro,
            fin_reparacion=fin_reparacion,
        )
        for f in det.FAMILIAS
    }
    cierre = piezas * takt
    for f, r in puntual["recuperacion"].items():
        abs_proc, saldo_proc = _absorcion_banda(
            fines_proceso_nominal[f],
            fines_proceso_paro[f],
            inicio_paro,
            fin_reparacion,
            cierre,
            takt,
            lote=None,
        )
        abs_lib, saldo_lib = _absorcion_banda(
            fines_nominal[f],
            fines_paro[f],
            inicio_paro,
            fin_reparacion,
            cierre,
            takt,
            lote=LOTE_LIBERACION[f],
        )
        r["absorcion_proceso_s"] = abs_proc
        r["saldo_proceso_al_corte"] = saldo_proc
        r["absorcion_liberada_s"] = abs_lib
        r["saldo_liberado_al_corte"] = saldo_lib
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


def _replica(argumentos):
    """Ejecuta una réplica con su propio par de flujos aleatorios."""
    nombre, politica, entradas, piezas, rng = argumentos
    resultado, _, _ = _correr(entradas, piezas, politica, rng)
    resultado["estabilidad"] = _tramos(resultado)
    return nombre, resultado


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
    rutas, parque, takt, opciones = _entradas(lavado_dedicado=lavado == "dedicado")
    entradas = rutas, parque, takt, opciones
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
    nominal, fines_nominal, fines_proceso_nominal = _correr(
        entradas, piezas, Politica(), comprobar=comprobar
    )
    nominal["estabilidad"] = _tramos(nominal)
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
    if solo_paradas_lavado:
        recursos = ("lavadora_culata", "lavadora_tapa")
        if procesos == 1:
            paradas = {
                r: _parada_puntual(
                    entradas, piezas, fines_nominal, fines_proceso_nominal, r
                )
                for r in recursos
            }
        else:
            with ProcessPoolExecutor(max_workers=len(recursos)) as executor:
                ensayos = {
                    r: executor.submit(
                        _parada_puntual,
                        entradas,
                        piezas,
                        fines_nominal,
                        fines_proceso_nominal,
                        r,
                    )
                    for r in recursos
                }
                paradas = {r: ensayo.result() for r, ensayo in ensayos.items()}
        return {**informe, "paradas_lavado": paradas}
    puntual = _parada_puntual(
        entradas,
        piezas,
        fines_nominal,
        fines_proceso_nominal,
        "torno_pistas_OP20",
    )

    # Se cierra tras liberar el último lote y devolver el último medio.
    # El turno tras el cierre parte con otro motor y arranca sobre su propio reloj.
    reinicio, _, _ = _correr(entradas, 1800, Politica())
    pre = nominal["horas_llegadas"]
    vacio = nominal["horas_hasta_vaciado_operativo"]
    calidad = rechazo.calcular()
    eta = calidad["calidad_estimada"]
    p_u = calidad["rechazo_limite_superior"]
    entradas_reserva = calidad["entradas_planificadas_por_familia"]
    perdidas = _perdida_transicion(nominal, reinicio, takt)
    por_familia_rearranque = {}
    for f in det.FAMILIAS:
        vaciado_f = nominal["arranque_y_vaciado"][f]["vaciado_desde_corte_h"]
        salidas_vac = nominal["arranque_y_vaciado"][f]["salidas_vaciado"]
        salidas_24 = reinicio["arranque_y_vaciado"][f]["salidas_24h"]
        deficit_f = perdidas[f]
        brutas_nom = math.floor(HORAS_ANUALES * 3600 / takt - deficit_f)
        buenas_eta = math.floor(brutas_nom * eta)
        muestras_dest = muestras_destructivas(f, brutas_nom)
        por_familia_rearranque[f] = {
            "vaciado_desde_corte_h": vaciado_f,
            "salidas_en_vaciado": salidas_vac,
            "primera_salida_tras_reabrir_h": reinicio["arranque_y_vaciado"][f][
                "primera_salida_h"
            ],
            "salidas_primeras_24h_tras_reabrir": salidas_24,
            "deficit_frente_al_takt_en_transicion_piezas": deficit_f,
            "brutas_calendario_menos_transicion_floor": brutas_nom,
            "buenas_esperadas_eta_floor": buenas_eta,
            "muestras_destructivas_anuales": muestras_dest,
            "entregables_tras_muestras_eta_floor": buenas_eta - muestras_dest,
            "brutas_pendientes_sobre_reserva": entradas_reserva - brutas_nom,
        }
    rearranque = {
        "corte_llegadas_h": pre,
        "vaciado_previo_h": vacio,
        "fin_cierre_horas_sobre_reloj_civil": vacio + CIERRE_AGOSTO_H,
        "horas_cerrado_calendario": CIERRE_AGOSTO_H,
        "regla_entera": "floor",
        "calidad_referencia": {
            "eta_puntual": eta,
            "p_U_cota_superior": p_u,
            "rendimiento_cota_1_menos_p_U": 1 - p_u,
            "entradas_reserva_anual_por_familia": entradas_reserva,
            "muestras_destructivas_metalografia_cig": muestras_destructivas(
                "CIG", entradas_reserva
            ),
        },
        "por_familia": por_familia_rearranque,
    }

    tareas = [
        (esc["id"], _politica_u45_disponibilidad(parque, esc), entradas, piezas, rng)
        for esc in CASOS_ALEATORIOS
        for rng in flujos(SEMILLA, replicas)
    ]
    grupos = defaultdict(list)
    if procesos == 1:
        for nombre, resultado in map(_replica, tareas):
            grupos[nombre].append(resultado)
    else:
        with ProcessPoolExecutor(max_workers=procesos) as executor:
            for nombre, resultado in executor.map(_replica, tareas):
                grupos[nombre].append(resultado)
    return {
        **informe,
        "parada_op20": puntual,
        "rearranque_nominal": rearranque,
        "variabilidad": dict(grupos),
        "estadistica_caudal": {
            nombre: _estadistica_caudal(corridas) for nombre, corridas in grupos.items()
        },
    }


def _correr_tarea_p2(args):
    """Ejecuta una corrida parametrizada para la batería de riesgos P2."""
    clave, entradas, piezas, politica, rng, kw = args
    resumen, fines, fines_proceso = _correr(entradas, piezas, politica, rng, **kw)
    resumen["estabilidad"] = _tramos(resumen)
    return clave, resumen, fines, fines_proceso


def _medir_parada_compuesta(
    entradas, piezas, fines_nominal, fines_proceso_nominal, fallos, etiqueta
):
    """Evalúa una o varias paradas (próximas, en relevo o tardías) frente al nominal."""
    takt = entradas[2]
    puntual, fines_paro, fines_proceso_paro = _correr(
        entradas, piezas, Politica(fallos=tuple(fallos))
    )
    inicio_paro = min(f.inicio_s for f in fallos)
    fin_reparacion = max(puntual["reparaciones_finalizadas_h"]) * 3600.0
    cortes = [*range(0, piezas, round(15 * 60 / takt)), piezas]
    cierre = piezas * takt
    recuperacion = {}
    for f in det.FAMILIAS:
        r = _recuperacion(
            fines_nominal[f],
            fines_paro[f],
            intervalo=takt,
            cortes=cortes,
            inicio_fallo=inicio_paro,
            fin_reparacion=fin_reparacion,
        )
        abs_proc, saldo_proc = _absorcion_banda(
            fines_proceso_nominal[f],
            fines_proceso_paro[f],
            inicio_paro,
            fin_reparacion,
            cierre,
            takt,
            lote=None,
        )
        abs_lib, saldo_lib = _absorcion_banda(
            fines_nominal[f],
            fines_paro[f],
            inicio_paro,
            fin_reparacion,
            cierre,
            takt,
            lote=LOTE_LIBERACION[f],
        )
        r["absorcion_proceso_h"] = None if abs_proc is None else round(abs_proc / 3600, 3)
        r["saldo_proceso_al_corte"] = saldo_proc
        r["absorcion_liberada_h"] = None if abs_lib is None else round(abs_lib / 3600, 3)
        r["saldo_liberado_al_corte"] = saldo_lib
        r["vaciado_desde_corte_h"] = round(
            puntual["arranque_y_vaciado"][f]["vaciado_desde_corte_h"], 3
        )
        recuperacion[f] = r
    return {
        "escenario": etiqueta,
        "fallos": [asdict(f) for f in fallos],
        "horas_hasta_vaciado_operativo": round(
            puntual["horas_hasta_vaciado_operativo"], 3
        ),
        "recuperacion": recuperacion,
    }


def ensayar_riesgos_p2(*, piezas=3600, replicas_q_tap=4, procesos=1):
    """Ejecuta los ensayos integrados de los riesgos P2 (06, 09, 10, 11, 12, 16, 17, 18)."""
    if piezas < 1800 or piezas % BLOQUE:
        raise ValueError("piezas debe ser >= 1800 y múltiplo de 180")
    base_ent = _entradas(lavado_dedicado=True)
    _, parque, takt, _ = base_ent
    rng_est = next(flujos(SEMILLA, 1))
    pol_996 = _politica_u45_disponibilidad(parque, CASOS_ALEATORIOS[0])
    pol_980 = _politica_u45_disponibilidad(parque, CASOS_ALEATORIOS[1])

    def _a_cad(ent, margen):
        return ent[0], ent[1], ent[2] / margen, ent[3]

    # 1. Riesgo 06: Q-TAP a 6 bastidores (72 pz) vs 5 bastidores (60 pz) en A996 y A980
    tareas = []
    for bast in (6, 5):
        ent_qt = _entradas(lavado_dedicado=True, retencion_q_tap_bastidores=bast)
        for esc, pol in (("A996_base", pol_996), ("A980_ZF", pol_980)):
            for idx_r, rng in enumerate(flujos(SEMILLA, replicas_q_tap)):
                tareas.append((("qtap", bast, esc, idx_r), ent_qt, piezas, pol, rng, {}))

    # 2. Riesgo 09: CUL-02 a +4% variando cota de cola, dotación, desplazamientos y puestos
    ent_cul_unb = base_ent
    ent_cul_lim = _entradas(lavado_dedicado=True, cola_max_extra={"banco_culata": 32})
    ent_cul_pers = _entradas(
        lavado_dedicado=True,
        cola_max_extra={"banco_culata": 32},
        dotacion_extra={"CUL": 2},
    )
    ent_cul_sindesp = _entradas(
        lavado_dedicado=True,
        cola_max_extra={"banco_culata": 32},
        sin_desplazamientos=True,
    )
    ent_cul_puesto = _entradas(
        lavado_dedicado=True,
        cola_max_extra={"banco_culata": 32},
        parque_extra={"banco_culata": 1},
    )
    for etq, ent_c in (
        ("abierta_mas4", ent_cul_unb),
        ("acotada_32_mas4", ent_cul_lim),
        ("acotada_32_mas2_op_cul", ent_cul_pers),
        ("acotada_32_sin_desplaz", ent_cul_sindesp),
        ("acotada_32_mas1_cul02", ent_cul_puesto),
    ):
        tareas.append((("cul02", etq), _a_cad(ent_c, 1.04), piezas, pol_996, rng_est, {}))

    # 3. Riesgo 11: Interrupción de suministro (con recuperación y desplazando cola)
    t_sumin = min(40 * 3600.0, 0.45 * piezas * takt)
    tareas.append(
        (
            ("suministro", "bache_4h_recuperable"),
            base_ent,
            piezas,
            Politica(),
            None,
            {"interrupcion_suministro": {"CUL": [(t_sumin, 4 * 3600.0, False)], "CIG": [(t_sumin, 4 * 3600.0, False)]}},
        )
    )
    tareas.append(
        (
            ("suministro", "retraso_4h_no_recuperado"),
            base_ent,
            piezas,
            Politica(),
            None,
            {"interrupcion_suministro": {"CUL": [(t_sumin, 4 * 3600.0, True)], "CIG": [(t_sumin, 4 * 3600.0, True)]}, "corte_eval_s": piezas * takt},
        )
    )

    # 4. Riesgo 12: Retornos de calidad (segunda pasada + cuarentena + desecho sin duplicar reserva)
    retornos_ej = (
        RetornoCalidad("TAP", 3, 2, 100, 1800.0),
        RetornoCalidad("TAP", 4, 3, 40, 1800.0, por_lote=True),
        RetornoCalidad("CIG", 7, 6, 100, 1800.0, tiempo_extra_s=40.0),
        RetornoCalidad("CIG", 10, 9, 150, 1800.0),
    )
    ent_cal = _entradas(
        lavado_dedicado=True,
        retornos_calidad=retornos_ej,
        desecho_cada={"CUL": 106, "TAP": 106, "CIG": 106},
    )
    tareas.append((("calidad", "nominal_retornos"), ent_cal, piezas, Politica(), None, {}))
    tareas.append((("calidad", "a996_retornos"), ent_cal, piezas, pol_996, rng_est, {}))

    # 5. Riesgos 16 & 17: Laboratorio CMM + traslado agrupado de 4 + calibración/avería/repetición
    ent_lab_4 = _entradas(
        lavado_dedicado=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        atencion_cierre_lab_s=15.0,
    )
    ent_lab_inc = _entradas(
        lavado_dedicado=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        atencion_cierre_lab_s=15.0,
        calibracion_cmm_cada_s=TURNO_S,
        calibracion_cmm_duracion_s=600.0,
        averia_cmm_inicio_s=32 * 3600.0,
        averia_cmm_duracion_s=2700.0,
        tasa_repeticion_lab=0.02,
    )
    tareas.append((("lab", "base_inmediato"), base_ent, piezas, pol_996, rng_est, {}))
    tareas.append((("lab", "agrupado_4"), ent_lab_4, piezas, pol_996, rng_est, {}))
    tareas.append((("lab", "agrupado_4_incidencias"), ent_lab_inc, piezas, pol_996, rng_est, {}))

    # 6. Riesgo 18: 6 enlaces de culata (dedicado vs pool 6) con recarga 10%
    recarga_10 = {
        "Al": 0.10,
        "Fe": 0.10,
        "termico": 0.10,
        "CUL01_CELDA": 0.10,
        "CUL-BRUTO_a_ESP-CUL-B-OUT": 0.10,
        "ESP-CUL-B-OUT": 0.10,
        "ESP-CUL-A-IN_a_CUL-A": 0.10,
        "CUL-A_a_ESP-CUL-A-OUT": 0.10,
        "ESP-CUL-A-OUT": 0.10,
        "ESP-CUL-C-IN_a_CUL-CIERRES": 0.10,
    }
    ent_6_ded = _entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=False,
        recarga_flota_pct=recarga_10,
    )
    ent_6_pool = _entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        recarga_flota_pct=recarga_10,
    )
    tareas.append((("cul01_6", "2_enlaces_previo"), base_ent, piezas, pol_996, rng_est, {}))
    tareas.append((("cul01_6", "6_enlaces_dedicados_recarga"), ent_6_ded, piezas, pol_996, rng_est, {}))
    tareas.append((("cul01_6", "6_enlaces_pool6_recarga"), ent_6_pool, piezas, pol_996, rng_est, {}))

    resultados = {}
    if procesos == 1:
        for clave, res_c, _, _ in map(_correr_tarea_p2, tareas):
            resultados[clave] = res_c
    else:
        with ProcessPoolExecutor(max_workers=procesos) as ex:
            for clave, res_c, _, _ in ex.map(_correr_tarea_p2, tareas):
                resultados[clave] = res_c

    # 7. Riesgo 10: Paradas múltiples/próximas, cambio de turno y lotes pendientes
    specs_paradas = (
        ("nominal", ()),
        (
            "proximas_op20_y_cul03",
            (
                FalloExplicito("torno_pistas_OP20", 0, 4 * TURNO_S, 45 * 60),
                FalloExplicito("lavadora_culata", 0, 4 * TURNO_S + 2 * 3600, 45 * 60),
            ),
        ),
        (
            "cruce_relevo_cul03",
            (FalloExplicito("lavadora_culata", 0, 4 * TURNO_S - 15 * 60, 45 * 60),),
        ),
        (
            "tardia_lotes_pendientes_op20",
            (
                FalloExplicito(
                    "torno_pistas_OP20", 0, max(1.0, (piezas * takt) - 8 * 3600), 45 * 60
                ),
            ),
        ),
    )
    tareas_paradas = [
        (etq, base_ent, piezas, Politica(fallos=fallos), None, {})
        for etq, fallos in specs_paradas
    ]
    res_paradas = {}
    if procesos == 1:
        for etq, r_p, fines_p, fines_proc_p in map(_correr_tarea_p2, tareas_paradas):
            res_paradas[etq] = (r_p, fines_p, fines_proc_p)
    else:
        with ProcessPoolExecutor(max_workers=min(procesos, len(tareas_paradas))) as ex:
            for etq, r_p, fines_p, fines_proc_p in ex.map(_correr_tarea_p2, tareas_paradas):
                res_paradas[etq] = (r_p, fines_p, fines_proc_p)
    _, fines_nom_p2, fines_proc_nom_p2 = res_paradas["nominal"]
    paradas_compuestas = []
    for etq, fallos in specs_paradas[1:]:
        puntual, fines_paro, fines_proceso_paro = res_paradas[etq]
        inicio_paro = min(f.inicio_s for f in fallos)
        fin_reparacion = max(puntual["reparaciones_finalizadas_h"]) * 3600.0
        cortes = [*range(0, piezas, round(15 * 60 / takt)), piezas]
        cierre = piezas * takt
        recuperacion = {}
        for f in det.FAMILIAS:
            r = _recuperacion(
                fines_nom_p2[f],
                fines_paro[f],
                intervalo=takt,
                cortes=cortes,
                inicio_fallo=inicio_paro,
                fin_reparacion=fin_reparacion,
            )
            abs_proc, saldo_proc = _absorcion_banda(
                fines_proc_nom_p2[f],
                fines_proceso_paro[f],
                inicio_paro,
                fin_reparacion,
                cierre,
                takt,
                lote=None,
            )
            abs_lib, saldo_lib = _absorcion_banda(
                fines_nom_p2[f],
                fines_paro[f],
                inicio_paro,
                fin_reparacion,
                cierre,
                takt,
                lote=LOTE_LIBERACION[f],
            )
            r["absorcion_proceso_h"] = None if abs_proc is None else round(abs_proc / 3600, 3)
            r["saldo_proceso_al_corte"] = saldo_proc
            r["absorcion_liberada_h"] = None if abs_lib is None else round(abs_lib / 3600, 3)
            r["saldo_liberado_al_corte"] = saldo_lib
            r["vaciado_desde_corte_h"] = round(
                puntual["arranque_y_vaciado"][f]["vaciado_desde_corte_h"], 3
            )
            recuperacion[f] = r
        paradas_compuestas.append(
            {
                "escenario": etq,
                "fallos": [asdict(f) for f in fallos],
                "horas_hasta_vaciado_operativo": round(
                    puntual["horas_hasta_vaciado_operativo"], 3
                ),
                "recuperacion": recuperacion,
            }
        )

    # Resumir bloques
    qtap_res = {}
    for bast in (6, 5):
        qtap_res[f"{bast}_bastidores_{bast * 12}_pz"] = {
            esc: {
                "pico_retencion_tap_pz": max(
                    resultados["qtap", bast, esc, i]["picos"]["retencion_auditoria_piezas"]["TAP"]
                    for i in range(replicas_q_tap)
                ),
                "bloqueos_retencion_tap_eventos": sum(
                    resultados["qtap", bast, esc, i]["picos"]["bloqueo_retencion_eventos"].get("TAP", 0)
                    for i in range(replicas_q_tap)
                ),
                "bloqueo_retencion_tap_h_media": round(
                    sum(
                        resultados["qtap", bast, esc, i]["picos"]["bloqueo_retencion_h"].get("TAP", 0.0)
                        for i in range(replicas_q_tap)
                    )
                    / replicas_q_tap,
                    4,
                ),
                "salidas_tap_al_corte_media": round(
                    sum(
                        resultados["qtap", bast, esc, i]["salidas_al_corte"]["TAP"]
                        for i in range(replicas_q_tap)
                    )
                    / replicas_q_tap,
                    2,
                ),
            }
            for esc in ("A996_base", "A980_ZF")
        }

    cul02_res = {
        etq: {
            "caudal_cul_pz_h": round(
                sum(t["caudal_pz_h"] for t in resultados["cul02", etq]["estabilidad"]["CUL"]["tramos"]) / 2,
                3,
            ),
            "pico_cola_cul02_pz": resultados["cul02", etq]["picos"]["cola_recurso_piezas"].get("banco_culata", 0),
            "pico_cola_cul01_cierres_pz": resultados["cul02", etq]["picos"]["cola_recurso_piezas"].get("CUL-01-CIERRES", 0),
            "salidas_cul_al_corte": resultados["cul02", etq]["salidas_al_corte"]["CUL"],
        }
        for etq in (
            "abierta_mas4",
            "acotada_32_mas4",
            "acotada_32_mas2_op_cul",
            "acotada_32_sin_desplaz",
            "acotada_32_mas1_cul02",
        )
    }

    calidad_res = {
        etq: {
            "salidas_al_corte": resultados["calidad", etq]["salidas_al_corte"],
            "conformes_al_corte": resultados["calidad", etq]["conformes_al_corte"],
            "retrabajos_por_puerta": resultados["calidad", etq]["calidad"]["retrabajos_por_puerta"],
            "cuarentena_max_piezas": resultados["calidad", etq]["calidad"]["cuarentena_max_piezas"],
            "desechadas_en_ruta": resultados["calidad", etq]["calidad"]["desechadas_por_familia"],
            "caudal_regimen_pz_h": {
                f: round(
                    sum(t["caudal_pz_h"] for t in resultados["calidad", etq]["estabilidad"][f]["tramos"]) / 2,
                    3,
                )
                for f in det.FAMILIAS
            },
        }
        for etq in ("nominal_retornos", "a996_retornos")
    }

    lab_res = {
        etq: {
            "laboratorio": resultados["lab", etq]["laboratorio"],
            "pico_retencion_piezas": resultados["lab", etq]["picos"]["retencion_auditoria_piezas"],
            "pico_retencion_bastidores": resultados["lab", etq]["picos"]["retencion_auditoria_bastidores"],
            "salidas_al_corte": resultados["lab", etq]["salidas_al_corte"],
        }
        for etq in ("base_inmediato", "agrupado_4", "agrupado_4_incidencias")
    }

    cul01_res = {
        etq: {
            "caudal_cul_pz_h": round(
                sum(t["caudal_pz_h"] for t in resultados["cul01_6", etq]["estabilidad"]["CUL"]["tramos"]) / 2,
                3,
            ),
            "salidas_cul_al_corte": resultados["cul01_6", etq]["salidas_al_corte"]["CUL"],
            "vaciado_cul_h": round(
                resultados["cul01_6", etq]["arranque_y_vaciado"]["CUL"]["vaciado_desde_corte_h"], 3
            ),
            "flota_utilizacion_pct": {
                g: round(100.0 * u, 2)
                for g, u in resultados["cul01_6", etq]["manutencion"]["flota_utilizacion"].items()
                if u is not None
            },
            "recargas_flota": resultados["cul01_6", etq]["recarga_flota"],
            "bloqueo_maquinas_h": round(
                sum(resultados["cul01_6", etq]["manutencion"]["bloqueo_s"].values()) / 3600.0, 3
            ),
        }
        for etq in ("2_enlaces_previo", "6_enlaces_dedicados_recarga", "6_enlaces_pool6_recarga")
    }

    suministro_res = {
        "horas_civiles_ano": 8760.0,
        "horas_cierre_agosto_civiles": float(CIERRE_AGOSTO_H),
        "horas_no_productivas_turnos_festivos": 8760.0 - CIERRE_AGOSTO_H - HORAS_ANUALES,
        "horas_productivas_base": float(HORAS_ANUALES),
        "estado_almacenes_inicial_final": "Ensayo arranca vacío con preformas disponibles; vaciado operativo completo al final.",
        "escenarios": {
            etq: {
                "entradas_al_corte": resultados["suministro", etq]["entradas_por_familia"],
                "salidas_al_corte": resultados["suministro", etq]["salidas_al_corte"],
                "wip_al_corte": resultados["suministro", etq]["wip_al_corte"],
                "horas_hasta_vaciado_operativo": round(
                    resultados["suministro", etq]["horas_hasta_vaciado_operativo"], 3
                ),
            }
            for etq in ("bache_4h_recuperable", "retraso_4h_no_recuperado")
        },
    }

    return {
        "piezas_ensayo": piezas,
        "riesgo_06_qtap_retencion": qtap_res,
        "riesgo_09_cul02_acotada": cul02_res,
        "riesgo_10_paradas_multiples": paradas_compuestas,
        "riesgo_11_calendario_y_suministro": suministro_res,
        "riesgo_12_calidad_retornos": calidad_res,
        "riesgos_16_17_laboratorio_agrupado": lab_res,
        "riesgo_18_cul01_seis_enlaces": cul01_res,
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
