"""Dimensiona y verifica por flujo y DES la intralogística automatizada (AGV/AMR) en U-45-COM.

Reutiliza el grafo ortogonal de U-45-COM, la matriz O-D de encaje-espacial-iu,
el contraste simétrico de manutención, la revalidación local de CUL-01, la
auditoría de SUP-03 y la jornada punta de muelles para justificar:
- 5 subflotas AGV/AMR no intercambiables (almacén 5N en par de colas ENT+PT,
  taller Al, taller Fe, térmico OP-80, CUL-01),
- carga flexible de oportunidad Li-ion (Selmair et al., 2019) sin doble
  descuento dentro del margen de ociosidad (A * min(0,85, 1 - p_carga)),
- disponibilidad técnica y capacidad dinámica (Dilefeld et al., 2024),
- cota analítica por ciclos sin tráfico ni carga (Rjeb et al., 2021),
- reserva física (standby N+1) por subflota verificada en reducción de colas,
- operación tripulada residual por simultaneidad de muelles sin doble conteo.

Publica `data/fabricacion/resultados/intralogistica-automatizada-u45.json` en SQLite.
"""

from __future__ import annotations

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
    ENFRIAMIENTO_BASE_S,
    PUESTOS,
    WIP_COM,
    _capacidad_wip,
    _configuracion_comercial,
    _parametros_layout,
)
from motor_manutencion import MotorManutencion, Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"

ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"
ENCAJE_ESPACIAL = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
CONTRASTE_MANUT = "data/fabricacion/resultados/contraste-manutencion-comercial-iu.json"
REPARTO_LOCAL = "data/distribucion-planta/resultados/reparto-local-culata.json"
DIMENSIONADO = "data/fabricacion/resultados/balance-tapa.json"
RENDIMIENTO = "data/fabricacion/fuentes/rendimiento-produccion.json"
METODO_SUP03 = "data/fabricacion/resultados/metodo-humano-sup03.json"

VELOCIDAD_NAVE_M_S = 1.5
VELOCIDAD_PASILLO_5N_M_S = 1.2
MANIOBRA_S = 15.0  # Tiempo genérico de transferencia supuesto (no medido OEM)
TIEMPO_CICLO_VERTICAL_5N_S = 40.0

OPORTUNIDAD_CARGA_BASE = 0.10
DISPONIBILIDAD_TEC_BASE = 0.98
TOPE_OCUPACION_BASE = 0.85

DIAS_LABORABLES_ANO = 235
HORAS_MUELLES_IN_TRUCK_MIN = 55.0
HORAS_MUELLES_OUT_TRUCK_MIN = 45.0
TRUCKS_IN_PUNTA_DIA = 15
TRUCKS_OUT_PUNTA_DIA = 15

# Masas, capacidades y restricciones físicas de U-45-COM
CESTA_TERMICA_PIEZAS = 36
MASA_CIGUENAL_PREFORMA_KG = 30.413
MASA_NETA_CESTA_TERMICA_KG = round(CESTA_TERMICA_PIEZAS * MASA_CIGUENAL_PREFORMA_KG, 2)
LIMITE_BRUTO_HORNO_OP80_KG = 1500.0
TARA_MAX_CESTA_TERMICA_KG = round(
    LIMITE_BRUTO_HORNO_OP80_KG - MASA_NETA_CESTA_TERMICA_KG, 2
)
BASTIDOR_MASA_BRUTA_DISENO_KG = 1000.0
CENTRO_CARGA_HIPOTESIS_MM = 600
HUECOS_MIN_ALM_ENT = 1251
HUECOS_MIN_ALM_PT = 4821
P_AND_D_HUECOS_NIVEL1_POR_ALMACEN = 4
RETARDO_ACTIVACION_5N_110M_S = 120.0  # ~110 m entre ALM-ENT y ALM-PT a 1,2 m/s + enlace

# Hipótesis existente de preventivo (simular_cobertura_turno_u45.py); correctivo AGV sin tasas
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
FLUJOS_MUELLES_DIRECTOS = frozenset({"S-01", "S-02"})
FLUJOS_RESIDUOS = frozenset({"W-01", "W-02", "W-03A", "W-03B"})
FLUJOS_CALIDAD_MUESTREO = frozenset(
    {"Q-S-TAP-CMM", "Q-S-TAP-EXT", "Q-S-CUL", "Q-S-CIG-120", "Q-S-CIG-140"}
)

FUENTES_EXTERIORES = [
    {
        "id": "SELMAIR-2019-BMW",
        "referencia": (
            "Selmair et al. (2019), §§3-4 — Scheduling charging operations of "
            "autonomous AGVs in automotive in-house logistics"
        ),
        "url": "http://max.selmair.de/pdf/Selmair%20et%20al%202019%20-%20Scheduling%20charging%20operations%20of%20autonomous%20AGVs%20in%20automotive%20in-house%20logistics.pdf",
        "rol": "Precedente de carga flexible de oportunidad para AGV en automoción.",
    },
    {
        "id": "DILEFELD-2024-LORE",
        "referencia": "Dilefeld et al. (2024/2025), §§3, 5, 6",
        "url": "https://doi.org/10.1108/lore-12-2024-0017",
        "rol": "Disponibilidad técnica y reserva dinámica de capacidad en flotas AGV/AMR.",
    },
    {
        "id": "RJEB-2021-HAL",
        "referencia": "Rjeb et al. (2021), §§2.1-2.2",
        "url": "https://hal.science/hal-03171181/document",
        "rol": "Cota analítica inferior por tiempos de ciclo sin tráfico, bloqueos ni recarga.",
    },
    {
        "id": "INSST-NTP-714",
        "referencia": "INSST NTP 714 + RD 486/1997 + RD 1215/1997 + ISO 3691-4",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669",
        "rol": "Marco de seguridad de circulación. La velocidad efectiva de 1,5 m/s es un supuesto de cálculo.",
    },
    {
        "id": "UNE-EN-15620",
        "referencia": "UNE-EN 15620:2022 + UNE-EN 15635:2010 + UNE-EN 1398:2010",
        "url": "https://www.en.une.org/",
        "rol": "Holguras en estantería selectiva 5N (pasillo 3,60 m >= Ast + 200 mm) y rampas de muelle.",
    },
]


@dataclass(frozen=True)
class SubflotaSpec:
    """Especificación de una subflota AGV/AMR no intercambiable."""

    id: str
    titulo: str
    tipo_vehiculo: str
    activos: int
    standby: int
    carga_ciclo_eq: float
    viajes_anuales: int
    ciclo_medio_s: float
    cv_ciclo: float
    restriccion_u45: str
    interfaz_fisica: str
    criterio_asignacion: str


def _factor_capacidad_base(
    carga_pct: float, disp: float, tope: float = TOPE_OCUPACION_BASE
) -> float:
    """Factor neto sin apilar recarga dentro del margen de ociosidad (A * min(tope, 1 - p_carga))."""
    return disp * min(tope, 1.0 - carga_pct)


def _factor_capacidad_apilado(
    carga_pct: float, disp: float, tope: float = TOPE_OCUPACION_BASE
) -> float:
    """Factor de sensibilidad con márgenes separados (A * tope * (1 - p_carga))."""
    return disp * tope * (1.0 - carga_pct)


def _activos_por_formula(
    eq: float,
    carga_pct: float,
    disp: float,
    *,
    apilar_margenes: bool = False,
    tope: float = TOPE_OCUPACION_BASE,
    minimo: int = 1,
) -> int:
    """Calcula activos por fórmula sin suelos ocultos."""
    factor = (
        _factor_capacidad_apilado(carga_pct, disp, tope)
        if apilar_margenes
        else _factor_capacidad_base(carga_pct, disp, tope)
    )
    return max(minimo, math.ceil(eq / factor))


def _mapear_nodo_u45(nodo: str, es_origen: bool, flujo_id: str) -> str:
    """Resuelve nodos agrupados de matriz O-D sobre el grafo de U-45-COM."""
    if nodo == "CUL-01":
        return "CUL-01-CIERRES" if (es_origen and flujo_id != "W-01") else "CUL-01-BRUTO"
    return nodo


def _medir_flujos_u45(
    encaje_com: dict,
    matriz_od: list[dict],
    apertura_h: float,
    *,
    maniobra_s: float = MANIOBRA_S,
) -> list[dict]:
    """Mide distancias y carga analítica de ciclo (Rjeb) de todos los flujos O-D sobre U-45-COM."""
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
        t_ciclo = round((d_ida + d_ret) / VELOCIDAD_NAVE_M_S + 2.0 * maniobra_s, 3)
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
        a
        for a in items
        if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19
    ]
    lines = [(a["id"], _aisle_centerline(a), a) for a in veh_aisles]
    points_per_aisle: dict[str, set[tuple[float, float]]] = {
        a["id"]: set() for a in veh_aisles
    }
    cross_edges = _build_aisle_crossings(lines, points_per_aisle)
    blocks = [r for r in items if r["categoria"] != "aisle"]
    block_ports_by_id = _attach_block_ports(
        blocks, lines, points_per_aisle, layout["id"]
    )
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
    dist = {sp: 0.0 for sp in s_ports}
    prev: dict[tuple[float, float], tuple[float, float] | None] = {
        sp: None for sp in s_ports
    }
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
    pasillos = []
    for u, v in pairwise(path):
        comunes = {
            aid
            for aid, pts in points_per_aisle.items()
            if u in pts and v in pts
        }
        if comunes:
            pasillos.extend(sorted(comunes))
    ys = [p[1] for p in path]
    return {
        "distancia_min_m": _r2(dist[best_dp]),
        "y_min_m": min(ys),
        "y_max_m": max(ys),
        "pasillos": list(dict.fromkeys(pasillos)),
    }


def _analizar_corredores_y_opcion_op_in(
    encaje_com: dict,
    flujos_medidos: list[dict],
    apertura_h: float,
) -> dict:
    """Verifica no segregación por y, traza corredores comunes y evalúa cabecera Este de OP-IN."""
    layout = encaje_com["layouts"]["U-45"]["layout"]
    graph, bay_ports, lines, points_per_aisle, cross_edges, gate_edges = (
        _construir_grafo_detalle(layout)
    )
    por_id = {f["id"]: f for f in flujos_medidos}
    dist_fn = build_aisle_graph_and_distances(layout)["distancia_fn"]

    trazas = {}
    corredores_al: set[str] = set()
    corredores_fe: set[str] = set()
    for fid in sorted(FLUJOS_AL_TALLER | FLUJOS_FE_TALLER | FLUJOS_TERMICO):
        fila = por_id[fid]
        o = _mapear_nodo_u45(fila["origen"], True, fid)
        d = _mapear_nodo_u45(fila["destino"], False, fid)
        tr = _trazar_ruta_corta(graph, bay_ports, points_per_aisle, o, d)
        trazas[fid] = tr
        if fid in FLUJOS_AL_TALLER:
            corredores_al.update(tr["pasillos"])
        else:
            corredores_fe.update(tr["pasillos"])

    comunes = sorted(corredores_al & corredores_fe)
    y_max_al = max(trazas[f]["y_max_m"] for f in FLUJOS_AL_TALLER)
    y_min_fe = min(trazas[f]["y_min_m"] for f in FLUJOS_FE_TALLER | FLUJOS_TERMICO)

    # Opción en layout fijo: punto de transferencia en extremo accesible Este de OP-IN
    # OP-IN ocupa x=0..42,0 m, y=76,4..88,4 m; TRUNK-MID1 ocupa x=42,4..47,4 m (eje x=44,9 m)
    op_in_el = next(e for e in layout["elementos"] if e["id"] == "SUP-01-07-OP-IN")
    trunk_mid1_el = next(e for e in layout["elementos"] if e["id"] == "TRUNK-MID1")
    brecha_este_m = round(
        trunk_mid1_el["x_m"] - (op_in_el["x_m"] + op_in_el["ancho_m"]), 2
    )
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
        wd = sum(
            (dw / dst_sum) * min(dist_opt_map[dp] for dp in d_ports if dp in dist_opt_map)
            for d_ports, dw in dst_list
        )
        return _r2(wd)

    d_l01_base = por_id["L-01"]["distancia_ida_u45_m"]
    d_l03a_base = por_id["L-03A"]["distancia_ida_u45_m"]
    d_l01_este = _dist_desde_este("REC-AL")
    d_l03a_este = _dist_desde_este("OP-10")
    ahorro_l01_eq = round(
        50578 * (2.0 * (d_l01_base - d_l01_este) / VELOCIDAD_NAVE_M_S) / 3600.0 / apertura_h,
        4,
    )
    ahorro_l03a_eq = round(
        25289 * (2.0 * (d_l03a_base - d_l03a_este) / VELOCIDAD_NAVE_M_S) / 3600.0 / apertura_h,
        4,
    )

    # Retorno interior de bastidores vacíos sin arco O-D en matriz
    pares_vacios_lin = (
        ("Al_CUL", "CUL-01-BRUTO", "CUL-04", 25289),
        ("Al_TAP", "TAP-01", "TAP-04", 25289),
        ("Fe_CIG", "WIP-CIG-1", "OP-140", 25289),
    )
    retorno_interior_detalle = {}
    for clave, ori, dst, viajes in pares_vacios_lin:
        d_m = round(float(dist_fn(ori, dst)), 2)
        t_c = round((2.0 * d_m) / VELOCIDAD_NAVE_M_S + 2.0 * MANIOBRA_S, 2)
        h_ano = round(viajes * t_c / 3600.0, 2)
        retorno_interior_detalle[clave] = {
            "tramo": f"{ori} -> {dst}",
            "viajes_anuales": viajes,
            "distancia_ida_m": d_m,
            "horas_anuales_si_dedicado": h_ano,
            "carga_eq_si_dedicado": round(h_ano / apertura_h, 4),
        }

    return {
        "segregacion_por_y_valida": False,
        "evidencia_no_segregacion": {
            "y_max_flujos_al_m": y_max_al,
            "y_min_flujos_fe_m": y_min_fe,
            "corredores_comunes_al_fe": comunes,
            "flujos_al_en_zona_norte": [
                f
                for f in sorted(FLUJOS_AL_TALLER)
                if trazas[f]["y_max_m"] >= 82.5
            ],
            "flujos_fe_en_zona_sur_u_oeste": [
                f
                for f in sorted(FLUJOS_FE_TALLER | FLUJOS_TERMICO)
                if trazas[f]["y_min_m"] <= 87.5
            ],
            "fondo_saco_trunk_div_w": {
                "pasillo": "TRUNK-DIV-W (y=71,4..76,4 m, x=0..66,6 m, fondo de saco oeste)",
                "flujos_que_lo_atraviesan": [
                    f
                    for f in sorted(trazas)
                    if "TRUNK-DIV-W" in trazas[f]["pasillos"]
                ],
            },
        },
        "gestion_comun_trafico_y_contenedores_protegidos": {
            "trafico_compartido": (
                "En U-45-COM los tramos comunes TRUNK-SEP-FE (y=85,0 m), TRUNK-MID1 (x=44,9 m), "
                "TRUNK-MID2 (x=69,1 m) y TRUNK-DIV-W (fondo de saco 42,4 m) operan bajo control común "
                "FMS/RCS con reserva de cantón en cruces CR-U-COM-02/03 y exclusión mutua de sentido "
                "único dentro del fondo de saco TRUNK-DIV-W."
            ),
            "contenedores_protegidos": (
                "La separación físico-química Al/Fe se mantiene por subflotas no intercambiables y "
                "portacargas cerrados/dedicados (bandejas y bastidores Al frente a cunas no abrasivas "
                "y bastidores Fe, más contenedores de viruta/CBN segregados), sin compartir superficies de contacto."
            ),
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
            "efecto_operativo": (
                "Habilitar transferencia en la cabecera Este de OP-IN hacia TRUNK-MID1 (x=42,0..42,4 m) "
                "saca L-01 y L-03A del fondo de saco TRUNK-DIV-W y del cruce CR-U-COM-02, enviando "
                "Al hacia el Sur (REC-AL) y Fe hacia el Norte (OP-10) dentro del layout fijo."
            ),
        },
        "retorno_interior_vacio_sin_od_en_matriz": {
            "alcance": (
                "Si los bastidores vaciados en cabecera de línea no retornan aprovechando la vuelta "
                "de L-04/L-05/L-06 sino como traslados propios hacia final de línea (CUL-04/TAP-04/OP-140), "
                "se genera carga adicional no incluida en matriz_origen_destino."
            ),
            "por_familia": retorno_interior_detalle,
            "total_al_eq_si_dedicado": round(
                retorno_interior_detalle["Al_CUL"]["carga_eq_si_dedicado"]
                + retorno_interior_detalle["Al_TAP"]["carga_eq_si_dedicado"],
                4,
            ),
            "total_fe_eq_si_dedicado": retorno_interior_detalle["Fe_CIG"][
                "carga_eq_si_dedicado"
            ],
        },
    }


def _calcular_almacen_5n(
    prog_com: dict,
    apertura_h: float,
    *,
    factor_doble_ciclo: float = 1.0,
    incluir_retornables_en_altura: bool = True,
    viajes_vacios_ent: int = 75000,
) -> dict:
    """Calcula ciclos 5N (3,60 m, h23=7,20 m) distinguiendo interfaz Este taller vs muelle y capacidad nivel 1."""
    ent = prog_com["alm_ent"]
    pt = prog_com["alm_pt"]

    # En ALM-ENT y ALM-PT los pasillos longitudinales (3,60 m) siguen lados_m[0] (Eje X)
    # y los dos pasillos transversales cierran Oeste y Este (eje Y):
    # - Interfaz muelle (paso directo 2,0 m en OP-IN/OP-OUT): d_muelle = lados_m[1]/2 + lados_m[0]/4
    # - Interfaz Este taller (TRUNK-MID1 / TRUNK-MID2 en testero Este): d_este = lados_m[0]/2 + lados_m[1]/4
    d_ent_muelle_m = round(ent["lados_m"][1] / 2.0 + ent["lados_m"][0] / 4.0, 2)
    d_ent_taller_m = round(ent["lados_m"][0] / 2.0 + ent["lados_m"][1] / 4.0, 2)
    d_pt_muelle_m = round(pt["lados_m"][1] / 2.0 + pt["lados_m"][0] / 4.0, 2)
    d_pt_taller_m = round(pt["lados_m"][0] / 2.0 + pt["lados_m"][1] / 4.0, 2)

    def _ciclo(dist_m: float) -> float:
        return round((2.0 * dist_m) / VELOCIDAD_PASILLO_5N_M_S + TIEMPO_CICLO_VERTICAL_5N_S, 2)

    t_ent_muelle_s = _ciclo(d_ent_muelle_m)
    t_ent_taller_s = _ciclo(d_ent_taller_m)
    t_pt_muelle_s = _ciclo(d_pt_muelle_m)
    t_pt_taller_s = _ciclo(d_pt_taller_m)

    # ALM-ENT: preformas (L-02/L-03B + L-04/05/06) entran y salen por frente Este (TRUNK-MID1);
    # vacíos S-02 (1:1 en matriz = 75.000) se cuentan UNA sola vez vía interfaz muelle OP-IN.
    ciclos_ent_preformas = 2 * (3 * 25289)
    ciclos_ent_vacios = (2 * viajes_vacios_ent) if incluir_retornables_en_altura else 0
    ciclos_ent_ef = round((ciclos_ent_preformas + ciclos_ent_vacios) * factor_doble_ciclo)
    h_ent_preformas = (ciclos_ent_preformas * factor_doble_ciclo) * t_ent_taller_s / 3600.0
    h_ent_vacios = (ciclos_ent_vacios * factor_doble_ciclo) * t_ent_muelle_s / 3600.0
    h_ent = round(h_ent_preformas + h_ent_vacios, 2)
    t_ent_pond_s = round(h_ent * 3600.0 / ciclos_ent_ef, 2)

    # ALM-PT: entradas (C-05/T-05/G-15) por frente Este (TRUNK-MID2); salidas (S-01) por muelle OP-OUT.
    ciclos_pt_taller = 3 * 25000
    ciclos_pt_muelle = 3 * 25000
    ciclos_pt_ef = round((ciclos_pt_taller + ciclos_pt_muelle) * factor_doble_ciclo)
    h_pt = round(
        (
            ciclos_pt_taller * factor_doble_ciclo * t_pt_taller_s
            + ciclos_pt_muelle * factor_doble_ciclo * t_pt_muelle_s
        )
        / 3600.0,
        2,
    )
    t_pt_pond_s = round(h_pt * 3600.0 / ciclos_pt_ef, 2)

    eq_ent = round(h_ent / apertura_h, 4)
    eq_pt = round(h_pt / apertura_h, 4)

    cap_ent = int(ent["capacidad_bastidores"])
    cap_pt = int(pt["capacidad_bastidores"])
    margen_ent = cap_ent - HUECOS_MIN_ALM_ENT
    margen_pt = cap_pt - HUECOS_MIN_ALM_PT

    return {
        "alm_ent": {
            "dimensiones_m": ent["lados_m"],
            "capacidad_bastidores": cap_ent,
            "huecos_minimos_requeridos": HUECOS_MIN_ALM_ENT,
            "margen_huecos_sobre_minimo": margen_ent,
            "huecos_nivel_1": cap_ent // 5,
            "huecos_nivel_1_pd_propuestos": P_AND_D_HUECOS_NIVEL1_POR_ALMACEN,
            "huecos_netos_tras_pd_nivel1": cap_ent - P_AND_D_HUECOS_NIVEL1_POR_ALMACEN,
            "conserva_minimo_tras_pd": (cap_ent - P_AND_D_HUECOS_NIVEL1_POR_ALMACEN)
            >= HUECOS_MIN_ALM_ENT,
            "pasillos_longitudinales_3_6m": ent["pasillos_longitudinales"],
            "distancia_media_muelle_m": d_ent_muelle_m,
            "distancia_media_este_taller_m": d_ent_taller_m,
            "ciclo_simple_muelle_s": t_ent_muelle_s,
            "ciclo_simple_este_taller_s": t_ent_taller_s,
            "ciclo_ponderado_s": t_ent_pond_s,
            "ciclos_preformas_ano": ciclos_ent_preformas,
            "ciclos_retornables_ano": ciclos_ent_vacios,
            "ciclos_efectivos_ano": ciclos_ent_ef,
            "horas_anuales": h_ent,
            "carga_equivalente_pares": eq_ent,
        },
        "alm_pt": {
            "dimensiones_m": pt["lados_m"],
            "capacidad_bastidores": cap_pt,
            "huecos_minimos_requeridos": HUECOS_MIN_ALM_PT,
            "margen_huecos_sobre_minimo": margen_pt,
            "huecos_nivel_1": cap_pt // 5,
            "huecos_nivel_1_pd_propuestos": P_AND_D_HUECOS_NIVEL1_POR_ALMACEN,
            "huecos_netos_tras_pd_nivel1": cap_pt - P_AND_D_HUECOS_NIVEL1_POR_ALMACEN,
            "conserva_minimo_tras_pd": (cap_pt - P_AND_D_HUECOS_NIVEL1_POR_ALMACEN)
            >= HUECOS_MIN_ALM_PT,
            "pasillos_longitudinales_3_6m": pt["pasillos_longitudinales"],
            "distancia_media_muelle_m": d_pt_muelle_m,
            "distancia_media_este_taller_m": d_pt_taller_m,
            "ciclo_simple_muelle_s": t_pt_muelle_s,
            "ciclo_simple_este_taller_s": t_pt_taller_s,
            "ciclo_ponderado_s": t_pt_pond_s,
            "ciclos_efectivos_ano": ciclos_pt_ef,
            "horas_anuales": h_pt,
            "carga_equivalente_pares": eq_pt,
        },
        "calibracion_vacios_s02_75000_vs_75867": {
            "s02_matriz_anual": viajes_vacios_ent,
            "in_preformas_anual": 3 * 25289,
            "diferencia_bastidores_ano": 3 * 25289 - viajes_vacios_ent,
            "hipotesis": (
                "S-02 (75.000/año) coincide 1:1 con S-01 (300.000 buenas/12) y se contabiliza "
                "una sola vez en ALM-ENT; los +867 bastidores/año frente a entradas con rechazo "
                "(75.867 = 3 x 25.289) suponen +1,16 % y quedan cubiertos como margen."
            ),
        },
        "total_5n": {
            "ciclos_efectivos_ano": ciclos_ent_ef + ciclos_pt_ef,
            "horas_anuales": round(h_ent + h_pt, 2),
            "carga_equivalente_pares": round(eq_ent + eq_pt, 4),
            "ciclo_medio_ponderado_s": round(
                (h_ent + h_pt) * 3600.0 / (ciclos_ent_ef + ciclos_pt_ef), 2
            ),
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
    umbral_carga_s = (
        dur_carga_s / max(1e-6, ratio_recarga) if carga_oportunidad_pct > 0 else math.inf
    )

    rng_llegadas = random.Random(seed)
    rng_servicio = random.Random(seed + 1_000_000)
    llegadas: list[float] = []
    t = 0.0
    dt_medio = 1.0 / tasa_llegada_s
    while True:
        dt = max(1.0, rng_llegadas.gauss(dt_medio, 0.15 * dt_medio))
        t += dt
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
            dur = max(
                5.0,
                rng_servicio.gauss(spec.ciclo_medio_s, spec.cv_ciclo * spec.ciclo_medio_s),
            )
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
    util_efectiva_pct = 100.0 * (trabajo_total_s + carga_total_s) / (n_fisico * horizonte_s)
    return {
        "misiones": len(llegadas),
        "misiones_reserva": misiones_reserva,
        "espera_media_s": sum(esperas) / len(esperas) if esperas else 0.0,
        "espera_p95_s": p95_s,
        "espera_max_s": max(esperas) if esperas else 0.0,
        "backlog_max_misiones": backlog_max,
        "misiones_ventana_baja": len(esperas_ventana),
        "espera_media_ventana_baja_s": (
            sum(esperas_ventana) / len(esperas_ventana) if esperas_ventana else 0.0
        ),
        "espera_max_ventana_baja_s": max(esperas_ventana) if esperas_ventana else 0.0,
        "backlog_max_ventana_baja": backlog_max_ventana,
        "utilizacion_efectiva_parque_pct": util_efectiva_pct,
        "carga_pct_sobre_tiempo_total": 100.0 * carga_total_s / (n_fisico * horizonte_s),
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
    """Simula una subflota en DES continuo a 3 turnos con carga Li-ion por umbral y baja de 1 unidad."""
    n_fisico = spec.activos + (spec.standby if con_standby else 0)
    horizonte_s = horizonte_h * 3600.0
    tasa_llegada_s = spec.viajes_anuales / (apertura_h * 3600.0)
    baja_ini_s = 240.0 * 3600.0
    baja_fin_s = baja_ini_s + baja_prolongada_h * 3600.0

    resultados_rep = [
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

    n_r = len(resultados_rep)
    salida = {
        "subflota": spec.id,
        "con_standby": con_standby,
        "vehiculos_fisicos": n_fisico,
        "activos_nominales": spec.activos,
        "baja_prolongada_h": baja_prolongada_h,
        "retardo_activacion_reserva_s": retardo_activacion_reserva_s if con_standby and baja_prolongada_h > 0 else 0.0,
        "reserva_excluida_en_operacion_normal": True,
        "misiones_medias_720h": round(sum(r["misiones"] for r in resultados_rep) / n_r, 1),
        "misiones_reserva_media": round(
            sum(r["misiones_reserva"] for r in resultados_rep) / n_r, 1
        ),
        "espera_media_s": round(sum(r["espera_media_s"] for r in resultados_rep) / n_r, 2),
        "espera_p95_s": round(sum(r["espera_p95_s"] for r in resultados_rep) / n_r, 2),
        "espera_max_s": round(max(r["espera_max_s"] for r in resultados_rep), 2),
        "backlog_max_misiones": max(r["backlog_max_misiones"] for r in resultados_rep),
        "utilizacion_efectiva_parque_pct": round(
            sum(r["utilizacion_efectiva_parque_pct"] for r in resultados_rep) / n_r, 2
        ),
        "carga_pct_sobre_tiempo_total": round(
            sum(r["carga_pct_sobre_tiempo_total"] for r in resultados_rep) / n_r, 2
        ),
    }
    if baja_prolongada_h > 0.0:
        salida["ventana_baja_240_264h"] = {
            "misiones_medias": round(
                sum(r["misiones_ventana_baja"] for r in resultados_rep) / n_r, 1
            ),
            "espera_media_s": round(
                sum(r["espera_media_ventana_baja_s"] for r in resultados_rep) / n_r, 2
            ),
            "espera_max_s": round(
                max(r["espera_max_ventana_baja_s"] for r in resultados_rep), 2
            ),
            "backlog_max_misiones": max(
                r["backlog_max_ventana_baja"] for r in resultados_rep
            ),
        }
    return salida


def _simular_5n_dos_zonas_des(alm_5n: dict, apertura_h: float) -> dict:
    """Simula ALM-ENT (2 activos) y ALM-PT (2 activos) en par de colas con standby compartido (+120 s)."""
    ent = alm_5n["alm_ent"]
    pt = alm_5n["alm_pt"]
    spec_ent = SubflotaSpec(
        id="ALM_5N_ENT",
        titulo="Almacén 5N entrada (ALM-ENT)",
        tipo_vehiculo="Retráctil 5N",
        activos=2,
        standby=1,
        carga_ciclo_eq=ent["carga_equivalente_pares"],
        viajes_anuales=ent["ciclos_efectivos_ano"],
        ciclo_medio_s=ent["ciclo_ponderado_s"],
        cv_ciclo=0.18,
        restriccion_u45="",
        interfaz_fisica="",
        criterio_asignacion="",
    )
    spec_pt = SubflotaSpec(
        id="ALM_5N_PT",
        titulo="Almacén 5N terminado (ALM-PT)",
        tipo_vehiculo="Retráctil 5N",
        activos=2,
        standby=1,
        carga_ciclo_eq=pt["carga_equivalente_pares"],
        viajes_anuales=pt["ciclos_efectivos_ano"],
        ciclo_medio_s=pt["ciclo_ponderado_s"],
        cv_ciclo=0.18,
        restriccion_u45="",
        interfaz_fisica="",
        criterio_asignacion="",
    )
    res_ent = {
        "nominal_con_carga_y_disponibilidad": _simular_subflota_des(
            spec_ent,
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=0.0,
            apertura_h=apertura_h,
        ),
        "baja_24h_sin_standby": _simular_subflota_des(
            spec_ent,
            con_standby=False,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=24.0,
            apertura_h=apertura_h,
        ),
        "baja_24h_con_standby_n_mas_1": _simular_subflota_des(
            spec_ent,
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=24.0,
            apertura_h=apertura_h,
            retardo_activacion_reserva_s=RETARDO_ACTIVACION_5N_110M_S,
        ),
    }
    res_pt = {
        "nominal_con_carga_y_disponibilidad": _simular_subflota_des(
            spec_pt,
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=0.0,
            apertura_h=apertura_h,
        ),
        "baja_24h_sin_standby": _simular_subflota_des(
            spec_pt,
            con_standby=False,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=24.0,
            apertura_h=apertura_h,
        ),
        "baja_24h_con_standby_n_mas_1": _simular_subflota_des(
            spec_pt,
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=24.0,
            apertura_h=apertura_h,
            retardo_activacion_reserva_s=RETARDO_ACTIVACION_5N_110M_S,
        ),
    }
    # Consolidado 5N gobernado por la zona más exigida (ALM-ENT) con 4 activos + 1 standby físico común
    consolidado = {}
    for caso_k in (
        "nominal_con_carga_y_disponibilidad",
        "baja_24h_sin_standby",
        "baja_24h_con_standby_n_mas_1",
    ):
        ce = res_ent[caso_k]
        cp = res_pt[caso_k]
        m_tot = round(ce["misiones_medias_720h"] + cp["misiones_medias_720h"], 1)
        # Cada zona se simula con reserva local. El parque comparte una sola, así que no se divide entre 6.
        n_parque = 5 if ce["con_standby"] else 4
        item = {
            "subflota": "ALM_5N_RETRACTIL",
            "modelo_colas": "par_de_colas_2_ENT_mas_2_PT_con_1_standby_comun",
            "con_standby": ce["con_standby"],
            "vehiculos_fisicos": n_parque,
            "activos_nominales": 4,
            "baja_prolongada_h": ce["baja_prolongada_h"],
            "retardo_activacion_reserva_s": ce["retardo_activacion_reserva_s"],
            "reserva_excluida_en_operacion_normal": True,
            "misiones_medias_720h": m_tot,
            "misiones_reserva_media": ce["misiones_reserva_media"],
            "espera_media_s": round(
                (
                    ce["espera_media_s"] * ce["misiones_medias_720h"]
                    + cp["espera_media_s"] * cp["misiones_medias_720h"]
                )
                / m_tot,
                2,
            ),
            "espera_p95_s": max(ce["espera_p95_s"], cp["espera_p95_s"]),
            "espera_max_s": max(ce["espera_max_s"], cp["espera_max_s"]),
            "backlog_max_misiones": max(
                ce["backlog_max_misiones"], cp["backlog_max_misiones"]
            ),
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


def _verificar_motor_manutencion_u45(encaje_com: dict, matriz_od: list[dict]) -> dict:
    """Contraste del núcleo en MotorManutencion (sin L-01, L-03A, C-05, T-05 ni G-15); 0 s = sin bloqueo de máquina."""
    u45 = encaje_com["layouts"]["U-45"]
    caso = det.construir_referencia()
    cfg = _configuracion_comercial(caso)
    dist_cul = [
        0.0,
        u45["geometria_local_cul01"]["distancias_traspaso"]["L1_BRUTO_A"]["borde_a_borde_m"][
            "ida"
        ],
        u45["geometria_local_cul01"]["distancias_traspaso"]["L2_A_CIERRES"]["borde_a_borde_m"][
            "ida"
        ],
    ]
    cadenas_raw, _, traslados = _parametros_layout(
        u45["layout"], dist_cul, matriz_od, caso["intervalo_s"]
    )
    cadenas = {
        k: tuple(
            Tramo(
                **{
                    campo: t[campo]
                    for campo in (
                        "origen",
                        "destino",
                        "grupo",
                        "carga",
                        "ida_s",
                        "retorno_s",
                        "recogida_s",
                        "deposito_s",
                    )
                },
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

    casos_linea = {
        "agv_base_nucleo_3_4_1": {"Al": 3, "Fe": 4, "termico": 1},
        "baja_1_al_sin_standby_2_4_1": {"Al": 2, "Fe": 4, "termico": 1},
        "sensibilidad_margenes_separados_4_4_1": {"Al": 4, "Fe": 4, "termico": 1},
        "baja_1_fe_sin_standby_4_3_1": {"Al": 4, "Fe": 3, "termico": 1},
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
            "utilizacion_pct": {
                k: round(v * 100.0, 2) for k, v in man["flota_utilizacion"].items()
            },
            "bloqueo_maquina_total_s": round(sum(man["bloqueo_s"].values()), 2),
            "espera_sin_medio_total_s": round(
                sum(t["sin_medio_s"] for t in man["tramos"].values()), 1
            ),
        }
    return {
        "alcance_contraste_nucleo": (
            "Contraste exclusivo del núcleo de línea en MotorManutencion (omite entradas L-01/L-03A "
            "y salidas a PT C-05/T-05/G-15, así como tráfico AGV, cruces y recarga). "
            "bloqueo_maquina_total_s = 0 indica ausencia de bloqueo de máquina en ese núcleo, no ausencia de tráfico."
        ),
        "casos": casos_out,
    }


def _construir_especificaciones(
    flujos_medidos: list[dict],
    alm_5n: dict,
    reval_cul01: dict,
    apertura_h: float,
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
    v_cul01 = 6 * 75866
    tc_cul01 = round(eq_cul01 * apertura_h * 3600.0 / v_cul01, 2)

    act_ent = _activos_por_formula(
        alm_5n["alm_ent"]["carga_equivalente_pares"],
        OPORTUNIDAD_CARGA_BASE,
        DISPONIBILIDAD_TEC_BASE,
    )
    act_pt = _activos_por_formula(
        alm_5n["alm_pt"]["carga_equivalente_pares"],
        OPORTUNIDAD_CARGA_BASE,
        DISPONIBILIDAD_TEC_BASE,
    )
    act_al = _activos_por_formula(eq_al, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)
    act_fe = _activos_por_formula(eq_fe, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)
    act_ter = _activos_por_formula(eq_ter, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)

    specs = [
        SubflotaSpec(
            id="ALM_5N_RETRACTIL",
            titulo="Almacenes 5N en dos zonas (ALM-ENT + ALM-PT)",
            tipo_vehiculo=(
                "Candidato condicionado: AGV/AMR retráctil 5N (h23 >= 7,20 m, Ast <= 3,40 m, "
                "placa de capacidad residual >= 1.000 kg al centro de carga real de 600 mm a plena altura, "
                "sin deducir nominal sin ficha)"
            ),
            activos=act_ent + act_pt,
            standby=1,
            carga_ciclo_eq=alm_5n["total_5n"]["carga_equivalente_pares"],
            viajes_anuales=alm_5n["total_5n"]["ciclos_efectivos_ano"],
            ciclo_medio_s=alm_5n["total_5n"]["ciclo_medio_ponderado_s"],
            cv_ciclo=0.18,
            restriccion_u45=(
                "Pasillos interiores 3,60 m (UNE-EN 15620 +200 mm), h23=7,20 m (coronación 8,70 m); "
                "P&D en nivel 1 dentro de línea sin invadir 3,60 m ni TRUNK-MID1/2 ni bajar de 1.251/4.821 huecos; "
                "no transferible con suelo."
            ),
            interfaz_fisica=(
                "Interfaz muelle (paso 2,0 m hacia OP-IN/OP-OUT: 24,80 m ENT / 46,35 m PT) e interfaz Este taller "
                "(TRUNK-MID1/2: 28,30 m ENT / 48,15 m PT); reserva común a ~110 m entre naves (retardo 120 s)."
            ),
            criterio_asignacion=(
                f"Subflota partida en dos zonas sin cola común ({act_ent} ALM-ENT + {act_pt} ALM-PT por fórmula "
                f"sobre 1,2523 y 0,8773 eq.); pool de 3 activos solo en sensibilidad con traslados."
            ),
        ),
        SubflotaSpec(
            id="TALLER_AL_HORIZ",
            titulo="Taller Aluminio horizontal (CUL + TAP)",
            tipo_vehiculo=(
                "AGV/AMR horizontal de carga unitaria (bandeja 4 pz 22-63 kg netos y bastidor 12 pz "
                "<= 1.000 kg brutos de diseño @ 600 mm, con placa residual al centro de carga real)"
            ),
            activos=act_al,
            standby=1,
            carga_ciclo_eq=eq_al,
            viajes_anuales=v_al,
            ciclo_medio_s=tc_al,
            cv_ciclo=0.25,
            restriccion_u45=(
                "Comparte TRUNK-SEP-FE, TRUNK-MID1/2 y fondo de saco TRUNK-DIV-W con gestión común de tráfico "
                "y contenedores cerrados/dedicados Al; pasillos >= 4,2 m y v <= 1,5 m/s (NTP 714)."
            ),
            interfaz_fisica="P&D ALM-ENT/ALM-PT, OP-IN (L-01), REC-AL, mesas/buffers CUL-02/03/04 y TAP-01..04.",
            criterio_asignacion=(
                f"Activado por fórmula sin apilar 10 % carga en 15 % ociosidad (factor 0,8330 -> {act_al} activos; "
                "4 activos en sensibilidad de márgenes separados)."
            ),
        ),
        SubflotaSpec(
            id="TALLER_FE_HORIZ",
            titulo="Taller Acero horizontal (CIG, sin OP-80)",
            tipo_vehiculo=(
                "AGV/AMR horizontal dedicado Fe (cuna no abrasiva tras OP-90 111-122 kg y bastidor 12 pz "
                "<= 1.000 kg brutos de diseño @ 600 mm, con placa residual al centro de carga real)"
            ),
            activos=act_fe,
            standby=1,
            carga_ciclo_eq=eq_fe,
            viajes_anuales=v_fe,
            ciclo_medio_s=tc_fe,
            cv_ciclo=0.22,
            restriccion_u45=(
                "Comparte TRUNK-MID1/2, TRUNK-SEP-FE y TRUNK-DIV-W (L-03A) bajo control FMS y cunas dedicadas Fe; "
                "TRUNK-CIG-M 6,0 m; cruces CR-U-COM-04/06/07/08."
            ),
            interfaz_fisica="OP-10, P&D ALM-ENT/ALM-PT, WIP-CIG-1 (48 pz), OP-20..OP-140 y WIP-CIG-3 (24 pz).",
            criterio_asignacion=f"Activado por fórmula (factor 0,8330 -> {act_fe} activos).",
        ),
        SubflotaSpec(
            id="TERMICO_OP80",
            titulo="Subsistema térmico OP-80 (cesta 36 pz @ 180 °C)",
            tipo_vehiculo=(
                f"AGV pesado de alta temperatura (capacidad residual >= {int(LIMITE_BRUTO_HORNO_OP80_KG)} kg "
                f"brutos al centro de carga real de cesta térmica: {MASA_NETA_CESTA_TERMICA_KG} kg netos + tara "
                f"<= {TARA_MAX_CESTA_TERMICA_KG} kg, sin deducir capacidad nominal sin placa)"
            ),
            activos=act_ter,
            standby=1,
            carga_ciclo_eq=eq_ter,
            viajes_anuales=v_ter,
            ciclo_medio_s=tc_ter,
            cv_ciclo=0.12,
            restriccion_u45=(
                "Horno OP-80 (Nabertherm W 2200/.. A o equiv., 3 uds x 96 kW, cámara 1,00 x 2,25 x 1,00 m, "
                "límite <= 1.500 kg, salida 180 °C); eje térmico WIP-CIG-2A -> OP-80 -> WIP-CIG-2B (60 min, "
                "3 cestas / 40 m²) -> OP-90 sobre TRUNK-CIG-M y TRUNK-SEP-FE; transferencia supuesta 15 s + 15 s."
            ),
            interfaz_fisica="Cargador de hornos OP-80, playa ventilada WIP-CIG-2B y enlace WIP-CIG-2A / OP-90.",
            criterio_asignacion=f"Activado por fórmula ({act_ter} activo).",
        ),
        SubflotaSpec(
            id="CUL01_CELDA",
            titulo="Célula local CUL-01 (4 enlaces bahía + 2 inter-esperas)",
            tipo_vehiculo=(
                "AMR portacunas 4 pz con módulo de transferencia a soporte local 2 pz (0,7 x 0,6 m), "
                "condicionado a contraste mecánico y de tiempos 4 vs 2 piezas"
            ),
            activos=6,
            standby=1,
            carga_ciclo_eq=eq_cul01,
            viajes_anuales=v_cul01,
            ciclo_medio_s=tc_cul01,
            cv_ciclo=0.15,
            restriccion_u45=(
                "Pasillos BR-AL1N..4 de 4,2 m en módulo 8x8 m; carga distribuida condicionada al detalle "
                "(no aparcar 7 AMR en BASE-MAN-CUL 24 m², ya ocupada por 8 cunas vacías = 9,60 m² netos)."
            ),
            interfaz_fisica="Soporte local 2 pz (banda frontal 2,0 m) y 16 cunas cerradas en ESP-CUL-* / BASE-MAN-CUL.",
            criterio_asignacion=(
                "Protección explícita de 6 activos (4 enlaces + 2 inter-esperas de revalidacion_local_cul01): "
                "no se adopta reducción de pool (5 activos por fórmula) sin contrastar interfaz 2/4 pz y soporte."
            ),
        ),
    ]
    desglose_cargas = {
        "al_nucleo_contraste_eq": round(
            sum(
                por_id[i]["carga_equivalente_pares"]
                for i in FLUJOS_AL_TALLER - {"L-01", "C-05", "T-05"}
            ),
            4,
        ),
        "al_frontera_l01_c05_t05_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in ("L-01", "C-05", "T-05")), 4
        ),
        "fe_nucleo_contraste_eq": round(
            sum(
                por_id[i]["carga_equivalente_pares"]
                for i in FLUJOS_FE_TALLER - {"L-03A", "G-15"}
            ),
            4,
        ),
        "fe_frontera_l03a_g15_eq": round(
            sum(por_id[i]["carga_equivalente_pares"] for i in ("L-03A", "G-15")), 4
        ),
        "cul01_inter_esperas_eq": round(sum(u_inter.values()) / 100.0, 4),
        "cul01_locales_bahia_eq": round(sum(u_loc.values()) / 100.0, 4),
        "cul01_pico_enlace_aislado_pct": max(u_loc.values()),
        "cul01_nota_origen_tiempos": (
            "Los tiempos de CUL-01 provienen del antecedente con 6 pares dedicados (1,1,1,1)+2; "
            "no prueban un pool común ni validan la interfaz 4 vs 2 piezas."
        ),
    }
    return specs, desglose_cargas


def _reconciliar_calidad_sup03(
    encaje_com: dict,
    sup03: dict,
    apertura_h: float,
) -> dict:
    """Reconcilia Q-S-* con auditorías de metodo-humano-sup03.json sin afirmar cobertura extra no verificada."""
    dist_fn = build_aisle_graph_and_distances(encaje_com["layouts"]["U-45"]["layout"])[
        "distancia_fn"
    ]
    auds = sup03["laboratorio_sup03"]["auditorias"]
    cmm_tap = next(a for a in auds if a["familia"] == "TAP" and a["equipo"] == "CMM")
    ext_tap = next(
        a for a in auds if a["familia"] == "TAP" and a["equipo"] == "extraccion_ISO_16232_Al"
    )
    cmm_cul = next(a for a in auds if a["familia"] == "CUL" and a["equipo"] == "CMM")
    ext_cul = next(
        a for a in auds if a["familia"] == "CUL" and a["equipo"] == "extraccion_ISO_16232_Al"
    )
    ext_cig = next(
        a for a in auds if a["familia"] == "CIG" and a["equipo"] == "extraccion_ISO_16232_Fe"
    )
    cmm_cig = next(a for a in auds if a["familia"] == "CIG" and a["equipo"] == "CMM")
    met_cig = next(
        a for a in auds if a["familia"] == "CIG" and a["equipo"] == "metalografia_y_dureza"
    )

    tramos_q = [
        ("Q-S-TAP-CMM", "TAP-04", "SUP-03", math.ceil(cmm_tap["muestras_anuales"]), "CMM 1/20"),
        ("Q-S-TAP-EXT", "TAP-03", "SUP-03", math.ceil(ext_tap["muestras_anuales"]), "EXT-AL 1/300"),
        (
            "Q-S-CUL",
            "CUL-04",
            "SUP-03",
            int(cmm_cul["muestras_anuales"]),
            "CMM+Rug 1/20 agrupado en punto CUL-04 (+15.174 si separado)",
        ),
        ("Q-S-CUL-EXT", "CUL-03", "SUP-03", int(ext_cul["muestras_anuales"]), "EXT-AL 1/300 x 4 lavadoras"),
        ("Q-S-CIG-120", "OP-120", "SUP-03", int(ext_cig["muestras_anuales"]), "EXT-FE 1/300"),
        (
            "Q-S-CIG-140",
            "OP-140",
            "SUP-03",
            int(cmm_cig["muestras_anuales"]),
            "CMM 1/20 + Rug 1/50 en OP-140",
        ),
        (
            "Q-S-CIG-MET",
            "OP-70",
            "SUP-03",
            int(met_cig["muestras_anuales"]),
            "Metalografía 1/1.000",
        ),
    ]
    detalle = []
    h_individual_tot = 0.0
    for qid, ori, dst, muestras, nota in tramos_q:
        d_m = round(float(dist_fn(ori, dst)), 2)
        tc_s = round((2.0 * d_m) / VELOCIDAD_NAVE_M_S + 2.0 * MANIOBRA_S, 2)
        h_ind = round(muestras * tc_s / 3600.0, 2)
        h_individual_tot += h_ind
        detalle.append(
            {
                "id": qid,
                "origen": ori,
                "destino": dst,
                "muestras_anuales_sup03": muestras,
                "distancia_ida_u45_m": d_m,
                "horas_anuales_1_a_1": h_ind,
                "nota": nota,
            }
        )
    h_individual_tot = round(h_individual_tot, 2)
    h_lote_4 = round(h_individual_tot / 4.0, 2)
    h_lote_12 = round(h_individual_tot / 12.0, 2)
    holgura_lab_h = round(
        sup03["laboratorio_sup03"]["calendario"]["horas_efectivas_anuales"]
        - sup03["laboratorio_sup03"]["carga_humana_total"]["total_h_anuales"],
        1,
    )
    return {
        "fuente_auditorias": METODO_SUP03,
        "detalle_flujos_qs": detalle,
        "horas_transporte_1_a_1_cota_superior": h_individual_tot,
        "eq_transporte_1_a_1": round(h_individual_tot / apertura_h, 4),
        "horas_con_lote_4_muestras": h_lote_4,
        "horas_con_lote_12_muestras": h_lote_12,
        "holgura_tecnico_sup03_h_anuales": holgura_lab_h,
        "responsable_supuesto": (
            "Supuesto operativo: el muestreo rutinario Q-S-* se atribuye a rutas agrupadas a cargo "
            "del verificador de calidad en planta / técnico SUP-03 (sin cargar las 5 subflotas AGV base); "
            "las cuarentenas paletizadas QT-* (frecuencia ND) quedan como apoyo residual sujeto a aviso."
        ),
        "cobertura_extra_no_verificada": (
            "No se afirma cobertura extra sin verificar: si el traslado Q-S-* fuera 1 a 1 sin agrupación "
            f"({h_individual_tot} h/año) superaría la holgura disponible de SUP-03 ({holgura_lab_h} h/año), "
            "y los traslados QT-* permanecen con frecuencia ND."
        ),
    }


def _evaluar_residual_tripulado(
    flujos_medidos: list[dict],
    reconciliacion_calidad: dict,
    apertura_h: float,
) -> dict:
    """Cuantifica operación tripulada residual justificada por simultaneidad, sin doble conteo de S-01/S-02 ni 1.500 h."""
    por_id = {f["id"]: f for f in flujos_medidos}
    citas = citas_dia()
    en_hora = [(v.cita, v) for v in citas]
    solape = [(v.cita + (45 if v.cita == 360 else 0), v) for v in citas]
    res_punta = comprobar(
        en_hora, {"IN": HORAS_MUELLES_IN_TRUCK_MIN, "OUT": HORAS_MUELLES_OUT_TRUCK_MIN}, 8
    )
    res_solape = comprobar(
        solape, {"IN": HORAS_MUELLES_IN_TRUCK_MIN, "OUT": HORAS_MUELLES_OUT_TRUCK_MIN}, 8
    )

    h_muelle_in_ano = round(
        DIAS_LABORABLES_ANO * TRUCKS_IN_PUNTA_DIA * HORAS_MUELLES_IN_TRUCK_MIN / 60.0, 2
    )
    h_muelle_out_ano = round(
        DIAS_LABORABLES_ANO * TRUCKS_OUT_PUNTA_DIA * HORAS_MUELLES_OUT_TRUCK_MIN / 60.0, 2
    )
    h_s01 = por_id["S-01"]["horas_anuales"]
    h_s02 = por_id["S-02"]["horas_anuales"]

    h_residuos_cuant = round(
        sum(por_id[k]["horas_anuales"] for k in ("W-01", "W-02", "W-03A")), 2
    )
    viajes_residuos_cuant = sum(
        por_id[k]["viajes_anuales"] for k in ("W-01", "W-02", "W-03A")
    )
    # Bolsa máxima no medida preservada como sensibilidad (y compatibilidad DES muelles)
    bolsa_maxima_apoyo_sens_h = 1500.0

    # Carga base medida sin doble conteo de S-01/S-02 (ya incluidos en 55/45 min) ni bolsa 1.500 h
    eq_in_base_sin_doble = round(h_muelle_in_ano / apertura_h, 4)
    eq_out_base_sin_doble = round((h_muelle_out_ano + h_residuos_cuant) / apertura_h, 4)
    eq_in_cota_solape = round((h_muelle_in_ano + h_s02) / apertura_h, 4)
    eq_out_cota_solape_y_bolsa = round(
        (h_muelle_out_ano + h_s01 + h_residuos_cuant + bolsa_maxima_apoyo_sens_h) / apertura_h,
        4,
    )

    return {
        "dotacion_residual_base_por_turno": 2,
        "sensibilidad_dotacion_residual_por_turno": 3,
        "tipo_equipo_residual_generico": (
            "Equipo de manutención tripulado genérico según carga e interfaz (bastidor 1,20x1,00 m "
            "<= 1.000 kg sobre rampas de muelle UNE-EN 1398, contenedor viruta/CBN 500 kg en SUP-05-06 "
            "e incidencias; contrapesado/apilador/transpaleta por definir en detalle sin preadjudicar transpaleta única)."
        ),
        "desglose_puestos_base": {
            "conductor_muelle_in_y_retornables": {
                "puestos_turno": 1,
                "alcance": "Descarga de tráileres IN (15/día punta, 55 min), enlace S-02 retornables vacíos (1:1 en muelle), inspección y P&D entrada.",
                "cota_base_medida_sin_doble_conteo_eq": eq_in_base_sin_doble,
                "cota_conservadora_con_s02_eq": eq_in_cota_solape,
            },
            "conductor_muelle_out_residuos_consumibles_incidencias": {
                "puestos_turno": 1,
                "alcance": "Carga de tráileres OUT (15/día punta, 45 min, S-01 en muelle), retirada segregada Al/Fe/CBN (W-01/02/03A -> SUP-05-06), consumibles, QT-* excepcionales e incidencias.",
                "cota_carga_muelle_out_eq": round(h_muelle_out_ano / apertura_h, 4),
                "horas_residuos_cuantificados_w01_w02_w03a": h_residuos_cuant,
                "viajes_residuos_cuantificados": viajes_residuos_cuant,
                "cota_base_medida_sin_doble_conteo_eq": eq_out_base_sin_doble,
                "horas_estimadas_w03b_consumibles_incidencias": bolsa_maxima_apoyo_sens_h,
                "naturaleza_bolsa_1500h": "bolsa_maxima_de_sensibilidad_no_medida_ni_cargada_como_base",
                "cota_conservadora_total_eq": eq_out_cota_solape_y_bolsa,
            },
        },
        "reconciliacion_calidad_sup03": reconciliacion_calidad,
        "simultaneidad_en_muelles": {
            "ensayo_punta_24h": {"espera_max_min": res_punta[3], "fin_jornada_min": res_punta[4]},
            "ensayo_solape_in_out": {"espera_max_min": res_solape[3], "fin_jornada_min": res_solape[4]},
            "justificacion_minimo_2_puestos": (
                "La dotación mínima de 2 puestos/turno se justifica por simultaneidad física en muelles "
                "(15 IN x 55 min + 15 OUT x 45 min = 25,0 h/día > 24 h y dos articulados en paralelo), "
                "no por suma con doble conteo de S-01/S-02 ni por la bolsa de sensibilidad de 1.500 h."
            ),
        },
        "contraste_frente_a_escenario_tripulado_anterior": {
            "conductores_turno_tripulado_anterior": 16,
            "desglose_anterior": "13 pares de línea U-45 (3 Al + 3 Fe + 1 térmico + 6 CUL-01) + 3 muelles/almacén/residuos",
            "conductores_turno_residual_agv": 2,
            "reduccion_puestos_turno": 14,
            "nota_anti_doble_conteo": (
                "Los 13 conductores de línea y las tareas de estantería 5N pasan a flota AGV/AMR sin mantener conductores en Bloque 2; "
                "permanecen exclusivamente 2 puestos/turno tripulados para muelles, residuos segregados y apoyos."
            ),
        },
    }


def _construir_sensibilidades(
    specs: list[SubflotaSpec],
    alm_5n: dict,
    flujos_medidos: list[dict],
    encaje_com: dict,
    reparto_local: dict,
    analisis_corredores: dict,
    apertura_h: float,
) -> dict:
    """Evalúa sensibilidades por fórmula explícita (sin suelos ocultos), márgenes separados, 5N, CUL-01 y OP-IN."""
    por_id = {f["id"]: f for f in flujos_medidos}
    base_act = sum(s.activos for s in specs)
    base_st = sum(s.standby for s in specs)
    base_tot = base_act + base_st

    def _tabla_formula(
        carga_pct: float,
        disp: float,
        *,
        apilar_margenes: bool = False,
        proteger_espaciales: bool = True,
    ) -> tuple[int, int, dict]:
        por_sub = {}
        for s in specs:
            if s.id == "ALM_5N_RETRACTIL" and proteger_espaciales:
                act = _activos_por_formula(
                    alm_5n["alm_ent"]["carga_equivalente_pares"],
                    carga_pct,
                    disp,
                    apilar_margenes=apilar_margenes,
                ) + _activos_por_formula(
                    alm_5n["alm_pt"]["carga_equivalente_pares"],
                    carga_pct,
                    disp,
                    apilar_margenes=apilar_margenes,
                )
            elif s.id == "CUL01_CELDA" and proteger_espaciales:
                act = max(
                    6,
                    _activos_por_formula(
                        s.carga_ciclo_eq,
                        carga_pct,
                        disp,
                        apilar_margenes=apilar_margenes,
                    ),
                )
            else:
                act = _activos_por_formula(
                    s.carga_ciclo_eq,
                    carga_pct,
                    disp,
                    apilar_margenes=apilar_margenes,
                )
            por_sub[s.id] = {"activos": act, "standby": s.standby, "fisicos": act + s.standby}
        tot_a = sum(v["activos"] for v in por_sub.values())
        tot_f = sum(v["fisicos"] for v in por_sub.values())
        return tot_a, tot_f, por_sub

    a_5, f_5, d_5 = _tabla_formula(0.05, DISPONIBILIDAD_TEC_BASE)
    a_15, f_15, d_15 = _tabla_formula(0.15, DISPONIBILIDAD_TEC_BASE)
    a_20, f_20, d_20 = _tabla_formula(0.20, DISPONIBILIDAD_TEC_BASE)
    a_95, f_95, d_95 = _tabla_formula(OPORTUNIDAD_CARGA_BASE, 0.95)
    a_sep, f_sep, d_sep = _tabla_formula(
        OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE, apilar_margenes=True
    )
    a_comb, f_comb, d_comb = _tabla_formula(0.15, 0.95, apilar_margenes=True)

    prog_com = encaje_com["programa_comercial"]
    alm_dc = _calcular_almacen_5n(
        prog_com, apertura_h, factor_doble_ciclo=0.70, incluir_retornables_en_altura=True
    )
    alm_sin_ret = _calcular_almacen_5n(
        prog_com, apertura_h, factor_doble_ciclo=1.0, incluir_retornables_en_altura=False
    )
    alm_75867 = _calcular_almacen_5n(
        prog_com,
        apertura_h,
        factor_doble_ciclo=1.0,
        incluir_retornables_en_altura=True,
        viajes_vacios_ent=3 * 25289,
    )

    act_5n_pool = _activos_por_formula(
        alm_5n["total_5n"]["carga_equivalente_pares"],
        OPORTUNIDAD_CARGA_BASE,
        DISPONIBILIDAD_TEC_BASE,
    )
    act_5n_dc = _activos_por_formula(
        alm_dc["total_5n"]["carga_equivalente_pares"],
        OPORTUNIDAD_CARGA_BASE,
        DISPONIBILIDAD_TEC_BASE,
    )
    act_5n_sin_ret = _activos_por_formula(
        alm_sin_ret["total_5n"]["carga_equivalente_pares"],
        OPORTUNIDAD_CARGA_BASE,
        DISPONIBILIDAD_TEC_BASE,
    )
    eq_base_5n = alm_5n["total_5n"]["carga_equivalente_pares"]
    eq_s02 = alm_75867["total_5n"]["carga_equivalente_pares"]
    margen_s02 = round(eq_s02 - eq_base_5n, 4)
    margen_txt = f"{margen_s02:.4f}".replace(".", ",")
    alm_5n["calibracion_vacios_s02_75000_vs_75867"]["margen_eq_5n"] = margen_s02
    alm_5n["calibracion_vacios_s02_75000_vs_75867"]["hipotesis"] = (
        "S-02 (75.000/año) coincide 1:1 con S-01 (300.000 buenas/12) y se contabiliza "
        "una sola vez en ALM-ENT; los +867 bastidores/año frente a entradas con rechazo "
        f"(75.867 = 3 x 25.289) suponen +1,16 % (+{margen_txt} eq. en 5N) y quedan cubiertos como margen."
    )

    # Sensibilidad pool 5N con retardo de activación sobre fallo (0 s vs 120 s vs 300 s)
    spec_5n_pool = SubflotaSpec(
        id="ALM_5N_POOL_SENS",
        titulo="Pool 5N",
        tipo_vehiculo="Retráctil 5N",
        activos=act_5n_pool,
        standby=1,
        carga_ciclo_eq=alm_5n["total_5n"]["carga_equivalente_pares"],
        viajes_anuales=alm_5n["total_5n"]["ciclos_efectivos_ano"],
        ciclo_medio_s=alm_5n["total_5n"]["ciclo_medio_ponderado_s"],
        cv_ciclo=0.18,
        restriccion_u45="",
        interfaz_fisica="",
        criterio_asignacion="",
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

    # Separación bastidor_12 vs bandeja_4/cuna_4 en taller Al y Fe (sin portacargas universal)
    al_bast_eq = sum(
        por_id[i]["carga_equivalente_pares"]
        for i in ("L-01", "L-02", "L-04", "L-05", "C-05", "T-05")
    )
    al_band_eq = sum(
        por_id[i]["carga_equivalente_pares"]
        for i in ("C-01", "C-02", "C-03", "C-04", "T-01", "T-02", "T-03", "T-04")
    )
    fe_bast_eq = sum(
        por_id[i]["carga_equivalente_pares"] for i in ("L-03A", "L-03B", "L-06", "G-15")
    )
    fe_band_eq = sum(
        por_id[i]["carga_equivalente_pares"]
        for i in FLUJOS_FE_TALLER - {"L-03A", "L-03B", "L-06", "G-15"}
    )
    al_sep_act = _activos_por_formula(
        al_bast_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    ) + _activos_por_formula(al_band_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)
    fe_sep_act = _activos_por_formula(
        fe_bast_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    ) + _activos_por_formula(fe_band_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)

    # CUL-01: fórmula teórica pura (sin suelo oculto), sensibilidad 2 vs 4 piezas (+15/+30 %) y refuerzo [1,2,2,1]+[1,1]
    cul_spec = next(s for s in specs if s.id == "CUL01_CELDA")
    cul_act_formula_pool = _activos_por_formula(
        cul_spec.carga_ciclo_eq, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
    )
    cul_sens_tiempos = {}
    for mult, etq in ((1.15, "mas_15pct"), (1.30, "mas_30pct")):
        eq_m = round(cul_spec.carga_ciclo_eq * mult, 4)
        tc_m = round(cul_spec.ciclo_medio_s * mult, 2)
        spec_m = SubflotaSpec(
            id="CUL01_CELDA",
            titulo=cul_spec.titulo,
            tipo_vehiculo=cul_spec.tipo_vehiculo,
            activos=6,
            standby=1,
            carga_ciclo_eq=eq_m,
            viajes_anuales=cul_spec.viajes_anuales,
            ciclo_medio_s=tc_m,
            cv_ciclo=cul_spec.cv_ciclo,
            restriccion_u45="",
            interfaz_fisica="",
            criterio_asignacion="",
        )
        des_m = _simular_subflota_des(
            spec_m,
            con_standby=True,
            carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
            disp_tecnica=DISPONIBILIDAD_TEC_BASE,
            baja_prolongada_h=0.0,
            apertura_h=apertura_h,
        )
        cul_sens_tiempos[etq] = {
            "carga_eq": eq_m,
            "ciclo_medio_s": tc_m,
            "activos_por_formula_base": _activos_por_formula(
                eq_m, OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE
            ),
            "des_6_activos_espera_media_s": des_m["espera_media_s"],
            "des_6_activos_espera_max_s": des_m["espera_max_s"],
            "des_6_activos_backlog_max": des_m["backlog_max_misiones"],
        }
    cul_ref_u = reparto_local["sensibilidades_diagnosticas"]["dotacion_local_cul_a_2_pares"][
        "U-45_45"
    ]["medios_manutencion"]

    # Térmico con transferencia supuesta 60 s recogida + 60 s depósito (vs 15 s)
    flujos_ter_60 = _medir_flujos_u45(
        encaje_com,
        [f for f in datos.load(ENCAJE_ESPACIAL, pointer="/intralogistica_y_distancias/matriz_origen_destino") if f["id"] in FLUJOS_TERMICO],
        apertura_h,
        maniobra_s=60.0,
    )
    eq_ter_60 = round(sum(f["carga_equivalente_pares"] for f in flujos_ter_60), 4)

    return {
        "referencia_base": {
            "activos": base_act,
            "standby": base_st,
            "fisicos_totales": base_tot,
            "tripulados_residuales_turno": 2,
            "nota_formula_base": (
                "Base con A*min(0,85, 1-p_carga) = 0,8330 (sin apilar 10 % recarga en 15 % ociosidad), "
                "5N partido en 2 ENT + 2 PT por fórmula zonal y CUL-01 protegido en 6 activos."
            ),
        },
        "1_carga_oportunidad_5pct": {
            "parametro": {"carga_oportunidad_pct": 5.0},
            "activos": a_5,
            "fisicos_totales": f_5,
            "delta_fisicos": f_5 - base_tot,
            "detalle": d_5,
        },
        "2_carga_oportunidad_15pct_en_ociosidad": {
            "parametro": {"carga_oportunidad_pct": 15.0},
            "activos": a_15,
            "fisicos_totales": f_15,
            "delta_fisicos": f_15 - base_tot,
            "detalle": d_15,
        },
        "2b_carga_oportunidad_20pct_supera_ociosidad": {
            "parametro": {"carga_oportunidad_pct": 20.0},
            "activos": a_20,
            "fisicos_totales": f_20,
            "delta_fisicos": f_20 - base_tot,
            "detalle": d_20,
        },
        "3_disponibilidad_tecnica_95pct": {
            "parametro": {"disponibilidad_tecnica_pct": 95.0},
            "activos": a_95,
            "fisicos_totales": f_95,
            "delta_fisicos": f_95 - base_tot,
            "detalle": d_95,
        },
        "3a_margenes_separados_10pct_carga_fuera_ociosidad": {
            "parametro": {"factor_apilado": round(_factor_capacidad_apilado(0.10, 0.98), 4)},
            "activos": a_sep,
            "fisicos_totales": f_sep,
            "delta_fisicos": f_sep - base_tot,
            "detalle": d_sep,
        },
        "3b_estres_combinado_margenes_separados_15pct_y_95pct": {
            "parametro": {
                "carga_oportunidad_pct": 15.0,
                "disponibilidad_tecnica_pct": 95.0,
                "factor_apilado": round(_factor_capacidad_apilado(0.15, 0.95), 4),
            },
            "activos": a_comb,
            "fisicos_totales": f_comb,
            "delta_fisicos": f_comb - base_tot,
            "detalle": d_comb,
        },
        "4_almacen_5n_pool_y_retardo_110m": {
            "carga_5n_eq": alm_5n["total_5n"]["carga_equivalente_pares"],
            "activos_pool_unificado_sin_particion": act_5n_pool,
            "fisicos_pool_con_standby": act_5n_pool + 1,
            "delta_fisicos_pool_vs_base_2_mas_2": (act_5n_pool + 1) - 5,
            "des_pool_3_activos_retardo_120s": {
                "espera_media_s": des_5n_pool_120["espera_media_s"],
                "espera_max_s": des_5n_pool_120["espera_max_s"],
                "backlog_max_misiones": des_5n_pool_120["backlog_max_misiones"],
                "nota": "No incluye tiempo adicional de desplazamiento entre ALM-ENT y ALM-PT (~110 m) por misión cruzada.",
            },
            "doble_ciclo_30pct_eq": alm_dc["total_5n"]["carga_equivalente_pares"],
            "activos_doble_ciclo_30pct_formula": act_5n_dc,
            "sin_retornables_en_altura_eq": alm_sin_ret["total_5n"]["carga_equivalente_pares"],
            "activos_sin_retornables_formula": act_5n_sin_ret,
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
            "delta_activos_al_fe": (al_sep_act + fe_sep_act) - (3 + 4),
            "delta_fisicos_con_standby_propio": (al_sep_act + fe_sep_act + 4) - (4 + 5),
        },
        "6_cul01_pool_teorico_y_sensibilidad_2_4_piezas": {
            "activos_formula_pool_sin_suelo": cul_act_formula_pool,
            "no_adoptado_sin_contraste": True,
            "sensibilidad_tiempos_2_vs_4": cul_sens_tiempos,
            "refuerzo_dedicado_1_2_2_1": {
                "activos_cul01": 8,
                "fisicos_cul01_con_1_standby": 9,
                "delta_fisicos_vs_base": 2,
                "utilizacion_entrada_cul_a_pct": cul_ref_u["reparto_local"][
                    "ESP-CUL-A-IN_a_CUL-A"
                ]["utilizacion_ventana_pct"],
                "utilizacion_salida_cul_a_pct": cul_ref_u["reparto_local"][
                    "CUL-A_a_ESP-CUL-A-OUT"
                ]["utilizacion_ventana_pct"],
            },
        },
        "7_opcion_op_in_cabecera_este": analisis_corredores[
            "opcion_punto_transferencia_op_in_cabecera_este"
        ],
        "8_standby_compartido_fe_y_termico": {
            "descripcion": (
                f"Si la reserva Fe cuenta con capacidad residual >= {int(LIMITE_BRUTO_HORNO_OP80_KG)} kg "
                f"brutos al centro de carga real de la cesta térmica ({MASA_NETA_CESTA_TERMICA_KG} kg netos + tara) "
                "y protecciones a 180 °C."
            ),
            "standby_totales": 4,
            "fisicos_totales": base_tot - 1,
            "delta_fisicos_vs_base": -1,
        },
        "9_tripulado_residual_3_conductores": {
            "conductores_turno": 3,
            "delta_conductores_turno_vs_base": 1,
            "descripcion": "1 Muelle IN + 1 Muelle OUT + 1 dedicado a residuos/consumibles/incidencias.",
        },
        "10_retorno_interior_vacio_sin_od": analisis_corredores[
            "retorno_interior_vacio_sin_od_en_matriz"
        ],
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
    matriz_od = datos.load(
        ENCAJE_ESPACIAL, pointer="/intralogistica_y_distancias/matriz_origen_destino"
    )
    contraste_manut = datos.load(CONTRASTE_MANUT)
    reparto_local = datos.load(REPARTO_LOCAL)
    dim = datos.load(DIMENSIONADO)
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    sup03 = datos.load(METODO_SUP03)

    apertura_h = float(dim["horas_nominales_base"])
    flujos_medidos = _medir_flujos_u45(encaje_com, matriz_od, apertura_h)
    analisis_corredores = _analizar_corredores_y_opcion_op_in(
        encaje_com, flujos_medidos, apertura_h
    )
    alm_5n = _calcular_almacen_5n(encaje_com["programa_comercial"], apertura_h)
    reval_cul01 = encaje_com["layouts"]["U-45"]["revalidacion_local_cul01"]

    specs, desglose_cargas = _construir_especificaciones(
        flujos_medidos, alm_5n, reval_cul01, apertura_h
    )

    verificacion_des_subflotas: dict[str, dict] = {}
    for spec in specs:
        if spec.id == "ALM_5N_RETRACTIL":
            verificacion_des_subflotas[spec.id] = _simular_5n_dos_zonas_des(
                alm_5n, apertura_h
            )
        else:
            verificacion_des_subflotas[spec.id] = {
                "nominal_con_carga_y_disponibilidad": _simular_subflota_des(
                    spec,
                    con_standby=True,
                    carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
                    disp_tecnica=DISPONIBILIDAD_TEC_BASE,
                    baja_prolongada_h=0.0,
                    apertura_h=apertura_h,
                ),
                "baja_24h_sin_standby": _simular_subflota_des(
                    spec,
                    con_standby=False,
                    carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
                    disp_tecnica=DISPONIBILIDAD_TEC_BASE,
                    baja_prolongada_h=24.0,
                    apertura_h=apertura_h,
                ),
                "baja_24h_con_standby_n_mas_1": _simular_subflota_des(
                    spec,
                    con_standby=True,
                    carga_oportunidad_pct=OPORTUNIDAD_CARGA_BASE,
                    disp_tecnica=DISPONIBILIDAD_TEC_BASE,
                    baja_prolongada_h=24.0,
                    apertura_h=apertura_h,
                ),
            }

    contraste_nucleo = _verificar_motor_manutencion_u45(encaje_com, matriz_od)
    reconciliacion_calidad = _reconciliar_calidad_sup03(encaje_com, sup03, apertura_h)
    residual = _evaluar_residual_tripulado(flujos_medidos, reconciliacion_calidad, apertura_h)
    sensibilidades = _construir_sensibilidades(
        specs,
        alm_5n,
        flujos_medidos,
        encaje_com,
        reparto_local,
        analisis_corredores,
        apertura_h,
    )

    activos_tot = sum(s.activos for s in specs)
    standby_tot = sum(s.standby for s in specs)
    fisicos_tot = activos_tot + standby_tot
    factor_base = _factor_capacidad_base(OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)
    factor_apilado = _factor_capacidad_apilado(OPORTUNIDAD_CARGA_BASE, DISPONIBILIDAD_TEC_BASE)

    subflotas_resumen = []
    for s in specs:
        util_ciclo = round(100.0 * s.carga_ciclo_eq / s.activos, 2)
        util_sobre_disp = round(util_ciclo / DISPONIBILIDAD_TEC_BASE, 2)
        util_apilada = round(
            util_ciclo / (DISPONIBILIDAD_TEC_BASE * (1.0 - OPORTUNIDAD_CARGA_BASE)), 2
        )
        subflotas_resumen.append(
            {
                "id": s.id,
                "titulo": s.titulo,
                "tipo_vehiculo": s.tipo_vehiculo,
                "criterio_asignacion": s.criterio_asignacion,
                "carga_ciclos_rjeb_eq": s.carga_ciclo_eq,
                "viajes_anuales": s.viajes_anuales,
                "ciclo_medio_s": s.ciclo_medio_s,
                "activos_base": s.activos,
                "standby_fisico_n_mas_1": s.standby,
                "parque_fisico_total": s.activos + s.standby,
                "utilizacion_ciclo_sobre_activos_pct": util_ciclo,
                "utilizacion_sobre_disponibilidad_pct": util_sobre_disp,
                "utilizacion_apilada_sensibilidad_pct": util_apilada,
                "restriccion_layout_u45": s.restriccion_u45,
                "interfaz_operativa": s.interfaz_fisica,
            }
        )

    manut_u45 = contraste_manut["comparativa_resumen_iu"]["U-45"]
    medios_mant_tot = fisicos_tot + 2
    preventivo_manut = {
        "medios_agv_amr": fisicos_tot,
        "medios_tripulados_residuales": 2,
        "medios_totales": medios_mant_tot,
        "horas_lv_por_medio_anuales": PREVENTIVO_MANUT_LV_H_UD,
        "horas_fuera_turno_por_medio_anuales": PREVENTIVO_MANUT_FUERA_H_UD,
        "horas_lv_anuales": round(medios_mant_tot * PREVENTIVO_MANUT_LV_H_UD, 1),
        "horas_fuera_turno_anuales": round(
            medios_mant_tot * PREVENTIVO_MANUT_FUERA_H_UD, 1
        ),
        "horas_totales_anuales": round(
            medios_mant_tot * (PREVENTIVO_MANUT_LV_H_UD + PREVENTIVO_MANUT_FUERA_H_UD), 1
        ),
        "correctivo_agv": (
            "Por resolver: la indisponibilidad técnica (2 %) y microparadas DES (MTTR 1.500 s) "
            "modelan indisponibilidad de flota de escenario y no acreditan horas-persona de reparación."
        ),
    }

    return {
        "estado": "intralogistica_automatizada_u45_dimensionada",
        "alcance": (
            "Dimensionado técnico y operativo de flota AGV/AMR en parque único a 3 turnos (5.640 h/año) "
            "para U-45-COM (5N/5N · 3,60 m), reserva física N+1 verificada como reducción de cola, "
            "carga Li-ion en margen de ociosidad, operación tripulada residual por simultaneidad y "
            "límites explícitos. No ejecuta Bloque 4.3 ni edita Bloque 4.1."
        ),
        "parametros_base": {
            "escenario_produccion": "V300000",
            "buenas_por_familia": int(rend["buenas_por_familia"]),
            "entradas_por_familia": int(rend["entradas_planificadas_por_familia"]),
            "apertura_h_anuales": apertura_h,
            "turnos_dia": 3,
            "layout_fijo": "U-45 comercial (193,0 x 125,2 m; 5N/5N · 3,60 m)",
            "velocidad_nave_m_s": VELOCIDAD_NAVE_M_S,
            "velocidad_pasillo_5n_m_s": VELOCIDAD_PASILLO_5N_M_S,
            "maniobra_carga_descarga_supuesta_s": MANIOBRA_S,
            "carga_oportunidad_li_ion_pct": round(OPORTUNIDAD_CARGA_BASE * 100.0, 1),
            "disponibilidad_tecnica_escenario_pct": round(DISPONIBILIDAD_TEC_BASE * 100.0, 1),
            "tope_utilizacion_operativa_pct": round(TOPE_OCUPACION_BASE * 100.0, 1),
            "factor_capacidad_base_sin_apilar": round(factor_base, 4),
            "factor_capacidad_sensibilidad_apilado": round(factor_apilado, 4),
            "politica_standby": (
                "Supuesto U-45: +1 unidad física (N+1) por subflota no intercambiable; reduce colas "
                "y esperas máximas en DES de cola aislada, sin validar buffers físicos ni tráfico."
            ),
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
            "conductores_tripulados_residuales_por_turno": residual[
                "dotacion_residual_base_por_turno"
            ],
            "equipos_tripulados_residuales_en_servicio": 2,
            "medios_fisicos_totales_mantenimiento_preventivo": medios_mant_tot,
            "antecedente_linea_tripulado_pares": int(
                manut_u45["flota_total_con_cul01_local"]["flota_base_total"]
            ),
            "antecedente_conductores_turno_tripulado": 16,
            "reduccion_conductores_turno": 16
            - residual["dotacion_residual_base_por_turno"],
        },
        "subflotas_agv_amr": subflotas_resumen,
        "detalle_termico_op80": {
            "equipo_referencia": "Horno OP-80 (candidato Nabertherm W 2200/.. A o equiv., 3 uds x 96 kW, cámara 1,00 x 2,25 x 1,00 m)",
            "eje_termico": "WIP-CIG-2A -> OP-80 -> WIP-CIG-2B (60 min, 3 cestas / 40 m²) -> OP-90 sobre TRUNK-CIG-M (6,0 m) y TRUNK-SEP-FE (5,0 m)",
            "piezas_cesta": CESTA_TERMICA_PIEZAS,
            "masa_neta_cesta_kg": MASA_NETA_CESTA_TERMICA_KG,
            "tara_maxima_cesta_kg": TARA_MAX_CESTA_TERMICA_KG,
            "limite_bruto_horno_kg": LIMITE_BRUTO_HORNO_OP80_KG,
            "tiempo_transferencia_supuesto_s": {"recogida_s": MANIOBRA_S, "deposito_s": MANIOBRA_S},
            "criterio_capacidad": "Capacidad residual >= 1.500 kg brutos al centro de carga real de la cesta; sin deducir nominal sin placa.",
        },
        "verificacion_pendiente_cul01": [
            "Despacho real de pool común en CUL-01 con averías de centros y tráfico en BR-AL1N..4 (4,2 m).",
            "Diseño y ciclo del módulo de transferencia de portacunas de 4 piezas a soporte local de 2 piezas (0,7 x 0,6 m).",
            "Distribución de puntos de carga de oportunidad sin estacionar los 7 AMR en BASE-MAN-CUL (24 m²).",
        ],
        "desglose_cargas_y_flujos_u45": {
            "resumen_comparativo_vs_contraste_linea": desglose_cargas,
            "analisis_corredores_y_opcion_op_in": analisis_corredores,
            "almacenes_5n": alm_5n,
            "flujos_od_medidos": flujos_medidos,
        },
        "verificacion_des": {
            "alcance_y_aproximaciones": {
                "afirmacion_verificada": "Reducción de cola y espera máxima frente a baja de 24 h sin reserva en modelo DES de cola aislada.",
                "promesa_continuidad_retirada": True,
                "buffers_fisicos_validados": False,
                "evidencia_buffer_no_validado": (
                    "En cola aislada, TERMICO_OP80 alcanza backlog_max = 8 (nominal) y 5 (baja con N+1) frente a "
                    "3 plazas físicas en WIP-CIG-2B; TALLER_FE_HORIZ alcanza 47-51 misiones."
                ),
                "aproximaciones": {
                    "bajas": "Baja prolongada determinista de 24 h en t=240 h + microparadas aleatorias (MTTR 1.500 s) como indisponibilidad técnica de escenario.",
                    "recarga": "Proxy por umbral de trabajo acumulado (+600 s al completar misión) sin curva SoC, número de cargadores ni desvío a cargador.",
                    "trafico": "Sin congestión multi-AGV en pasillos, sin bloqueo de cruces CR-U-COM-01..08 ni bloqueo de fondo de saco TRUNK-DIV-W.",
                },
            },
            "subflotas_3_turnos_720h": verificacion_des_subflotas,
            "contraste_nucleo_motor_manutencion": contraste_nucleo,
        },
        "operacion_tripulada_residual": residual,
        "mantenimiento_manutencion": preventivo_manut,
        "sensibilidades": sensibilidades,
        "marco_preservado_bloque_4_3": {
            "regimen_adquisicion_base": "Compra amortizable Li-ion con carga flexible de oportunidad sin sala ATEX.",
            "sensibilidades_financieras_4_3": [
                "Plomo-ácido (con sala ATEX)",
                "Renting financiero sin mantenimiento",
            ],
            "exclusiones_4_3": [
                "Full-service (frontera con Bloque 4.4)",
                "Muelles imputados al Bloque 4.1",
            ],
            "activos_para_futuro_bloque_4_3": {
                "agv_amr_fisicos_por_subflota": {s.id: s.activos + s.standby for s in specs},
                "total_agv_amr_fisicos": fisicos_tot,
                "equipos_tripulados_residuales_genericos": 2,
                "especificacion_equipo_tripulado_residual": residual[
                    "tipo_equipo_residual_generico"
                ],
                "estanterias_5n_huecos": {
                    "ALM-ENT": encaje_com["programa_comercial"]["alm_ent"][
                        "capacidad_bastidores"
                    ],
                    "ALM-PT": encaje_com["programa_comercial"]["alm_pt"][
                        "capacidad_bastidores"
                    ],
                },
            },
        },
        "fuentes_bibliograficas_y_normativas": FUENTES_EXTERIORES,
        "fuentes_sha256": {
            ruta: datos.digest(ruta)
            for ruta in (
                ENCAJE_COMERCIAL,
                ENCAJE_ESPACIAL,
                CONTRASTE_MANUT,
                REPARTO_LOCAL,
                DIMENSIONADO,
                RENDIMIENTO,
                METODO_SUP03,
            )
        },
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
        f"(ahorro {r['reduccion_conductores_turno']} puestos/turno vs 16)"
    )


if __name__ == "__main__":
    main()
