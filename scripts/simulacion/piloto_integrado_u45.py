"""Piloto DES de U-45-COM con turnos, manutención y liberación de auditorías."""

from __future__ import annotations

import argparse
import json
import math
import re
from bisect import bisect_right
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
    FalloExplicito,
    Politica,
)
from simulacion_estocastica.motor import EJECUTANDO_MANUAL, ESPERANDO_PERSONAL
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.resultados import estimar
from simular_cobertura_turno_u45 import (
    CONTRASTE_MANUT,
    ENCAJE_COMERCIAL,
    METODO_SUP03,
    OLEADAS_PAUSA,
    PAUSA_S,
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


class MotorPiloto(MotorManutencion):
    """Extiende la manutención comercial con turnos y liberación de auditorías."""

    def __init__(self, *args, desplazamientos, auditorias, **kwargs):
        """Prepara el calendario, el estado del laboratorio y los contadores."""
        super().__init__(*args, registrar_traza=False, **kwargs)
        self.desplazamientos = desplazamientos
        self.auditorias = auditorias
        self.ubicacion = {}
        self.caminando = {}
        self.caminata_s = 0.0
        self.relevos = 0
        self.fin_vaciado_s = None
        self.solape_activo = False
        self.entrante = {}
        self.equipos_lab = set()
        self.tecnico_ocupado = False
        self.cola_lab = []
        self.conteo_auditorias = Counter()
        self.auditorias_pendientes = defaultdict(set)
        self.lotes_en_ensayo = defaultdict(set)
        self.retenidas = set()
        self.pico_retencion = dict.fromkeys(det.FAMILIAS, 0)
        self.pico_lab = 0
        self.pico_lab_por_equipo = Counter()
        self.espera_lab_s = []
        self.pico_cola_recurso = Counter()
        self.pico_cola_personal = Counter()
        self.pico_cola_transporte = Counter()
        self.pico_cola_mantenimiento = 0
        self.pico_wip = dict.fromkeys(det.FAMILIAS, 0)
        self.fines_proceso = defaultdict(list)
        self.fin_reparaciones = []
        self.cola_en_corte = {}

    @staticmethod
    def _grupo_espacial(nombre):
        """Concilia las tres bahías con la matriz publicada para CUL-01."""
        return "centro_culata" if nombre.startswith("CUL-01-") else nombre

    def _seleccionar_persona(self, grupo, nombre, indice, duracion_s):
        """Elige la persona con menor viaje que puede acabar antes de su pausa."""
        turno = int(self.ahora // TURNO_S)
        desplazamientos = self.desplazamientos
        recurso = self._grupo_espacial(nombre)
        candidatos = []
        for persona in self.libres[grupo]:
            anterior = self.ubicacion.get((grupo, persona))
            if anterior is None or anterior == (nombre, indice):
                viaje_s = 0.0
            else:
                previo, _ = anterior
                if nombre == previo:
                    viaje_s = desplazamientos["tiempos_intra_celda_s"][recurso]
                else:
                    origen = self._grupo_espacial(previo)
                    viaje_s = (
                        desplazamientos["distancias_entre_recursos_m"][origen][recurso]
                        / VELOCIDAD_PEATON_M_S
                    )
            pausa = turno * TURNO_S + 2 * 3600 + (persona % OLEADAS_PAUSA) * PAUSA_S
            if (
                self.ahora >= pausa + PAUSA_S
                or self.ahora + viaje_s + duracion_s <= pausa
            ):
                candidatos.append((viaje_s, persona))
        if not candidatos:
            return None
        viaje_s, persona = min(candidatos)
        self.caminando[nombre, indice] = self.ahora
        if self.solape_activo:
            self.entrante[grupo, persona] = (nombre, indice)
        return persona, viaje_s

    def _despachar_personal(self, grupo):
        """Reserva la persona y programa el fin de fase sin bloqueo de cabeza de cola antes de pausas."""
        cola = self.peticiones[grupo]
        omitidas = deque()
        while self.libres[grupo] and cola:
            solicitud, nombre, indice, token = cola[0]
            unidad = self.recursos[nombre].parque[indice]
            if (
                unidad.token != token
                or unidad.estado != det.OCUPADA
                or unidad.fase_estado != ESPERANDO_PERSONAL
            ):
                cola.popleft()
                continue
            duracion = unidad.segmento_actual.duracion_s
            asignacion = self._seleccionar_persona(grupo, nombre, indice, duracion)
            if asignacion is None:
                omitidas.append(cola.popleft())
                continue
            persona, traslado_s = asignacion
            cola.popleft()
            self.libres[grupo].remove(persona)
            familia, paso, piezas, _ = unidad.trabajo
            self._imputar_espera_personal(
                nombre, familia, piezas, self.ahora - solicitud
            )
            unidad.fase_estado = EJECUTANDO_MANUAL
            unidad.persona_actual = persona
            unidad.fase_inicio = self.ahora + traslado_s
            unidad.fase_fin = unidad.fase_inicio + duracion
            unidad.token += 1
            self.programar(
                unidad.fase_fin,
                det.FIN,
                familia,
                piezas[0][0],
                paso,
                lambda n=nombre, i=indice, token=unidad.token: self._fin_segmento_si(
                    n, i, token
                ),
            )
        if omitidas:
            omitidas.extend(cola)
            cola.clear()
            cola.extend(omitidas)

    def _terminar(self, nombre, indice):
        """Congela la exposición al acabar la fase, aunque quede bloqueada la salida."""
        self._pausar_reloj_operativo(nombre, indice)
        super()._terminar(nombre, indice)

    def _imputar_segmento(
        self, nombre, indice, seg, hecho, *, liberar_persona=False, truncar_traza=False
    ):
        """Cierra el viaje y conserva la posición si la persona llegó al equipo."""
        if liberar_persona:
            unidad = self.recursos[nombre].parque[indice]
            salida = self.caminando.pop((nombre, indice))
            self.caminata_s += min(self.ahora, unidad.fase_inicio) - salida
            posicion = (self.grupo_por_recurso[nombre], unidad.persona_actual)
            self.ubicacion[posicion] = (
                (nombre, indice) if self.ahora >= unidad.fase_inicio else None
            )
        return super()._imputar_segmento(
            nombre,
            indice,
            seg,
            hecho,
            liberar_persona=liberar_persona,
            truncar_traza=truncar_traza,
        )

    def _despertar_grupos(self):
        """Revisa las peticiones pendientes al cambiar la disponibilidad de personal."""
        for grupo in self.libres:
            self._despachar_personal(grupo)

    def _iniciar_solape(self):
        """Transfiere la posición de cada puesto de trabajo al personal entrante."""
        self.solape_activo = True
        self.entrante = dict(self.ubicacion)
        for nombre, recurso in self.recursos.items():
            for indice, unidad in enumerate(recurso.parque):
                if unidad.persona_actual is not None:
                    self.entrante[
                        self.grupo_por_recurso[nombre], unidad.persona_actual
                    ] = (nombre, indice)

    def _relevar(self):
        """Intercambia las dotaciones sin asignar dos operadores a un puesto."""
        self.relevos += 1
        self.solape_activo = False
        self.ubicacion = self.entrante
        self.entrante = {}
        self._despertar_grupos()

    def _programar_turno(self, comienzo):
        """Programa el fin de cada oleada de pausas y los dos hitos del relevo."""
        if comienzo >= self.ventana[1] and (
            self.fin_vaciado_s is not None or not self.eventos
        ):
            return
        if comienzo:
            self._relevar()
        cambio = comienzo + TURNO_S
        for i in range(1, OLEADAS_PAUSA + 1):
            self.programar(
                comienzo + 2 * 3600 + i * PAUSA_S,
                det.APERTURA,
                "",
                -1,
                i,
                self._despertar_grupos,
            )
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

    def _iniciar_reparacion(self, nombre, indice):
        """Imputa el desplazamiento al mantenedor que toma la reparación."""
        unidad = self.recursos[nombre].parque[indice]
        unidad.reparacion_prevista += self.desplazamientos[
            "tiempo_desplazamiento_mantenedor_ida_vuelta_s"
        ]
        super()._iniciar_reparacion(nombre, indice)

    def _fin_reparacion(self, nombre, indice, duracion_rep):
        """Anota la reincorporación efectiva del equipo averiado."""
        self.fin_reparaciones.append(self.ahora)
        super()._fin_reparacion(nombre, indice, duracion_rep)

    def _entrar(self, familia, identificador, paso, lista_desde):
        """Solicita auditorías en su origen y retiene a la salida si faltan resultados."""
        pieza = (familia, identificador)
        for auditoria in self.auditorias.get((familia, paso), ()):
            contador = self.conteo_auditorias[familia, auditoria]
            self.conteo_auditorias[familia, auditoria] += 1
            lote = (familia, auditoria, contador // auditoria.cada)
            # El primer miembro inicia la auditoría. El resto comparte su resultado.
            if contador % auditoria.cada == 0:
                self.cola_lab.append((self.ahora, lote))
                self.lotes_en_ensayo[lote] = set()
            if lote in self.lotes_en_ensayo:
                self.lotes_en_ensayo[lote].add(pieza)
                self.auditorias_pendientes[pieza].add(lote)
        if paso == len(self.rutas[familia]):
            self.fines_proceso[familia].append(self.ahora)
            if pieza in self.auditorias_pendientes:
                self.retenidas.add(pieza)
                return
        super()._entrar(familia, identificador, paso, lista_desde)

    def _fin_atencion_lab(self):
        """Libera al técnico para que atienda a otro equipo."""
        self.tecnico_ocupado = False

    def _fin_ensayo_lab(self, lote):
        """Libera el equipo y las piezas cuyo último ensayo acaba con conformidad."""
        _, auditoria, _ = lote
        self.equipos_lab.remove(auditoria.equipo)
        for pieza in sorted(self.lotes_en_ensayo.pop(lote)):
            faltan = self.auditorias_pendientes[pieza]
            faltan.remove(lote)
            if not faltan:
                del self.auditorias_pendientes[pieza]
                if pieza in self.retenidas:
                    self.retenidas.remove(pieza)
                    familia, identificador = pieza
                    super()._entrar(
                        familia, identificador, len(self.rutas[familia]), self.ahora
                    )

    def _despachar_lab(self):
        """Asigna al técnico la petición más antigua con equipo disponible."""
        if self.tecnico_ocupado:
            return
        for i, (solicitud, lote) in enumerate(self.cola_lab):
            familia, auditoria, ordinal = lote
            if auditoria.equipo in self.equipos_lab:
                continue
            self.cola_lab.pop(i)
            self.tecnico_ocupado = True
            self.equipos_lab.add(auditoria.equipo)
            self.espera_lab_s.append(self.ahora - solicitud)
            self.programar(
                self.ahora + auditoria.tecnico_s,
                det.FIN,
                familia,
                ordinal,
                0,
                self._fin_atencion_lab,
            )
            self.programar(
                self.ahora + auditoria.equipo_s,
                det.FIN,
                familia,
                ordinal,
                0,
                lambda lote=lote: self._fin_ensayo_lab(lote),
            )
            return

    def _activar(self):
        """Actualiza manutención, laboratorio y máximos después de cada evento."""
        super()._activar()
        self._despachar_lab()
        if (
            self.fin_vaciado_s is None
            and self.ahora >= self.ventana[1]
            and self.creadas == sum(self.terminadas.values())
            and not any(self.medios.values())
        ):
            self.fin_vaciado_s = self.ahora
        for nombre, recurso in self.recursos.items():
            self.pico_cola_recurso[nombre] = max(
                self.pico_cola_recurso[nombre], recurso.esperando()
            )
        for grupo, cola in self.peticiones.items():
            self.pico_cola_personal[grupo] = max(
                self.pico_cola_personal[grupo], len(cola)
            )
        for clave, cola in self.colas.items():
            self.pico_cola_transporte[clave] = max(
                self.pico_cola_transporte[clave], len(cola)
            )
        self.pico_lab = max(self.pico_lab, len(self.cola_lab))
        for equipo, n in Counter(lote[1].equipo for _, lote in self.cola_lab).items():
            self.pico_lab_por_equipo[equipo] = max(self.pico_lab_por_equipo[equipo], n)
        self.pico_cola_mantenimiento = max(
            self.pico_cola_mantenimiento, len(self.cola_mant)
        )
        retenidas = Counter(familia for familia, _ in self.retenidas)
        for familia in self.pico_wip:
            self.pico_wip[familia] = max(
                self.pico_wip[familia],
                self.creadas_por_familia[familia] - self.terminadas[familia],
            )
            self.pico_retencion[familia] = max(
                self.pico_retencion[familia], retenidas[familia]
            )

    def _conservacion(self):
        """Concilia identidades físicas por familia, incluidas las retenidas por auditoría."""
        presentes = Counter(self.en_transito.keys())
        presentes.update(self.retenidas)
        for recurso in self.recursos.values():
            for (_, familia), piezas in recurso.formando.items():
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

    def _capturar_corte(self, instante_s):
        """Concilia el material y registra la ocupación a la izquierda del corte."""
        self._conservacion()
        super()._capturar_corte(instante_s)
        self.cola_en_corte[instante_s] = {
            "recurso": {r: recurso.esperando() for r, recurso in self.recursos.items()},
            "personal": {g: len(c) for g, c in self.peticiones.items()},
            "mantenimiento": len(self.cola_mant),
            "laboratorio": len(self.cola_lab),
            "retenidas": dict(Counter(f for f, _ in self.retenidas)),
            "plazas_reservadas": dict(self.ocupacion),
            "relevos": self.relevos,
        }

    def correr(self, *args, **kwargs):
        """Inicia el calendario y ejecuta el mismo bucle de eventos que manutención."""
        self._programar_turno(0)
        return super().correr(*args, **kwargs)


def _entradas(*, lavado_dedicado=False):
    """Carga las rutas, el personal, la flota y la calidad del caso comercial."""
    caso = det.construir_referencia()
    rutas = rutas_comerciales_dedicadas(caso)
    parque = parques_comerciales_dedicados(caso)["U45_COM"]
    fases = adaptar_fases(leer_catalogo(), rutas)
    id_perfil = datos.load(
        COBERTURA_TURNO,
        pointer="/resumen_plantilla_turno/perfil_operativo_recomendado/id",
    )
    dotacion = datos.load(
        COBERTURA_TURNO,
        pointer=f"/simulaciones_directos/{id_perfil}/dotacion_por_grupo",
    )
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
    plazas = manut["ensayos"]["base"]["capacidad_piezas"]
    flota = manut["flota_base_85"]
    if lavado_dedicado:
        # Dos personas de la misma dotación cubren el lavado. El parque y las plazas no cambian.
        dotacion = dict(dotacion)
        dotacion["CUL"] -= 2
        dotacion["lavado_culata"] = 2
        grupos["lavadora_culata"] = "lavado_culata"

    distancias = datos.load(
        ENCAJE_COMERCIAL,
        pointer="/layouts/U-45/geometria_local_cul01/distancias_traspaso",
    )
    llenas, vacias = _tiempos_enlace_desde_distancias(distancias)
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
        plazas.update(dict.fromkeys((origen, destino), PLAZAS_EXTREMO * PIEZAS_CUNA))
        flota[origen] = 1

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

    return (
        rutas,
        parque,
        caso["intervalo_s"],
        {
            "dotacion": dotacion,
            "fases": fases,
            "grupo_por_recurso": grupos,
            "desplazamientos": datos.load(
                COBERTURA_TURNO, pointer="/desplazamientos_u45"
            ),
            "cadenas": cadenas,
            "flota": flota,
            "plazas": plazas,
            "cola_max": dict(COLA_MAX_ABIERTAS),
            "auditorias": dict(auditorias),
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


def _correr(entradas, piezas, politica, rng=None, *, comprobar=False):
    """Ejecuta una trayectoria, verifica su balance y resume las ventanas."""
    rutas, parque, takt, opciones = entradas
    fin = piezas * takt
    cortes = sorted({0, piezas, *range(BLOQUE, piezas, BLOQUE)})
    cortes_s = sorted(
        {
            *(i * takt for i in cortes),
            *(i * TURNO_S for i in range(1, math.floor(fin / TURNO_S) + 1)),
        }
    )
    rng_ciclos_por_clave, rng_fallos_por_unidad = _flujos_crn(rutas, parque, rng)
    motor = MotorPiloto(
        rutas,
        parque,
        politica,
        ventana=(0, fin),
        cortes_s=cortes_s,
        conservar_intervalos=False,
        rng_ciclos=None if rng is None else rng[0],
        rng_fallos=None if rng is None else rng[1],
        rng_ciclos_por_clave=rng_ciclos_por_clave,
        rng_fallos_por_unidad=rng_fallos_por_unidad,
        **opciones,
    )
    res = motor.correr(
        [det.Llegadas(f, piezas, takt) for f in det.FAMILIAS],
        comprobar=comprobar,
        limite_eventos=MAX_EVENTOS,
    )
    motor._conservacion()
    if (
        res.base.en_curso
        or any(motor.ocupacion.values())
        or any(motor.medios.values())
        or motor.lotes_en_ensayo
        or motor.cola_lab
        or motor.cola_mant
        or res.tope_fallos_alcanzado
    ):
        raise RuntimeError(
            f"La corrida no vació el sistema o alcanzó un tope: {res.base.terminadas}. "
            f"Plazas: {motor.ocupacion}; colas: "
            f"{ {r: rec.esperando() for r, rec in motor.recursos.items() if rec.esperando()} }."
        )
    fines = {
        f: sorted(fin for _, _, fin in res.salidas_piezas[f]) for f in det.FAMILIAS
    }
    if any(len(salidas) != piezas for salidas in fines.values()):
        raise RuntimeError("El vaciado no liberó todos los identificadores por familia")
    corte_fin = res.instantaneas_cortes[-1]
    if corte_fin.entradas_por_familia != dict.fromkeys(det.FAMILIAS, piezas):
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
            "salidas_vaciado": piezas - corte_fin.terminadas_por_familia[f],
            "vaciado_desde_corte_h": max(0.0, fines[f][-1] - fin) / 3600,
        }
        for f in det.FAMILIAS
    }
    manutencion = motor.resumen_manutencion()
    manutencion["tramos"] = {
        "/".join(map(str, k)): v for k, v in manutencion["tramos"].items()
    }
    resumen = {
        "horas_llegadas": fin / 3600,
        "entradas_por_familia": corte_fin.entradas_por_familia,
        "salidas_al_corte": corte_fin.terminadas_por_familia,
        "salidas_tras_vaciado": res.base.terminadas,
        "relevos_durante_llegadas": motor.cola_en_corte[fin]["relevos"],
        "horas_hasta_ultima_salida": max(t[-1] for t in fines.values()) / 3600,
        "horas_hasta_vaciado_operativo": motor.fin_vaciado_s / 3600,
        "arranque_y_vaciado": subida,
        "fallos_antes_corte": corte_fin.fallos,
        "fallos_incluido_vaciado": res.fallos,
        "reparaciones_finalizadas_h": [t / 3600 for t in motor.fin_reparaciones],
        "espera_mantenimiento_total_h": res.espera_mantenimiento_s / 3600,
        "espera_personal_h": sum(res.espera_personal_s.values()) / 3600,
        "desplazamientos_personal_h": motor.caminata_s / 3600,
        "manutencion": manutencion,
        "picos": {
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
        },
        "laboratorio": {
            "auditorias_completadas": len(motor.espera_lab_s),
            "espera_maxima_s": max(motor.espera_lab_s, default=0),
        },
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
    excursiones = [
        (i, lag) for i, (_, lag) in enumerate(puntos) if lag > TOLERANCIA_BANDA_PIEZAS
    ]
    if not excursiones:
        return 0.0, saldo_corte
    idx_pico = max(excursiones, key=lambda x: x[1])[0]
    for idx in range(idx_pico + 1, len(puntos)):
        t_ini, lag = puntos[idx]
        if t_ini < reparacion or lag > TOLERANCIA_BANDA_PIEZAS:
            continue
        t_fin = min(cierre, t_ini + ventana_permanencia_s)
        en_ventana = [
            l for tt, l in puntos[idx:] if tt <= t_fin + 1e-9
        ]
        if len(en_ventana) >= 2 and all(
            l <= TOLERANCIA_BANDA_PIEZAS for l in en_ventana
        ):
            return max(0.0, t_ini - reparacion), saldo_corte
    return None, saldo_corte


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


def main():
    """Emite el informe en la salida estándar para su consulta reproducible."""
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
    p.add_argument(
        "--comprobar",
        action="store_true",
        help="verifica el balance nominal en cada evento",
    )
    a = p.parse_args()
    if not 0 <= a.replicas <= MAX_REPLICAS or a.procesos < 1:
        p.error(f"se requieren de 0 a {MAX_REPLICAS} réplicas y al menos un proceso")
    print(
        json.dumps(
            calcular(
                piezas=a.piezas,
                replicas=a.replicas,
                procesos=a.procesos,
                comprobar=a.comprobar,
                lavado=a.lavado,
                solo_nominal=a.nominal,
                solo_paradas_lavado=a.solo_paradas_lavado,
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
