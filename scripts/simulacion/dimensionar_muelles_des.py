"""Dimensionado DES estocástico de muelles, playa, cola y dotación.

Publica `data/distribucion-planta/resultados/dimensionado-muelles-des.json` en SQLite.
"""

from __future__ import annotations

import argparse
import heapq
import math
import os
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np

import almacen_datos as datos
import distribucion_elegida
from comprobar_jornada_muelles import JORNADA_MIN, citas_dia
from comprobar_maniobras import salidas_cuatro_muelles
from replantear_op_in import recorridos_m
from simulacion_estocastica.muestreo import duracion
from simulacion_estocastica.resultados import estimar

ROOT = datos.ROOT
DESTINO = ROOT / "data/distribucion-planta/resultados/dimensionado-muelles-des.json"

SEMILLA = 20261209
REPLICAS_BASE = 24
DIAS_WARMUP = 5
DIAS_MEDICION = 235

SETUP_MUELLE_MIN = 8.0
CIERRE_MUELLE_MIN = 8.0
# Tiempo medio por unidad en un semirremolque de 13,6 m con contrapesada y acopio a 5 m de la rampa.
DESCARGA_S_BASTIDOR = 30.4 * 60.0 / 33
CARGA_S_BASTIDOR = 38.4 * 60.0 / 33
ACOPIO_EN_RAMPA_M = 5.0
VELOCIDAD_CARRETILLA_M_S = 1.5
BASTIDORES_CITA = 22
# Minutos de manipulación de la cita de 55/45 min, supuestos sin desglose.
MANIP_CITA_SUPUESTA_MIN = {"IN": 39.0, "OUT": 29.0}
MANIOBRA_PLAYA_MIN = 8.0
VENTANA_ANTICIPADA_MIN = 15.0
REINTENTO_EXTERNO_MIN = 10.0

TURNO_MIN = 480.0
PAUSA_MIN = 20.0
INICIO_PAUSA_TURNO_MIN = 140.0
SEPARACION_PAUSAS_MIN = 25.0

CONDUCTORES_TURNO = 3
LOTES_AUXILIARES_PLANTA_DIA = 24
PLAZAS_ESPERA_BASE = 2
PLAZAS_ESPERA_SENS = 4
MODULO_PUERTA_M = 4.0
MARGEN_EXTREMO_3_PUERTAS_M = 2.0
SEPARACION_EJES_CENTRADOS_M = 6.0
MARGEN_EXTREMO_CENTRADO_M = 3.0
M2_BRUTOS_POR_BASTIDOR_PLAYA = 2.2

# Con una sola puerta IN las visitas no caben en la jornada: ver ``ocupacion_puerta_unica_pct``.
CONFIGURACIONES_MUELLES = (
    {"id": "2IN_1OUT", "n_in": 2, "n_out": 1},
    {"id": "2IN_2OUT", "n_in": 2, "n_out": 2},
    {"id": "3IN_3OUT", "n_in": 3, "n_out": 3},
    # Orden usado por las sensibilidades: la segunda es 2 IN + 2 OUT.
)


def _tiempos_cita() -> dict[str, tuple[float, float]]:
    """Minutos de descarga y de carga de una cita con intercambio 1:1 de llenos y vacíos.

    En IN se añade el recorrido hasta los llenos y el carril de vacíos de OP-IN. En OUT el acopio
    está junto a la rampa y S-01/S-02 llevan los bastidores desde y hasta ALM-PT.
    """
    recorridos = recorridos_m()

    def minutos(segundos: float, distancia_m: float) -> float:
        extra_s = 2.0 * (distancia_m - ACOPIO_EN_RAMPA_M) / VELOCIDAD_CARRETILLA_M_S
        return BASTIDORES_CITA * (segundos + extra_s) / 60.0

    return {
        "IN": (
            minutos(DESCARGA_S_BASTIDOR, recorridos["llenos"]),
            minutos(CARGA_S_BASTIDOR, recorridos["vacios"]),
        ),
        "OUT": (
            minutos(DESCARGA_S_BASTIDOR, ACOPIO_EN_RAMPA_M),
            minutos(CARGA_S_BASTIDOR, ACOPIO_EN_RAMPA_M),
        ),
    }


TIEMPOS_CITA_MIN = _tiempos_cita()
DESCARGA_IN_MIN = TIEMPOS_CITA_MIN["IN"][0]
MANIP_MIN = {flujo: sum(t) for flujo, t in TIEMPOS_CITA_MIN.items()}


@dataclass(frozen=True)
class EscenarioDES:
    """Parámetros de llegadas, servicio, playa, averías y operarios."""

    id: str
    sigma_cita_min: float
    prob_retraso_grave: float
    retraso_grave_min: tuple[float, float]
    tasa_sin_cita_dia: float
    cv_servicio: float
    factor_servicio: float
    maniobra_media_min: float
    cv_maniobra: float
    mttf_muelle_min: float | None
    mttr_muelle_min: float
    cv_mttr: float
    n_operarios: int = CONDUCTORES_TURNO
    ventana_anticipada_min: float = VENTANA_ANTICIPADA_MIN


ESCENARIOS = (
    EscenarioDES("S1_normal", 12.0, 0.0, (0.0, 0.0), 0.0, 0.15, 1.0, 8.0, 0.15, 5970.0, 30.0, 0.25),
    EscenarioDES(
        "S2_incidencias_trafico",
        12.0,
        0.25,
        (30.0, 90.0),
        1.5,
        0.25,
        1.0,
        8.5,
        0.20,
        5970.0,
        30.0,
        0.25,
    ),
    EscenarioDES(
        "S3_averia_muelle", 12.0, 0.0, (0.0, 0.0), 0.0, 0.15, 1.0, 8.0, 0.15, 43200.0, 240.0, 0.30
    ),
    EscenarioDES(
        "S4_estres_combinado",
        12.0,
        0.25,
        (30.0, 90.0),
        1.5,
        0.25,
        1.15,
        10.0,
        0.20,
        8820.0,
        180.0,
        0.30,
    ),
)


@dataclass
class Camion:
    """Entidad camión con su ciclo completo puerta-cola-playa-muelle-salida."""

    vid: int
    flujo: str
    familia: str
    cita_min: float
    llegada_min: float
    elegible_min: float
    bastidores: int
    es_sin_cita: bool
    t_setup: float
    t_manip: float
    t_cierre: float
    t_man_in: float
    t_man_out: float
    inicio_espera_min: float = 0.0
    entrada_playa_min: float = 0.0
    atraque_min: float = 0.0
    fin_setup_min: float = 0.0
    inicio_manip_min: float = 0.0
    listo_salida_min: float = 0.0
    salida_min: float = 0.0
    muelle_idx: int = -1
    fue_desviado_externo: bool = False
    reintentos_externos: int = 0
    primer_desvio_min: float | None = None
    fin_retencion_externa_min: float | None = None


def leer_entradas_repositorio() -> dict:
    """Lee las entradas canónicas del repositorio desde SQLite."""
    fuentes = (
        "data/fabricacion/fuentes/rendimiento-produccion.json",
        "data/emplazamiento/resultados/reserva-cierre.json",
        "data/emplazamiento/almacenamiento-preliminar.json",
        "data/distribucion-planta/resultados/encaje-comercial.json",
        "data/fabricacion/resultados/intralogistica-automatizada.json",
    )
    rend = datos.load(ROOT / fuentes[0])["modelo_estadistico"]
    reserva = datos.load(ROOT / fuentes[1])
    alm = datos.load(ROOT / fuentes[2])["politica_entrada_y_retornables"]
    enc = datos.load(ROOT / fuentes[3])
    intra = datos.load(ROOT / fuentes[4])

    dias_base = next(
        int(e["jornadas_entrega"])
        for e in reserva["escenarios"]
        if e["escenario"] == "ENTREGAS_INTERRUMPIDAS"
    )
    distribucion = distribucion_elegida.cargar(enc)
    elems = {e["id"]: e for e in distribucion["layout"]["elementos"]}
    fachada = distribucion["validacion_geometrica"]["fachada_muelles"]
    entradas_fam = int(rend["entradas_planificadas_por_familia"])
    buenas_fam = int(rend["buenas_por_familia"])
    citas_base = citas_dia()
    citas_dia_in = sum(1 for v in citas_base if v.flujo == "IN")
    citas_dia_out = sum(1 for v in citas_base if v.flujo == "OUT")

    # Carga tripulada residual alineada con intralogistica-automatizada.json (sin L-01, L-03A ni 5N).
    flujos_intra = {r["id"]: r for r in intra["desglose_cargas_y_flujos"]["flujos_od_medidos"]}
    res_out = intra["operacion_tripulada_residual"]["desglose_puestos_base"][
        "conductor_muelle_out_residuos_consumibles_incidencias"
    ]
    s01_h = float(flujos_intra["S-01"]["horas_anuales"])
    s02_h = float(flujos_intra["S-02"]["horas_anuales"])
    w_cuant_h = float(res_out["horas_residuos_cuantificados_w01_w02_w03a"])
    apoyo_est_h = float(res_out["horas_estimadas_w03b_consumibles_incidencias"])
    s01_min_j = (s01_h * 60.0) / dias_base
    s02_min_j = (s02_h * 60.0) / dias_base
    res_min_j = (w_cuant_h * 60.0) / dias_base
    apoyo_min_j = (apoyo_est_h * 60.0) / dias_base
    aux_planta_min_j = res_min_j + apoyo_min_j

    maniobras_4 = salidas_cuatro_muelles(hacia_sur=True)

    return {
        "familias": int(rend["familias"]),
        "entradas_anuales_por_familia": entradas_fam,
        "buenas_anuales_por_familia": buenas_fam,
        "bastidores_in_por_familia_ano": math.ceil(
            entradas_fam / int(alm["piezas_por_bastidor_preformas"])
        ),
        "bastidores_out_por_familia_ano": math.ceil(
            buenas_fam / int(alm["piezas_por_bastidor_final"])
        ),
        "dias_base_235": dias_base,
        "citas_dia_in": citas_dia_in,
        "citas_dia_out": citas_dia_out,
        "carga_residual_agv": {
            "flujos_excluidos_automatizados": ["L-01", "L-03A", "ciclos_5N"],
            "s01_horas_anuales": round(s01_h, 2),
            "s02_horas_anuales": round(s02_h, 2),
            "s01_min_por_jornada": round(s01_min_j, 3),
            "s02_min_por_jornada": round(s02_min_j, 3),
            "s01_s02_min_por_lote_camion_out": round((s01_min_j + s02_min_j) / citas_dia_out, 3),
            "residuos_cuantificados_w01_w02_w03a_horas_anuales": round(w_cuant_h, 2),
            "residuos_cuantificados_viajes_anuales": int(res_out["viajes_residuos_cuantificados"]),
            "residuos_cuantificados_min_por_jornada": round(res_min_j, 3),
            "reserva_w03b_consumibles_incidencias_horas_anuales": round(apoyo_est_h, 2),
            "reserva_w03b_consumibles_incidencias_min_por_jornada": round(apoyo_min_j, 3),
            "carga_auxiliar_planta_min_por_jornada": round(aux_planta_min_j, 3),
            "lotes_auxiliares_planta_por_jornada": LOTES_AUXILIARES_PLANTA_DIA,
            "carga_auxiliar_planta_min_por_lote": round(
                aux_planta_min_j / LOTES_AUXILIARES_PLANTA_DIA, 3
            ),
            "carga_auxiliar_total_min_por_jornada": round(
                s01_min_j + s02_min_j + aux_planta_min_j, 3
            ),
        },
        "tiempos_cita_min": {
            f: {"descarga": round(d, 2), "carga": round(c, 2)}
            for f, (d, c) in TIEMPOS_CITA_MIN.items()
        },
        "recorridos_op_in_m": recorridos_m(),
        "ocupacion_puerta_unica_pct": {
            f: round(
                100.0
                * n
                * (SETUP_MUELLE_MIN + MANIP_MIN[f] + CIERRE_MUELLE_MIN + 2 * MANIOBRA_PLAYA_MIN)
                / JORNADA_MIN,
                2,
            )
            for f, n in (("IN", citas_dia_in), ("OUT", citas_dia_out))
        },
        "op_in_m2": float(elems["SUP-01-07-OP-IN"]["superficie_m2"]),
        "op_out_m2": float(elems["SUP-01-07-OP-OUT"]["superficie_m2"]),
        "fachada_op_in_m": float(fachada["OP_IN_fachada_m"]["Oeste"]),
        "fachada_op_out_m": float(fachada["OP_OUT_fachada_m"]["Oeste"]),
        "fondo_playa_base_m": float(
            distribucion["contraste_parcela"]["rectangulo_cribado_base"]["banda_oeste_m"]
        )
        - 10.0,
        "cribado_salidas_cuatro_muelles": {
            "ejes_centrados_separacion_m": SEPARACION_EJES_CENTRADOS_M,
            "margen_extremo_m": MARGEN_EXTREMO_CENTRADO_M,
            "esperas_incluidas_en_cribado": PLAZAS_ESPERA_BASE,
            "profundidad_maxima_m": max(v["profundidad_maxima_m"] for v in maniobras_4.values()),
            "area_fuera_patio_max_m2": max(v["area_fuera_patio_m2"] for v in maniobras_4.values()),
            "holgura_atracados_min_m": min(
                v["holgura_atracados_min_m"] for v in maniobras_4.values()
            ),
            "holgura_esperas_min_m": min(v["holgura_esperas_min_m"] for v in maniobras_4.values()),
            "por_puerta": maniobras_4,
        },
    }


def generar_camiones_campana(
    esc: EscenarioDES,
    dias_totales: int,
    rng_lleg,
    rng_serv,
    rng_man,
    manip_min: dict[str, float] = MANIP_MIN,
) -> list[Camion]:
    """Genera el flujo continuo de camiones con citas, variabilidad y sin-cita."""
    citas_plantilla = citas_dia()
    patron_in = (21, 22, 22, 22, 21)
    patron_out = (21, 21, 22, 22, 21)
    camiones: list[Camion] = []
    vid = 0

    def _maniobra() -> float:
        return (
            max(4.0, duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra))
            if esc.cv_maniobra > 0
            else esc.maniobra_media_min
        )

    for dia in range(dias_totales):
        base_dia = dia * float(JORNADA_MIN)
        conteo_ola = {"IN": {}, "OUT": {}}
        for viaje in citas_plantilla:
            idx_ola = conteo_ola[viaje.flujo].get(viaje.familia, 0)
            conteo_ola[viaje.flujo][viaje.familia] = idx_ola + 1
            bast = (patron_in if viaje.flujo == "IN" else patron_out)[idx_ola % 5]
            cita_abs = base_dia + float(viaje.cita)
            if esc.prob_retraso_grave > 0.0 and rng_lleg.random() < esc.prob_retraso_grave:
                desv = float(rng_lleg.uniform(*esc.retraso_grave_min))
            elif esc.sigma_cita_min > 0.0:
                desv = float(np.clip(rng_lleg.normal(0.0, esc.sigma_cita_min), -30.0, 45.0))
            else:
                desv = 0.0
            llegada = max(0.0, cita_abs + desv)
            t_manip_nom = manip_min[viaje.flujo] * esc.factor_servicio
            camiones.append(
                Camion(
                    vid=vid,
                    flujo=viaje.flujo,
                    familia=viaje.familia,
                    cita_min=cita_abs,
                    llegada_min=llegada,
                    elegible_min=max(llegada, cita_abs - esc.ventana_anticipada_min),
                    bastidores=bast,
                    es_sin_cita=False,
                    t_setup=duracion(
                        rng_serv, SETUP_MUELLE_MIN * esc.factor_servicio, esc.cv_servicio
                    ),
                    t_manip=duracion(rng_serv, t_manip_nom, esc.cv_servicio),
                    t_cierre=duracion(
                        rng_serv, CIERRE_MUELLE_MIN * esc.factor_servicio, esc.cv_servicio
                    ),
                    t_man_in=_maniobra(),
                    t_man_out=_maniobra(),
                )
            )
            vid += 1

        if esc.tasa_sin_cita_dia > 0.0:
            for _ in range(int(rng_lleg.poisson(esc.tasa_sin_cita_dia))):
                flujo = "IN" if rng_lleg.random() < 0.5 else "OUT"
                llegada = base_dia + float(rng_lleg.uniform(360.0, 1320.0))
                t_manip_nom = (18.0 if flujo == "IN" else 15.0) * esc.factor_servicio
                camiones.append(
                    Camion(
                        vid=vid,
                        flujo=flujo,
                        familia="AUX",
                        cita_min=llegada,
                        llegada_min=llegada,
                        elegible_min=llegada,
                        bastidores=8,
                        es_sin_cita=True,
                        t_setup=duracion(rng_serv, 6.0 * esc.factor_servicio, esc.cv_servicio),
                        t_manip=duracion(rng_serv, t_manip_nom, esc.cv_servicio),
                        t_cierre=duracion(rng_serv, 6.0 * esc.factor_servicio, esc.cv_servicio),
                        t_man_in=_maniobra(),
                        t_man_out=_maniobra(),
                    )
                )
                vid += 1

    camiones.sort(key=lambda c: (c.llegada_min, c.cita_min, c.vid))
    return camiones


class _SimuladorMuelles:
    """Motor DES continuo de playa única, espera finita/externa, muelles y operarios."""

    def __init__(
        self,
        camiones: list[Camion],
        *,
        n_in: int,
        n_out: int,
        n_operarios: int,
        carga_out_por_camion_min: float,
        carga_aux_planta_dia_min: float,
        lotes_aux_dia: int,
        carga_almacen_min: float,
        plazas_espera: int | None,
        reintento_externo_min: float,
        dias_warmup: int,
        dias_medicion: int,
        mttf_muelle_min: float | None,
        mttr_muelle_min: float,
        cv_mttr: float,
        rng_averia,
        averia_puntual: tuple[str, int, float, float] | None,
        incluir_pausas: bool,
    ) -> None:
        self.camiones = camiones
        self.n_in = n_in
        self.n_out = n_out
        self.total_muelles = n_in + n_out
        self.n_operarios = n_operarios
        self.carga_out = carga_out_por_camion_min
        self.carga_almacen_min = carga_almacen_min
        self.plazas_espera = plazas_espera
        self.reintento_externo_min = reintento_externo_min
        self.dias_warmup = dias_warmup
        self.dias_medicion = dias_medicion
        self.dias_totales = dias_warmup + dias_medicion
        self.t_inicio_med = dias_warmup * float(JORNADA_MIN)
        self.t_fin_med = self.dias_totales * float(JORNADA_MIN)
        self.mttf_muelle_min = mttf_muelle_min
        self.mttr_muelle_min = mttr_muelle_min
        self.cv_mttr = cv_mttr
        self.rng_averia = rng_averia

        self.estado_muelle = ["libre"] * self.total_muelles
        self.tiempo_ocupado_muelle = [0.0] * self.total_muelles
        self.tiempo_averiado_muelle = [0.0] * self.total_muelles
        self.tiempo_cierre_entradas_muelle = [0.0] * self.total_muelles
        self.averia_pendiente_dur: list[float | None] = [None] * self.total_muelles
        self.averia_pendiente_reprog = [False] * self.total_muelles
        self.averias_diferidas = 0

        self.detalle_averia_puntual: dict | None = None
        if averia_puntual is not None:
            fl_av, idx_rel, t_av_ini, dur_av = averia_puntual
            self.detalle_averia_puntual = {
                "flujo": fl_av,
                "muelle_idx": idx_rel if fl_av == "IN" else n_in + idx_rel,
                "t_averia_solicitada_min": t_av_ini,
                "duracion_parada_efectiva_min": dur_av,
                "inicio_cierre_entradas_min": t_av_ini,
                "inicio_parada_efectiva_min": None,
                "fin_parada_efectiva_min": None,
                "duracion_cierre_entradas_min": None,
                "fue_diferida_por_camion_ocupado": False,
            }

        self.bast_act = {"IN": 0, "OUT": 0}
        self.max_bast = {"IN": 0, "OUT": 0}
        self.playa_ocupada = False
        self.tiempo_playa_ocupada = 0.0

        self.op_muelle = 0
        self.op_aux = 0
        self.op_en_pausa = 0
        self.op_pausa_pendiente = 0
        self.max_op_en_pausa_sim = 0
        self.tiempo_op_trabajo = 0.0
        self.tiempo_op_pausa = 0.0

        self.cola_espera: list[Camion] = []
        self.cola_espera_cnt = {"IN": 0, "OUT": 0}
        self.cola_externa: dict[int, Camion] = {}
        self.cola_externa_cnt = {"IN": 0, "OUT": 0}
        self.cola_salidas: deque[Camion] = deque()
        self.cola_ops_muelle: deque[Camion] = deque()
        self.cola_almacen: deque[float] = deque()

        self.ultimo_t = 0.0
        self.area_cola_elegible = 0.0
        self.max_cola_fisica = 0
        self.max_demanda_externa = 0
        self.max_cola_elegible = 0
        self.muestras_fin_dia: dict[int, float] = {}
        self.cola_elegible_0000: dict[int, int] = {}
        self.pendientes_fin = len(camiones)

        self.eventos: list[tuple[float, int, int, str, object]] = []
        self.seq = 0
        self._programar_inicial(
            carga_aux_planta_dia_min, lotes_aux_dia, incluir_pausas, averia_puntual
        )

    def push(self, t: float, prio: int, tipo: str, data: object = None) -> None:
        heapq.heappush(self.eventos, (t, prio, self.seq, tipo, data))
        self.seq += 1

    def _programar_inicial(
        self,
        carga_aux_planta_dia_min: float,
        lotes_aux_dia: int,
        incluir_pausas: bool,
        averia_puntual: tuple[str, int, float, float] | None,
    ) -> None:
        for cam in self.camiones:
            self.push(cam.llegada_min, 5, "llegada", cam)
        for d in range(self.dias_warmup, self.dias_totales):
            self.push((d + 1) * float(JORNADA_MIN), 6, "corte_0000", d)
        if carga_aux_planta_dia_min > 0.0 and lotes_aux_dia > 0:
            dur_lote = carga_aux_planta_dia_min / lotes_aux_dia
            paso = float(JORNADA_MIN) / lotes_aux_dia
            for d in range(self.dias_totales):
                base_d = d * float(JORNADA_MIN)
                for k in range(lotes_aux_dia):
                    self.push(base_d + (k + 0.5) * paso, 3, "lote_auxiliar", dur_lote)
        if incluir_pausas:
            for turno in range(self.dias_totales * 3 + 2):
                t_turno = turno * TURNO_MIN
                for op_i in range(self.n_operarios):
                    t_p = t_turno + INICIO_PAUSA_TURNO_MIN + op_i * SEPARACION_PAUSAS_MIN
                    if t_p < (self.dias_totales + 2) * JORNADA_MIN:
                        self.push(t_p, 3, "inicio_pausa")
        if (
            self.mttf_muelle_min is not None
            and self.mttf_muelle_min > 0.0
            and self.rng_averia is not None
        ):
            for m_idx in range(self.total_muelles):
                t_f = float(self.rng_averia.exponential(self.mttf_muelle_min))
                if t_f < (self.dias_totales + 2) * JORNADA_MIN:
                    self.push(t_f, 3, "fallo_muelle", m_idx)
        if averia_puntual is not None:
            fl_av, idx_rel, t_av_ini, dur_av = averia_puntual
            m_abs = idx_rel if fl_av == "IN" else self.n_in + idx_rel
            self.push(t_av_ini, 3, "fallo_muelle_puntual", (m_abs, dur_av))

    def _acumular_hasta(self, t_nuevo: float) -> None:
        a = max(self.ultimo_t, self.t_inicio_med)
        b = min(t_nuevo, self.t_fin_med)
        if b > a:
            dt = b - a
            n_fis = self.cola_espera_cnt["IN"] + self.cola_espera_cnt["OUT"]
            n_ext = self.cola_externa_cnt["IN"] + self.cola_externa_cnt["OUT"]
            n_eleg = n_fis + n_ext
            self.area_cola_elegible += dt * n_eleg
            self.max_cola_fisica = max(self.max_cola_fisica, n_fis)
            self.max_demanda_externa = max(self.max_demanda_externa, n_ext)
            self.max_cola_elegible = max(self.max_cola_elegible, n_eleg)
            if self.playa_ocupada:
                self.tiempo_playa_ocupada += dt
            self.tiempo_op_trabajo += dt * (self.op_muelle + self.op_aux)
            self.tiempo_op_pausa += dt * self.op_en_pausa
            self.max_op_en_pausa_sim = max(self.max_op_en_pausa_sim, self.op_en_pausa)
            for m_idx, st in enumerate(self.estado_muelle):
                if st == "ocupado":
                    self.tiempo_ocupado_muelle[m_idx] += dt
                elif st == "averiado":
                    self.tiempo_averiado_muelle[m_idx] += dt
                if st == "averiado" or self.averia_pendiente_dur[m_idx] is not None:
                    self.tiempo_cierre_entradas_muelle[m_idx] += dt
            self.max_bast["IN"] = max(self.max_bast["IN"], self.bast_act["IN"])
            self.max_bast["OUT"] = max(self.max_bast["OUT"], self.bast_act["OUT"])
        self.ultimo_t = t_nuevo

    def _despachar_operarios(self, t: float) -> None:
        while self.op_muelle + self.op_aux + self.op_en_pausa < self.n_operarios:
            if self.cola_ops_muelle:
                cam = self.cola_ops_muelle.popleft()
                self.op_muelle += 1
                cam.inicio_manip_min = t
                self.push(t + cam.t_manip, 1, "fin_manip", cam)
            elif self.op_pausa_pendiente > 0 and self.op_en_pausa < 1:
                self.op_pausa_pendiente -= 1
                self.op_en_pausa += 1
                if self.t_inicio_med <= t < self.t_fin_med:
                    self.max_op_en_pausa_sim = max(self.max_op_en_pausa_sim, self.op_en_pausa)
                self.push(t + PAUSA_MIN, 1, "fin_pausa")
            elif self.cola_almacen:
                dur_alm = self.cola_almacen.popleft()
                self.op_aux += 1
                self.push(t + dur_alm, 2, "fin_almacen")
            else:
                break

    def _muelle_libre_para(self, flujo: str) -> int | None:
        rango = range(self.n_in) if flujo == "IN" else range(self.n_in, self.total_muelles)
        return next((m for m in rango if self.estado_muelle[m] == "libre"), None)

    def _ocupar_muelle(self, cam: Camion, m_idx: int, t: float) -> None:
        self.bast_act[cam.flujo] += cam.bastidores * 2
        self.playa_ocupada = True
        self.estado_muelle[m_idx] = "ocupado"
        cam.muelle_idx = m_idx
        cam.entrada_playa_min = t
        self.push(t + cam.t_man_in, 1, "fin_entrada_playa", cam)

    def _despachar_playa(self, t: float) -> None:
        if self.playa_ocupada:
            return
        if self.cola_salidas:
            cam = self.cola_salidas.popleft()
            self.playa_ocupada = True
            self.push(t + cam.t_man_out, 0, "fin_salida_playa", cam)
            return
        candidato: tuple[int, Camion, int] | None = None
        for idx, cam in enumerate(self.cola_espera):
            m_idx = self._muelle_libre_para(cam.flujo)
            if m_idx is not None and (
                candidato is None
                or (cam.elegible_min, cam.vid) < (candidato[1].elegible_min, candidato[1].vid)
            ):
                candidato = (idx, cam, m_idx)
        if candidato is not None:
            idx, cam, m_idx = candidato
            del self.cola_espera[idx]
            self.cola_espera_cnt[cam.flujo] -= 1
            self._ocupar_muelle(cam, m_idx, t)

    def _intentar_admitir(self, cam: Camion, t: float, *, desde_reintento: bool) -> None:
        m_directo = self._muelle_libre_para(cam.flujo)
        if (
            not self.playa_ocupada
            and not self.cola_salidas
            and m_directo is not None
            and not any(self._muelle_libre_para(c.flujo) is not None for c in self.cola_espera)
            and (
                desde_reintento or not any(c.flujo == cam.flujo for c in self.cola_externa.values())
            )
        ):
            if cam.fue_desviado_externo and cam.fin_retencion_externa_min is None:
                cam.fin_retencion_externa_min = t
            self._ocupar_muelle(cam, m_directo, t)
            return

        if self.plazas_espera is None or len(self.cola_espera) < self.plazas_espera:
            if cam.fue_desviado_externo and cam.fin_retencion_externa_min is None:
                cam.fin_retencion_externa_min = t
            self.cola_espera.append(cam)
            self.cola_espera_cnt[cam.flujo] += 1
            self._despachar_playa(t)
            return

        if not cam.fue_desviado_externo:
            cam.fue_desviado_externo = True
            cam.primer_desvio_min = t
        cam.reintentos_externos += 1
        self.cola_externa[cam.vid] = cam
        self.cola_externa_cnt[cam.flujo] += 1
        self.push(t + self.reintento_externo_min, 4, "reintento_externo", cam)

    def _reprogramar_fallo(self, m_idx: int, t: float) -> None:
        if self.mttf_muelle_min is not None and self.rng_averia is not None:
            sig_f = t + float(self.rng_averia.exponential(self.mttf_muelle_min))
            if sig_f < (self.dias_totales + 2) * JORNADA_MIN:
                self.push(sig_f, 3, "fallo_muelle", m_idx)

    def _procesar(self, t: float, tipo: str, data: object) -> None:
        if tipo == "llegada":
            cam: Camion = data
            cam.inicio_espera_min = t
            if cam.elegible_min > t + 1e-9:
                self.push(cam.elegible_min, 4, "elegible_cita", cam)
            else:
                self._intentar_admitir(cam, t, desde_reintento=False)
        elif tipo == "elegible_cita":
            self._intentar_admitir(data, t, desde_reintento=False)
        elif tipo == "reintento_externo":
            cam = data
            if cam.vid in self.cola_externa:
                del self.cola_externa[cam.vid]
                self.cola_externa_cnt[cam.flujo] -= 1
            self._intentar_admitir(cam, t, desde_reintento=True)
        elif tipo == "fin_entrada_playa":
            cam = data
            self.playa_ocupada = False
            cam.atraque_min = t
            self.push(t + cam.t_setup, 2, "fin_setup", cam)
        elif tipo == "fin_setup":
            cam = data
            cam.fin_setup_min = t
            self.cola_ops_muelle.append(cam)
        elif tipo == "fin_manip":
            cam = data
            self.op_muelle -= 1
            # S-01/S-02 se reparten entre las citas: un camión sin cita no trae carga propia.
            if cam.flujo == "OUT" and not cam.es_sin_cita and self.carga_out > 0.0:
                self.cola_almacen.append(self.carga_out)
            if self.carga_almacen_min > 0.0:
                self.cola_almacen.append(self.carga_almacen_min)
            self.push(t + cam.t_cierre, 0, "fin_cierre", cam)
        elif tipo == "fin_cierre":
            cam = data
            cam.listo_salida_min = t
            self.cola_salidas.append(cam)
        elif tipo == "fin_salida_playa":
            cam = data
            self.playa_ocupada = False
            cam.salida_min = t
            m_idx = cam.muelle_idx
            self.bast_act[cam.flujo] -= cam.bastidores * 2
            dur_pend = self.averia_pendiente_dur[m_idx]
            if dur_pend is not None:
                reprog = self.averia_pendiente_reprog[m_idx]
                self.averia_pendiente_dur[m_idx] = None
                self.averia_pendiente_reprog[m_idx] = False
                self.estado_muelle[m_idx] = "averiado"
                det = self.detalle_averia_puntual
                if (
                    det is not None
                    and m_idx == det["muelle_idx"]
                    and not reprog
                    and det["inicio_parada_efectiva_min"] is None
                ):
                    det["inicio_parada_efectiva_min"] = t
                    det["fin_parada_efectiva_min"] = t + dur_pend
                    det["duracion_cierre_entradas_min"] = (
                        t + dur_pend - det["inicio_cierre_entradas_min"]
                    )
                self.push(t + dur_pend, 2, "fin_reparacion_muelle", (m_idx, reprog))
            else:
                self.estado_muelle[m_idx] = "libre"
            self.pendientes_fin -= 1
            dia_cita = int(cam.cita_min // JORNADA_MIN)
            self.muestras_fin_dia[dia_cita] = max(
                self.muestras_fin_dia.get(dia_cita, 0.0), t - dia_cita * JORNADA_MIN
            )
        elif tipo == "inicio_pausa":
            self.op_pausa_pendiente += 1
        elif tipo == "fin_pausa":
            self.op_en_pausa -= 1
        elif tipo == "lote_auxiliar":
            self.cola_almacen.append(float(data))
        elif tipo == "fin_almacen":
            self.op_aux -= 1
        elif tipo == "fallo_muelle":
            m_idx = int(data)
            dur_rep = (
                max(10.0, duracion(self.rng_averia, self.mttr_muelle_min, self.cv_mttr))
                if self.cv_mttr > 0
                else self.mttr_muelle_min
            )
            if self.estado_muelle[m_idx] == "libre":
                self.estado_muelle[m_idx] = "averiado"
                self.push(t + dur_rep, 2, "fin_reparacion_muelle", (m_idx, True))
            elif (
                self.estado_muelle[m_idx] == "ocupado" and self.averia_pendiente_dur[m_idx] is None
            ):
                self.averia_pendiente_dur[m_idx] = dur_rep
                self.averia_pendiente_reprog[m_idx] = True
                if self.t_inicio_med <= t < self.t_fin_med:
                    self.averias_diferidas += 1
            else:
                self._reprogramar_fallo(m_idx, t)
        elif tipo == "fin_reparacion_muelle":
            m_idx, reprogramar = data
            self.estado_muelle[m_idx] = "libre"
            if reprogramar:
                self._reprogramar_fallo(m_idx, t)
        elif tipo == "fallo_muelle_puntual":
            m_abs, dur_av = data
            det = self.detalle_averia_puntual
            if self.estado_muelle[m_abs] == "libre":
                self.estado_muelle[m_abs] = "averiado"
                if det is not None:
                    det["inicio_parada_efectiva_min"] = t
                    det["fin_parada_efectiva_min"] = t + dur_av
                    det["duracion_cierre_entradas_min"] = dur_av
                    det["fue_diferida_por_camion_ocupado"] = False
                self.push(t + dur_av, 2, "fin_reparacion_muelle", (m_abs, False))
            elif self.estado_muelle[m_abs] == "ocupado":
                self.averia_pendiente_dur[m_abs] = dur_av
                self.averia_pendiente_reprog[m_abs] = False
                if self.t_inicio_med <= t < self.t_fin_med:
                    self.averias_diferidas += 1
                if det is not None:
                    det["fue_diferida_por_camion_ocupado"] = True
        elif tipo == "corte_0000":
            self.cola_elegible_0000[int(data)] = (
                self.cola_espera_cnt["IN"]
                + self.cola_espera_cnt["OUT"]
                + self.cola_externa_cnt["IN"]
                + self.cola_externa_cnt["OUT"]
            )

    def ejecutar(self) -> dict:
        while self.eventos:
            t = self.eventos[0][0]
            if t > self.ultimo_t:
                self._acumular_hasta(t)
            hubo_fase_1 = False
            while self.eventos and abs(self.eventos[0][0] - t) <= 1e-12 and self.eventos[0][1] <= 3:
                _, _, _, tipo, data = heapq.heappop(self.eventos)
                self._procesar(t, tipo, data)
                hubo_fase_1 = True
            if hubo_fase_1:
                self._despachar_operarios(t)
                self._despachar_playa(t)
            while self.eventos and abs(self.eventos[0][0] - t) <= 1e-12 and self.eventos[0][1] <= 5:
                _, _, _, tipo, data = heapq.heappop(self.eventos)
                self._procesar(t, tipo, data)
                self._despachar_playa(t)
                self._despachar_operarios(t)
            while self.eventos and abs(self.eventos[0][0] - t) <= 1e-12:
                _, _, _, tipo, data = heapq.heappop(self.eventos)
                self._procesar(t, tipo, data)

        medidos = [c for c in self.camiones if self.t_inicio_med <= c.cita_min < self.t_fin_med]
        arr_esp = np.array([c.entrada_playa_min - c.elegible_min for c in medidos], dtype=float)
        arr_est = np.array([c.salida_min - c.llegada_min for c in medidos], dtype=float)
        arr_sal = np.array(
            [c.salida_min - c.t_man_out - c.listo_salida_min for c in medidos], dtype=float
        )
        arr_op = np.array([c.inicio_manip_min - c.fin_setup_min for c in medidos], dtype=float)
        camiones_desviados = sum(1 for c in medidos if c.fue_desviado_externo)

        dias_cita_sin_salir = 0
        max_cita_sin_salir = 0
        for d_c in range(self.dias_warmup, self.dias_totales):
            t_c = (d_c + 1) * float(JORNADA_MIN)
            n_pend = sum(
                1
                for c in self.camiones
                if (not c.es_sin_cita) and c.cita_min < t_c and c.salida_min > t_c + 1e-9
            )
            dias_cita_sin_salir += n_pend > 0
            max_cita_sin_salir = max(max_cita_sin_salir, n_pend)

        dur_med_min = self.dias_medicion * float(JORNADA_MIN)
        dias_cola_0000 = sum(
            1
            for d in range(self.dias_warmup, self.dias_totales)
            if self.cola_elegible_0000.get(d, 0) > 0
        )
        return {
            "camiones_medidos": len(medidos),
            "pendientes_fin_campana": self.pendientes_fin,
            "plazas_espera_fisicas": self.plazas_espera,
            "espera_elegible_media_min": float(np.mean(arr_esp)),
            "espera_elegible_p95_min": float(np.percentile(arr_esp, 95)),
            "espera_elegible_max_min": float(np.max(arr_esp)),
            "espera_salida_apron_media_min": float(np.mean(arr_sal)),
            "espera_operario_media_min": float(np.mean(arr_op)),
            "estancia_total_media_min": float(np.mean(arr_est)),
            "cola_elegible_media_veh": self.area_cola_elegible / dur_med_min,
            "cola_fisica_max_veh": self.max_cola_fisica,
            "demanda_pendiente_externa_max_veh": self.max_demanda_externa,
            "cola_elegible_max_veh": self.max_cola_elegible,
            "camiones_desviados_externo": camiones_desviados,
            "pct_camiones_desviados_externo": 100.0 * camiones_desviados / len(medidos)
            if medidos
            else 0.0,
            "reintentos_externos_totales": sum(c.reintentos_externos for c in medidos),
            "pct_dias_cola_elegible_0000": 100.0 * dias_cola_0000 / self.dias_medicion,
            "cola_elegible_0000_max_veh": max(self.cola_elegible_0000.values())
            if self.cola_elegible_0000
            else 0,
            "pct_dias_visitas_cita_sin_salir_0000": 100.0
            * dias_cita_sin_salir
            / self.dias_medicion,
            "visitas_cita_sin_salir_0000_max_veh": max_cita_sin_salir,
            "utilizacion_muelles_in_pct": 100.0
            * sum(self.tiempo_ocupado_muelle[: self.n_in])
            / (self.n_in * dur_med_min)
            if self.n_in > 0
            else 0.0,
            "utilizacion_muelles_out_pct": 100.0
            * sum(self.tiempo_ocupado_muelle[self.n_in :])
            / (self.n_out * dur_med_min)
            if self.n_out > 0
            else 0.0,
            "indisponibilidad_media_muelles_pct": 100.0
            * sum(self.tiempo_averiado_muelle)
            / (self.total_muelles * dur_med_min),
            "cierre_entradas_medio_muelles_pct": 100.0
            * sum(self.tiempo_cierre_entradas_muelle)
            / (self.total_muelles * dur_med_min),
            "averias_diferidas_en_ocupado": self.averias_diferidas,
            "detalle_averia_puntual": self.detalle_averia_puntual,
            "utilizacion_playa_pct": 100.0 * self.tiempo_playa_ocupada / dur_med_min,
            "utilizacion_operarios_total_pct": 100.0
            * self.tiempo_op_trabajo
            / (self.n_operarios * dur_med_min),
            "utilizacion_operarios_con_pausas_pct": 100.0
            * (self.tiempo_op_trabajo + self.tiempo_op_pausa)
            / (self.n_operarios * dur_med_min),
            "max_operarios_en_pausa_simultaneos": self.max_op_en_pausa_sim,
            "pico_bastidores_op_in": self.max_bast["IN"],
            "pico_bastidores_op_out": self.max_bast["OUT"],
            "fin_ultimo_dia_max_min": max(self.muestras_fin_dia.values())
            if self.muestras_fin_dia
            else 0.0,
        }


def simular_muelles(
    camiones: list[Camion],
    *,
    n_in: int,
    n_out: int,
    n_operarios: int,
    carga_out_por_camion_min: float = 0.0,
    carga_aux_planta_dia_min: float = 0.0,
    lotes_aux_dia: int = LOTES_AUXILIARES_PLANTA_DIA,
    carga_almacen_min: float = 0.0,
    plazas_espera: int | None = PLAZAS_ESPERA_BASE,
    reintento_externo_min: float = REINTENTO_EXTERNO_MIN,
    dias_warmup: int,
    dias_medicion: int,
    mttf_muelle_min: float | None = None,
    mttr_muelle_min: float = 0.0,
    cv_mttr: float = 0.25,
    rng_averia=None,
    averia_puntual: tuple[str, int, float, float] | None = None,
    incluir_pausas: bool = True,
) -> dict:
    """Ejecuta el DES continuo de playa, espera física/externa, muelles y operarios."""
    return _SimuladorMuelles(
        camiones,
        n_in=n_in,
        n_out=n_out,
        n_operarios=n_operarios,
        carga_out_por_camion_min=carga_out_por_camion_min,
        carga_aux_planta_dia_min=carga_aux_planta_dia_min,
        lotes_aux_dia=lotes_aux_dia,
        carga_almacen_min=carga_almacen_min,
        plazas_espera=plazas_espera,
        reintento_externo_min=reintento_externo_min,
        dias_warmup=dias_warmup,
        dias_medicion=dias_medicion,
        mttf_muelle_min=mttf_muelle_min,
        mttr_muelle_min=mttr_muelle_min,
        cv_mttr=cv_mttr,
        rng_averia=rng_averia,
        averia_puntual=averia_puntual,
        incluir_pausas=incluir_pausas,
    ).ejecutar()


def _correr_replica_crn(tarea: tuple) -> tuple[str, dict[int, dict[str, dict]]]:
    """Ejecuta una réplica CRN para todas las configuraciones solicitadas."""
    esc, hijo_seed, configs, carga_res, plazas_lista, dias_warmup, dias_medicion = tarea
    s_lleg, s_serv, s_man, s_av = hijo_seed.spawn(4)
    cam_base = generar_camiones_campana(
        esc,
        dias_warmup + dias_medicion,
        np.random.default_rng(s_lleg),
        np.random.default_rng(s_serv),
        np.random.default_rng(s_man),
    )
    salida: dict[int, dict[str, dict]] = {}
    for plazas_esp in plazas_lista:
        bucket = salida.setdefault(plazas_esp, {})
        for cfg in configs:
            bucket[cfg["id"]] = simular_muelles(
                [Camion(**c.__dict__) for c in cam_base],
                n_in=cfg["n_in"],
                n_out=cfg["n_out"],
                n_operarios=esc.n_operarios,
                carga_out_por_camion_min=carga_res["s01_s02_min_por_lote_camion_out"],
                carga_aux_planta_dia_min=carga_res["carga_auxiliar_planta_min_por_jornada"],
                lotes_aux_dia=carga_res["lotes_auxiliares_planta_por_jornada"],
                plazas_espera=plazas_esp,
                dias_warmup=dias_warmup,
                dias_medicion=dias_medicion,
                mttf_muelle_min=esc.mttf_muelle_min,
                mttr_muelle_min=esc.mttr_muelle_min,
                cv_mttr=esc.cv_mttr,
                rng_averia=np.random.default_rng(s_av),
            )
    return esc.id, salida


METRICAS_RESUMEN = (
    "espera_elegible_media_min",
    "espera_elegible_p95_min",
    "espera_elegible_max_min",
    "espera_salida_apron_media_min",
    "espera_operario_media_min",
    "estancia_total_media_min",
    "cola_elegible_media_veh",
    "cola_fisica_max_veh",
    "demanda_pendiente_externa_max_veh",
    "cola_elegible_max_veh",
    "camiones_desviados_externo",
    "pct_camiones_desviados_externo",
    "reintentos_externos_totales",
    "pct_dias_cola_elegible_0000",
    "cola_elegible_0000_max_veh",
    "pct_dias_visitas_cita_sin_salir_0000",
    "visitas_cita_sin_salir_0000_max_veh",
    "utilizacion_muelles_in_pct",
    "utilizacion_muelles_out_pct",
    "indisponibilidad_media_muelles_pct",
    "cierre_entradas_medio_muelles_pct",
    "averias_diferidas_en_ocupado",
    "utilizacion_playa_pct",
    "utilizacion_operarios_total_pct",
    "utilizacion_operarios_con_pausas_pct",
    "max_operarios_en_pausa_simultaneos",
    "pico_bastidores_op_in",
    "pico_bastidores_op_out",
)


def resumir_replicas(filas: list[dict]) -> dict:
    """Agrega media, desviación, extremos, IC95 Student-t no degenerado y regla 3/n."""
    n_rep = len(filas)
    out: dict = {"replicas": n_rep}
    for k in METRICAS_RESUMEN:
        vals = [float(f[k]) for f in filas]
        est = estimar(vals)
        sin_var = est.desviacion == 0.0
        todos_cero = all(v == 0.0 for v in vals)
        out[k] = {
            "media": round(est.media, 4),
            "desviacion": round(est.desviacion, 4),
            "ic95_inf": None if (sin_var or est.ic95_inf is None) else round(est.ic95_inf, 4),
            "ic95_sup": None if (sin_var or est.ic95_sup is None) else round(est.ic95_sup, 4),
            "min": round(min(vals), 4),
            "max": round(max(vals), 4),
            "cota_sup_95_regla_del_tres_replicas": (
                round(min(1.0, 3.0 / n_rep), 4) if todos_cero and n_rep > 0 else None
            ),
        }
    return out


def verificar_casos_deterministas(entradas: dict) -> dict:
    """Verifica el motor DES frente a casos deterministas, retención externa y paradas IN/OUT."""
    d0 = EscenarioDES(
        "D0_base", 0.0, 0.0, (0.0, 0.0), 0.0, 0.0, 1.0, 8.0, 0.0, None, 0.0, 0.0, 2, 1e9
    )
    rng_cero = np.random.default_rng(1)
    # La referencia determinista usa la cita de 55/45 min de comprobar_jornada_muelles.
    cam_d0 = generar_camiones_campana(d0, 1, rng_cero, rng_cero, rng_cero, MANIP_CITA_SUPUESTA_MIN)
    res_d0 = simular_muelles(
        cam_d0,
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=PLAZAS_ESPERA_BASE,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )

    citas_solape = [
        Camion(
            vid=i,
            flujo=v.flujo,
            familia=v.familia,
            cita_min=float(v.cita + (45 if v.cita == 360 else 0)),
            llegada_min=float(v.cita + (45 if v.cita == 360 else 0)),
            elegible_min=float(v.cita + (45 if v.cita == 360 else 0)),
            bastidores=22,
            es_sin_cita=False,
            t_setup=8.0,
            t_manip=(70.0 if v.flujo == "IN" else 60.0) - 16.0,
            t_cierre=8.0,
            t_man_in=12.0,
            t_man_out=12.0,
        )
        for i, v in enumerate(citas_dia())
    ]
    d1_out = {}
    for clave, n_mu, pl in (
        ("1IN_1OUT_4_plazas", 1, PLAZAS_ESPERA_SENS),
        ("1IN_1OUT_2_plazas_retencion", 1, PLAZAS_ESPERA_BASE),
        ("2IN_2OUT_2_plazas", 2, PLAZAS_ESPERA_BASE),
    ):
        r = simular_muelles(
            [Camion(**c.__dict__) for c in citas_solape],
            n_in=n_mu,
            n_out=n_mu,
            n_operarios=2,
            plazas_espera=pl,
            dias_warmup=0,
            dias_medicion=1,
            incluir_pausas=False,
        )
        d1_out[clave] = {
            "cola_elegible_max_veh": r["cola_elegible_max_veh"],
            "cola_fisica_max_veh": r["cola_fisica_max_veh"],
            "demanda_externa_max_veh": r["demanda_pendiente_externa_max_veh"],
            "camiones_desviados_externo": r["camiones_desviados_externo"],
            "reintentos_externos_totales": r["reintentos_externos_totales"],
            "espera_elegible_max_min": round(r["espera_elegible_max_min"], 3),
            "ultima_salida_min": round(r["fin_ultimo_dia_max_min"], 3),
        }

    cam_d2 = generar_camiones_campana(d0, 8, rng_cero, rng_cero, rng_cero)
    carga_res = entradas["carga_residual_agv"]
    d2_out = {}
    for clave_d2, flujo_av, t_off in (
        ("D2_parada_aislada_8h_muelle_IN", "IN", 380.0),
        ("D2_parada_aislada_8h_muelle_OUT", "OUT", 425.0),
    ):
        d2_out[clave_d2] = {}
        for cfg_id, n_in, n_out in (("2IN_1OUT", 2, 1), ("2IN_2OUT", 2, 2)):
            r = simular_muelles(
                [Camion(**c.__dict__) for c in cam_d2],
                n_in=n_in,
                n_out=n_out,
                n_operarios=CONDUCTORES_TURNO,
                carga_out_por_camion_min=carga_res["s01_s02_min_por_lote_camion_out"],
                carga_aux_planta_dia_min=carga_res["carga_auxiliar_planta_min_por_jornada"],
                lotes_aux_dia=carga_res["lotes_auxiliares_planta_por_jornada"],
                plazas_espera=PLAZAS_ESPERA_SENS,
                dias_warmup=1,
                dias_medicion=7,
                averia_puntual=(flujo_av, 0, 2 * JORNADA_MIN + t_off, 480.0),
            )
            det_av = r["detalle_averia_puntual"] or {}
            d2_out[clave_d2][cfg_id] = {
                "cola_elegible_max_veh": r["cola_elegible_max_veh"],
                "cola_fisica_max_veh": r["cola_fisica_max_veh"],
                "demanda_externa_max_veh": r["demanda_pendiente_externa_max_veh"],
                "espera_elegible_max_min": round(r["espera_elegible_max_min"], 2),
                "fue_diferida_por_camion_ocupado": det_av.get("fue_diferida_por_camion_ocupado"),
                "duracion_cierre_entradas_min": round(
                    float(det_av.get("duracion_cierre_entradas_min") or 0.0), 2
                ),
                "duracion_parada_efectiva_min": round(
                    float(det_av.get("duracion_parada_efectiva_min") or 0.0), 2
                ),
            }

    return {
        "D0_citas_base_1IN_1OUT": {
            "espera_elegible_max_min": round(res_d0["espera_elegible_max_min"], 3),
            "cola_elegible_max_veh": res_d0["cola_elegible_max_veh"],
            "ultima_salida_min": round(res_d0["fin_ultimo_dia_max_min"], 3),
            "esperado_referencia_min": 22 * 60 + 46,
        },
        "D1_solape_y_servicio_prolongado": d1_out,
        **d2_out,
    }


def ejecutar_campana(
    entradas: dict,
    *,
    replicas: int = REPLICAS_BASE,
    dias_warmup: int = DIAS_WARMUP,
    dias_medicion: int = DIAS_MEDICION,
    procesos: int = 1,
) -> dict:
    """Ejecuta verificación determinista, matriz estocástica CRN (2 y 4 plazas) y sensibilidades."""
    verif = verificar_casos_deterministas(entradas)
    carga_res = entradas["carga_residual_agv"]
    plazas_matriz = (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS)

    ss_base = np.random.SeedSequence(SEMILLA)
    sens_specs = (
        (
            "S4_estres_2_operarios_2IN_2OUT",
            EscenarioDES(**{**ESCENARIOS[-1].__dict__, "id": "S4_2_operarios", "n_operarios": 2}),
            (CONFIGURACIONES_MUELLES[1],),
            plazas_matriz,
        ),
        (
            "S1_sin_retencion_anticipada_2IN_2OUT",
            EscenarioDES(
                **{
                    **ESCENARIOS[0].__dict__,
                    "id": "S1_sin_retencion_anticipada",
                    "ventana_anticipada_min": 1e9,
                }
            ),
            (CONFIGURACIONES_MUELLES[1],),
            plazas_matriz,
        ),
    )

    hijos_esc = ss_base.spawn(len(ESCENARIOS) + len(sens_specs))
    tareas = [
        (esc, hijo, CONFIGURACIONES_MUELLES, carga_res, plazas_matriz, dias_warmup, dias_medicion)
        for idx_esc, esc in enumerate(ESCENARIOS)
        for hijo in hijos_esc[idx_esc].spawn(replicas)
    ] + [
        (esc_s, hijo, cfgs_s, carga_res, plazas_s, dias_warmup, dias_medicion)
        for idx_s, (_sid, esc_s, cfgs_s, plazas_s) in enumerate(sens_specs)
        for hijo in hijos_esc[len(ESCENARIOS) + idx_s].spawn(replicas)
    ]

    if procesos > 1 and len(tareas) > 1:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            salidas_crn = list(pool.map(_correr_replica_crn, tareas))
    else:
        salidas_crn = list(map(_correr_replica_crn, tareas))

    agrupado: dict[str, dict[int, dict[str, list[dict]]]] = {}
    for eid, por_plaza in salidas_crn:
        b_eid = agrupado.setdefault(eid, {})
        for pl, mapa_cfgs in por_plaza.items():
            b_pl = b_eid.setdefault(pl, {})
            for cid, row in mapa_cfgs.items():
                b_pl.setdefault(cid, []).append(row)

    def _construir_matriz(n_plazas: int) -> dict:
        return {
            esc.id: {
                "plazas_espera_fisicas": n_plazas,
                "parametros": {
                    "sigma_cita_min": esc.sigma_cita_min,
                    "prob_retraso_grave": esc.prob_retraso_grave,
                    "retraso_grave_min": list(esc.retraso_grave_min),
                    "tasa_sin_cita_dia": esc.tasa_sin_cita_dia,
                    "cv_servicio": esc.cv_servicio,
                    "factor_servicio": esc.factor_servicio,
                    "maniobra_media_min": esc.maniobra_media_min,
                    "cv_maniobra": esc.cv_maniobra,
                    "mttf_muelle_min": esc.mttf_muelle_min,
                    "mttr_muelle_min": esc.mttr_muelle_min,
                    "n_operarios_turno": esc.n_operarios,
                    "plazas_espera_fisicas": n_plazas,
                    "reintento_externo_min": REINTENTO_EXTERNO_MIN,
                },
                "configuraciones": {
                    cfg["id"]: resumir_replicas(agrupado[esc.id][n_plazas][cfg["id"]])
                    for cfg in CONFIGURACIONES_MUELLES
                },
            }
            for esc in ESCENARIOS
        }

    matriz_2pl = _construir_matriz(PLAZAS_ESPERA_BASE)
    matriz_4pl = _construir_matriz(PLAZAS_ESPERA_SENS)

    sensibilidades: dict = {
        f"{sid}_{pl}_plazas": {
            "plazas_espera_fisicas": pl,
            "resumen": resumir_replicas(agrupado[esc_s.id][pl]["2IN_2OUT"]),
        }
        for sid, esc_s, _, plazas_s in sens_specs
        for pl in plazas_s
    }
    sensibilidades["comparativa_espera_2_vs_4_plazas_2IN_2OUT"] = {
        esc.id: {
            f"{pl}_plazas": {
                "espera_elegible_media_min": m[esc.id]["configuraciones"]["2IN_2OUT"][
                    "espera_elegible_media_min"
                ]["media"],
                "pct_camiones_desviados_externo": m[esc.id]["configuraciones"]["2IN_2OUT"][
                    "pct_camiones_desviados_externo"
                ]["media"],
                "demanda_pendiente_externa_max_veh": m[esc.id]["configuraciones"]["2IN_2OUT"][
                    "demanda_pendiente_externa_max_veh"
                ]["max"],
            }
            for pl, m in ((2, matriz_2pl), (4, matriz_4pl))
        }
        for esc in ESCENARIOS
    }

    s4_22_4pl = matriz_4pl["S4_estres_combinado"]["configuraciones"]["2IN_2OUT"]
    pico_bast_in = math.ceil(s4_22_4pl["pico_bastidores_op_in"]["max"])
    pico_bast_out = math.ceil(s4_22_4pl["pico_bastidores_op_out"]["max"])

    return {
        "semilla": SEMILLA,
        "horizonte_simulacion": {
            "replicas": replicas,
            "dias_warmup": dias_warmup,
            "dias_medicion": dias_medicion,
            "camiones_programados_dia": entradas["citas_dia_in"] + entradas["citas_dia_out"],
        },
        "entradas_repositorio": entradas,
        "verificacion_determinista_y_extremos": verif,
        "escenarios_estocasticos": matriz_2pl,
        "escenarios_estocasticos_4_plazas": matriz_4pl,
        "sensibilidades": sensibilidades,
        "verificacion_espacial": {
            "validacion_layout_completa": False,
            "fachada_oeste_op_in_m": entradas["fachada_op_in_m"],
            "fachada_oeste_op_out_m": entradas["fachada_op_out_m"],
            "muelles_por_flujo_compatibles_con_12m": 2,
            "fachada_requerida_3_puertas_m": 3 * MODULO_PUERTA_M + 2 * MARGEN_EXTREMO_3_PUERTAS_M,
            "requiere_redibujo_nave_para_6_muelles": True,
            "cribado_cinematico_salidas_4_muelles": entradas["cribado_salidas_cuatro_muelles"],
            "playa_interior_op_in_m2": entradas["op_in_m2"],
            "playa_interior_op_out_m2": entradas["op_out_m2"],
            "acopios_op_in": "data/distribucion-planta/resultados/replanteo-op-in.json",
            "acopios_op_out_verificados": False,
            "pico_bastidores_op_in_s4": pico_bast_in,
            "superficie_bruta_pico_op_in_m2": round(pico_bast_in * M2_BRUTOS_POR_BASTIDOR_PLAYA, 2),
            "pico_bastidores_op_out_s4": pico_bast_out,
            "superficie_bruta_pico_op_out_m2": round(
                pico_bast_out * M2_BRUTOS_POR_BASTIDOR_PLAYA, 2
            ),
        },
        "decision_recomendada": {
            "muelles_totales": 4,
            "desglose_muelles": {"IN": 2, "OUT": 2},
            "estado_decision": "candidato_y_coste_de_estudio_condicionado_a_comprobacion_cinematica",
            "validacion_layout_completa": False,
            "plazas_espera_recomendadas": PLAZAS_ESPERA_SENS,
            "fondo_playa_oeste_m": entradas["fondo_playa_base_m"],
            "operarios_muelle_almacen_por_turno": CONDUCTORES_TURNO,
            "sin_redibujo_layout": True,
        },
    }


def _imprimir_resumen(res: dict) -> None:
    for titulo, clave_matriz in (
        ("MATRIZ ESTOCASTICA (2 PLAZAS BASE)", "escenarios_estocasticos"),
        ("MATRIZ ESTOCASTICA (4 PLAZAS AMPLIACION)", "escenarios_estocasticos_4_plazas"),
    ):
        print(f"\n=== {titulo} ===")
        for esc_id, esc_data in res[clave_matriz].items():
            print(f"\n--- {esc_id} ---")
            for cfg_id, cfg in esc_data["configuraciones"].items():
                inf = cfg["espera_elegible_media_min"]["ic95_inf"]
                sup = cfg["espera_elegible_media_min"]["ic95_sup"]
                ic_txt = (
                    f"[{inf:5.2f},{sup:5.2f}]"
                    if inf is not None and sup is not None
                    else "[  N/A,  N/A]"
                )
                print(
                    f"  {cfg_id:8s} | esp={cfg['espera_elegible_media_min']['media']:6.2f}m {ic_txt} "
                    f"p95={cfg['espera_elegible_p95_min']['media']:6.2f}m "
                    f"fis_max={cfg['cola_fisica_max_veh']['max']:g} "
                    f"ext_max={cfg['demanda_pendiente_externa_max_veh']['max']:g} "
                    f"desv={cfg['pct_camiones_desviados_externo']['media']:5.2f}% "
                    f"uIN={cfg['utilizacion_muelles_in_pct']['media']:4.1f}% "
                    f"uOUT={cfg['utilizacion_muelles_out_pct']['media']:4.1f}% "
                    f"uOps={cfg['utilizacion_operarios_total_pct']['media']:4.1f}%"
                )


def main() -> None:
    parser = argparse.ArgumentParser(description="Dimensionado DES de muelles")
    parser.add_argument("--replicas", type=int, default=REPLICAS_BASE)
    parser.add_argument("--dias", type=int, default=None)
    parser.add_argument("--procesos", type=int, default=min(8, max(1, os.cpu_count() or 1)))
    parser.add_argument("--solo-imprimir", action="store_true")
    args = parser.parse_args()

    entradas = leer_entradas_repositorio()
    dias = entradas["dias_base_235"] if args.dias is None else args.dias
    res = ejecutar_campana(
        entradas, replicas=args.replicas, dias_medicion=dias, procesos=args.procesos
    )
    _imprimir_resumen(res)
    if not args.solo_imprimir:
        datos.save(DESTINO, res, ensure_ascii=False, indent=2)
        print(f"\nGuardado en SQLite: {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
