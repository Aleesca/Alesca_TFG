"""Dimensiona y verifica por flujo y DES la intralogística automatizada (AGV/AMR) en U-45-COM.

Publica `data/fabricacion/resultados/intralogistica-automatizada-u45.json` en SQLite.
"""

from __future__ import annotations

import functools
import heapq
import math
import random
from collections import deque
from copy import deepcopy
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import almacen_datos as datos
from _encaje_iu_grafo import (
    _add_direct_warehouse_gates,
    _aisle_centerline,
    _attach_block_ports,
    _build_aisle_crossings,
    _build_graph_and_check_leaves,
    _dijkstra_from_ports,
    _r2,
    build_aisle_graph_and_distances,
)
from comprobar_jornada_muelles_u45 import citas_dia, comprobar
from contrastar_manutencion_comercial_iu import (
    DEPOSITO_AGV_S,
    DISPONIBILIDAD_TEC_BASE,
    ENFRIAMIENTO_BASE_S,
    MANIOBRA_S,
    PUESTOS,
    RECOGIDA_AGV_S,
    TOPE_OCUPACION_BASE,
    WIP_COM,
    _capacidad_wip,
    _configuracion_comercial,
    _parametros_layout,
    marcha_agv_s,
)
from motor_manutencion import MotorManutencion, Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica
from simular_reparto_local_culata import PLAZAS_EXTREMO

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"

ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
ENCAJE_ESPACIAL = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
REPARTO_LOCAL = "data/distribucion-planta/resultados/reparto-local-culata.json"
DIMENSIONADO = "data/fabricacion/resultados/balance-tapa.json"
RENDIMIENTO = "data/fabricacion/fuentes/rendimiento-produccion.json"
METODO_SUP03 = "data/fabricacion/resultados/metodo-humano-sup03.json"
ALMACENAMIENTO_PRELIM = "data/emplazamiento/almacenamiento-preliminar.json"
RESERVA_CIERRE = "data/emplazamiento/resultados/reserva-cierre.json"
TRAFICO = "data/distribucion-planta/resultados/trafico-dinamico-u45.json"

VELOCIDAD_NAVE_M_S = 1.5
VELOCIDAD_PASILLO_5N_M_S = 1.2
TIEMPO_CICLO_VERTICAL_5N_S = 40.0

OPORTUNIDAD_CARGA_BASE = 0.10

HORAS_MUELLES_IN_TRUCK_MIN = 55.0
HORAS_MUELLES_OUT_TRUCK_MIN = 45.0
LIMITE_BRUTO_HORNO_OP80_KG = 1500.0
P_AND_D_HUECOS_NIVEL1_POR_ALMACEN = 4
RETARDO_ACTIVACION_5N_110M_S = 120.0
BOLSA_APOYO_SENS_H = 1500.0

# Pares de línea del antecedente tripulado, del contraste con 15 s por toma y depósito.
ANTECEDENTE_PARES_LINEA = 13

PREVENTIVO_MANUT_LV_H_UD = 15.0
PREVENTIVO_MANUT_FUERA_H_UD = 20.0

FLUJOS_AL_TALLER = frozenset(
    {
        "L-01",
        "L-02",
        "L-04",
        "L-05",
        "C-01",
        "C-02",
        "C-03",
        "C-04",
        "C-05",
        "T-01",
        "T-02",
        "T-03",
        "T-04",
        "T-05",
    }
)
FLUJOS_FE_TALLER = frozenset(
    {
        "L-03A",
        "L-03B",
        "L-06",
        "G-02",
        "G-03",
        "G-04",
        "G-05",
        "G-06A",
        "G-09",
        "G-10",
        "G-11",
        "G-12",
        "G-13",
        "G-14",
        "G-15",
    }
)
FLUJOS_TERMICO = frozenset({"G-06B", "G-07", "G-08"})
FLUJOS_TALLER = FLUJOS_AL_TALLER | FLUJOS_FE_TALLER


@dataclass(frozen=True)
class SubflotaSpec:
    """Especificación de una subflota AGV/AMR no intercambiable."""

    id: str
    activos: int
    standby: int
    carga_ciclo_eq: float
    viajes_anuales: int
    ciclo_medio_s: float
    cv_ciclo: float


def _factor_capacidad(
    carga_pct: float,
    disp: float,
    *,
    apilar_margenes: bool = False,
    tope: float = TOPE_OCUPACION_BASE,
) -> float:
    """Factor neto de capacidad: base A*min(tope, 1-p) o apilado A*tope*(1-p)."""
    return disp * (tope * (1.0 - carga_pct) if apilar_margenes else min(tope, 1.0 - carga_pct))


def _activos_por_formula(
    eq: float,
    carga_pct: float,
    disp: float,
    *,
    apilar_margenes: bool = False,
    tope: float = TOPE_OCUPACION_BASE,
    minimo: int = 1,
) -> int:
    """Calcula activos mínimos por fórmula sin suelos ocultos."""
    factor = _factor_capacidad(carga_pct, disp, apilar_margenes=apilar_margenes, tope=tope)
    return max(minimo, math.ceil(eq / factor))


@functools.cache
def _carga_vacios_preforma() -> dict[str, float]:
    """Carga que añade a cada subflota de taller devolver a OP-IN los vacíos de preforma.

    No está en la matriz O-D: la mide el tráfico dinámico sobre sus rutas, y no depende de la flota.
    """
    return datos.load(TRAFICO, pointer="/retorno_vacios_preforma/carga_vacios_eq")


def _activos_subflota(sid: str, eq: float, carga_pct: float, disp: float, **opciones) -> int:
    """Activos por fórmula de una subflota con la devolución de vacíos de preforma."""
    return _activos_por_formula(eq + _carga_vacios_preforma().get(sid, 0.0), carga_pct, disp, **opciones)


def _mapear_nodo_u45(nodo: str, es_origen: bool, flujo_id: str) -> str:
    """Resuelve nodos agrupados de matriz O-D sobre el grafo de U-45-COM."""
    if nodo == "CUL-01":
        return "CUL-01-CIERRES" if (es_origen and flujo_id != "W-01") else "CUL-01-BRUTO"
    return nodo


def ciclo_taller_s(d_ida: float, d_ret: float, velocidad: float = VELOCIDAD_NAVE_M_S) -> float:
    """Ciclo de un AGV de taller: marcha de ida y de vuelta, toma y depósito."""
    return marcha_agv_s(d_ida, velocidad) + marcha_agv_s(d_ret, velocidad) + RECOGIDA_AGV_S + DEPOSITO_AGV_S


def _medir_flujos_u45(
    encaje_com: dict,
    matriz_od: list[dict],
    apertura_h: float,
    *,
    maniobra_s: float = MANIOBRA_S,
) -> list[dict]:
    """Mide distancias y carga analítica de ciclo (Rjeb) de los flujos O-D sobre U-45-COM.

    Los flujos de taller llevan la toma y el depósito de sus AGV; el resto, ``maniobra_s`` en cada extremo.
    """
    dist_fn = build_aisle_graph_and_distances(encaje_com["layouts"]["U-45"]["layout"])[
        "distancia_fn"
    ]
    filas = []
    for fila in matriz_od:
        fid = fila["id"]
        o_u45 = _mapear_nodo_u45(fila["origen"], True, fid)
        d_u45 = _mapear_nodo_u45(fila["destino"], False, fid)
        d_ida = round(float(dist_fn(o_u45, d_u45)), 2)
        d_ret = round(float(dist_fn(d_u45, o_u45)), 2)
        if fid in FLUJOS_TALLER:
            t_ciclo = ciclo_taller_s(d_ida, d_ret)
        else:
            t_ciclo = (d_ida + d_ret) / VELOCIDAD_NAVE_M_S + 2.0 * maniobra_s
        t_ciclo = round(t_ciclo, 3)
        viajes = fila["viajes_anuales"]
        if isinstance(viajes, int) and viajes > 0:
            horas = round(viajes * t_ciclo / 3600.0, 2)
            eq = round(horas / apertura_h, 4)
        else:
            horas = None
            eq = None
        filas.append(
            {
                "id": fid,
                "grupo_origen": fila["grupo"],
                "origen": fila["origen"],
                "destino": fila["destino"],
                "unidad_transferencia": fila["unidad_transferencia"],
                "viajes_anuales": viajes,
                "distancia_ida_u45_m": d_ida,
                "distancia_retorno_u45_m": d_ret,
                "tiempo_ciclo_s": t_ciclo,
                "horas_anuales": horas,
                "carga_equivalente_pares": eq,
            }
        )
    return filas


def _construir_grafo_detalle(layout: dict) -> tuple[dict, dict, list, dict, list, list]:
    """Construye grafo multipuerto con mapa de pasillos por punto para trazar recorridos."""
    items = layout["elementos"]
    veh_aisles = [
        a for a in items if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19
    ]
    lines = [(a["id"], _aisle_centerline(a), a) for a in veh_aisles]
    points_per_aisle: dict[str, set[tuple[float, float]]] = {a["id"]: set() for a in veh_aisles}
    cross_edges = _build_aisle_crossings(lines, points_per_aisle)
    blocks = [r for r in items if r["categoria"] != "aisle"]
    block_ports_by_id = _attach_block_ports(blocks, lines, points_per_aisle, layout["id"])
    gate_edges, _ = _add_direct_warehouse_gates(blocks, block_ports_by_id)
    bay_ports: dict[str, list[tuple[list[tuple[float, float]], int]]] = {}
    for b, b_ports in block_ports_by_id.values():
        bay_ports.setdefault(b["canonical_id"], []).append(
            (list(dict.fromkeys(b_ports)), b["unidades_subbloque"] or 1)
        )
    graph, _ = _build_graph_and_check_leaves(
        lines, points_per_aisle, cross_edges + gate_edges, layout["id"]
    )
    return graph, bay_ports, lines, points_per_aisle, cross_edges, gate_edges


def _trazar_ruta_corta(
    graph: dict,
    bay_ports: dict,
    points_per_aisle: dict[str, set[tuple[float, float]]],
    src_id: str,
    dst_id: str,
) -> dict:
    """Traza distancia mínima, banda y usada y pasillos recorridos entre dos nodos."""
    s_ports = [p for plist, _ in bay_ports[src_id] for p in plist]
    d_ports = [p for plist, _ in bay_ports[dst_id] for p in plist]
    dist = dict.fromkeys(s_ports, 0.0)
    prev: dict[tuple[float, float], tuple[float, float] | None] = dict.fromkeys(s_ports, None)
    pq = [(0.0, sp) for sp in s_ports]
    heapq.heapify(pq)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u] + 1e-9:
            continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd + 1e-9 < dist.get(v, 1e12):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
    best_dp = min(d_ports, key=lambda p: dist.get(p, 1e12))
    path = []
    cur: tuple[float, float] | None = best_dp
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    pasillos = [
        aid
        for u, v in pairwise(path)
        for aid, pts in sorted(points_per_aisle.items())
        if u in pts and v in pts
    ]
    ys = [p[1] for p in path]
    return {
        "distancia_min_m": _r2(dist[best_dp]),
        "y_min_m": min(ys),
        "y_max_m": max(ys),
        "pasillos": list(dict.fromkeys(pasillos)),
        "nodos": [list(p) for p in path],
    }


def _simular_cul01_6_enlaces_des(
    encaje_com: dict,
    reval_cul01: dict,
    apertura_h: float,
    *,
    horizonte_h: float = 720.0,
    semillas: tuple[int, ...] = (20261209, 20261210, 20261211),
) -> dict:
    """Simula los 6 enlaces acoplados de CUL-01 (4 bahía + 2 inter-esperas, soportes 2 pz, 16 cunas, recarga)."""
    caso = det.construir_referencia()
    takt_s = float(caso["intervalo_s"])
    util_loc = reval_cul01["utilizacion_reparto_local_pct"]
    util_int = reval_cul01["utilizacion_inter_esperas_pct"]
    ciclos_6 = {
        "B1_BRUTO_OUT": round((util_loc["CUL-BRUTO_a_ESP-CUL-B-OUT"] / 100.0) * 4.0 * takt_s, 2),
        "L1_BRUTO_A": round((util_int["L1_BRUTO_A"] / 100.0) * 4.0 * takt_s, 2),
        "B2_A_IN": round((util_loc["ESP-CUL-A-IN_a_CUL-A"] / 100.0) * 4.0 * takt_s, 2),
        "B3_A_OUT": round((util_loc["CUL-A_a_ESP-CUL-A-OUT"] / 100.0) * 4.0 * takt_s, 2),
        "L2_A_CIERRES": round((util_int["L2_A_CIERRES"] / 100.0) * 4.0 * takt_s, 2),
        "B4_CIERRES_IN": round((util_loc["ESP-CUL-C-IN_a_CUL-CIERRES"] / 100.0) * 4.0 * takt_s, 2),
    }
    orden_enlaces = tuple(ciclos_6)
    horizonte_s = horizonte_h * 3600.0
    dt_lote = 4.0 * takt_s
    dur_carga_s = 600.0
    ratio_recarga = OPORTUNIDAD_CARGA_BASE / (1.0 - OPORTUNIDAD_CARGA_BASE)
    umbral_carga_s = dur_carga_s / ratio_recarga
    mttr_micro_s = 1500.0
    ciclo_medio = sum(ciclos_6.values()) / len(ciclos_6)
    p_micro = (1.0 - DISPONIBILIDAD_TEC_BASE) * ciclo_medio / (DISPONIBILIDAD_TEC_BASE * mttr_micro_s)

    sop_por_bahia = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
    sop_lote = 2  # Cada cuna de 4 pz ocupa 2 soportes de 2 piezas.
    esp_cap_cunas = PLAZAS_EXTREMO
    proc_c_4 = dt_lote

    def _tabla_crn(seed: int) -> tuple[list[float], dict[tuple[int, str], tuple[float, float]]]:
        """Genera llegadas y perturbaciones CRN idénticas para todos los modos."""
        rng_arr = random.Random(seed)
        rng_ops = random.Random(seed + 10_000)
        n_lotes = int(horizonte_s // dt_lote)
        llegadas_l: list[float] = []
        perturb: dict[tuple[int, str], tuple[float, float]] = {}
        for idx_l in range(n_lotes):
            t_l = max(0.0, idx_l * dt_lote + rng_arr.gauss(0.0, 0.05 * dt_lote))
            if t_l >= horizonte_s:
                continue
            llegadas_l.append(t_l)
            for ek in orden_enlaces:
                dur = max(10.0, rng_ops.gauss(ciclos_6[ek], 0.12 * ciclos_6[ek]))
                t_mic = rng_ops.expovariate(1.0 / mttr_micro_s) if rng_ops.random() < p_micro else 0.0
                perturb[idx_l, ek] = (dur, t_mic)
        return llegadas_l, perturb

    tablas_crn = {seed: _tabla_crn(seed) for seed in semillas}

    def _correr_modo(modo: str, baja_h: float, con_standby: bool) -> dict:
        def _replica(seed):
            llegadas_l, perturb = tablas_crn[seed]
            n_veh = 7 if (modo == "pool" and con_standby) else 6
            veh_ocup = [False] * n_veh
            trabajo_rec = [0.0] * n_veh
            baja_ini_s = 240.0 * 3600.0
            baja_fin_s = baja_ini_s + baja_h * 3600.0
            veh_en_baja = False
            reserva_activa = False
            cunas_orig = {"L1": 4, "L2": 4}
            cunas_base = {"L1": 4, "L2": 4}
            sop_ocup = {"CUL-01-BRUTO": 0, "CUL-01-A": 0, "CUL-01-CIERRES": 0}
            sop_max = {"CUL-01-BRUTO": 0, "CUL-01-A": 0, "CUL-01-CIERRES": 0}
            esp_ocup = {
                "ESP-CUL-B-OUT": 0,
                "ESP-CUL-A-IN": 0,
                "ESP-CUL-A-OUT": 0,
                "ESP-CUL-C-IN": 0,
            }
            esp_max = dict(esp_ocup)
            bloq_bruto_sop = deque()
            bloq_bruto_ev = 0
            bloq_bruto_ini_s = None
            bloq_bruto_reloj_s = 0.0
            desp_ret_sop_esp: dict[str, int] = dict.fromkeys(orden_enlaces, 0)
            esperando_rec = {k: False for k in orden_enlaces}
            colas = {k: deque() for k in orden_enlaces}
            ev: list[tuple[float, int, object]] = []
            for idx_l, t_l in enumerate(llegadas_l):
                heapq.heappush(ev, (t_l, 1, ("B1_BRUTO_OUT", t_l, idx_l)))
            if baja_h > 0.0:
                heapq.heappush(ev, (baja_ini_s, 3, None))
                heapq.heappush(ev, (baja_fin_s, 2, None))
            esperas_tot: list[float] = []
            esperas_por_enlace = {k: [] for k in orden_enlaces}
            backlog_max = 0
            misiones = 0
            retornos_base = 0
            trabajo_tot = 0.0
            carga_tot = 0.0

            def _libre_para(enlace_idx: int) -> int | None:
                if modo == "dedicado":
                    return None if veh_ocup[enlace_idx] else enlace_idx
                cands = [
                    i
                    for i in range(n_veh)
                    if not veh_ocup[i] and (i < 6 or reserva_activa) and not (i == 0 and veh_en_baja)
                ]
                return min(cands, key=trabajo_rec.__getitem__) if cands else None

            def _espacio_destino(ek: str) -> tuple[bool, str | None]:
                if ek == "B1_BRUTO_OUT":
                    return esp_ocup["ESP-CUL-B-OUT"] < esp_cap_cunas, "ESP-CUL-B-OUT"
                if ek == "L1_BRUTO_A":
                    return esp_ocup["ESP-CUL-A-IN"] < esp_cap_cunas, "ESP-CUL-A-IN"
                if ek == "B2_A_IN":
                    return sop_ocup["CUL-01-A"] + sop_lote <= sop_por_bahia["CUL-01-A"], "CUL-01-A"
                if ek == "B3_A_OUT":
                    return esp_ocup["ESP-CUL-A-OUT"] < esp_cap_cunas, "ESP-CUL-A-OUT"
                if ek == "L2_A_CIERRES":
                    return esp_ocup["ESP-CUL-C-IN"] < esp_cap_cunas, "ESP-CUL-C-IN"
                return sop_ocup["CUL-01-CIERRES"] + sop_lote <= sop_por_bahia["CUL-01-CIERRES"], "CUL-01-CIERRES"

            def _despachar(t_now: float) -> None:
                nonlocal misiones, retornos_base, trabajo_tot, carga_tot, bloq_bruto_ini_s, bloq_bruto_reloj_s
                progreso = True
                while progreso:
                    progreso = False
                    while bloq_bruto_sop and sop_ocup["CUL-01-BRUTO"] + sop_lote <= sop_por_bahia["CUL-01-BRUTO"]:
                        idx_b, t_b = bloq_bruto_sop.popleft()
                        sop_ocup["CUL-01-BRUTO"] += sop_lote
                        sop_max["CUL-01-BRUTO"] = max(sop_max["CUL-01-BRUTO"], sop_ocup["CUL-01-BRUTO"])
                        colas["B1_BRUTO_OUT"].append((t_b, idx_b))
                    if not bloq_bruto_sop and bloq_bruto_ini_s is not None:
                        bloq_bruto_reloj_s += max(0.0, t_now - bloq_bruto_ini_s)
                        bloq_bruto_ini_s = None
                    for ei, ek in enumerate(orden_enlaces):
                        if not colas[ek]:
                            esperando_rec[ek] = False
                            continue
                        cabe_dest, _ = _espacio_destino(ek)
                        if not cabe_dest:
                            if not esperando_rec[ek]:
                                desp_ret_sop_esp[ek] += 1
                                esperando_rec[ek] = True
                            continue
                        if ek in ("B1_BRUTO_OUT", "B3_A_OUT"):
                            lk = "L1" if ek == "B1_BRUTO_OUT" else "L2"
                            if cunas_orig[lk] <= 0 and cunas_base[lk] <= 0:
                                continue
                        idx_v = _libre_para(ei)
                        if idx_v is None:
                            continue
                        esperando_rec[ek] = False
                        t_req, idx_l = colas[ek].popleft()
                        esp = max(0.0, t_now - t_req)
                        esperas_tot.append(esp)
                        esperas_por_enlace[ek].append(esp)
                        dur, t_mic = perturb[idx_l, ek]
                        if ek == "B1_BRUTO_OUT":
                            sop_ocup["CUL-01-BRUTO"] -= sop_lote
                            esp_ocup["ESP-CUL-B-OUT"] += 1
                            esp_max["ESP-CUL-B-OUT"] = max(esp_max["ESP-CUL-B-OUT"], esp_ocup["ESP-CUL-B-OUT"])
                        elif ek == "L1_BRUTO_A":
                            esp_ocup["ESP-CUL-A-IN"] += 1
                            esp_max["ESP-CUL-A-IN"] = max(esp_max["ESP-CUL-A-IN"], esp_ocup["ESP-CUL-A-IN"])
                        elif ek == "B2_A_IN":
                            sop_ocup["CUL-01-A"] += sop_lote
                            sop_max["CUL-01-A"] = max(sop_max["CUL-01-A"], sop_ocup["CUL-01-A"])
                        elif ek == "B3_A_OUT":
                            sop_ocup["CUL-01-A"] -= sop_lote
                            esp_ocup["ESP-CUL-A-OUT"] += 1
                            esp_max["ESP-CUL-A-OUT"] = max(esp_max["ESP-CUL-A-OUT"], esp_ocup["ESP-CUL-A-OUT"])
                        elif ek == "L2_A_CIERRES":
                            esp_ocup["ESP-CUL-C-IN"] += 1
                            esp_max["ESP-CUL-C-IN"] = max(esp_max["ESP-CUL-C-IN"], esp_ocup["ESP-CUL-C-IN"])
                        elif ek == "B4_CIERRES_IN":
                            sop_ocup["CUL-01-CIERRES"] += sop_lote
                            sop_max["CUL-01-CIERRES"] = max(sop_max["CUL-01-CIERRES"], sop_ocup["CUL-01-CIERRES"])
                        if ek in ("B1_BRUTO_OUT", "B3_A_OUT"):
                            lk = "L1" if ek == "B1_BRUTO_OUT" else "L2"
                            if cunas_orig[lk] > 0:
                                cunas_orig[lk] -= 1
                            else:
                                cunas_base[lk] -= 1
                                retornos_base += 1
                                dur += 20.0
                        trabajo_tot += dur
                        trabajo_rec[idx_v] += dur
                        t_ent = t_now + dur
                        t_fin = t_ent + t_mic
                        if trabajo_rec[idx_v] >= umbral_carga_s:
                            t_fin += dur_carga_s
                            carga_tot += dur_carga_s
                            trabajo_rec[idx_v] = 0.0
                        veh_ocup[idx_v] = True
                        misiones += 1
                        heapq.heappush(ev, (t_ent, 4, (ek, t_now, idx_l)))
                        heapq.heappush(ev, (t_fin, 0, idx_v))
                        progreso = True

            while ev:
                t_now, tipo, val = heapq.heappop(ev)
                if tipo == 1:
                    ek, t_req, idx_l = val
                    if ek == "B1_BRUTO_OUT":
                        if sop_ocup["CUL-01-BRUTO"] + sop_lote <= sop_por_bahia["CUL-01-BRUTO"]:
                            sop_ocup["CUL-01-BRUTO"] += sop_lote
                            sop_max["CUL-01-BRUTO"] = max(sop_max["CUL-01-BRUTO"], sop_ocup["CUL-01-BRUTO"])
                            colas[ek].append((t_req, idx_l))
                        else:
                            bloq_bruto_sop.append((idx_l, t_req))
                            bloq_bruto_ev += 1
                            if bloq_bruto_ini_s is None:
                                bloq_bruto_ini_s = t_now
                    else:
                        colas[ek].append((t_req, idx_l))
                elif tipo == 0:
                    veh_ocup[val] = False
                elif tipo == 4:
                    ek, _, idx_l = val
                    idx_e = orden_enlaces.index(ek)
                    if ek == "L1_BRUTO_A":
                        cunas_orig["L1"] += 1
                        esp_ocup["ESP-CUL-B-OUT"] -= 1
                    elif ek == "B2_A_IN":
                        esp_ocup["ESP-CUL-A-IN"] -= 1
                    elif ek == "L2_A_CIERRES":
                        cunas_orig["L2"] += 1
                        esp_ocup["ESP-CUL-A-OUT"] -= 1
                    elif ek == "B4_CIERRES_IN":
                        esp_ocup["ESP-CUL-C-IN"] -= 1
                        heapq.heappush(ev, (t_now + 0.5 * proc_c_4, 5, None))
                    if ek == "B2_A_IN":
                        heapq.heappush(ev, (t_now + 0.5 * dt_lote, 6, idx_l))
                    elif idx_e + 1 < len(orden_enlaces):
                        colas[orden_enlaces[idx_e + 1]].append((t_now, idx_l))
                elif tipo == 5:
                    sop_ocup["CUL-01-CIERRES"] -= sop_lote
                elif tipo == 6:
                    colas["B3_A_OUT"].append((t_now, val))
                elif tipo == 3:
                    veh_en_baja = True
                    if con_standby:
                        reserva_activa = True
                elif tipo == 2:
                    veh_en_baja = False
                    reserva_activa = False
                _despachar(t_now)
                backlog_max = max(backlog_max, sum(len(q) for q in colas.values()))

            if bloq_bruto_ini_s is not None:
                bloq_bruto_reloj_s += max(0.0, horizonte_s - bloq_bruto_ini_s)
                bloq_bruto_ini_s = None
            return (
                {
                    "misiones": misiones,
                    "espera_media_s": sum(esperas_tot) / len(esperas_tot) if esperas_tot else 0.0,
                    "espera_max_s": max(esperas_tot, default=0.0),
                    "backlog_max_misiones": backlog_max,
                    "retornos_cunas_desde_base": retornos_base,
                    "utilizacion_efectiva_pct": 100.0 * (trabajo_tot + carga_tot) / (n_veh * horizonte_s),
                    "espera_max_por_enlace_s": {
                        k: round(max(v, default=0.0), 2) for k, v in esperas_por_enlace.items()
                    },
                    "bloqueo_bruto_soporte_eventos": bloq_bruto_ev,
                    "bloqueo_bruto_soporte_s": bloq_bruto_reloj_s,
                    "bloqueo_bruto_lotes_pendientes_cierre": len(bloq_bruto_sop),
                    "despachos_retenidos_soporte_esp": dict(desp_ret_sop_esp),
                    "ocupacion_max_soportes_2pz": dict(sop_max),
                    "ocupacion_max_esp_cunas": dict(esp_max),
                }
            )

        reps = [_replica(seed) for seed in semillas]
        n_r = len(reps)
        return {
            "modo": modo,
            "vehiculos_activos": 6,
            "vehiculos_fisicos": 7 if (modo == "pool" and con_standby) else 6,
            "baja_24h": baja_h > 0.0,
            "crn_semillas_identicas": True,
            "misiones_medias": round(sum(r["misiones"] for r in reps) / n_r, 1),
            "espera_media_s": round(sum(r["espera_media_s"] for r in reps) / n_r, 2),
            "espera_max_s": round(max(r["espera_max_s"] for r in reps), 2),
            "backlog_max_misiones": max(r["backlog_max_misiones"] for r in reps),
            "retornos_desde_base_medio": round(sum(r["retornos_cunas_desde_base"] for r in reps) / n_r, 1),
            "utilizacion_efectiva_parque_pct": round(
                sum(r["utilizacion_efectiva_pct"] for r in reps) / n_r, 2
            ),
            "espera_max_por_enlace_s": {
                k: round(max(r["espera_max_por_enlace_s"][k] for r in reps), 2)
                for k in orden_enlaces
            },
            "bloqueo_maquina_bruto_soporte_eventos_max": max(
                r["bloqueo_bruto_soporte_eventos"] for r in reps
            ),
            "bloqueo_maquina_bruto_soporte_max_s": round(
                max(r["bloqueo_bruto_soporte_s"] for r in reps), 2
            ),
            "despachos_retenidos_soporte_esp_max": {
                k: max(r["despachos_retenidos_soporte_esp"][k] for r in reps)
                for k in orden_enlaces
            },
            "ocupacion_max_soportes_2pz": {
                k: max(r["ocupacion_max_soportes_2pz"][k] for r in reps)
                for k in sop_por_bahia
            },
            "ocupacion_max_esp_cunas": {
                k: max(r["ocupacion_max_esp_cunas"][k] for r in reps)
                for k in ("ESP-CUL-B-OUT", "ESP-CUL-A-IN", "ESP-CUL-A-OUT", "ESP-CUL-C-IN")
            },
        }

    return {
        "ciclos_6_enlaces_s": ciclos_6,
        "cunas_totales_cerradas": 16,
        "soportes_2pz_por_bahia": {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18},
        "conciliacion_flota_planta": {
            "ALM_5N_RETRACTIL": {"activos": 4, "standby": 1, "fisicos": 5},
            "TALLER_AL_HORIZ": {"activos": 6, "standby": 1, "fisicos": 7},
            "TALLER_FE_HORIZ": {"activos": 6, "standby": 1, "fisicos": 7},
            "TERMICO_OP80": {"activos": 1, "standby": 1, "fisicos": 2},
            "CUL01_CELDA_6_enlaces": {"activos": 6, "standby": 1, "fisicos": 7},
            "total_planta": {"activos": 23, "standby": 5, "fisicos": 28},
        },
        "escenarios": {
            "dedicado_6_enlaces_sin_baja": _correr_modo("dedicado", 0.0, False),
            "pool_6_activos_nominal": _correr_modo("pool", 0.0, False),
            "pool_baja_24h_sin_standby": _correr_modo("pool", 24.0, False),
            "pool_baja_24h_con_standby_n_mas_1": _correr_modo("pool", 24.0, True),
        },
    }


def _mapear_cruces_por_flujo(encaje_com: dict, flujos_medidos: list[dict]) -> dict[str, tuple[str, ...]]:
    """Asigna a cada flujo O-D los cruces CR-U-COM-01..08 y fondo de saco TRUNK-DIV-W que atraviesa."""
    u45 = encaje_com["layouts"]["U-45"]
    layout = u45["layout"]
    cruces = u45["cruces_catalogados"]["cruces"]
    graph, bay_ports, _, points_per_aisle, _, _ = _construir_grafo_detalle(layout)
    mapa: dict[str, tuple[str, ...]] = {}
    for fila in flujos_medidos:
        fid = fila["id"]
        o_u45 = _mapear_nodo_u45(fila["origen"], True, fid)
        d_u45 = _mapear_nodo_u45(fila["destino"], False, fid)
        if o_u45 not in bay_ports or d_u45 not in bay_ports:
            continue
        tr = _trazar_ruta_corta(
            graph,
            bay_ports,
            points_per_aisle,
            o_u45,
            d_u45,
        )
        tocados: list[str] = []
        nodos = tr["nodos"]
        for c in cruces:
            cx, cy = c["ubicacion_m"]
            for (x1, y1), (x2, y2) in pairwise(nodos):
                if (
                    min(x1, x2) - 3.0 <= cx <= max(x1, x2) + 3.0
                    and min(y1, y2) - 3.0 <= cy <= max(y1, y2) + 3.0
                ):
                    tocados.append(c["id"])
                    break
        if "TRUNK-DIV-W" in tr["pasillos"]:
            tocados.append("TRUNK-DIV-W")
        # Interacciones en cabeceras Este frente a PED-E (CR-U-COM-06..08)
        if any(x >= 165.0 for x, _ in nodos):
            for pasillo, cruce in (("TRUNK-SEP-FE", "CR-U-COM-06"),
                                   ("TRUNK-CIG-M", "CR-U-COM-07"),
                                   ("TRUNK-N", "CR-U-COM-08")):
                if pasillo in tr["pasillos"]:
                    tocados.append(cruce)
        mapa[fid] = tuple(dict.fromkeys(tocados))
    return mapa


def _piezas_por_unidad_transporte(unidad: str) -> int:
    """Devuelve el tamaño de lote por viaje según unidad de transferencia."""
    if "36" in str(unidad):
        return 36
    if "12" in str(unidad):
        return 12
    if "4" in str(unidad):
        return 4
    return 1


def _capacidad_buffer_destino_s(fila: dict, dt_lote_s: float) -> float | None:
    """Calcula la autonomía temporal en destino según WIP_COM, PUESTOS y puesto activo."""
    dst = fila["destino"]
    if dst in ("ALM-PT", "ALM-ENT", "SUP-05-06", "SUP-03"):
        return None
    pz_viaje = _piezas_por_unidad_transporte(fila.get("unidad_transferencia", ""))
    if dst in WIP_COM:
        n_plazas, pz_plaza = WIP_COM[dst]
        lotes = max(1.0, (n_plazas * pz_plaza) / pz_viaje)
        return lotes * dt_lote_s
    pz_dest = PUESTOS.get(f"{dst}:entrada")
    if pz_dest is not None:
        lotes = max(1.0, pz_dest / pz_viaje) + 1.0
        return lotes * dt_lote_s
    return 3.0 * dt_lote_s


def _simular_trafico_y_averias_des(
    encaje_com: dict,
    flujos_medidos: list[dict],
    specs: list[SubflotaSpec],
    apertura_h: float,
    *,
    horizonte_h: float = 240.0,
    semillas: tuple[int, ...] = (20261209, 20261210, 20261211),
) -> dict:
    """Simula los 18+5 AGV y residual, 8 cruces, TRUNK-DIV-W y acoplamiento a paro por falta de material."""
    cruces_mapa = _mapear_cruces_por_flujo(encaje_com, flujos_medidos)
    u45_cruces = [c["id"] for c in encaje_com["layouts"]["U-45"]["cruces_catalogados"]["cruces"]]
    recursos_trafico = (*u45_cruces, "TRUNK-DIV-W")
    cruces_peatonales = frozenset({"CR-U-COM-05", "CR-U-COM-06", "CR-U-COM-07", "CR-U-COM-08"})

    flujos_por_subflota = {
        "TALLER_AL_HORIZ": [f for f in flujos_medidos if f["id"] in FLUJOS_AL_TALLER],
        "TALLER_FE_HORIZ": [f for f in flujos_medidos if f["id"] in FLUJOS_FE_TALLER],
        "TERMICO_OP80": [f for f in flujos_medidos if f["id"] in FLUJOS_TERMICO],
    }
    w03b_row = next(f for f in flujos_medidos if f["id"] == "W-03B")
    viajes_cota_w03b = round(BOLSA_APOYO_SENS_H * 3600.0 / float(w03b_row["tiempo_ciclo_s"]))
    flujos_residual_base = [f for f in flujos_medidos if f["id"] in ("W-01", "W-02", "W-03A")]
    specs_con_res = [
        *specs,
        SubflotaSpec(
            "RESIDUAL_TRIPULADO",
            2,
            0,
            1.0,
            sum(f["viajes_anuales"] for f in flujos_residual_base),
            200.0,
            0.20,
        ),
    ]
    specs_by_id_all = {s.id: s for s in specs_con_res}

    horizonte_s = horizonte_h * 3600.0
    turno_s = 8.0 * 3600.0
    pico_relevo_dur_s = 900.0
    dur_carga_s = 600.0
    umbral_carga_s = dur_carga_s * (1.0 - OPORTUNIDAD_CARGA_BASE) / OPORTUNIDAD_CARGA_BASE
    mttr_micro_s = 1500.0

    def _tabla_trafico_crn(seed: int, *, incluir_cota_w03b: bool) -> list[tuple]:
        """Genera llegadas, ciclos y microparadas CRN idénticas para todos los escenarios."""
        rng_arr = random.Random(seed)
        rng_ops = random.Random(seed + 10_000)
        p_mic_map = {
            sid: (1.0 - DISPONIBILIDAD_TEC_BASE) * sp.ciclo_medio_s / (DISPONIBILIDAD_TEC_BASE * mttr_micro_s)
            for sid, sp in specs_by_id_all.items()
        }
        eventos_llegada: list[tuple] = []

        def _generar(sid: str, fid: str, t_c: float, viajes: int, cruces_f: tuple[str, ...], cap_buf_s: float | None, dt_consumo_s: float | None = None):
            dt_m = (apertura_h * 3600.0) / viajes
            dt_cons = dt_m if dt_consumo_s is None else dt_consumo_s
            t = rng_arr.uniform(0.0, dt_m)
            cv_c = specs_by_id_all[sid].cv_ciclo
            p_m = p_mic_map[sid]
            while t < horizonte_s:
                dur = max(5.0, rng_ops.gauss(t_c, cv_c * t_c))
                t_mic = rng_ops.expovariate(1.0 / mttr_micro_s) if rng_ops.random() < p_m else 0.0
                eventos_llegada.append((t, sid, fid, t_c, dur, t_mic, dt_cons, cruces_f, cap_buf_s))
                t += max(1.0, rng_arr.gauss(dt_m, 0.15 * dt_m))

        for sid, lista_f in flujos_por_subflota.items():
            for f in lista_f:
                dt_m = (apertura_h * 3600.0) / f["viajes_anuales"]
                cap_b = _capacidad_buffer_destino_s(f, dt_m)
                _generar(sid, f["id"], float(f["tiempo_ciclo_s"]), int(f["viajes_anuales"]), cruces_mapa.get(f["id"], ()), cap_b)
        sp_5n = specs_by_id_all["ALM_5N_RETRACTIL"]
        dt_5n = (apertura_h * 3600.0) / sp_5n.viajes_anuales
        _generar("ALM_5N_RETRACTIL", "ALM_5N_RETRACTIL", sp_5n.ciclo_medio_s, sp_5n.viajes_anuales, ("CR-U-COM-01", "CR-U-COM-02"), 4.0 * 2.0 * dt_5n, 2.0 * dt_5n)
        sp_cul = specs_by_id_all["CUL01_CELDA"]
        dt_cul = (apertura_h * 3600.0) / sp_cul.viajes_anuales
        _generar("CUL01_CELDA", "CUL01_CELDA", sp_cul.ciclo_medio_s, sp_cul.viajes_anuales, ("CR-U-COM-05",), 3.0 * 6.0 * dt_cul, 6.0 * dt_cul)
        for f in flujos_residual_base:
            _generar("RESIDUAL_TRIPULADO", f["id"], float(f["tiempo_ciclo_s"]), int(f["viajes_anuales"]), cruces_mapa.get(f["id"], ()), None)
        if incluir_cota_w03b:
            _generar(
                "RESIDUAL_TRIPULADO",
                "W-03B",
                float(w03b_row["tiempo_ciclo_s"]),
                viajes_cota_w03b,
                cruces_mapa.get("W-03B", ()),
                None,
            )
        eventos_llegada.sort(key=lambda item: item[0])
        return eventos_llegada

    tablas_base = {seed: _tabla_trafico_crn(seed, incluir_cota_w03b=False) for seed in semillas}
    tablas_cr08 = {seed: _tabla_trafico_crn(seed, incluir_cota_w03b=True) for seed in semillas}

    def _correr_escenario_trafico(
        baja_subflota: str | None, con_standby: bool, *, incluir_cota_w03b: bool = False
    ) -> dict:
        tablas = tablas_cr08 if incluir_cota_w03b else tablas_base

        def _replica(seed):
            flotas_act = {s.id: s.activos for s in specs_con_res}
            n_fis = {s.id: (s.activos + (s.standby if con_standby else 0)) for s in specs_con_res}
            veh_ocup = {sid: [False] * n_fis[sid] for sid in n_fis}
            trabajo_rec = {sid: [0.0] * n_fis[sid] for sid in n_fis}
            colas_sub = {sid: deque() for sid in n_fis}
            colas_cruce = {cid: deque() for cid in recursos_trafico}
            cruce_libre_en = dict.fromkeys(recursos_trafico, 0.0)
            cruce_pico_cola = dict.fromkeys(recursos_trafico, 0)
            cruce_esperas = {cid: [] for cid in recursos_trafico}
            esperas_relevo_peatonal: list[float] = []
            hambre_eventos = dict.fromkeys(n_fis, 0)
            paro_hambre_s = dict.fromkeys(n_fis, 0.0)
            paro_hambre_ev = dict.fromkeys(n_fis, 0)
            buffer_rem_s: dict[str, float] = {}
            ultimo_arribo_s: dict[str, float] = {}
            esperas_sub = {sid: [] for sid in n_fis}

            baja_ini_s = 96.0 * 3600.0
            baja_fin_s = 120.0 * 3600.0
            veh_en_baja = dict.fromkeys(n_fis, False)
            reserva_activa = dict.fromkeys(n_fis, False)

            ev: list[tuple[float, int, object]] = []
            for t_req, sid, fid, t_c_nom, dur_base, t_mic, dt_cons, cruces_f, cap_b in tablas[seed]:
                heapq.heappush(ev, (t_req, 1, (sid, fid, t_c_nom, dur_base, t_mic, dt_cons, cruces_f, cap_b, t_req)))
                if fid not in buffer_rem_s and cap_b is not None:
                    buffer_rem_s[fid] = cap_b
                    ultimo_arribo_s[fid] = t_req + t_c_nom

            if baja_subflota is not None:
                heapq.heappush(ev, (baja_ini_s, 3, baja_subflota))
                if con_standby:
                    ret = RETARDO_ACTIVACION_5N_110M_S if baja_subflota == "ALM_5N_RETRACTIL" else 0.0
                    if ret > 0.0:
                        heapq.heappush(ev, (baja_ini_s + ret, 4, baja_subflota))
                heapq.heappush(ev, (baja_fin_s, 2, baja_subflota))

            def _es_punta_relevo(t_val: float) -> bool:
                mod = t_val % turno_s
                return mod >= turno_s - pico_relevo_dur_s or mod <= 300.0

            def _ocupar_cruces(t_start: float, cruces_f: tuple[str, ...]) -> float:
                demora_trafico = 0.0
                for cid in cruces_f:
                    t_paso = 28.3 if cid == "TRUNK-DIV-W" else 3.0
                    if cid in cruces_peatonales and _es_punta_relevo(t_start):
                        t_paso += 8.0
                    t_disp = max(t_start, cruce_libre_en[cid])
                    esp_c = t_disp - t_start
                    cruce_esperas[cid].append(esp_c)
                    if cid in cruces_peatonales and _es_punta_relevo(t_start):
                        esperas_relevo_peatonal.append(esp_c)
                    if esp_c > 0.0:
                        colas_cruce[cid].append(t_disp)
                        while colas_cruce[cid] and colas_cruce[cid][0] <= t_start:
                            colas_cruce[cid].popleft()
                        cruce_pico_cola[cid] = max(cruce_pico_cola[cid], len(colas_cruce[cid]) + 1)
                    else:
                        cruce_pico_cola[cid] = max(cruce_pico_cola[cid], 1)
                    cruce_libre_en[cid] = t_disp + t_paso
                    demora_trafico += esp_c
                return demora_trafico

            def _despachar_sub(sid: str, t_now: float) -> None:
                n_act = flotas_act[sid]
                while colas_sub[sid]:
                    cands = [
                        i
                        for i in range(n_fis[sid])
                        if not veh_ocup[sid][i]
                        and (i < n_act or reserva_activa[sid])
                        and not (i == 0 and veh_en_baja[sid])
                    ]
                    if not cands:
                        return
                    fid, _t_c_nom, dur_base, t_mic, dt_cons, cruces_f, cap_b, t_req = colas_sub[sid].popleft()
                    idx_v = min(cands, key=trabajo_rec[sid].__getitem__)
                    esp_v = max(0.0, t_now - t_req)
                    esperas_sub[sid].append(esp_v)
                    if esp_v > 1800.0:
                        hambre_eventos[sid] += 1
                    dem_cruces = _ocupar_cruces(t_now, cruces_f)
                    dur = dur_base + dem_cruces
                    t_entrega = t_now + dur
                    if cap_b is not None:
                        buf = buffer_rem_s.get(fid, cap_b)
                        t_prev = ultimo_arribo_s.get(fid, t_entrega)
                        dt_ent = max(0.0, t_entrega - t_prev)
                        if dt_ent > buf:
                            paro_hambre_s[sid] += dt_ent - buf
                            paro_hambre_ev[sid] += 1
                            buf = 0.0
                        else:
                            buf -= dt_ent
                        buffer_rem_s[fid] = min(cap_b, buf + dt_cons)
                        if t_entrega > t_prev:
                            ultimo_arribo_s[fid] = t_entrega
                    trabajo_rec[sid][idx_v] += dur
                    t_fin = t_entrega + t_mic
                    if sid != "RESIDUAL_TRIPULADO" and trabajo_rec[sid][idx_v] >= umbral_carga_s:
                        t_fin += dur_carga_s
                        trabajo_rec[sid][idx_v] = 0.0
                    veh_ocup[sid][idx_v] = True
                    heapq.heappush(ev, (t_fin, 0, (sid, idx_v)))

            while ev:
                t_now, tipo, val = heapq.heappop(ev)
                if tipo == 1:
                    sid, fid, t_c_nom, dur_base, t_mic, dt_cons, cruces_f, cap_b, t_req = val
                    colas_sub[sid].append((fid, t_c_nom, dur_base, t_mic, dt_cons, cruces_f, cap_b, t_req))
                    _despachar_sub(sid, t_now)
                elif tipo == 0:
                    sid, idx_v = val
                    veh_ocup[sid][idx_v] = False
                    _despachar_sub(sid, t_now)
                elif tipo == 3:
                    sid = val
                    veh_en_baja[sid] = True
                    if con_standby and sid != "ALM_5N_RETRACTIL":
                        reserva_activa[sid] = True
                    _despachar_sub(sid, t_now)
                elif tipo == 4:
                    sid = val
                    reserva_activa[sid] = True
                    _despachar_sub(sid, t_now)
                else:
                    sid = val
                    veh_en_baja[sid] = False
                    reserva_activa[sid] = False
                    _despachar_sub(sid, t_now)

            return (
                {
                    "cruces": {
                        cid: {
                            "cruces_totales": len(cruce_esperas[cid]),
                            "cola_max_veh": cruce_pico_cola[cid],
                            "espera_media_s": sum(cruce_esperas[cid]) / len(cruce_esperas[cid])
                            if cruce_esperas[cid]
                            else 0.0,
                            "espera_max_s": max(cruce_esperas[cid], default=0.0),
                        }
                        for cid in recursos_trafico
                    },
                    "punta_relevo_espera_max_s": max(esperas_relevo_peatonal, default=0.0),
                    "punta_relevo_espera_media_s": (
                        sum(esperas_relevo_peatonal) / len(esperas_relevo_peatonal)
                        if esperas_relevo_peatonal
                        else 0.0
                    ),
                    "subflotas": {
                        sid: {
                            "espera_media_s": sum(esperas_sub[sid]) / len(esperas_sub[sid])
                            if esperas_sub[sid]
                            else 0.0,
                            "espera_max_s": max(esperas_sub[sid], default=0.0),
                            "eventos_demora_critica_gt_1800s": hambre_eventos[sid],
                            "paro_maquina_hambre_h": paro_hambre_s[sid] / 3600.0,
                            "eventos_paro_hambre": paro_hambre_ev[sid],
                        }
                        for sid in n_fis
                    },
                }
            )

        reps = [_replica(seed) for seed in semillas]
        n_r = len(reps)
        return {
            "baja_subflota": baja_subflota,
            "con_standby": con_standby,
            "crn_semillas_identicas": True,
            "incluye_cota_w03b_cruce_08": incluir_cota_w03b,
            "cruces": {
                cid: {
                    "cruces_medios": round(sum(r["cruces"][cid]["cruces_totales"] for r in reps) / n_r, 1),
                    "cola_max_veh": max(r["cruces"][cid]["cola_max_veh"] for r in reps),
                    "espera_media_s": round(sum(r["cruces"][cid]["espera_media_s"] for r in reps) / n_r, 2),
                    "espera_max_s": round(max(r["cruces"][cid]["espera_max_s"] for r in reps), 2),
                }
                for cid in recursos_trafico
            },
            "punta_relevo_peatonal": {
                "espera_media_s": round(sum(r["punta_relevo_espera_media_s"] for r in reps) / n_r, 2),
                "espera_max_s": round(max(r["punta_relevo_espera_max_s"] for r in reps), 2),
            },
            "subflotas": {
                sid: {
                    "espera_media_s": round(sum(r["subflotas"][sid]["espera_media_s"] for r in reps) / n_r, 2),
                    "espera_max_s": round(max(r["subflotas"][sid]["espera_max_s"] for r in reps), 2),
                    "eventos_demora_critica_gt_1800s_medio": round(
                        sum(r["subflotas"][sid]["eventos_demora_critica_gt_1800s"] for r in reps) / n_r,
                        2,
                    ),
                    "paro_maquina_hambre_h_medio": round(
                        sum(r["subflotas"][sid]["paro_maquina_hambre_h"] for r in reps) / n_r,
                        3,
                    ),
                    "eventos_paro_hambre_medio": round(
                        sum(r["subflotas"][sid]["eventos_paro_hambre"] for r in reps) / n_r,
                        1,
                    ),
                }
                for sid in reps[0]["subflotas"]
            },
        }

    return {
        "horizonte_h": horizonte_h,
        "semillas": len(semillas),
        "crn_semillas_identicas": True,
        "cota_sensibilidad_w03b_viajes_anuales": viajes_cota_w03b,
        "cruces_por_flujo_od": cruces_mapa,
        "escenarios": {
            "nominal_relevo_y_cruces": _correr_escenario_trafico(None, True),
            "sensibilidad_cruce_08_cota_w03b": _correr_escenario_trafico(
                None, True, incluir_cota_w03b=True
            ),
            "baja_al_24h_sin_standby": _correr_escenario_trafico("TALLER_AL_HORIZ", False),
            "baja_al_24h_con_standby": _correr_escenario_trafico("TALLER_AL_HORIZ", True),
            "baja_fe_24h_sin_standby": _correr_escenario_trafico("TALLER_FE_HORIZ", False),
            "baja_fe_24h_con_standby": _correr_escenario_trafico("TALLER_FE_HORIZ", True),
            "baja_5n_24h_con_standby_120s": _correr_escenario_trafico("ALM_5N_RETRACTIL", True),
            "baja_cul01_24h_con_standby": _correr_escenario_trafico("CUL01_CELDA", True),
        },
    }


def _analizar_corredores_y_opcion_op_in(
    encaje_com: dict,
    flujos_medidos: list[dict],
    apertura_h: float,
    bast_in_fam: int,
) -> dict:
    """Verifica no segregación por y, corredores comunes, opción cabecera Este OP-IN y retornos sin O-D."""
    layout = encaje_com["layouts"]["U-45"]["layout"]
    graph, bay_ports, lines, points_per_aisle, cross_edges, gate_edges = _construir_grafo_detalle(
        layout
    )
    por_id = {f["id"]: f for f in flujos_medidos}
    dist_fn = build_aisle_graph_and_distances(layout)["distancia_fn"]

    trazas = {}
    corredores_al: set[str] = set()
    corredores_fe: set[str] = set()
    for fid in sorted(FLUJOS_AL_TALLER | FLUJOS_FE_TALLER | FLUJOS_TERMICO):
        fila = por_id[fid]
        tr = _trazar_ruta_corta(
            graph,
            bay_ports,
            points_per_aisle,
            _mapear_nodo_u45(fila["origen"], True, fid),
            _mapear_nodo_u45(fila["destino"], False, fid),
        )
        trazas[fid] = tr
        (corredores_al if fid in FLUJOS_AL_TALLER else corredores_fe).update(tr["pasillos"])

    # Opción en layout fijo: punto de transferencia en cabecera Este de OP-IN hacia TRUNK-MID1
    op_in_el = next(e for e in layout["elementos"] if e["id"] == "SUP-01-07-OP-IN")
    trunk_mid1_el = next(e for e in layout["elementos"] if e["id"] == "TRUNK-MID1")
    brecha_este_m = round(trunk_mid1_el["x_m"] - (op_in_el["x_m"] + op_in_el["ancho_m"]), 2)
    p_op_in_este = (
        round(trunk_mid1_el["x_m"] + trunk_mid1_el["ancho_m"] / 2.0, 3),
        round(op_in_el["y_m"] + op_in_el["alto_m"] / 2.0, 3),
    )
    points_opt = deepcopy(points_per_aisle)
    points_opt["TRUNK-MID1"].add(p_op_in_este)
    graph_opt, nodos_hoja_opt = _build_graph_and_check_leaves(
        lines, points_opt, cross_edges + gate_edges, "U-45-OP-IN-ESTE"
    )
    dist_opt_map = _dijkstra_from_ports(graph_opt, [p_op_in_este])

    def _dist_desde_este(dst_id: str) -> float:
        dst_list = bay_ports[dst_id]
        dst_sum = sum(dw for _, dw in dst_list)
        return _r2(
            sum(
                (dw / dst_sum) * min(dist_opt_map[dp] for dp in d_ports if dp in dist_opt_map)
                for d_ports, dw in dst_list
            )
        )

    d_l01_base = por_id["L-01"]["distancia_ida_u45_m"]
    d_l03a_base = por_id["L-03A"]["distancia_ida_u45_m"]
    d_l01_este = _dist_desde_este("REC-AL")
    d_l03a_este = _dist_desde_este("OP-10")
    ahorro_l01_eq = round(
        por_id["L-01"]["viajes_anuales"]
        * (2.0 * (d_l01_base - d_l01_este) / VELOCIDAD_NAVE_M_S)
        / 3600.0
        / apertura_h,
        4,
    )
    ahorro_l03a_eq = round(
        por_id["L-03A"]["viajes_anuales"]
        * (2.0 * (d_l03a_base - d_l03a_este) / VELOCIDAD_NAVE_M_S)
        / 3600.0
        / apertura_h,
        4,
    )

    retorno_interior = {}
    for clave, ori, dst in (
        ("Al_CUL", "CUL-01-BRUTO", "CUL-04"),
        ("Al_TAP", "TAP-01", "TAP-04"),
        ("Fe_CIG", "WIP-CIG-1", "OP-140"),
    ):
        d_m = round(float(dist_fn(ori, dst)), 2)
        t_c = round(ciclo_taller_s(d_m, d_m), 2)
        h_ano = round(bast_in_fam * t_c / 3600.0, 2)
        retorno_interior[clave] = {
            "tramo": f"{ori} -> {dst}",
            "viajes_anuales": bast_in_fam,
            "distancia_ida_m": d_m,
            "horas_anuales_si_dedicado": h_ano,
            "carga_eq_si_dedicado": round(h_ano / apertura_h, 4),
        }

    return {
        "segregacion_por_y_valida": False,
        "evidencia_no_segregacion": {
            "y_max_flujos_al_m": max(trazas[f]["y_max_m"] for f in FLUJOS_AL_TALLER),
            "y_min_flujos_fe_m": min(
                trazas[f]["y_min_m"] for f in FLUJOS_FE_TALLER | FLUJOS_TERMICO
            ),
            "corredores_comunes_al_fe": sorted(corredores_al & corredores_fe),
            "flujos_al_en_zona_norte": [
                f for f in sorted(FLUJOS_AL_TALLER) if trazas[f]["y_max_m"] >= 82.5
            ],
            "flujos_fe_en_zona_sur_u_oeste": [
                f
                for f in sorted(FLUJOS_FE_TALLER | FLUJOS_TERMICO)
                if trazas[f]["y_min_m"] <= 87.5
            ],
            "flujos_en_trunk_div_w": [
                f for f in sorted(trazas) if "TRUNK-DIV-W" in trazas[f]["pasillos"]
            ],
        },
        "opcion_punto_transferencia_op_in_cabecera_este": {
            "validado_en_grafo": True,
            "nodos_hoja_br_en_grafo": [
                n for n in nodos_hoja_opt if any(a.startswith("BR-") for a in n["aisles"])
            ],
            "punto_eje_trunk_mid1_m": list(p_op_in_este),
            "brecha_borde_op_in_a_pasillo_m": brecha_este_m,
            "distancia_l01_base_m": d_l01_base,
            "distancia_l01_cabecera_este_m": d_l01_este,
            "distancia_l01_con_brecha_04m": _r2(d_l01_este + brecha_este_m),
            "distancia_l03a_base_m": d_l03a_base,
            "distancia_l03a_cabecera_este_m": d_l03a_este,
            "distancia_l03a_con_brecha_04m": _r2(d_l03a_este + brecha_este_m),
            "ahorro_al_eq": ahorro_l01_eq,
            "ahorro_fe_eq": ahorro_l03a_eq,
        },
        "retorno_interior_vacio_sin_od_en_matriz": {
            "por_familia": retorno_interior,
            "total_al_eq_si_dedicado": round(
                retorno_interior["Al_CUL"]["carga_eq_si_dedicado"]
                + retorno_interior["Al_TAP"]["carga_eq_si_dedicado"],
                4,
            ),
            "total_fe_eq_si_dedicado": retorno_interior["Fe_CIG"]["carga_eq_si_dedicado"],
        },
    }


def _calcular_almacen_5n(
    prog_com: dict,
    huecos_min: dict[str, int],
    apertura_h: float,
    bast_in_total: int,
    bast_out_total: int,
    *,
    factor_doble_ciclo: float = 1.0,
    incluir_retornables_en_altura: bool = True,
    viajes_vacios_ent: int | None = None,
) -> dict:
    """Calcula ciclos 5N (3,60 m, h23=7,20 m) diferenciando interfaz muelle vs Este taller."""
    if viajes_vacios_ent is None:
        viajes_vacios_ent = bast_out_total

    def _ciclo(dist_m: float) -> float:
        return round((2.0 * dist_m) / VELOCIDAD_PASILLO_5N_M_S + TIEMPO_CICLO_VERTICAL_5N_S, 2)

    def _zona(zona_cfg: dict, min_huecos: int, ciclos_taller: int, ciclos_muelle: int) -> dict:
        lx, ly = zona_cfg["lados_m"]
        d_muelle = round(ly / 2.0 + lx / 4.0, 2)
        d_taller = round(lx / 2.0 + ly / 4.0, 2)
        t_muelle = _ciclo(d_muelle)
        t_taller = _ciclo(d_taller)
        ciclos_ef = round((ciclos_taller + ciclos_muelle) * factor_doble_ciclo)
        horas = round(
            factor_doble_ciclo * (ciclos_taller * t_taller + ciclos_muelle * t_muelle) / 3600.0,
            2,
        )
        cap = int(zona_cfg["capacidad_bastidores"])
        netos = cap - P_AND_D_HUECOS_NIVEL1_POR_ALMACEN
        return {
            "dimensiones_m": zona_cfg["lados_m"],
            "capacidad_bastidores": cap,
            "huecos_minimos_requeridos": min_huecos,
            "margen_huecos_sobre_minimo": cap - min_huecos,
            "huecos_nivel_1": cap // 5,
            "huecos_nivel_1_pd_propuestos": P_AND_D_HUECOS_NIVEL1_POR_ALMACEN,
            "huecos_netos_tras_pd_nivel1": netos,
            "conserva_minimo_tras_pd": netos >= min_huecos,
            "pasillos_longitudinales_3_6m": zona_cfg["pasillos_longitudinales"],
            "distancia_media_muelle_m": d_muelle,
            "distancia_media_este_taller_m": d_taller,
            "ciclo_simple_muelle_s": t_muelle,
            "ciclo_simple_este_taller_s": t_taller,
            "ciclo_ponderado_s": round(horas * 3600.0 / ciclos_ef, 2),
            "ciclos_efectivos_ano": ciclos_ef,
            "horas_anuales": horas,
            "carga_equivalente_pares": round(horas / apertura_h, 4),
        }

    ciclos_ent_pref = 2 * bast_in_total
    ciclos_ent_vac = (2 * viajes_vacios_ent) if incluir_retornables_en_altura else 0
    alm_ent = _zona(prog_com["alm_ent"], huecos_min["ALM-ENT"], ciclos_ent_pref, ciclos_ent_vac)
    alm_ent["ciclos_preformas_ano"] = ciclos_ent_pref
    alm_ent["ciclos_retornables_ano"] = ciclos_ent_vac

    alm_pt = _zona(prog_com["alm_pt"], huecos_min["ALM-PT"], bast_out_total, bast_out_total)

    ciclos_tot = alm_ent["ciclos_efectivos_ano"] + alm_pt["ciclos_efectivos_ano"]
    horas_tot = round(alm_ent["horas_anuales"] + alm_pt["horas_anuales"], 2)
    return {
        "alm_ent": alm_ent,
        "alm_pt": alm_pt,
        "calibracion_vacios_s02_75000_vs_75867": {
            "s02_matriz_anual": viajes_vacios_ent,
            "in_preformas_anual": bast_in_total,
            "diferencia_bastidores_ano": bast_in_total - viajes_vacios_ent,
        },
        "total_5n": {
            "ciclos_efectivos_ano": ciclos_tot,
            "horas_anuales": horas_tot,
            "carga_equivalente_pares": round(alm_ent["carga_equivalente_pares"] + alm_pt["carga_equivalente_pares"], 4),
            "ciclo_medio_ponderado_s": round(horas_tot * 3600.0 / ciclos_tot, 2),
        },
    }


def _simular_replica_des(
    spec: SubflotaSpec,
    *,
    n_fisico: int,
    horizonte_s: float,
    tasa_llegada_s: float,
    baja_ini_s: float,
    baja_fin_s: float,
    baja_prolongada_h: float,
    retardo_activacion_reserva_s: float,
    carga_oportunidad_pct: float,
    disp_tecnica: float,
    seed: int,
) -> dict:
    """Ejecuta una réplica DES de cola aislada con proxy de recarga por umbral, microparadas y baja opcional."""
    ratio_recarga = carga_oportunidad_pct / max(1e-6, 1.0 - carga_oportunidad_pct)
    dur_carga_s = 600.0
    umbral_carga_s = dur_carga_s / max(1e-6, ratio_recarga) if carga_oportunidad_pct > 0 else math.inf

    rng_llegadas = random.Random(seed)
    rng_servicio = random.Random(seed + 1_000_000)
    llegadas: list[float] = []
    t = 0.0
    dt_medio = 1.0 / tasa_llegada_s
    while True:
        t += max(1.0, rng_llegadas.gauss(dt_medio, 0.15 * dt_medio))
        if t >= horizonte_s:
            break
        llegadas.append(t)

    trabajo_desde_carga = [0.0] * n_fisico
    mttr_micro_s = 1500.0
    p_micro_por_mision = (
        (1.0 - disp_tecnica) * spec.ciclo_medio_s / (disp_tecnica * mttr_micro_s)
        if disp_tecnica < 1.0
        else 0.0
    )

    esperas: list[float] = []
    esperas_ventana: list[float] = []
    trabajo_total_s = 0.0
    carga_total_s = 0.0
    backlog_max = 0
    backlog_max_ventana = 0
    misiones_reserva = 0
    en_cola: deque[float] = deque()

    ev: list[tuple[float, int, int]] = []
    for i_l, t_l in enumerate(llegadas):
        heapq.heappush(ev, (t_l, 1, i_l))
    if baja_prolongada_h > 0.0:
        heapq.heappush(ev, (baja_ini_s, 3, 0))
        if retardo_activacion_reserva_s > 0.0:
            heapq.heappush(ev, (baja_ini_s + retardo_activacion_reserva_s, 4, 0))
        heapq.heappush(ev, (baja_fin_s, 2, 0))

    veh_en_baja = False
    reserva_activa = False
    veh_ocupado = [False] * n_fisico

    def despachar(t_now: float) -> None:
        nonlocal trabajo_total_s, carga_total_s, misiones_reserva
        while en_cola:
            cand = [
                i
                for i in range(n_fisico)
                if not veh_ocupado[i]
                and (i < spec.activos or reserva_activa)
                and not (i == 0 and veh_en_baja)
            ]
            if not cand:
                return
            t_req = en_cola.popleft()
            idx_v = min(cand, key=trabajo_desde_carga.__getitem__)
            misiones_reserva += idx_v >= spec.activos
            esp = max(0.0, t_now - t_req)
            esperas.append(esp)
            if baja_prolongada_h > 0.0 and baja_ini_s <= t_req < baja_fin_s:
                esperas_ventana.append(esp)
            dur = max(5.0, rng_servicio.gauss(spec.ciclo_medio_s, spec.cv_ciclo * spec.ciclo_medio_s))
            trabajo_total_s += dur
            trabajo_desde_carga[idx_v] += dur
            t_fin = t_now + dur
            if rng_servicio.random() < p_micro_por_mision:
                t_fin += rng_servicio.expovariate(1.0 / mttr_micro_s)
            if trabajo_desde_carga[idx_v] >= umbral_carga_s:
                t_fin += dur_carga_s
                carga_total_s += dur_carga_s
                trabajo_desde_carga[idx_v] = 0.0
            veh_ocupado[idx_v] = True
            heapq.heappush(ev, (t_fin, 0, idx_v))

    while ev:
        t_now, tipo, val = heapq.heappop(ev)
        if tipo == 1:
            en_cola.append(t_now)
        elif tipo == 0:
            veh_ocupado[val] = False
        elif tipo == 3:
            veh_en_baja = True
            if retardo_activacion_reserva_s <= 0.0:
                reserva_activa = True
        elif tipo == 4:
            reserva_activa = True
        else:
            veh_en_baja = False
            reserva_activa = False
        despachar(t_now)
        backlog_max = max(backlog_max, len(en_cola))
        if baja_prolongada_h > 0.0 and baja_ini_s <= t_now < baja_fin_s:
            backlog_max_ventana = max(backlog_max_ventana, len(en_cola))

    if len(esperas) != len(llegadas):
        raise RuntimeError(f"El vaciado de {spec.id} dejó misiones pendientes")

    esperas_ord = sorted(esperas)
    p95_s = (
        esperas_ord[min(len(esperas_ord) - 1, int(0.95 * (len(esperas_ord) - 1)))]
        if esperas_ord
        else 0.0
    )
    return {
        "misiones": len(llegadas),
        "misiones_reserva": misiones_reserva,
        "espera_media_s": sum(esperas) / len(esperas) if esperas else 0.0,
        "espera_p95_s": p95_s,
        "espera_max_s": max(esperas) if esperas else 0.0,
        "backlog_max_misiones": backlog_max,
        "misiones_ventana_baja": len(esperas_ventana),
        "espera_media_ventana_baja_s": sum(esperas_ventana) / len(esperas_ventana)
        if esperas_ventana
        else 0.0,
        "espera_max_ventana_baja_s": max(esperas_ventana) if esperas_ventana else 0.0,
        "backlog_max_ventana_baja": backlog_max_ventana,
        "utilizacion_efectiva_parque_pct": 100.0
        * (trabajo_total_s + carga_total_s)
        / (n_fisico * horizonte_s),
    }


def _simular_subflota_des(
    spec: SubflotaSpec,
    *,
    con_standby: bool,
    carga_oportunidad_pct: float,
    disp_tecnica: float,
    baja_prolongada_h: float,
    apertura_h: float,
    retardo_activacion_reserva_s: float = 0.0,
    horizonte_h: float = 720.0,
    semillas: tuple[int, ...] = (20261209, 20261210, 20261211),
) -> dict:
    """Simula una subflota en DES continuo a 3 turnos con carga Li-ion por umbral y baja opcional."""
    n_fisico = spec.activos + (spec.standby if con_standby else 0)
    horizonte_s = horizonte_h * 3600.0
    tasa_llegada_s = spec.viajes_anuales / (apertura_h * 3600.0)
    baja_ini_s = 240.0 * 3600.0
    baja_fin_s = baja_ini_s + baja_prolongada_h * 3600.0

    reps = [
        _simular_replica_des(
            spec,
            n_fisico=n_fisico,
            horizonte_s=horizonte_s,
            tasa_llegada_s=tasa_llegada_s,
            baja_ini_s=baja_ini_s,
            baja_fin_s=baja_fin_s,
            baja_prolongada_h=baja_prolongada_h,
            retardo_activacion_reserva_s=retardo_activacion_reserva_s,
            carga_oportunidad_pct=carga_oportunidad_pct,
            disp_tecnica=disp_tecnica,
            seed=seed,
        )
        for seed in semillas
    ]
    n_r = len(reps)
    salida = {
        "subflota": spec.id,
        "con_standby": con_standby,
        "vehiculos_fisicos": n_fisico,
        "activos_nominales": spec.activos,
        "baja_prolongada_h": baja_prolongada_h,
        "retardo_activacion_reserva_s": (
            retardo_activacion_reserva_s if con_standby and baja_prolongada_h > 0 else 0.0
        ),
        "reserva_excluida_en_operacion_normal": True,
        "misiones_medias_720h": round(sum(r["misiones"] for r in reps) / n_r, 1),
        "misiones_reserva_media": round(sum(r["misiones_reserva"] for r in reps) / n_r, 1),
        "espera_media_s": round(sum(r["espera_media_s"] for r in reps) / n_r, 2),
        "espera_p95_s": round(sum(r["espera_p95_s"] for r in reps) / n_r, 2),
        "espera_max_s": round(max(r["espera_max_s"] for r in reps), 2),
        "backlog_max_misiones": max(r["backlog_max_misiones"] for r in reps),
        "utilizacion_efectiva_parque_pct": round(
            sum(r["utilizacion_efectiva_parque_pct"] for r in reps) / n_r, 2
        ),
    }
    if baja_prolongada_h > 0.0:
        salida["ventana_baja_240_264h"] = {
            "misiones_medias": round(sum(r["misiones_ventana_baja"] for r in reps) / n_r, 1),
            "espera_media_s": round(sum(r["espera_media_ventana_baja_s"] for r in reps) / n_r, 2),
            "espera_max_s": round(max(r["espera_max_ventana_baja_s"] for r in reps), 2),
            "backlog_max_misiones": max(r["backlog_max_ventana_baja"] for r in reps),
        }
    return salida


def _correr_casos_des(
    spec: SubflotaSpec, apertura_h: float, *, retardo_reserva_s: float = 0.0
) -> dict:
    """Ejecuta los 3 casos DES estándar (nominal, baja sin standby y baja con standby N+1)."""
    casos = (
        ("nominal_con_carga_y_disponibilidad", True, 0.0, 0.0),
        ("baja_24h_sin_standby", False, 24.0, 0.0),
        ("baja_24h_con_standby_n_mas_1", True, 24.0, retardo_reserva_s),
    )
    return {
        clave: _simular_subflota_des(
            spec,
            con_standby=con_st,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=baja_h,
            apertura_h=apertura_h,
            retardo_activacion_reserva_s=ret_s,
        )
        for clave, con_st, baja_h, ret_s in casos
    }


def _simular_5n_dos_zonas_des(alm_5n: dict, apertura_h: float) -> dict:
    """Simula ALM-ENT (2 activos) y ALM-PT (2 activos) con standby físico común (+120 s)."""
    specs_5n = {
        zid: SubflotaSpec(
            id=f"ALM_5N_{zid.upper()}",
            activos=2,
            standby=1,
            carga_ciclo_eq=alm_5n[f"alm_{zid}"]["carga_equivalente_pares"],
            viajes_anuales=alm_5n[f"alm_{zid}"]["ciclos_efectivos_ano"],
            ciclo_medio_s=alm_5n[f"alm_{zid}"]["ciclo_ponderado_s"],
            cv_ciclo=0.18,
        )
        for zid in ("ent", "pt")
    }
    res_ent = _correr_casos_des(
        specs_5n["ent"], apertura_h, retardo_reserva_s=RETARDO_ACTIVACION_5N_110M_S
    )
    res_pt = _correr_casos_des(
        specs_5n["pt"], apertura_h, retardo_reserva_s=RETARDO_ACTIVACION_5N_110M_S
    )
    consolidado = {}
    for caso_k in res_ent:
        ce, cp = res_ent[caso_k], res_pt[caso_k]
        m_tot = round(ce["misiones_medias_720h"] + cp["misiones_medias_720h"], 1)
        n_parque = 5 if ce["con_standby"] else 4
        item = {
            "subflota": "ALM_5N_RETRACTIL",
            "con_standby": ce["con_standby"],
            "vehiculos_fisicos": n_parque,
            "activos_nominales": 4,
            "baja_prolongada_h": ce["baja_prolongada_h"],
            "retardo_activacion_reserva_s": ce["retardo_activacion_reserva_s"],
            "reserva_excluida_en_operacion_normal": True,
            "misiones_medias_720h": m_tot,
            "misiones_reserva_media": ce["misiones_reserva_media"],
            "espera_media_s": round(
                (ce["espera_media_s"] * ce["misiones_medias_720h"] + cp["espera_media_s"] * cp["misiones_medias_720h"])
                / m_tot,
                2,
            ),
            "espera_p95_s": max(ce["espera_p95_s"], cp["espera_p95_s"]),
            "espera_max_s": max(ce["espera_max_s"], cp["espera_max_s"]),
            "backlog_max_misiones": max(ce["backlog_max_misiones"], cp["backlog_max_misiones"]),
            "utilizacion_efectiva_parque_pct": round(
                (
                    ce["utilizacion_efectiva_parque_pct"] * ce["vehiculos_fisicos"]
                    + cp["utilizacion_efectiva_parque_pct"] * cp["vehiculos_fisicos"]
                )
                / n_parque,
                2,
            ),
            "detalle_por_zona": {"ALM_5N_ENT": ce, "ALM_5N_PT": cp},
        }
        if "ventana_baja_240_264h" in ce:
            item["ventana_baja_240_264h"] = ce["ventana_baja_240_264h"]
        consolidado[caso_k] = item
    return consolidado


def _verificar_motor_manutencion_u45(encaje_com: dict, matriz_od: list[dict], specs: list[SubflotaSpec]) -> dict:
    """Contraste del núcleo en MotorManutencion con la flota base (omite L-01, L-03A, C-05, T-05 y G-15)."""
    u45 = encaje_com["layouts"]["U-45"]
    caso = det.construir_referencia()
    cfg = _configuracion_comercial(caso)
    dist_cul = [
        0.0,
        u45["geometria_local_cul01"]["distancias_traspaso"]["L1_BRUTO_A"]["borde_a_borde_m"]["ida"],
        u45["geometria_local_cul01"]["distancias_traspaso"]["L2_A_CIERRES"]["borde_a_borde_m"]["ida"],
    ]
    cadenas_raw, _, traslados = _parametros_layout(u45["layout"], dist_cul, matriz_od, caso["intervalo_s"])
    campos_tramo = ("origen", "destino", "grupo", "carga", "ida_s", "retorno_s", "recogida_s", "deposito_s")
    cadenas = {
        k: tuple(
            Tramo(
                **{campo: t[campo] for campo in campos_tramo},
                espera_destino_s=(
                    ENFRIAMIENTO_BASE_S
                    if k == ("CIG", 6) and t["destino"].startswith("WIP-CIG-2B")
                    else 0.0
                ),
            )
            for t in tramos
        )
        for k, tramos in cadenas_raw.items()
    }
    plazas = _capacidad_wip(WIP_COM) | PUESTOS
    piezas_serie = 3000
    llegadas = [det.Llegadas(f, piezas_serie, caso["intervalo_s"]) for f in det.FAMILIAS]
    ventana = (1000 * caso["intervalo_s"], piezas_serie * caso["intervalo_s"])

    activos = {s.id: s.activos for s in specs}
    base = {"Al": activos["TALLER_AL_HORIZ"], "Fe": activos["TALLER_FE_HORIZ"], "termico": activos["TERMICO_OP80"]}
    casos_linea = {
        "agv_base_nucleo": base,
        "baja_1_al_sin_standby": base | {"Al": base["Al"] - 1},
        "baja_1_fe_sin_standby": base | {"Fe": base["Fe"] - 1},
    }
    casos_out = {}
    for nombre, flota in casos_linea.items():
        motor = MotorManutencion(
            cfg["rutas"],
            cfg["parque_dedicado"],
            Politica(),
            dotacion=cfg["dotacion"],
            fases=cfg["fases"],
            grupo_por_recurso=cfg["grupos"],
            registrar_traza=False,
            cadenas=cadenas,
            flota=flota,
            plazas=plazas,
            ventana=ventana,
            traslados=traslados,
        )
        res = motor.correr(llegadas, comprobar=True)
        man = motor.resumen_manutencion()
        casos_out[nombre] = {
            "flota_linea": flota,
            "terminadas": res.base.terminadas,
            "utilizacion_pct": {k: round(v * 100.0, 2) for k, v in man["flota_utilizacion"].items()},
            "bloqueo_maquina_total_s": round(sum(man["bloqueo_s"].values()), 2),
            "espera_sin_medio_total_s": round(sum(t["sin_medio_s"] for t in man["tramos"].values()), 1),
        }
    return {"casos": casos_out}


def _construir_especificaciones(
    flujos_medidos: list[dict],
    alm_5n: dict,
    reval_cul01: dict,
    apertura_h: float,
    entradas_fam: int,
) -> tuple[list[SubflotaSpec], dict]:
    """Construye las 5 subflotas no intercambiables aplicando A*min(0,85, 1-p_carga) y protección espacial."""
    por_id = {f["id"]: f for f in flujos_medidos}

    def _agg(ids: frozenset[str]) -> tuple[float, int, float]:
        eq = sum(por_id[i]["carga_equivalente_pares"] for i in ids)
        viajes = sum(por_id[i]["viajes_anuales"] for i in ids)
        horas = sum(por_id[i]["horas_anuales"] for i in ids)
        return round(eq, 4), viajes, round(horas * 3600.0 / viajes, 2)

    eq_al, v_al, tc_al = _agg(FLUJOS_AL_TALLER)
    eq_fe, v_fe, tc_fe = _agg(FLUJOS_FE_TALLER)
    eq_ter, v_ter, tc_ter = _agg(FLUJOS_TERMICO)

    u_inter = reval_cul01["utilizacion_inter_esperas_pct"]
    u_loc = reval_cul01["utilizacion_reparto_local_pct"]
    eq_cul01 = round((sum(u_inter.values()) + sum(u_loc.values())) / 100.0, 4)
    v_cul01 = 6 * math.ceil(entradas_fam / 4)
    tc_cul01 = round(eq_cul01 * apertura_h * 3600.0 / v_cul01, 2)

    act_ent = _activos_por_formula(
        alm_5n["alm_ent"]["carga_equivalente_pares"], OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    )
    act_pt = _activos_por_formula(
        alm_5n["alm_pt"]["carga_equivalente_pares"], OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    )
    specs = [
        SubflotaSpec(
            id="ALM_5N_RETRACTIL",
            activos=act_ent + act_pt,
            standby=1,
            carga_ciclo_eq=alm_5n["total_5n"]["carga_equivalente_pares"],
            viajes_anuales=alm_5n["total_5n"]["ciclos_efectivos_ano"],
            ciclo_medio_s=alm_5n["total_5n"]["ciclo_medio_ponderado_s"],
            cv_ciclo=0.18,
        ),
        SubflotaSpec(
            id="TALLER_AL_HORIZ",
            activos=_activos_subflota("TALLER_AL_HORIZ", eq_al, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE),
            standby=1,
            carga_ciclo_eq=eq_al,
            viajes_anuales=v_al,
            ciclo_medio_s=tc_al,
            cv_ciclo=0.25,
        ),
        SubflotaSpec(
            id="TALLER_FE_HORIZ",
            activos=_activos_subflota("TALLER_FE_HORIZ", eq_fe, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE),
            standby=1,
            carga_ciclo_eq=eq_fe,
            viajes_anuales=v_fe,
            ciclo_medio_s=tc_fe,
            cv_ciclo=0.22,
        ),
        SubflotaSpec(
            id="TERMICO_OP80",
            activos=_activos_por_formula(eq_ter, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE),
            standby=1,
            carga_ciclo_eq=eq_ter,
            viajes_anuales=v_ter,
            ciclo_medio_s=tc_ter,
            cv_ciclo=0.12,
        ),
        SubflotaSpec(
            id="CUL01_CELDA",
            activos=6,
            standby=1,
            carga_ciclo_eq=eq_cul01,
            viajes_anuales=v_cul01,
            ciclo_medio_s=tc_cul01,
            cv_ciclo=0.15,
        ),
    ]
    desglose_cargas = {
        "al_nucleo_contraste_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in FLUJOS_AL_TALLER - {"L-01", "C-05", "T-05"}),
            4,
        ),
        "al_frontera_l01_c05_t05_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in ("L-01", "C-05", "T-05")), 4
        ),
        "fe_nucleo_contraste_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in FLUJOS_FE_TALLER - {"L-03A", "G-15"}),
            4,
        ),
        "fe_frontera_l03a_g15_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in ("L-03A", "G-15")), 4
        ),
        "cul01_inter_esperas_eq": round(sum(u_inter.values()) / 100.0, 4),
        "cul01_locales_bahia_eq": round(sum(u_loc.values()) / 100.0, 4),
        "cul01_pico_enlace_aislado_pct": max(u_loc.values()),
    }
    return specs, desglose_cargas


def _reconciliar_calidad_sup03(encaje_com: dict, sup03: dict, apertura_h: float) -> dict:
    """Reconcilia Q-S-* con auditorías de metodo-humano-sup03.json."""
    dist_fn = build_aisle_graph_and_distances(encaje_com["layouts"]["U-45"]["layout"])[
        "distancia_fn"
    ]
    auds = {(a["familia"], a["equipo"]): a for a in sup03["laboratorio_sup03"]["auditorias"]}
    tramos_q = (
        ("Q-S-TAP-CMM", "TAP-04", "SUP-03", math.ceil(auds[("TAP", "CMM")]["muestras_anuales"])),
        ("Q-S-TAP-EXT", "TAP-03", "SUP-03", math.ceil(auds[("TAP", "extraccion_ISO_16232_Al")]["muestras_anuales"])),
        ("Q-S-CUL", "CUL-04", "SUP-03", int(auds[("CUL", "CMM")]["muestras_anuales"])),
        ("Q-S-CUL-EXT", "CUL-03", "SUP-03", int(auds[("CUL", "extraccion_ISO_16232_Al")]["muestras_anuales"])),
        ("Q-S-CIG-120", "OP-120", "SUP-03", int(auds[("CIG", "extraccion_ISO_16232_Fe")]["muestras_anuales"])),
        ("Q-S-CIG-140", "OP-140", "SUP-03", int(auds[("CIG", "CMM")]["muestras_anuales"])),
        ("Q-S-CIG-MET", "OP-70", "SUP-03", int(auds[("CIG", "metalografia_y_dureza")]["muestras_anuales"])),
    )
    detalle = []
    for qid, ori, dst, muestras in tramos_q:
        d_m = round(float(dist_fn(ori, dst)), 2)
        tc_s = round((2.0 * d_m) / VELOCIDAD_NAVE_M_S + 2.0 * MANIOBRA_S, 2)
        detalle.append(
            {
                "id": qid,
                "origen": ori,
                "destino": dst,
                "muestras_anuales_sup03": muestras,
                "distancia_ida_u45_m": d_m,
                "horas_anuales_1_a_1": round(muestras * tc_s / 3600.0, 2),
            }
        )
    h_individual_tot = round(sum(d["horas_anuales_1_a_1"] for d in detalle), 2)
    holgura_lab_h = round(
        sup03["laboratorio_sup03"]["calendario"]["horas_efectivas_anuales"]
        - sup03["laboratorio_sup03"]["carga_humana_total"]["total_h_anuales"],
        1,
    )
    return {
        "detalle_flujos_qs": detalle,
        "horas_transporte_1_a_1_cota_superior": h_individual_tot,
        "eq_transporte_1_a_1": round(h_individual_tot / apertura_h, 4),
        "horas_con_lote_4_muestras": round(h_individual_tot / 4.0, 2),
        "horas_con_lote_12_muestras": round(h_individual_tot / 12.0, 2),
        "holgura_tecnico_sup03_h_anuales": holgura_lab_h,
    }


def _evaluar_residual_tripulado(
    flujos_medidos: list[dict],
    reconciliacion_calidad: dict,
    apertura_h: float,
    dias_laborables: int,
) -> dict:
    """Cuantifica operación tripulada residual por simultaneidad, sin doble conteo de S-01/S-02 ni 1.500 h."""
    por_id = {f["id"]: f for f in flujos_medidos}
    citas = citas_dia()
    n_in_dia = sum(1 for v in citas if v.flujo == "IN")
    n_out_dia = sum(1 for v in citas if v.flujo == "OUT")
    en_hora = [(v.cita, v) for v in citas]
    solape = [(v.cita + (45 if v.cita == 360 else 0), v) for v in citas]
    res_punta = comprobar(en_hora, {"IN": HORAS_MUELLES_IN_TRUCK_MIN, "OUT": HORAS_MUELLES_OUT_TRUCK_MIN}, 8)
    res_solape = comprobar(solape, {"IN": HORAS_MUELLES_IN_TRUCK_MIN, "OUT": HORAS_MUELLES_OUT_TRUCK_MIN}, 8)

    h_muelle_in_ano = round(dias_laborables * n_in_dia * HORAS_MUELLES_IN_TRUCK_MIN / 60.0, 2)
    h_muelle_out_ano = round(dias_laborables * n_out_dia * HORAS_MUELLES_OUT_TRUCK_MIN / 60.0, 2)
    h_residuos_cuant = round(sum(por_id[k]["horas_anuales"] for k in ("W-01", "W-02", "W-03A")), 2)
    viajes_residuos_cuant = sum(por_id[k]["viajes_anuales"] for k in ("W-01", "W-02", "W-03A"))
    ant_tripulado = ANTECEDENTE_PARES_LINEA + 3

    return {
        "dotacion_residual_base_por_turno": 2,
        "sensibilidad_dotacion_residual_por_turno": 3,
        "desglose_puestos_base": {
            "conductor_muelle_in_y_retornables": {
                "puestos_turno": 1,
                "cota_base_medida_sin_doble_conteo_eq": round(h_muelle_in_ano / apertura_h, 4),
                "cota_conservadora_con_s02_eq": round(
                    (h_muelle_in_ano + por_id["S-02"]["horas_anuales"]) / apertura_h, 4
                ),
            },
            "conductor_muelle_out_residuos_consumibles_incidencias": {
                "puestos_turno": 1,
                "cota_carga_muelle_out_eq": round(h_muelle_out_ano / apertura_h, 4),
                "horas_residuos_cuantificados_w01_w02_w03a": h_residuos_cuant,
                "viajes_residuos_cuantificados": viajes_residuos_cuant,
                "cota_base_medida_sin_doble_conteo_eq": round(
                    (h_muelle_out_ano + h_residuos_cuant) / apertura_h, 4
                ),
                "horas_estimadas_w03b_consumibles_incidencias": BOLSA_APOYO_SENS_H,
                "cota_conservadora_total_eq": round(
                    (h_muelle_out_ano + por_id["S-01"]["horas_anuales"] + h_residuos_cuant + BOLSA_APOYO_SENS_H)
                    / apertura_h,
                    4,
                ),
            },
        },
        "reconciliacion_calidad_sup03": reconciliacion_calidad,
        "simultaneidad_en_muelles": {
            "ensayo_punta_24h": {"espera_max_min": res_punta[3], "fin_jornada_min": res_punta[4]},
            "ensayo_solape_in_out": {"espera_max_min": res_solape[3], "fin_jornada_min": res_solape[4]},
        },
        "contraste_frente_a_escenario_tripulado_anterior": {
            "conductores_turno_tripulado_anterior": ant_tripulado,
            "conductores_turno_residual_agv": 2,
            "reduccion_puestos_turno": ant_tripulado - 2,
        },
    }


def _construir_sensibilidades(
    specs: list[SubflotaSpec],
    alm_5n: dict,
    flujos_medidos: list[dict],
    encaje_com: dict,
    matriz_od: list[dict],
    reparto_local: dict,
    analisis_corredores: dict,
    huecos_min: dict[str, int],
    apertura_h: float,
    bast_in_total: int,
    bast_out_total: int,
) -> dict:
    """Evalúa sensibilidades por fórmula explícita (sin suelos ocultos), márgenes separados, 5N, CUL-01 y OP-IN."""
    por_id = {f["id"]: f for f in flujos_medidos}
    base_act = sum(s.activos for s in specs)
    base_st = sum(s.standby for s in specs)
    base_tot = base_act + base_st

    def _tabla_formula(carga_pct: float, disp: float, *, apilar_margenes: bool = False) -> tuple[int, int, dict]:
        por_sub = {}
        for s in specs:
            if s.id == "ALM_5N_RETRACTIL":
                act = _activos_por_formula(
                    alm_5n["alm_ent"]["carga_equivalente_pares"], carga_pct, disp, apilar_margenes=apilar_margenes
                ) + _activos_por_formula(
                    alm_5n["alm_pt"]["carga_equivalente_pares"], carga_pct, disp, apilar_margenes=apilar_margenes
                )
            elif s.id == "CUL01_CELDA":
                act = max(6, _activos_por_formula(s.carga_ciclo_eq, carga_pct, disp, apilar_margenes=apilar_margenes))
            else:
                act = _activos_subflota(s.id, s.carga_ciclo_eq, carga_pct, disp, apilar_margenes=apilar_margenes)
            por_sub[s.id] = {"activos": act, "standby": s.standby, "fisicos": act + s.standby}
        return sum(v["activos"] for v in por_sub.values()), sum(v["fisicos"] for v in por_sub.values()), por_sub

    sens_formula = {}
    casos_formula = (
        ("1_carga_oportunidad_5pct", 0.05, DISPONIBILIDAD_TEC_BASE, False, {"carga_oportunidad_pct": 5.0}),
        ("2_carga_oportunidad_15pct_en_ociosidad", 0.15, DISPONIBILIDAD_TEC_BASE, False, {"carga_oportunidad_pct": 15.0}),
        ("2b_carga_oportunidad_20pct_supera_ociosidad", 0.20, DISPONIBILIDAD_TEC_BASE, False, {"carga_oportunidad_pct": 20.0}),
        ("3_disponibilidad_tecnica_95pct", OPORTUNIDAD_CARGA_BASE, 0.95, False, {"disponibilidad_tecnica_pct": 95.0}),
        (
            "3a_margenes_separados_10pct_carga_fuera_ociosidad",
            OPORTUNIDAD_CARGA_BASE,
            DISPONIBILIDAD_TEC_BASE,
            True,
            {"factor_apilado": round(_factor_capacidad(0.10, 0.98, apilar_margenes=True), 4)},
        ),
        (
            "3b_estres_combinado_margenes_separados_15pct_y_95pct",
            0.15,
            0.95,
            True,
            {
                "carga_oportunidad_pct": 15.0,
                "disponibilidad_tecnica_pct": 95.0,
                "factor_apilado": round(_factor_capacidad(0.15, 0.95, apilar_margenes=True), 4),
            },
        ),
    )
    for clave, carga_p, disp_p, apilar, param in casos_formula:
        act, fis, det_sub = _tabla_formula(carga_p, disp_p, apilar_margenes=apilar)
        sens_formula[clave] = {
            "parametro": param,
            "activos": act,
            "fisicos_totales": fis,
            "delta_fisicos": fis - base_tot,
            "detalle": det_sub,
        }

    prog_com = encaje_com["programa_comercial"]
    alm_dc = _calcular_almacen_5n(
        prog_com, huecos_min, apertura_h, bast_in_total, bast_out_total,
        factor_doble_ciclo=0.70, incluir_retornables_en_altura=True,
    )
    alm_sin_ret = _calcular_almacen_5n(
        prog_com, huecos_min, apertura_h, bast_in_total, bast_out_total,
        factor_doble_ciclo=1.0, incluir_retornables_en_altura=False,
    )
    alm_75867 = _calcular_almacen_5n(
        prog_com, huecos_min, apertura_h, bast_in_total, bast_out_total,
        factor_doble_ciclo=1.0, incluir_retornables_en_altura=True, viajes_vacios_ent=bast_in_total,
    )

    act_5n_pool = _activos_por_formula(alm_5n["total_5n"]["carga_equivalente_pares"], OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)
    eq_s02 = alm_75867["total_5n"]["carga_equivalente_pares"]
    margen_s02 = round(eq_s02 - alm_5n["total_5n"]["carga_equivalente_pares"], 4)
    alm_5n["calibracion_vacios_s02_75000_vs_75867"]["margen_eq_5n"] = margen_s02

    spec_5n_pool = SubflotaSpec(
        id="ALM_5N_POOL_SENS",
        activos=act_5n_pool,
        standby=1,
        carga_ciclo_eq=alm_5n["total_5n"]["carga_equivalente_pares"],
        viajes_anuales=alm_5n["total_5n"]["ciclos_efectivos_ano"],
        ciclo_medio_s=alm_5n["total_5n"]["ciclo_medio_ponderado_s"],
        cv_ciclo=0.18,
    )
    des_5n_pool_120 = _simular_subflota_des(
        spec_5n_pool,
        con_standby=True,
        carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
        disp_tecnica=DISPONIBILIDAD_TEC_BASE,
        baja_prolongada_h=24.0,
        apertura_h=apertura_h,
        retardo_activacion_reserva_s=RETARDO_ACTIVACION_5N_110M_S,
    )

    al_bast_ids = ("L-01", "L-02", "L-04", "L-05", "C-05", "T-05")
    fe_bast_ids = ("L-03A", "L-03B", "L-06", "G-15")
    al_bast_eq = sum(por_id[i]["carga_equivalente_pares"] for i in al_bast_ids)
    al_band_eq = sum(por_id[i]["carga_equivalente_pares"] for i in FLUJOS_AL_TALLER - set(al_bast_ids))
    fe_bast_eq = sum(por_id[i]["carga_equivalente_pares"] for i in fe_bast_ids)
    fe_band_eq = sum(por_id[i]["carga_equivalente_pares"] for i in FLUJOS_FE_TALLER - set(fe_bast_ids))
    taller_act = sum(s.activos for s in specs if s.id in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ"))
    al_sep_act = _activos_subflota(
        "TALLER_AL_HORIZ", al_bast_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    ) + _activos_por_formula(
        al_band_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    )
    fe_sep_act = _activos_subflota(
        "TALLER_FE_HORIZ", fe_bast_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    ) + _activos_por_formula(
        fe_band_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    )

    cul_spec = next(s for s in specs if s.id == "CUL01_CELDA")
    cul_sens_tiempos = {}
    for mult, etq in ((1.15, "mas_15pct"), (1.30, "mas_30pct")):
        eq_m = round(cul_spec.carga_ciclo_eq * mult, 4)
        tc_m = round(cul_spec.ciclo_medio_s * mult, 2)
        des_m = _simular_subflota_des(
            SubflotaSpec("CUL01_CELDA", 6, 1, eq_m, cul_spec.viajes_anuales, tc_m, cul_spec.cv_ciclo),
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=0.0,
            apertura_h=apertura_h,
        )
        cul_sens_tiempos[etq] = {
            "carga_eq": eq_m,
            "ciclo_medio_s": tc_m,
            "activos_por_formula_base": _activos_por_formula(eq_m, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE),
            "des_6_activos_espera_media_s": des_m["espera_media_s"],
            "des_6_activos_espera_max_s": des_m["espera_max_s"],
            "des_6_activos_backlog_max": des_m["backlog_max_misiones"],
        }
    cul_ref_u = reparto_local["sensibilidades_diagnosticas"]["dotacion_local_cul_a_2_pares"]["U-45_45"][
        "medios_manutencion"
    ]

    flujos_ter_60 = _medir_flujos_u45(
        encaje_com, [f for f in matriz_od if f["id"] in FLUJOS_TERMICO], apertura_h, maniobra_s=60.0
    )
    eq_ter_60 = round(sum(f["carga_equivalente_pares"] for f in flujos_ter_60), 4)

    return {
        "referencia_base": {
            "activos": base_act,
            "standby": base_st,
            "fisicos_totales": base_tot,
            "tripulados_residuales_turno": 2,
        },
        **sens_formula,
        "4_almacen_5n_pool_y_retardo_110m": {
            "carga_5n_eq": alm_5n["total_5n"]["carga_equivalente_pares"],
            "activos_pool_unificado_sin_particion": act_5n_pool,
            "fisicos_pool_con_standby": act_5n_pool + 1,
            "delta_fisicos_pool_vs_base_2_mas_2": (act_5n_pool + 1) - 5,
            "des_pool_3_activos_retardo_120s": {
                "espera_media_s": des_5n_pool_120["espera_media_s"],
                "espera_max_s": des_5n_pool_120["espera_max_s"],
                "backlog_max_misiones": des_5n_pool_120["backlog_max_misiones"],
            },
            "doble_ciclo_30pct_eq": alm_dc["total_5n"]["carga_equivalente_pares"],
            "activos_doble_ciclo_30pct_formula": _activos_por_formula(
                alm_dc["total_5n"]["carga_equivalente_pares"], OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
            ),
            "sin_retornables_en_altura_eq": alm_sin_ret["total_5n"]["carga_equivalente_pares"],
            "activos_sin_retornables_formula": _activos_por_formula(
                alm_sin_ret["total_5n"]["carga_equivalente_pares"], OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
            ),
            "s02_calibrado_75867_eq": eq_s02,
            "margen_s02_75867_eq": margen_s02,
        },
        "5_taller_sin_portacargas_universal_bastidor_vs_bandeja": {
            "al_bastidores_eq": round(al_bast_eq, 4),
            "al_bandejas_eq": round(al_band_eq, 4),
            "al_activos_separados": al_sep_act,
            "fe_bastidores_eq": round(fe_bast_eq, 4),
            "fe_bandejas_eq": round(fe_band_eq, 4),
            "fe_activos_separados": fe_sep_act,
            "delta_activos_al_fe": (al_sep_act + fe_sep_act) - taller_act,
            # Cada tipo de portacargas lleva su propia reserva: cuatro en lugar de dos.
            "delta_fisicos_con_standby_propio": (al_sep_act + fe_sep_act + 4) - (taller_act + 2),
        },
        "6_cul01_pool_teorico_y_sensibilidad_2_4_piezas": {
            "activos_formula_pool_sin_suelo": _activos_por_formula(
                cul_spec.carga_ciclo_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
            ),
            "no_adoptado_sin_contraste": True,
            "sensibilidad_tiempos_2_vs_4": cul_sens_tiempos,
            "refuerzo_dedicado_1_2_2_1": {
                "activos_cul01": 8,
                "fisicos_cul01_con_1_standby": 9,
                "delta_fisicos_vs_base": 2,
                "utilizacion_entrada_cul_a_pct": cul_ref_u["reparto_local"]["ESP-CUL-A-IN_a_CUL-A"][
                    "utilizacion_ventana_pct"
                ],
                "utilizacion_salida_cul_a_pct": cul_ref_u["reparto_local"]["CUL-A_a_ESP-CUL-A-OUT"][
                    "utilizacion_ventana_pct"
                ],
            },
        },
        "7_opcion_op_in_cabecera_este": analisis_corredores["opcion_punto_transferencia_op_in_cabecera_este"],
        "8_standby_compartido_fe_y_termico": {
            "standby_totales": 4,
            "fisicos_totales": base_tot - 1,
            "delta_fisicos_vs_base": -1,
        },
        "9_tripulado_residual_3_conductores": {
            "conductores_turno": 3,
            "delta_conductores_turno_vs_base": 1,
        },
        "10_retorno_interior_vacio_sin_od": analisis_corredores["retorno_interior_vacio_sin_od_en_matriz"],
        "11_termico_tiempo_transferencia_60s": {
            "maniobra_s_por_extremo": 60.0,
            "carga_eq": eq_ter_60,
            "activos_requeridos": _activos_por_formula(
                eq_ter_60, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
            ),
        },
    }


def calcular() -> dict:
    """Calcula el dimensionado completo de la intralogística automatizada en U-45-COM."""
    encaje_com = datos.load(ENCAJE_COMERCIAL)
    encaje_esp = datos.load(ENCAJE_ESPACIAL)
    reparto_local = datos.load(REPARTO_LOCAL)
    dim = datos.load(DIMENSIONADO)
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    sup03 = datos.load(METODO_SUP03)
    alm_prelim = datos.load(ALMACENAMIENTO_PRELIM)["politica_entrada_y_retornables"]
    reserva = datos.load(RESERVA_CIERRE)

    matriz_od = encaje_esp["intralogistica_y_distancias"]["matriz_origen_destino"]
    huecos_min = {
        a["id"]: int(a["demanda_bastidores"]) for a in encaje_esp["programa_espacial"]["almacenes"]
    }
    apertura_h = float(dim["horas_nominales_base"])
    buenas_fam = int(rend["buenas_por_familia"])
    entradas_fam = int(rend["entradas_planificadas_por_familia"])
    familias = int(rend["familias"])
    bast_in_fam = math.ceil(entradas_fam / int(alm_prelim["piezas_por_bastidor_preformas"]))
    bast_out_fam = math.ceil(buenas_fam / int(alm_prelim["piezas_por_bastidor_final"]))
    bast_in_total = familias * bast_in_fam
    bast_out_total = familias * bast_out_fam
    dias_laborables = next(
        int(e["jornadas_entrega"]) for e in reserva["escenarios"] if e["escenario"] == "ENTREGAS_INTERRUMPIDAS"
    )

    prog_com = encaje_com["programa_comercial"]
    cesta_termica_pz = int(prog_com["wip_cig_2b_piezas"]) // int(prog_com["wip_cig_2b_plazas_cesta"])
    masa_ciguenal_kg = float(sup03["torno_op20"]["cargador_definido"]["masa_forja_kg"])
    masa_neta_cesta_kg = round(cesta_termica_pz * masa_ciguenal_kg, 2)
    tara_max_cesta_kg = round(LIMITE_BRUTO_HORNO_OP80_KG - masa_neta_cesta_kg, 2)

    flujos_medidos = _medir_flujos_u45(encaje_com, matriz_od, apertura_h)
    analisis_corredores = _analizar_corredores_y_opcion_op_in(
        encaje_com, flujos_medidos, apertura_h, bast_in_fam
    )
    alm_5n = _calcular_almacen_5n(prog_com, huecos_min, apertura_h, bast_in_total, bast_out_total)
    reval_cul01 = encaje_com["layouts"]["U-45"]["revalidacion_local_cul01"]

    specs, desglose_cargas = _construir_especificaciones(
        flujos_medidos, alm_5n, reval_cul01, apertura_h, entradas_fam
    )
    verificacion_des_subflotas = {
        s.id: (
            _simular_5n_dos_zonas_des(alm_5n, apertura_h)
            if s.id == "ALM_5N_RETRACTIL"
            else _correr_casos_des(s, apertura_h)
        )
        for s in specs
    }
    verificacion_cul01_6_enlaces = _simular_cul01_6_enlaces_des(
        encaje_com, reval_cul01, apertura_h
    )
    verificacion_trafico_y_averias = _simular_trafico_y_averias_des(
        encaje_com, flujos_medidos, specs, apertura_h
    )
    contraste_nucleo = _verificar_motor_manutencion_u45(encaje_com, matriz_od, specs)
    reconciliacion_calidad = _reconciliar_calidad_sup03(encaje_com, sup03, apertura_h)
    residual = _evaluar_residual_tripulado(
        flujos_medidos, reconciliacion_calidad, apertura_h, dias_laborables
    )
    sensibilidades = _construir_sensibilidades(
        specs,
        alm_5n,
        flujos_medidos,
        encaje_com,
        matriz_od,
        reparto_local,
        analisis_corredores,
        huecos_min,
        apertura_h,
        bast_in_total,
        bast_out_total,
    )

    activos_tot = sum(s.activos for s in specs)
    standby_tot = sum(s.standby for s in specs)
    fisicos_tot = activos_tot + standby_tot
    medios_mant_tot = fisicos_tot + residual["dotacion_residual_base_por_turno"]

    subflotas_resumen = [
        {
            "id": s.id,
            "carga_ciclos_rjeb_eq": s.carga_ciclo_eq,
            "viajes_anuales": s.viajes_anuales,
            "ciclo_medio_s": s.ciclo_medio_s,
            "activos_base": s.activos,
            "standby_fisico_n_mas_1": s.standby,
            "parque_fisico_total": s.activos + s.standby,
            "utilizacion_ciclo_sobre_activos_pct": round(100.0 * s.carga_ciclo_eq / s.activos, 2),
            "utilizacion_sobre_disponibilidad_pct": round(
                100.0 * s.carga_ciclo_eq / (s.activos * DISPONIBILIDAD_TEC_BASE), 2
            ),
            "utilizacion_apilada_sensibilidad_pct": round(
                100.0 * s.carga_ciclo_eq / (s.activos * DISPONIBILIDAD_TEC_BASE * (1.0 - OPORTUNIDAD_CARGA_BASE)),
                2,
            ),
        }
        for s in specs
    ]

    return {
        "estado": "intralogistica_automatizada_u45_dimensionada",
        "parametros_base": {
            "escenario_produccion": "V300000",
            "buenas_por_familia": buenas_fam,
            "entradas_por_familia": entradas_fam,
            "apertura_h_anuales": apertura_h,
            "turnos_dia": 3,
            "velocidad_nave_m_s": VELOCIDAD_NAVE_M_S,
            "velocidad_pasillo_5n_m_s": VELOCIDAD_PASILLO_5N_M_S,
            "maniobra_carga_descarga_supuesta_s": {
                "recogida_agv_taller": RECOGIDA_AGV_S,
                "deposito_agv_taller": DEPOSITO_AGV_S,
                "resto_por_extremo": MANIOBRA_S,
            },
            "carga_oportunidad_li_ion_pct": round(OPORTUNIDAD_CARGA_BASE * 100.0, 1),
            "disponibilidad_tecnica_escenario_pct": round(DISPONIBILIDAD_TEC_BASE * 100.0, 1),
            "tope_utilizacion_operativa_pct": round(TOPE_OCUPACION_BASE * 100.0, 1),
            "factor_capacidad_base_sin_apilar": round(
                _factor_capacidad(OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE), 4
            ),
            "factor_capacidad_sensibilidad_apilado": round(
                _factor_capacidad(OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE, apilar_margenes=True), 4
            ),
            "limite_masa_bastidor_kg": float(alm_prelim["limite_masa_unidad_kg"]),
        },
        "resumen_parque_unico_3_turnos": {
            "subflotas_automatizadas": len(specs),
            "agv_amr_activos_base": activos_tot,
            "agv_amr_standby_fisico": standby_tot,
            "agv_amr_parque_fisico_total": fisicos_tot,
            "carga_total_ciclos_rjeb_eq": round(sum(s.carga_ciclo_eq for s in specs), 4),
            "utilizacion_media_ciclo_sobre_activos_pct": round(
                100.0 * sum(s.carga_ciclo_eq for s in specs) / activos_tot, 2
            ),
            "conductores_tripulados_residuales_por_turno": residual["dotacion_residual_base_por_turno"],
            "equipos_tripulados_residuales_en_servicio": residual["dotacion_residual_base_por_turno"],
            "medios_fisicos_totales_mantenimiento_preventivo": medios_mant_tot,
            "antecedente_linea_tripulado_pares": ANTECEDENTE_PARES_LINEA,
            "antecedente_conductores_turno_tripulado": residual[
                "contraste_frente_a_escenario_tripulado_anterior"
            ]["conductores_turno_tripulado_anterior"],
            "reduccion_conductores_turno": residual[
                "contraste_frente_a_escenario_tripulado_anterior"
            ]["reduccion_puestos_turno"],
        },
        "subflotas_agv_amr": subflotas_resumen,
        "detalle_termico_op80": {
            "piezas_cesta": cesta_termica_pz,
            "masa_neta_cesta_kg": masa_neta_cesta_kg,
            "tara_maxima_cesta_kg": tara_max_cesta_kg,
            "limite_bruto_horno_kg": LIMITE_BRUTO_HORNO_OP80_KG,
            "tiempo_transferencia_supuesto_s": {"recogida_s": MANIOBRA_S, "deposito_s": MANIOBRA_S},
        },
        "desglose_cargas_y_flujos_u45": {
            "resumen_comparativo_vs_contraste_linea": desglose_cargas,
            "analisis_corredores_y_opcion_op_in": analisis_corredores,
            "almacenes_5n": alm_5n,
            "flujos_od_medidos": flujos_medidos,
        },
        "verificacion_des": {
            "alcance_y_aproximaciones": {
                "promesa_continuidad_retirada": True,
                "buffers_fisicos_validados": False,
                "incluye_cul01_6_enlaces_y_cruces": True,
                "soportes_2pz_y_esp_limitan_despacho": True,
                "crn_semillas_identicas": True,
                "cruce_08_mapeado_y_ensayado": True,
                "acoplamiento_buffers_paro_maquina": True,
            },
            "subflotas_3_turnos_720h": verificacion_des_subflotas,
            "cul01_6_enlaces_acoplados": verificacion_cul01_6_enlaces,
            "trafico_8_cruces_relevo_y_averias": verificacion_trafico_y_averias,
            "contraste_nucleo_motor_manutencion": contraste_nucleo,
        },
        "operacion_tripulada_residual": residual,
        "mantenimiento_manutencion": {
            "medios_agv_amr": fisicos_tot,
            "medios_tripulados_residuales": residual["dotacion_residual_base_por_turno"],
            "medios_totales": medios_mant_tot,
            "horas_lv_por_medio_anuales": PREVENTIVO_MANUT_LV_H_UD,
            "horas_fuera_turno_por_medio_anuales": PREVENTIVO_MANUT_FUERA_H_UD,
            "horas_lv_anuales": round(medios_mant_tot * PREVENTIVO_MANUT_LV_H_UD, 1),
            "horas_fuera_turno_anuales": round(medios_mant_tot * PREVENTIVO_MANUT_FUERA_H_UD, 1),
            "horas_totales_anuales": round(
                medios_mant_tot * (PREVENTIVO_MANUT_LV_H_UD + PREVENTIVO_MANUT_FUERA_H_UD), 1
            ),
        },
        "sensibilidades": sensibilidades,
    }


def main() -> None:
    """Calcula y guarda en SQLite el dimensionado de intralogística automatizada en U-45."""
    res = calcular()
    datos.save(DESTINO, res, ensure_ascii=False, indent=2)
    r = res["resumen_parque_unico_3_turnos"]
    print(
        f"Guardado {DESTINO} | AGV/AMR: {r['agv_amr_activos_base']} activos + "
        f"{r['agv_amr_standby_fisico']} standby = {r['agv_amr_parque_fisico_total']} físicos | "
        f"Tripulados residuales/turno: {r['conductores_tripulados_residuales_por_turno']} "
        f"(ahorro {r['reduccion_conductores_turno']} puestos/turno vs {r['antecedente_conductores_turno_tripulado']})"
    )


if __name__ == "__main__":
    main()
