"""Dimensionado DES estocástico de muelles, playa, cola y dotación.

Publica `data/distribucion-planta/resultados/dimensionado-muelles-des.json` en SQLite.
"""

from __future__ import annotations

import argparse
import heapq
import math
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass, replace

import numpy as np

import almacen_datos as datos
import distribucion_elegida
import paralelo
from comprobar_jornada_muelles import JORNADA_MIN, citas_dia
from comprobar_maniobras import salidas_cuatro_muelles
from replantear_op_in import recorridos_m as recorridos_in_m
from replantear_op_in import recorridos_out_m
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

# Con una sola puerta IN u OUT las visitas no caben en la jornada (> 100 %): ver ``ocupacion_puerta_unica_pct``.
CONFIGURACIONES_MUELLES = {"2IN_2OUT": (2, 2), "3IN_3OUT": (3, 3)}


def _tiempos_cita() -> dict[str, tuple[float, float]]:
    """Minutos de descarga y de carga de una cita con intercambio 1:1 de llenos y vacíos.

    En IN se añade el recorrido hasta los llenos y el carril de vacíos de OP-IN. En OUT se añade
    el recorrido hasta el retorno de vacíos y los pedidos de OP-OUT; S-01/S-02 conectan con ALM-PT.
    """
    recorridos_in = recorridos_in_m()
    recorridos_out = recorridos_out_m()

    def minutos(segundos: float, distancia_m: float) -> float:
        extra_s = 2.0 * (distancia_m - ACOPIO_EN_RAMPA_M) / VELOCIDAD_CARRETILLA_M_S
        return BASTIDORES_CITA * (segundos + extra_s) / 60.0

    return {
        "IN": (
            minutos(DESCARGA_S_BASTIDOR, recorridos_in["llenos"]),
            minutos(CARGA_S_BASTIDOR, recorridos_in["vacios"]),
        ),
        "OUT": (
            minutos(DESCARGA_S_BASTIDOR, recorridos_out["retorno"]),
            minutos(CARGA_S_BASTIDOR, recorridos_out["pedido"]),
        ),
    }


TIEMPOS_CITA_MIN = _tiempos_cita()
DESCARGA_IN_MIN = TIEMPOS_CITA_MIN["IN"][0]
MANIP_MIN = {flujo: sum(t) for flujo, t in TIEMPOS_CITA_MIN.items()}


@dataclass(frozen=True)
class EscenarioDES:
    """Parámetros de llegadas, servicio, playa, averías y operarios."""

    id: str
    sigma_cita_min: float = 12.0
    prob_retraso_grave: float = 0.0
    retraso_grave_min: tuple[float, float] = (0.0, 0.0)
    tasa_sin_cita_dia: float = 0.0
    cv_servicio: float = 0.15
    factor_servicio: float = 1.0
    maniobra_media_min: float = MANIOBRA_PLAYA_MIN
    cv_maniobra: float = 0.15
    mttf_muelle_min: float = 5970.0
    mttr_muelle_min: float = 30.0
    cv_mttr: float = 0.25
    n_operarios: int = CONDUCTORES_TURNO
    ventana_anticipada_min: float = VENTANA_ANTICIPADA_MIN


_INCIDENCIAS = EscenarioDES(
    "S2_incidencias_trafico",
    prob_retraso_grave=0.25,
    retraso_grave_min=(30.0, 90.0),
    tasa_sin_cita_dia=1.5,
    cv_servicio=0.25,
    maniobra_media_min=8.5,
    cv_maniobra=0.20,
)
ESCENARIOS = (
    EscenarioDES("S1_normal"),
    _INCIDENCIAS,
    EscenarioDES("S3_averia_muelle", mttf_muelle_min=43200.0, mttr_muelle_min=240.0, cv_mttr=0.30),
    replace(
        _INCIDENCIAS,
        id="S4_estres_combinado",
        factor_servicio=1.15,
        maniobra_media_min=10.0,
        mttf_muelle_min=8820.0,
        mttr_muelle_min=180.0,
        cv_mttr=0.30,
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
    entrada_playa_min: float = 0.0
    atraque_min: float = 0.0
    fin_setup_min: float = 0.0
    inicio_manip_min: float = 0.0
    listo_salida_min: float = 0.0
    salida_min: float = 0.0
    muelle_idx: int = -1
    reintentos_externos: int = 0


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
    citas = Counter(v.flujo for v in citas_dia())

    # Carga tripulada residual alineada con intralogistica-automatizada.json (sin L-01, L-03A ni 5N).
    flujos_intra = {r["id"]: r for r in intra["desglose_cargas_y_flujos"]["flujos_od_medidos"]}
    res_out = intra["operacion_tripulada_residual"]["desglose_puestos_base"][
        "conductor_muelle_out_residuos_consumibles_incidencias"
    ]
    horas = {
        "s01": flujos_intra["S-01"]["horas_anuales"],
        "s02": flujos_intra["S-02"]["horas_anuales"],
        "residuos": res_out["horas_residuos_cuantificados_w01_w02_w03a"],
        "apoyo": res_out["horas_estimadas_w03b_consumibles_incidencias"],
    }
    min_jornada = {k: (h * 60.0) / dias_base for k, h in horas.items()}
    camion_out_min = min_jornada["s01"] + min_jornada["s02"]
    aux_planta_min = min_jornada["residuos"] + min_jornada["apoyo"]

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
        "citas_dia_in": citas["IN"],
        "citas_dia_out": citas["OUT"],
        "carga_residual_agv": {
            "flujos_excluidos_automatizados": ["L-01", "L-03A", "ciclos_5N"],
            "s01_horas_anuales": round(horas["s01"], 2),
            "s02_horas_anuales": round(horas["s02"], 2),
            "s01_min_por_jornada": round(min_jornada["s01"], 3),
            "s02_min_por_jornada": round(min_jornada["s02"], 3),
            "s01_s02_min_por_lote_camion_out": round(camion_out_min / citas["OUT"], 3),
            "residuos_cuantificados_w01_w02_w03a_horas_anuales": round(horas["residuos"], 2),
            "residuos_cuantificados_viajes_anuales": int(res_out["viajes_residuos_cuantificados"]),
            "residuos_cuantificados_min_por_jornada": round(min_jornada["residuos"], 3),
            "reserva_w03b_consumibles_incidencias_horas_anuales": round(horas["apoyo"], 2),
            "reserva_w03b_consumibles_incidencias_min_por_jornada": round(min_jornada["apoyo"], 3),
            "carga_auxiliar_planta_min_por_jornada": round(aux_planta_min, 3),
            "lotes_auxiliares_planta_por_jornada": LOTES_AUXILIARES_PLANTA_DIA,
            "carga_auxiliar_planta_min_por_lote": round(
                aux_planta_min / LOTES_AUXILIARES_PLANTA_DIA, 3
            ),
            "carga_auxiliar_total_min_por_jornada": round(camion_out_min + aux_planta_min, 3),
        },
        "tiempos_cita_min": {
            f: {"descarga": round(d, 2), "carga": round(c, 2)}
            for f, (d, c) in TIEMPOS_CITA_MIN.items()
        },
        "recorridos_op_in_m": recorridos_in_m(),
        "recorridos_op_out_m": recorridos_out_m(),
        "ocupacion_puerta_unica_pct": {
            f: round(
                100.0
                * n
                * (SETUP_MUELLE_MIN + MANIP_MIN[f] + CIERRE_MUELLE_MIN + 2 * MANIOBRA_PLAYA_MIN)
                / JORNADA_MIN,
                2,
            )
            for f, n in citas.items()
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
    patron = {"IN": (21, 22, 22, 22, 21), "OUT": (21, 21, 22, 22, 21)}
    camiones: list[Camion] = []

    def servicio(minutos: float) -> float:
        return duracion(rng_serv, minutos * esc.factor_servicio, esc.cv_servicio)

    def maniobra() -> float:
        return max(4.0, duracion(rng_man, esc.maniobra_media_min, esc.cv_maniobra))

    def anadir(flujo, familia, cita, llegada, elegible, bastidores, setup, manip, cierre) -> None:
        camiones.append(
            Camion(
                vid=len(camiones),
                flujo=flujo,
                familia=familia,
                cita_min=cita,
                llegada_min=llegada,
                elegible_min=elegible,
                bastidores=bastidores,
                es_sin_cita=familia == "AUX",
                t_setup=servicio(setup),
                t_manip=servicio(manip),
                t_cierre=servicio(cierre),
                t_man_in=maniobra(),
                t_man_out=maniobra(),
            )
        )

    for dia in range(dias_totales):
        base_dia = dia * float(JORNADA_MIN)
        olas = Counter()
        for viaje in citas_dia():
            cita = base_dia + viaje.cita
            if esc.prob_retraso_grave > 0.0 and rng_lleg.random() < esc.prob_retraso_grave:
                desv = float(rng_lleg.uniform(*esc.retraso_grave_min))
            else:
                desv = float(np.clip(rng_lleg.normal(0.0, esc.sigma_cita_min), -30.0, 45.0))
            llegada = max(0.0, cita + desv)
            anadir(
                viaje.flujo,
                viaje.familia,
                cita,
                llegada,
                max(llegada, cita - esc.ventana_anticipada_min),
                patron[viaje.flujo][olas[viaje.flujo, viaje.familia]],
                SETUP_MUELLE_MIN,
                manip_min[viaje.flujo],
                CIERRE_MUELLE_MIN,
            )
            olas[viaje.flujo, viaje.familia] += 1
        for _ in range(int(rng_lleg.poisson(esc.tasa_sin_cita_dia))):
            flujo = "IN" if rng_lleg.random() < 0.5 else "OUT"
            llegada = base_dia + float(rng_lleg.uniform(360.0, 1320.0))
            manip = 18.0 if flujo == "IN" else 15.0
            anadir(flujo, "AUX", llegada, llegada, llegada, 8, 6.0, manip, 6.0)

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
        dias_warmup: int,
        dias_medicion: int,
        carga_out_por_camion_min: float = 0.0,
        carga_aux_planta_dia_min: float = 0.0,
        plazas_espera: int = PLAZAS_ESPERA_BASE,
        averias: tuple[EscenarioDES, np.random.Generator] | None = None,
        averia_puntual: tuple[str, float, float] | None = None,
        incluir_pausas: bool = True,
    ) -> None:
        """``averia_puntual`` da el flujo de la puerta que falla, el instante y los minutos parada."""
        self.camiones = camiones
        self.n_in = n_in
        self.n_out = n_out
        self.total_muelles = n_in + n_out
        self.n_operarios = n_operarios
        self.carga_out = carga_out_por_camion_min
        self.plazas_espera = plazas_espera
        self.dias_medidos = range(dias_warmup, dias_warmup + dias_medicion)
        self.t_inicio_med = dias_warmup * float(JORNADA_MIN)
        self.t_fin_med = self.dias_medidos.stop * float(JORNADA_MIN)
        self.t_fin_averias = self.t_fin_med + 2 * JORNADA_MIN
        self.averias = averias

        self.estado_muelle = ["libre"] * self.total_muelles
        # Avería que espera a que salga el camión: minutos de parada y si es la puntual.
        self.averia_pendiente: list[tuple[float, bool] | None] = [None] * self.total_muelles
        self.averias_diferidas = 0
        self.detalle_averia_puntual: dict | None = None

        # Tiempos y máximos en la ventana de medida; los de cada muelle, por su estado.
        self.tiempo: Counter = Counter()
        self.maximo: Counter = Counter()
        self.bast_act = {"IN": 0, "OUT": 0}
        self.playa_ocupada = False
        self.op_muelle = self.op_aux = self.op_en_pausa = self.op_pausa_pendiente = 0

        self.cola_espera: list[Camion] = []
        self.cola_externa: dict[int, Camion] = {}
        self.cola_salidas: deque[Camion] = deque()
        self.cola_ops_muelle: deque[Camion] = deque()
        self.cola_almacen: deque[float] = deque()
        self.ultimo_t = 0.0
        self.fin_dia_max = 0.0
        self.cola_elegible_0000: list[int] = []
        self.pendientes_fin = len(camiones)

        self.eventos: list[tuple] = []
        self.seq = 0
        for cam in camiones:
            self.push(cam.llegada_min, 5, self._llegada, cam)
        for d in self.dias_medidos:
            self.push((d + 1) * float(JORNADA_MIN), 6, self._corte_0000)
        if carga_aux_planta_dia_min > 0.0:
            dur_lote = carga_aux_planta_dia_min / LOTES_AUXILIARES_PLANTA_DIA
            paso = float(JORNADA_MIN) / LOTES_AUXILIARES_PLANTA_DIA
            for d in range(self.dias_medidos.stop):
                for k in range(LOTES_AUXILIARES_PLANTA_DIA):
                    t_lote = d * float(JORNADA_MIN) + (k + 0.5) * paso
                    self.push(t_lote, 3, self._lote_auxiliar, dur_lote)
        if incluir_pausas:
            for turno in range(self.dias_medidos.stop * 3 + 2):
                t_pausa = turno * TURNO_MIN + INICIO_PAUSA_TURNO_MIN
                for op_i in range(n_operarios):
                    self.push(t_pausa + op_i * SEPARACION_PAUSAS_MIN, 3, self._inicio_pausa)
        if averias:
            for m_idx in range(self.total_muelles):
                self._programar_fallo(m_idx, 0.0)
        if averia_puntual:
            flujo, t_averia, parada_min = averia_puntual
            self.push(t_averia, 3, self._fallo_muelle, 0 if flujo == "IN" else n_in, parada_min)

    def push(self, t: float, prio: int, accion, *args) -> None:
        heapq.heappush(self.eventos, (t, prio, self.seq, accion, args))
        self.seq += 1

    def _acumular_hasta(self, t_nuevo: float) -> None:
        dt = min(t_nuevo, self.t_fin_med) - max(self.ultimo_t, self.t_inicio_med)
        self.ultimo_t = t_nuevo
        if dt <= 0:
            return
        fisica, externa = len(self.cola_espera), len(self.cola_externa)
        self.tiempo["cola_elegible"] += dt * (fisica + externa)
        self.tiempo["playa"] += dt * self.playa_ocupada
        self.tiempo["op_trabajo"] += dt * (self.op_muelle + self.op_aux)
        self.tiempo["op_pausa"] += dt * self.op_en_pausa
        for m_idx, estado in enumerate(self.estado_muelle):
            self.tiempo[estado, m_idx] += dt
            if estado == "averiado" or self.averia_pendiente[m_idx]:
                self.tiempo["cerrado", m_idx] += dt
        for clave, valor in (
            ("fisica", fisica),
            ("externa", externa),
            ("elegible", fisica + externa),
            ("en_pausa", self.op_en_pausa),
            *self.bast_act.items(),
        ):
            self.maximo[clave] = max(self.maximo[clave], valor)

    def _despachar_operarios(self, t: float) -> None:
        while self.op_muelle + self.op_aux + self.op_en_pausa < self.n_operarios:
            if self.cola_ops_muelle:
                cam = self.cola_ops_muelle.popleft()
                self.op_muelle += 1
                cam.inicio_manip_min = t
                self.push(t + cam.t_manip, 1, self._fin_manip, cam)
            elif self.op_pausa_pendiente and not self.op_en_pausa:
                self.op_pausa_pendiente -= 1
                self.op_en_pausa = 1
                self.push(t + PAUSA_MIN, 1, self._fin_pausa)
            elif self.cola_almacen:
                self.op_aux += 1
                self.push(t + self.cola_almacen.popleft(), 2, self._fin_almacen)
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
        self.push(t + cam.t_man_in, 1, self._fin_entrada_playa, cam)

    def _despachar_playa(self, t: float) -> None:
        if self.playa_ocupada:
            return
        if self.cola_salidas:
            cam = self.cola_salidas.popleft()
            self.playa_ocupada = True
            self.push(t + cam.t_man_out, 0, self._fin_salida_playa, cam)
            return
        candidatos = [c for c in self.cola_espera if self._muelle_libre_para(c.flujo) is not None]
        if candidatos:
            cam = min(candidatos, key=lambda c: (c.elegible_min, c.vid))
            self.cola_espera.remove(cam)
            self._ocupar_muelle(cam, self._muelle_libre_para(cam.flujo), t)

    def _admitir(self, t: float, cam: Camion) -> None:
        """Lleva el camión al muelle, a una plaza de espera o, si no hay, fuera de la planta."""
        desde_fuera = self.cola_externa.pop(cam.vid, None)
        m_directo = self._muelle_libre_para(cam.flujo)
        if (
            not self.playa_ocupada
            and not self.cola_salidas
            and m_directo is not None
            and not any(self._muelle_libre_para(c.flujo) is not None for c in self.cola_espera)
            and (desde_fuera or not any(c.flujo == cam.flujo for c in self.cola_externa.values()))
        ):
            self._ocupar_muelle(cam, m_directo, t)
        elif len(self.cola_espera) < self.plazas_espera:
            self.cola_espera.append(cam)
            self._despachar_playa(t)
        else:
            cam.reintentos_externos += 1
            self.cola_externa[cam.vid] = cam
            self.push(t + REINTENTO_EXTERNO_MIN, 4, self._admitir, cam)

    def _programar_fallo(self, m_idx: int, t: float) -> None:
        esc, rng = self.averias
        t_fallo = t + float(rng.exponential(esc.mttf_muelle_min))
        if t_fallo < self.t_fin_averias:
            self.push(t_fallo, 3, self._fallo_muelle, m_idx)

    def _parar_muelle(self, t: float, m_idx: int, parada_min: float, puntual: bool) -> None:
        self.estado_muelle[m_idx] = "averiado"
        if puntual:
            self.detalle_averia_puntual["duracion_cierre_entradas_min"] += (
                t + parada_min - self.detalle_averia_puntual["t_averia_min"]
            )
        self.push(t + parada_min, 2, self._fin_reparacion_muelle, m_idx, puntual)

    # Eventos

    def _llegada(self, t: float, cam: Camion) -> None:
        if cam.elegible_min > t + 1e-9:
            self.push(cam.elegible_min, 4, self._admitir, cam)
        else:
            self._admitir(t, cam)

    def _fin_entrada_playa(self, t: float, cam: Camion) -> None:
        self.playa_ocupada = False
        cam.atraque_min = t
        self.push(t + cam.t_setup, 2, self._fin_setup, cam)

    def _fin_setup(self, t: float, cam: Camion) -> None:
        cam.fin_setup_min = t
        self.cola_ops_muelle.append(cam)

    def _fin_manip(self, t: float, cam: Camion) -> None:
        self.op_muelle -= 1
        # S-01/S-02 se reparten entre las citas: un camión sin cita no trae carga propia.
        if cam.flujo == "OUT" and not cam.es_sin_cita and self.carga_out > 0.0:
            self.cola_almacen.append(self.carga_out)
        self.push(t + cam.t_cierre, 0, self._fin_cierre, cam)

    def _fin_cierre(self, t: float, cam: Camion) -> None:
        cam.listo_salida_min = t
        self.cola_salidas.append(cam)

    def _fin_salida_playa(self, t: float, cam: Camion) -> None:
        self.playa_ocupada = False
        cam.salida_min = t
        self.bast_act[cam.flujo] -= cam.bastidores * 2
        self.pendientes_fin -= 1
        self.fin_dia_max = max(self.fin_dia_max, t - cam.cita_min // JORNADA_MIN * JORNADA_MIN)
        pendiente = self.averia_pendiente[cam.muelle_idx]
        self.averia_pendiente[cam.muelle_idx] = None
        if pendiente:
            self._parar_muelle(t, cam.muelle_idx, *pendiente)
        else:
            self.estado_muelle[cam.muelle_idx] = "libre"

    def _inicio_pausa(self, t: float) -> None:
        self.op_pausa_pendiente += 1

    def _fin_pausa(self, t: float) -> None:
        self.op_en_pausa = 0

    def _lote_auxiliar(self, t: float, minutos: float) -> None:
        self.cola_almacen.append(minutos)

    def _fin_almacen(self, t: float) -> None:
        self.op_aux -= 1

    def _fallo_muelle(self, t: float, m_idx: int, puntual_min: float | None = None) -> None:
        """Para la puerta o, si la ocupa un camión, la deja pendiente de su salida."""
        ocupado = self.estado_muelle[m_idx] == "ocupado"
        puntual = puntual_min is not None
        if puntual:
            parada_min = puntual_min
            self.detalle_averia_puntual = {
                "t_averia_min": t,
                "duracion_parada_efectiva_min": parada_min,
                "duracion_cierre_entradas_min": 0.0,
                "fue_diferida_por_camion_ocupado": ocupado,
            }
        else:
            esc, rng = self.averias
            parada_min = max(10.0, duracion(rng, esc.mttr_muelle_min, esc.cv_mttr))
        if self.estado_muelle[m_idx] == "libre":
            self._parar_muelle(t, m_idx, parada_min, puntual)
        elif ocupado and self.averia_pendiente[m_idx] is None:
            self.averia_pendiente[m_idx] = parada_min, puntual
            self.averias_diferidas += self.t_inicio_med <= t < self.t_fin_med
        elif not puntual:
            self._programar_fallo(m_idx, t)

    def _fin_reparacion_muelle(self, t: float, m_idx: int, puntual: bool) -> None:
        self.estado_muelle[m_idx] = "libre"
        if not puntual:
            self._programar_fallo(m_idx, t)

    def _corte_0000(self, t: float) -> None:
        self.cola_elegible_0000.append(len(self.cola_espera) + len(self.cola_externa))

    def _ejecutar_eventos(self, t: float, prio_max: int):
        """Procesa los eventos de ``t`` hasta la prioridad dada y se detiene tras cada uno."""
        while (
            self.eventos and abs(self.eventos[0][0] - t) <= 1e-12 and self.eventos[0][1] <= prio_max
        ):
            _, _, _, accion, args = heapq.heappop(self.eventos)
            accion(t, *args)
            yield

    def avanzar(self) -> None:
        """Procesa todos los eventos del siguiente instante."""
        t = self.eventos[0][0]
        self._acumular_hasta(t)
        if sum(1 for _ in self._ejecutar_eventos(t, 3)):
            self._despachar_operarios(t)
            self._despachar_playa(t)
        for _ in self._ejecutar_eventos(t, 5):
            self._despachar_playa(t)
            self._despachar_operarios(t)
        deque(self._ejecutar_eventos(t, 6), maxlen=0)

    def ejecutar(self) -> dict:
        while self.eventos:
            self.avanzar()
        return self._resumir()

    def _resumir(self) -> dict:
        medidos = [c for c in self.camiones if self.t_inicio_med <= c.cita_min < self.t_fin_med]
        espera = np.array([c.entrada_playa_min - c.elegible_min for c in medidos])
        desviados = sum(c.reintentos_externos > 0 for c in medidos)
        sin_salir = [
            sum(
                not c.es_sin_cita and c.cita_min < medianoche and c.salida_min > medianoche + 1e-9
                for c in self.camiones
            )
            for medianoche in ((d + 1) * float(JORNADA_MIN) for d in self.dias_medidos)
        ]
        dias = len(self.dias_medidos)
        minutos = dias * float(JORNADA_MIN)

        def uso(clave: str, muelles: range) -> float:
            total = sum(self.tiempo[clave, m] for m in muelles)
            return 100.0 * total / (len(muelles) * minutos)

        todos = range(self.total_muelles)
        trabajo = self.tiempo["op_trabajo"]
        return {
            "espera_elegible_media_min": float(np.mean(espera)),
            "espera_elegible_p95_min": float(np.percentile(espera, 95)),
            "espera_elegible_max_min": float(np.max(espera)),
            "espera_salida_apron_media_min": float(
                np.mean([c.salida_min - c.t_man_out - c.listo_salida_min for c in medidos])
            ),
            "espera_operario_media_min": float(
                np.mean([c.inicio_manip_min - c.fin_setup_min for c in medidos])
            ),
            "estancia_total_media_min": float(
                np.mean([c.salida_min - c.llegada_min for c in medidos])
            ),
            "cola_elegible_media_veh": self.tiempo["cola_elegible"] / minutos,
            "cola_fisica_max_veh": self.maximo["fisica"],
            "demanda_pendiente_externa_max_veh": self.maximo["externa"],
            "cola_elegible_max_veh": self.maximo["elegible"],
            "camiones_desviados_externo": desviados,
            "pct_camiones_desviados_externo": 100.0 * desviados / len(medidos),
            "reintentos_externos_totales": sum(c.reintentos_externos for c in medidos),
            "pct_dias_cola_elegible_0000": 100.0 * sum(map(bool, self.cola_elegible_0000)) / dias,
            "cola_elegible_0000_max_veh": max(self.cola_elegible_0000),
            "pct_dias_visitas_cita_sin_salir_0000": 100.0 * sum(map(bool, sin_salir)) / dias,
            "visitas_cita_sin_salir_0000_max_veh": max(sin_salir),
            "utilizacion_muelles_in_pct": uso("ocupado", todos[: self.n_in]),
            "utilizacion_muelles_out_pct": uso("ocupado", todos[self.n_in :]),
            "indisponibilidad_media_muelles_pct": uso("averiado", todos),
            "cierre_entradas_medio_muelles_pct": uso("cerrado", todos),
            "averias_diferidas_en_ocupado": self.averias_diferidas,
            "utilizacion_playa_pct": 100.0 * self.tiempo["playa"] / minutos,
            "utilizacion_operarios_total_pct": 100.0 * trabajo / (self.n_operarios * minutos),
            "utilizacion_operarios_con_pausas_pct": 100.0
            * (trabajo + self.tiempo["op_pausa"])
            / (self.n_operarios * minutos),
            "max_operarios_en_pausa_simultaneos": self.maximo["en_pausa"],
            "pico_bastidores_op_in": self.maximo["IN"],
            "pico_bastidores_op_out": self.maximo["OUT"],
        } | {clave: getattr(self, clave) for clave in SIN_RESUMEN}


# Datos de una réplica que no se promedian entre réplicas.
SIN_RESUMEN = ("pendientes_fin", "fin_dia_max", "detalle_averia_puntual")


def simular_muelles(camiones: list[Camion], **opciones) -> dict:
    """Ejecuta el DES continuo de playa, espera física/externa, muelles y operarios."""
    return _SimuladorMuelles(camiones, **opciones).ejecutar()


def cargas_auxiliares(carga: dict) -> dict[str, float]:
    """Opciones del DES con la carga de S-01/S-02 por camión y la de planta por jornada."""
    return {
        "carga_out_por_camion_min": carga["s01_s02_min_por_lote_camion_out"],
        "carga_aux_planta_dia_min": carga["carga_auxiliar_planta_min_por_jornada"],
    }


def _correr_replica_crn(tarea: tuple) -> dict[tuple[str, int, str], dict]:
    """Ejecuta una réplica con los mismos camiones y averías en cada configuración y espera."""
    esc, semilla, configs, carga, dias_medicion = tarea
    *s_camiones, s_averias = semilla.spawn(4)
    camiones = generar_camiones_campana(
        esc, DIAS_WARMUP + dias_medicion, *(np.random.default_rng(s) for s in s_camiones)
    )
    salida = {}
    for plazas in (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS):
        for cfg in configs:
            n_in, n_out = CONFIGURACIONES_MUELLES[cfg]
            salida[esc.id, plazas, cfg] = simular_muelles(
                [replace(c) for c in camiones],
                n_in=n_in,
                n_out=n_out,
                n_operarios=esc.n_operarios,
                plazas_espera=plazas,
                dias_warmup=DIAS_WARMUP,
                dias_medicion=dias_medicion,
                averias=(esc, np.random.default_rng(s_averias)),
                **cargas_auxiliares(carga),
            )
    return salida


def resumir_replicas(filas: list[dict]) -> dict:
    """Agrega media, desviación, extremos, IC95 Student-t no degenerado y regla 3/n."""
    n_rep = len(filas)
    out: dict = {"replicas": n_rep}
    for k in filas[0].keys() - SIN_RESUMEN:
        vals = [float(f[k]) for f in filas]
        est = estimar(vals)
        sin_ic = est.desviacion == 0.0 or est.ic95_inf is None
        out[k] = {
            "media": round(est.media, 4),
            "desviacion": round(est.desviacion, 4),
            "ic95_inf": None if sin_ic else round(est.ic95_inf, 4),
            "ic95_sup": None if sin_ic else round(est.ic95_sup, 4),
            "min": round(min(vals), 4),
            "max": round(max(vals), 4),
            "cota_sup_95_regla_del_tres_replicas": (
                None if any(vals) else round(min(1.0, 3.0 / n_rep), 4)
            ),
        }
    return out


def _colas(r: dict, decimales: int) -> dict:
    """Colas y espera máximas de un caso determinista."""
    return {
        "cola_elegible_max_veh": r["cola_elegible_max_veh"],
        "cola_fisica_max_veh": r["cola_fisica_max_veh"],
        "demanda_externa_max_veh": r["demanda_pendiente_externa_max_veh"],
        "espera_elegible_max_min": round(r["espera_elegible_max_min"], decimales),
    }


def verificar_casos_deterministas(entradas: dict) -> dict:
    """Verifica el motor DES frente a casos deterministas, retención externa y paradas IN/OUT."""
    d0 = EscenarioDES(
        "D0_base",
        sigma_cita_min=0.0,
        cv_servicio=0.0,
        cv_maniobra=0.0,
        ventana_anticipada_min=1e9,
    )
    rng_cero = np.random.default_rng(1)
    un_dia = {
        "n_operarios": 2,
        "dias_warmup": 0,
        "dias_medicion": 1,
        "incluir_pausas": False,
    }
    # La referencia determinista usa la cita de 55/45 min de comprobar_jornada_muelles.
    cam_d0 = generar_camiones_campana(d0, 1, rng_cero, rng_cero, rng_cero, MANIP_CITA_SUPUESTA_MIN)
    res_d0 = simular_muelles(cam_d0, n_in=1, n_out=1, **un_dia)

    citas_solape = []
    for i, v in enumerate(citas_dia()):
        cita = float(v.cita + (45 if v.cita == 360 else 0))
        manip = (70.0 if v.flujo == "IN" else 60.0) - 16.0
        citas_solape.append(
            Camion(i, v.flujo, v.familia, cita, cita, cita, 22, False, 8.0, manip, 8.0, 12.0, 12.0)
        )
    d1_out = {}
    for clave, n_mu, plazas in (
        ("1IN_1OUT_4_plazas", 1, PLAZAS_ESPERA_SENS),
        ("1IN_1OUT_2_plazas_retencion", 1, PLAZAS_ESPERA_BASE),
        ("2IN_2OUT_2_plazas", 2, PLAZAS_ESPERA_BASE),
    ):
        r = simular_muelles(
            [replace(c) for c in citas_solape],
            n_in=n_mu,
            n_out=n_mu,
            plazas_espera=plazas,
            **un_dia,
        )
        d1_out[clave] = _colas(r, 3) | {
            "camiones_desviados_externo": r["camiones_desviados_externo"],
            "reintentos_externos_totales": r["reintentos_externos_totales"],
            "ultima_salida_min": round(r["fin_dia_max"], 3),
        }

    cam_d2 = generar_camiones_campana(d0, 8, rng_cero, rng_cero, rng_cero)
    d2_out = {}
    for flujo, t_off in (("IN", 380.0), ("OUT", 425.0)):
        n_in, n_out = CONFIGURACIONES_MUELLES["2IN_2OUT"]
        r = simular_muelles(
            [replace(c) for c in cam_d2],
            n_in=n_in,
            n_out=n_out,
            n_operarios=CONDUCTORES_TURNO,
            plazas_espera=PLAZAS_ESPERA_SENS,
            dias_warmup=1,
            dias_medicion=7,
            averia_puntual=(flujo, 2 * JORNADA_MIN + t_off, 480.0),
            **cargas_auxiliares(entradas["carga_residual_agv"]),
        )
        averia = r["detalle_averia_puntual"]
        d2_out[f"D2_parada_aislada_8h_muelle_{flujo}"] = {
            "2IN_2OUT": _colas(r, 2)
            | {
                "fue_diferida_por_camion_ocupado": averia["fue_diferida_por_camion_ocupado"],
                **{
                    clave: round(averia[clave], 2)
                    for clave in ("duracion_cierre_entradas_min", "duracion_parada_efectiva_min")
                },
            }
        }

    return {
        "D0_citas_base_1IN_1OUT": {
            "espera_elegible_max_min": round(res_d0["espera_elegible_max_min"], 3),
            "cola_elegible_max_veh": res_d0["cola_elegible_max_veh"],
            "ultima_salida_min": round(res_d0["fin_dia_max"], 3),
            "esperado_referencia_min": 22 * 60 + 46,
        },
        "D1_solape_y_servicio_prolongado": d1_out,
        **d2_out,
    }


def ejecutar_campana(
    entradas: dict, *, replicas: int = REPLICAS_BASE, dias_medicion: int = DIAS_MEDICION
) -> dict:
    """Ejecuta verificación determinista, matriz estocástica CRN (2 y 4 plazas) y sensibilidades."""
    sensibles = (
        replace(ESCENARIOS[-1], id="S4_estres_2_operarios_2IN_2OUT", n_operarios=2),
        replace(
            ESCENARIOS[0], id="S1_sin_retencion_anticipada_2IN_2OUT", ventana_anticipada_min=1e9
        ),
    )
    ensayos = [(esc, tuple(CONFIGURACIONES_MUELLES)) for esc in ESCENARIOS]
    ensayos += [(esc, ("2IN_2OUT",)) for esc in sensibles]
    hijos = np.random.SeedSequence(SEMILLA).spawn(len(ensayos))
    tareas = [
        (esc, semilla, configs, entradas["carga_residual_agv"], dias_medicion)
        for (esc, configs), hijo in zip(ensayos, hijos, strict=True)
        for semilla in hijo.spawn(replicas)
    ]
    filas = defaultdict(list)
    for salida in paralelo.mapear(_correr_replica_crn, tareas):
        for clave, fila in salida.items():
            filas[clave].append(fila)
    resumen = {clave: resumir_replicas(replicas_caso) for clave, replicas_caso in filas.items()}

    def matriz(plazas: int) -> dict:
        salida = {}
        for esc in ESCENARIOS:
            parametros = asdict(esc)
            for ajeno in ("id", "cv_mttr", "ventana_anticipada_min"):
                del parametros[ajeno]
            salida[esc.id] = {
                "plazas_espera_fisicas": plazas,
                "parametros": parametros
                | {
                    "n_operarios_turno": parametros.pop("n_operarios"),
                    "plazas_espera_fisicas": plazas,
                    "reintento_externo_min": REINTENTO_EXTERNO_MIN,
                },
                "configuraciones": {
                    cfg: resumen[esc.id, plazas, cfg] for cfg in CONFIGURACIONES_MUELLES
                },
            }
        return salida

    plazas_ensayadas = (PLAZAS_ESPERA_BASE, PLAZAS_ESPERA_SENS)
    sensibilidades: dict = {
        f"{esc.id}_{plazas}_plazas": {
            "plazas_espera_fisicas": plazas,
            "resumen": resumen[esc.id, plazas, "2IN_2OUT"],
        }
        for esc in sensibles
        for plazas in plazas_ensayadas
    }
    sensibilidades["comparativa_espera_2_vs_4_plazas_2IN_2OUT"] = {
        esc.id: {
            f"{plazas}_plazas": {
                metrica: resumen[esc.id, plazas, "2IN_2OUT"][metrica][estadistico]
                for metrica, estadistico in (
                    ("espera_elegible_media_min", "media"),
                    ("pct_camiones_desviados_externo", "media"),
                    ("demanda_pendiente_externa_max_veh", "max"),
                )
            }
            for plazas in plazas_ensayadas
        }
        for esc in ESCENARIOS
    }

    s4_22_4pl = resumen[ESCENARIOS[-1].id, PLAZAS_ESPERA_SENS, "2IN_2OUT"]
    pico_bast_in = math.ceil(s4_22_4pl["pico_bastidores_op_in"]["max"])
    pico_bast_out = math.ceil(s4_22_4pl["pico_bastidores_op_out"]["max"])

    return {
        "semilla": SEMILLA,
        "horizonte_simulacion": {
            "replicas": replicas,
            "dias_warmup": DIAS_WARMUP,
            "dias_medicion": dias_medicion,
            "camiones_programados_dia": entradas["citas_dia_in"] + entradas["citas_dia_out"],
        },
        "entradas_repositorio": entradas,
        "verificacion_determinista_y_extremos": verificar_casos_deterministas(entradas),
        "escenarios_estocasticos": matriz(PLAZAS_ESPERA_BASE),
        "escenarios_estocasticos_4_plazas": matriz(PLAZAS_ESPERA_SENS),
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
            "acopios_op_out": "data/distribucion-planta/resultados/replanteo-op-in.json#/op_out",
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
    for clave in ("escenarios_estocasticos", "escenarios_estocasticos_4_plazas"):
        for esc_id, esc in res[clave].items():
            print(f"\n--- {esc_id}, {esc['plazas_espera_fisicas']} plazas ---")
            for cfg_id, cfg in esc["configuraciones"].items():
                espera = cfg["espera_elegible_media_min"]
                print(
                    f"  {cfg_id:8s} | esp={espera['media']:6.2f}m "
                    f"[{espera['ic95_inf']},{espera['ic95_sup']}] "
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
    parser.add_argument("--solo-imprimir", action="store_true")
    args = parser.parse_args()

    entradas = leer_entradas_repositorio()
    dias = entradas["dias_base_235"] if args.dias is None else args.dias
    res = ejecutar_campana(entradas, replicas=args.replicas, dias_medicion=dias)
    _imprimir_resumen(res)
    if not args.solo_imprimir:
        datos.save(DESTINO, res)
        print(f"\nGuardado en SQLite: {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
