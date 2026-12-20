"""Simulación determinista del reparto local de culata en CUL-01 (I-45 y U-45).

Extiende el contraste entre esperas ``ESP-*`` de ``contrastar_flujo_culata``
incorporando los recorridos reales sobre el grafo de pasillos entre módulos
``8×8 m`` y esperas ``ESP-*``, soportes locales finitos, 26 operarios directos
en grupo común según ``fases-atencion.json``, medios locales finitos y retorno
cerrado de cunas vacías para parques de 44 (8+18+18) y 45 (8+19+18) centros
sobre el reloj nominal de 66,9081 s/entrada (sin descuento 0,85 en máquina).

Alcance del ensayo aislado: serie de 9.000 llegadas a ``CUL-BRUTO`` hasta
la salida de ``CUL-CIERRES`` con descarga libre. La referencia no incluye
averías ni la sensibilidad ``+10 s`` en ``CUL-A``.
"""

from __future__ import annotations

import argparse
import itertools
from collections import deque
from copy import deepcopy
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count, pairwise
from math import inf, isfinite
from pathlib import Path

import almacen_datos as ad
import calcular_encaje_espacial_iu as iu
import contrastar_flujo_culata as cfc
from _encaje_iu_grafo import (
    _aisle_centerline,
    _build_aisle_crossings,
    _dijkstra_from_ports,
)
from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from simulacion_determinista import simulacion_determinista as det

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/distribucion-planta/resultados/reparto-local-culata.json"
ENCAJE_PATH = "data/distribucion-planta/resultados/encaje-espacial-iu.json"
FASES_PATH = "data/fabricacion/resultados/fases-atencion.json"
PERSONAL_ESTOCASTICO_PATH = (
    "data/fabricacion/resultados/contraste-personal-estocastico.json"
)
RUTA_CULATA_PATH = "data/fabricacion/tiempos-ruta-estudio.json"
RECUENTO_PATH = "data/fabricacion/resultados/recuento-puestos.json"

PIEZAS_SERIE = 9_000
VENTANA_DEFECTO = (1_000, 8_000)
PIEZAS_CUNA = 4
VELOCIDAD_REF_M_S = 1.5
T_PIEZA_LOCAL_S = 15.0
CAP_SOPORTE_LOCAL = 2
OPERARIOS_COMUNES_CUL01 = 26
MEDIOS_LOCALES_BASE = (1, 1, 1, 1)
PLAZAS_EXTREMO = 3
PLAZAS_VACIAS_EXTREMO = 1
CUNAS_POR_ENLACE = 8

MANIOBRAS_ESP_S = {
    "recogida_llena": 15.0,
    "entrega_llena": 15.0,
    "recogida_vacia": 10.0,
    "deposito_vacia": 10.0,
}

SUBCONJUNTO_44 = {
    "I-45": ("CUL-A-D2_0_0",),
    "U-45": ("CUL-A-S_4_0",),
}
SUBCONJUNTO_49 = SUBCONJUNTO_44

GRUPOS_CUL01 = ("CUL-BRUTO", "CUL-A", "CUL-CIERRES")
GRUPOS_CANONICOS = ("CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES")
STAGING_IDS = (
    "BASE-MAN-CUL",
    "ESP-CUL-B-OUT",
    "ESP-CUL-A-IN",
    "ESP-CUL-A-OUT",
    "ESP-CUL-C-IN",
)



def _r2(val: float) -> float:
    """Redondea un flotante a 2 decimales con el criterio del encaje espacial."""
    return iu._r2(val)


def _r3(val: float) -> float:
    """Redondea un flotante a 3 decimales para métricas temporales."""
    return round(float(val), 3)


def _stats_lista(valores: list[float], *, dec: int = 3) -> dict:
    """Resume una lista numérica con recuento, media y máximo."""
    if not valores:
        return {"n": 0, "media": 0.0, "max": 0.0}
    return {
        "n": len(valores),
        "media": round(sum(valores) / len(valores), dec),
        "max": round(max(valores), dec),
    }


def _puertos_y_anchos(
    bloque: dict, veh_aisles: list[dict]
) -> list[tuple[str, tuple[float, float], float]]:
    """Calcula puertos ortogonales sobre cada pasillo vehicular adyacente a un bloque."""
    puertos: list[tuple[str, tuple[float, float], float]] = []
    for a in veh_aisles:
        ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
        typ = "H" if aw >= ah else "V"
        coord = round(ay + ah / 2.0, 3) if typ == "H" else round(ax + aw / 2.0, 3)
        seg_s, seg_e = (
            (round(ax, 3), round(ax + aw, 3))
            if typ == "H"
            else (round(ay, 3), round(ay + ah, 3))
        )
        tx_s, tx_e = (
            max(bloque["x_m"], ax),
            min(bloque["x_m"] + bloque["ancho_m"], ax + aw),
        )
        ty_s, ty_e = (
            max(bloque["y_m"], ay),
            min(bloque["y_m"] + bloque["alto_m"], ay + ah),
        )
        touch_lr = (
            abs(ax + aw - bloque["x_m"]) < 0.1
            or abs(ax - (bloque["x_m"] + bloque["ancho_m"])) < 0.1
        ) and (ty_e - ty_s) > 0.5
        touch_tb = (
            abs(ay + ah - bloque["y_m"]) < 0.1
            or abs(ay - (bloque["y_m"] + bloque["alto_m"])) < 0.1
        ) and (tx_e - tx_s) > 0.5
        ancho = min(aw, ah)
        if touch_lr:
            py = round((ty_s + ty_e) / 2.0, 3)
            if typ == "V":
                pt = (coord, round(min(max(py, seg_s), seg_e), 3))
            else:
                bx = ax + aw if abs(ax + aw - bloque["x_m"]) < 0.1 else ax
                pt = (round(min(max(bx, seg_s), seg_e), 3), coord)
            puertos.append((a["id"], pt, ancho))
        elif touch_tb:
            px = round((tx_s + tx_e) / 2.0, 3)
            if typ == "H":
                pt = (round(min(max(px, seg_s), seg_e), 3), coord)
            else:
                by = ay + ah if abs(ay + ah - bloque["y_m"]) < 0.1 else ay
                pt = (coord, round(min(max(by, seg_s), seg_e), 3))
            puertos.append((a["id"], pt, ancho))
    return puertos


def _construir_grafo_pasillos(
    veh_aisles: list[dict],
    puertos_por_bloque: dict[str, list[tuple[str, tuple[float, float], float]]],
) -> dict[tuple[float, float], list[tuple[tuple[float, float], float]]]:
    """Construye el grafo de ejes de pasillos vehiculares con los puertos adyacentes."""
    lines = [(a["id"], _aisle_centerline(a), a) for a in veh_aisles]
    points_per_aisle: dict[str, set[tuple[float, float]]] = {
        a["id"]: set() for a in veh_aisles
    }
    cross_edges = _build_aisle_crossings(lines, points_per_aisle)

    for puertos in puertos_por_bloque.values():
        for aid, pt, _ in puertos:
            points_per_aisle[aid].add(pt)

    graph: dict[tuple[float, float], list[tuple[tuple[float, float], float]]] = {}

    def add_edge(u: tuple[float, float], v: tuple[float, float], w: float) -> None:
        if u == v:
            return
        graph.setdefault(u, []).append((v, w))
        graph.setdefault(v, []).append((u, w))

    for aid, (typ, _, _, _), _ in lines:
        pts = sorted(
            points_per_aisle[aid],
            key=(lambda p: p[0]) if typ == "H" else (lambda p: p[1]),
        )
        for p, q in pairwise(pts):
            add_edge(p, q, abs(p[0] - q[0]) + abs(p[1] - q[1]))

    for u, v, w in cross_edges:
        add_edge(u, v, w)

    return graph


def _dijkstra_pasillos(
    graph: dict[tuple[float, float], list[tuple[tuple[float, float], float]]],
    origen: tuple[float, float],
) -> dict[tuple[float, float], float]:
    """Calcula la distancia mínima sobre el grafo de ejes desde ``origen``."""
    return _dijkstra_from_ports(graph, [origen])


def _extraer_slots_grupo(
    lay: dict, cid: str, veh_aisles: list[dict], drop: set[str]
) -> tuple[list[tuple], dict[str, list[tuple[str, tuple[float, float], float]]]]:
    """Extrae módulos 8×8 m y puertos adyacentes para un grupo canónico."""
    meta = []
    puertos_grupo: dict[str, list[tuple[str, tuple[float, float], float]]] = {}
    for e in lay["elementos"]:
        if e["canonical_id"] != cid:
            continue
        nx = round(e["ancho_m"] / 8.0)
        ny = round(e["alto_m"] / 8.0)
        if nx * ny != e["unidades_subbloque"]:
            raise ValueError(f"Sub-bloque incompatible con módulos 8×8 m: {e['id']}")
        for ix in range(nx):
            for iy in range(ny):
                sid = f"{e['id']}_{ix}_{iy}"
                if sid in drop:
                    continue
                blk = iu._block(
                    sid,
                    "prod",
                    e["x_m"] + ix * 8.0,
                    e["y_m"] + iy * 8.0,
                    8.0,
                    8.0,
                    "any1",
                    "aluminio",
                    sid,
                    sid,
                    1,
                )
                puertos = _puertos_y_anchos(blk, veh_aisles)
                if not puertos:
                    raise ValueError(f"Módulo sin pasillo vehicular adyacente: {sid}")
                ramales = [p[0] for p in puertos if p[0].startswith("BR-")]
                primario = ramales[0] if ramales else puertos[0][0]
                meta.append((primario, blk["x_m"], blk["y_m"], sid, blk, puertos))
                puertos_grupo[sid] = puertos
    meta.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
    return meta, puertos_grupo


def _extraer_slots_locales(
    lay: dict, veh_aisles: list[dict], drop: set[str]
) -> tuple[
    dict[str, list[tuple[str, tuple[float, float], float]]],
    dict[str, tuple[str, tuple[float, float], float]],
    dict[str, list[str]],
    dict[str, list[tuple]],
]:
    """Extrae los puertos de esperas y los módulos 8×8 m de cada grupo de CUL-01."""
    puertos_por_bloque: dict[str, list[tuple[str, tuple[float, float], float]]] = {}
    puerto_fijo: dict[str, tuple[str, tuple[float, float], float]] = {}
    for elem in lay["elementos"]:
        if elem["id"] in STAGING_IDS:
            ps = _puertos_y_anchos(elem, veh_aisles)
            if not ps:
                raise ValueError(
                    f"Espera o base sin pasillo vehicular adyacente: {elem['id']}"
                )
            puertos_por_bloque[elem["id"]] = ps
            puerto_fijo[elem["id"]] = ps[0]

    slots: dict[str, list[str]] = {}
    slots_raw: dict[str, list[tuple]] = {}
    for cid in GRUPOS_CANONICOS:
        meta, puertos_grupo = _extraer_slots_grupo(lay, cid, veh_aisles, drop)
        puertos_por_bloque.update(puertos_grupo)
        slots[cid] = [x[3] for x in meta]
        slots_raw[cid] = meta
    return puertos_por_bloque, puerto_fijo, slots, slots_raw


def _seleccionar_puertos_slots(
    slots_raw: dict[str, list[tuple]],
    esp_dmaps: dict[str, dict[tuple[float, float], float]],
    puerto_fijo: dict[str, tuple[str, tuple[float, float], float]],
) -> dict[str, list[dict]]:
    """Fija el puerto frontal óptimo de cada módulo 8×8 m hacia su(s) espera(s)."""
    esps_por_grupo = {
        "CUL-01-BRUTO": ("ESP-CUL-B-OUT",),
        "CUL-01-A": ("ESP-CUL-A-IN", "ESP-CUL-A-OUT"),
        "CUL-01-CIERRES": ("ESP-CUL-C-IN",),
    }
    slots_meta: dict[str, list[dict]] = {}
    for cid in GRUPOS_CANONICOS:
        esps = esps_por_grupo[cid]
        lista_meta = []
        for x in slots_raw[cid]:
            sid, ps = x[3], x[5]
            best = min(
                ps,
                key=lambda p: (
                    round(
                        sum(
                            esp_dmaps[eid][p[1]]
                            + p[2] / 2.0
                            + puerto_fijo[eid][2] / 2.0
                            for eid in esps
                        ),
                        6,
                    ),
                    0 if p[0].startswith("BR-") else 1,
                    p[0],
                ),
            )
            puerto_fijo[sid] = best
            lista_meta.append(
                {
                    "slot_id": sid,
                    "x_m": x[1],
                    "y_m": x[2],
                    "pasillo_primario": x[0],
                    "puerto_frente_pasillo": best[0],
                    "puerto_frente_xy": list(best[1]),
                    "pasillos_adyacentes": [p[0] for p in ps],
                }
            )
        slots_meta[cid] = lista_meta
    return slots_meta


def _pares_subgrafos(slots: dict[str, list[str]]) -> set[tuple[str, str]]:
    """Construye el conjunto de pares origen-destino necesarios en cada subgrafo."""
    subgrafos = [
        list(STAGING_IDS),
        ["BASE-MAN-CUL", "ESP-CUL-B-OUT"] + slots["CUL-01-BRUTO"],
        ["BASE-MAN-CUL", "ESP-CUL-A-IN", "ESP-CUL-A-OUT"] + slots["CUL-01-A"],
        ["BASE-MAN-CUL", "ESP-CUL-C-IN"] + slots["CUL-01-CIERRES"],
    ]
    pares_necesarios: set[tuple[str, str]] = set()
    for grupo_nodos in subgrafos:
        for i, u in enumerate(grupo_nodos):
            pares_necesarios.add((u, u))
            for v in grupo_nodos[i + 1 :]:
                pares_necesarios.add((u, v))
                pares_necesarios.add((v, u))
    return pares_necesarios


def _calcular_distancias_locales(
    slots: dict[str, list[str]],
    puerto_fijo: dict[str, tuple[str, tuple[float, float], float]],
    graph: dict[tuple[float, float], list[tuple[tuple[float, float], float]]],
    layout_id: str,
) -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], float]]:
    """Calcula y verifica simetría de distancias eje y borde-a-borde por subgrafo."""
    target_ids = list(STAGING_IDS) + [
        sid for cid in GRUPOS_CANONICOS for sid in slots[cid]
    ]
    pares_necesarios = _pares_subgrafos(slots)

    dmaps_pt: dict[tuple[float, float], dict[tuple[float, float], float]] = {}
    dist_borde: dict[tuple[str, str], float] = {}
    dist_eje: dict[tuple[str, str], float] = {}
    for src in target_ids:
        _aid_s, pt_s, w_s = puerto_fijo[src]
        dm = dmaps_pt.get(pt_s)
        if dm is None:
            dm = _dijkstra_pasillos(graph, pt_s)
            dmaps_pt[pt_s] = dm
        for dst in target_ids:
            if (src, dst) not in pares_necesarios:
                continue
            if src == dst:
                dist_borde[(src, dst)] = 0.0
                dist_eje[(src, dst)] = 0.0
            else:
                _, pt_d, w_d = puerto_fijo[dst]
                de = dm[pt_d]
                dist_eje[(src, dst)] = _r2(de)
                dist_borde[(src, dst)] = _r2(de + w_s / 2.0 + w_d / 2.0)

    for (u, v), val in dist_borde.items():
        if abs(val - dist_borde[(v, u)]) > 1e-9:
            raise AssertionError(f"Distancia asimétrica en {layout_id}: {u} <-> {v}")
    return dist_borde, dist_eje


def _validar_distancias_traspaso(
    sol: dict,
    layout_id: str,
    dist_borde: dict[tuple[str, str], float],
    dist_eje: dict[tuple[str, str], float],
) -> dict:
    """Contrasta las distancias calculadas contra las publicadas en encaje-espacial-iu."""
    dist_traspaso = sol["analisis"][layout_id]["distancias_traspaso"]
    for link_key in ("L1_BRUTO_A", "L2_A_CIERRES"):
        orig = dist_traspaso[link_key]["origen"]
        dst = dist_traspaso[link_key]["destino"]
        borde_pub = dist_traspaso[link_key]["borde_a_borde_m"]
        eje_pub = dist_traspaso[link_key]["eje_m"]
        assert dist_borde[("BASE-MAN-CUL", orig)] == borde_pub["acceso"]
        assert dist_borde[(orig, dst)] == borde_pub["ida"]
        assert dist_borde[(dst, "BASE-MAN-CUL")] == borde_pub["retorno_base"]
        assert dist_borde[(dst, orig)] == borde_pub["retorno_vacia"]
        assert dist_eje[("BASE-MAN-CUL", orig)] == eje_pub["acceso"]
        assert dist_eje[(orig, dst)] == eje_pub["ida"]
        assert dist_eje[(dst, "BASE-MAN-CUL")] == eje_pub["retorno_base"]
        assert dist_eje[(dst, orig)] == eje_pub["retorno_vacia"]
    return dist_traspaso


def _resumir_distancias_locales(
    slots: dict[str, list[str]],
    dist_eje: dict[tuple[str, str], float],
    dist_borde: dict[tuple[str, str], float],
) -> dict:
    """Resume mínimos, medias y máximos de distancia local para cada tramo."""
    resumen = {}
    for etiqueta, cid, esp in (
        ("CUL-BRUTO_a_ESP-CUL-B-OUT", "CUL-01-BRUTO", "ESP-CUL-B-OUT"),
        ("ESP-CUL-A-IN_a_CUL-A", "CUL-01-A", "ESP-CUL-A-IN"),
        ("CUL-A_a_ESP-CUL-A-OUT", "CUL-01-A", "ESP-CUL-A-OUT"),
        ("ESP-CUL-C-IN_a_CUL-CIERRES", "CUL-01-CIERRES", "ESP-CUL-C-IN"),
    ):
        ejes = [dist_eje[(sid, esp)] for sid in slots[cid]]
        bordes = [dist_borde[(sid, esp)] for sid in slots[cid]]
        resumen[etiqueta] = {
            "n_maquinas": len(slots[cid]),
            "eje_min_m": _r2(min(ejes)),
            "eje_media_m": _r2(sum(ejes) / len(ejes)),
            "eje_max_m": _r2(max(ejes)),
            "borde_min_m": _r2(min(bordes)),
            "borde_media_m": _r2(sum(bordes) / len(bordes)),
            "borde_max_m": _r2(max(bordes)),
        }
    return resumen


def extraer_geometria_local(
    layout_id: str,
    parque_49: bool = False,
    encaje: dict | None = None,
    drop_override: tuple[str, ...] | None = None,
) -> dict:
    """Extrae módulos 8×8 m, puerto frontal único por módulo y distancias eje/borde."""
    if layout_id not in SUBCONJUNTO_44:
        raise ValueError(f"Implantación no admitida: {layout_id}")
    if encaje is None:
        encaje = ad.load(ROOT / ENCAJE_PATH)

    sol = encaje["solucion_cul01_dedicado_45"]
    lay = deepcopy(sol["layouts"][layout_id])
    retirados_44 = set(SUBCONJUNTO_44[layout_id])
    drop = (
        set(drop_override)
        if drop_override is not None
        else (retirados_44 if parque_49 else set())
    )

    veh_aisles = [
        a
        for a in lay["elementos"]
        if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19
    ]
    puertos_por_bloque, puerto_fijo, slots, slots_raw = _extraer_slots_locales(
        lay, veh_aisles, drop
    )
    graph = _construir_grafo_pasillos(veh_aisles, puertos_por_bloque)
    esp_dmaps = {
        eid: _dijkstra_pasillos(graph, puerto_fijo[eid][1]) for eid in STAGING_IDS
    }
    slots_meta = _seleccionar_puertos_slots(slots_raw, esp_dmaps, puerto_fijo)
    dist_borde, dist_eje = _calcular_distancias_locales(
        slots, puerto_fijo, graph, layout_id
    )
    dist_traspaso = _validar_distancias_traspaso(sol, layout_id, dist_borde, dist_eje)
    resumen_distancias = _resumir_distancias_locales(slots, dist_eje, dist_borde)

    slots_comunes_cul_a = [sid for sid in slots["CUL-01-A"] if sid not in drop]
    return {
        "layout_id": layout_id,
        "parque_49": parque_49,
        "parque_total": sum(len(v) for v in slots.values()),
        "centros": (
            len(slots["CUL-01-BRUTO"]),
            len(slots["CUL-01-A"]),
            len(slots["CUL-01-CIERRES"]),
        ),
        "slots_retirados_49": sorted(drop),
        "slots_comunes_cul_a": slots_comunes_cul_a,
        "slots": slots,
        "slots_meta": slots_meta,
        "dist_borde": dist_borde,
        "dist_eje": dist_eje,
        "distancias_traspaso": dist_traspaso,
        "resumen_distancias_locales_m": resumen_distancias,
    }


def tour_optimo(
    dist_borde: dict[tuple[str, str], float],
    dist_eje: dict[tuple[str, str], float],
    inicio: str,
    fin: str,
    paradas: list[str] | tuple[str, ...],
) -> tuple[float, float, tuple[str, ...]]:
    """Devuelve la ruta de menor distancia borde-a-borde sobre hasta 4 paradas."""
    unicas = tuple(dict.fromkeys(paradas))
    if not unicas:
        raise ValueError("Se requiere al menos una parada para calcular el recorrido")
    if len(unicas) == 1:
        s = unicas[0]
        return (
            _r2(dist_borde[(inicio, s)] + dist_borde[(s, fin)]),
            _r2(dist_eje[(inicio, s)] + dist_eje[(s, fin)]),
            unicas,
        )
    mejor_b = inf
    mejor_perm = unicas
    for perm in itertools.permutations(unicas):
        d_b = dist_borde[(inicio, perm[0])]
        for a, b in pairwise(perm):
            d_b += dist_borde[(a, b)]
        d_b += dist_borde[(perm[-1], fin)]
        if d_b < mejor_b - 1e-9:
            mejor_b = d_b
            mejor_perm = perm
    d_e = dist_eje[(inicio, mejor_perm[0])]
    for a, b in pairwise(mejor_perm):
        d_e += dist_eje[(a, b)]
    d_e += dist_eje[(mejor_perm[-1], fin)]
    return _r2(mejor_b), _r2(d_e), mejor_perm


def _tiempos_enlace_desde_distancias(
    distancias_traspaso: dict, velocidad_m_s: float = VELOCIDAD_REF_M_S
) -> tuple[tuple[tuple[float, float], ...], tuple[tuple[float, ...], ...]]:
    """Calcula los tiempos de misiones llenas y vacías entre ESP-* a velocidad dada."""
    tiempos_full = []
    tiempos_vacia = []
    for key in ("L1_BRUTO_A", "L2_A_CIERRES"):
        b = distancias_traspaso[key]["borde_a_borde_m"]
        t_toma = round(
            b["acceso"] / velocidad_m_s + MANIOBRAS_ESP_S["recogida_llena"], 2
        )
        t_ent = round(
            t_toma + b["ida"] / velocidad_m_s + MANIOBRAS_ESP_S["entrega_llena"], 2
        )
        tiempos_full.append((t_toma, t_ent))
        tiempos_vacia.append(
            (
                MANIOBRAS_ESP_S["recogida_vacia"],
                b["retorno_vacia"] / velocidad_m_s,
                MANIOBRAS_ESP_S["deposito_vacia"],
                b["acceso"] / velocidad_m_s,
                b["retorno_base"] / velocidad_m_s,
            )
        )
    return tuple(tiempos_full), tuple(tiempos_vacia)


def recuperar_referencia_entre_esperas(encaje: dict | None = None) -> dict:
    """Reproduce y verifica los 4 casos de referencia entre esperas con cunas cerradas."""
    if encaje is None:
        encaje = ad.load(ROOT / ENCAJE_PATH)
    sol = encaje["solucion_cul01_dedicado_45"]
    ref = det.construir_referencia()
    objetivo = VENTANA_DEFECTO[1] - VENTANA_DEFECTO[0]
    casos = {}
    for layout_id, _parque_44, centros in (
        ("I-45", False, (8, 19, 18)),
        ("I-45", True, (8, 18, 18)),
        ("U-45", False, (8, 19, 18)),
        ("U-45", True, (8, 18, 18)),
    ):
        dist_tr = sol["analisis"][layout_id]["distancias_traspaso"]
        t_full, t_vac = _tiempos_enlace_desde_distancias(dist_tr, VELOCIDAD_REF_M_S)
        r = cfc.simular_cunas_cerradas(
            ref,
            centros,
            PIEZAS_SERIE,
            PLAZAS_EXTREMO,
            CUNAS_POR_ENLACE,
            t_full,
            t_vac,
            plazas_vacias_extremo=PLAZAS_VACIAS_EXTREMO,
            compartido=False,
            ventana=VENTANA_DEFECTO,
            comprobar=True,
        )
        fila_pub = next(
            row
            for row in sol["analisis"][layout_id]["verificacion_cunas_cerradas_des"]
            if row["velocidad_m_s"] == VELOCIDAD_REF_M_S
            and row["parque"] == sum(centros)
            and row["cunas_por_enlace"] == CUNAS_POR_ENLACE
            and not row["compartido"]
        )
        assert r["salidas"] == fila_pub["salidas"]
        assert r["variacion_wip"] == fila_pub["variacion_wip"]
        assert list(r["viajes_vacia_acoplado"]) == fila_pub["viajes_vacia_acoplado"]
        assert (
            list(r["viajes_vacia_independiente"])
            == fila_pub["viajes_vacia_independiente"]
        )
        assert (
            list(r["viajes_vacia_independiente_ventana"])
            == fila_pub["viajes_vacia_independiente_ventana"]
        )
        assert list(r["viajes_reserva_base"]) == fila_pub["viajes_reserva_base"]
        assert list(r["pico_orig_total"]) == fila_pub["pico_orig_total"]
        assert list(r["pico_dest_total"]) == fila_pub["pico_dest_total"]
        assert list(r["pico_dest_vacias"]) == fila_pub["pico_dest_vacias"]
        assert list(r["pico_base_vacias"]) == fila_pub["pico_base_vacias"]
        clave = f"{layout_id}_{sum(centros)}"
        casos[clave] = {
            "layout_id": layout_id,
            "parque": sum(centros),
            "centros": list(centros),
            "entradas": r["entradas"],
            "salidas": r["salidas"],
            "deficit": max(0, r["entradas"] - r["salidas"]),
            "variacion_wip": r["variacion_wip"],
            "terminadas": r["terminadas"],
            "vaciado_s": _r3(r["vaciado_s"]),
            "bloqueo_s_por_entrada": [_r3(x / objetivo) for x in r["bloqueo_s"]],
            "hambre_s_por_entrada": [_r3(x / objetivo) for x in r["hambre_s"]],
            "viajes_llenas": list(r["viajes_llenas"]),
            "viajes_vacia_acoplado": list(r["viajes_vacia_acoplado"]),
            "viajes_vacia_independiente": list(r["viajes_vacia_independiente"]),
            "viajes_vacia_independiente_ventana": list(
                r["viajes_vacia_independiente_ventana"]
            ),
            "viajes_reserva_base": list(r["viajes_reserva_base"]),
            "pico_orig_plazas": list(r["pico_orig_plazas"]),
            "pico_orig_total": list(r["pico_orig_total"]),
            "pico_dest_plazas": list(r["pico_dest_plazas"]),
            "pico_dest_total": list(r["pico_dest_total"]),
            "pico_dest_vacias": list(r["pico_dest_vacias"]),
            "pico_base_vacias": list(r["pico_base_vacias"]),
        }
    return casos


_ST_HAMB = 0
_ST_PREP = 1
_ST_PROC = 2
_ST_ESP = 3
_ST_BLOQ = 4
_ST_PARADA = 5

_BUCKET_POR_ESTADO = {
    "LIBRE": _ST_HAMB,
    "ESPERANDO_PERSONAL": _ST_ESP,
    "BLOQUEADA": _ST_BLOQ,
    "PARADA": _ST_PARADA,
}


@dataclass(frozen=True)
class ParadaCULA:
    """Interrupción de una fase automática en un centro de CUL-A."""

    slot_id: str
    inicio_s: float
    duracion_s: float


@dataclass
class _CNC:
    """Representa una máquina individual de CUL-01 con sus soportes locales."""

    idx: int
    slot_id: str
    grupo: int
    estado: str = "LIBRE"
    estado_bucket: int = _ST_HAMB
    in_buf: int = 0
    in_res: int = 0
    in_ts: deque = field(default_factory=deque)
    out_buf: int = 0
    out_res: int = 0
    out_unres_ts: deque = field(default_factory=deque)
    fases_pend: deque = field(default_factory=deque)
    fase_actual: tuple[float, bool, bool] | None = None
    fin_fase_s: float | None = None
    fin_est_s: float = 0.0
    libre_desde: float = 0.0
    pico_in: int = 0
    pico_out: int = 0
    procesadas: int = 0


@dataclass
class _EnlaceEstado:
    """Conserva el inventario cerrado de cunas, plazas y métricas de un enlace."""

    orig_name: str
    dest_name: str
    n_cunas: int
    cap_extremo: int
    acopio_libres: int
    reparto_libres: int
    sop_out_total: int = 0
    sop_in_total: int = 0
    orig_cunas: deque = field(default_factory=deque)
    res_orig_full: int = 0
    orig_vacias: int = 0
    en_acopio_cunas: int = 0
    en_acopio_pcs: int = 0
    viaje_cargada: int = 0
    viaje_piezas: int = 0
    dest_cunas: deque = field(default_factory=deque)
    dest_llenas: int = 0  # Incluye las reservadas hasta su retirada física.
    estado_picos: tuple | None = None
    res_dest: int = 0
    res_dest_cero: int = 0
    dest_vacias: int = 0
    res_dest_vacia: int = 0
    en_reparto_cunas: int = 0
    en_reparto_pcs: int = 0
    viaje_vacia: int = 0
    base_vacias: int = 0
    inter_ocupado: bool = False
    inter_busy_s: float = 0.0
    inter_misiones_serie: int = 0
    inter_misiones_ventana: int = 0
    inter_dur_ventana: list = field(default_factory=list)
    acopio_busy_s: float = 0.0
    acopio_misiones_serie: int = 0
    acopio_misiones_ventana: int = 0
    acopio_dist_borde_ventana: list = field(default_factory=list)
    acopio_dist_eje_ventana: list = field(default_factory=list)
    acopio_dur_ventana: list = field(default_factory=list)
    acopio_paradas_ventana: list = field(default_factory=list)
    acopio_piezas_ventana: list = field(default_factory=list)
    reparto_busy_s: float = 0.0
    reparto_misiones_serie: int = 0
    reparto_misiones_ventana: int = 0
    reparto_dist_borde_ventana: list = field(default_factory=list)
    reparto_dist_eje_ventana: list = field(default_factory=list)
    reparto_dur_ventana: list = field(default_factory=list)
    reparto_paradas_ventana: list = field(default_factory=list)
    reparto_piezas_ventana: list = field(default_factory=list)
    viajes_vacia_acoplado_serie: int = 0
    viajes_vacia_acoplado_ventana: int = 0
    viajes_vacia_indep_serie: int = 0
    viajes_vacia_indep_ventana: int = 0
    viajes_reserva_base_serie: int = 0
    viajes_reserva_base_ventana: int = 0
    acopio_desde_base_serie: int = 0
    acopio_desde_base_ventana: int = 0
    desvio_reparto_base_serie: int = 0
    desvio_reparto_base_ventana: int = 0
    retenciones_cero_dest_serie: int = 0
    retenciones_cero_dest_ventana: int = 0
    retenciones_cero_dest_efectivas_serie: int = 0
    retenciones_cero_dest_efectivas_ventana: int = 0
    pico_orig_llenas_fisicas_serie: int = 0
    pico_orig_llenas_fisicas_ventana: int = 0
    pico_orig_llenas_res: int = 0
    pico_orig_vacias: int = 0
    pico_orig_vacias_ventana: int = 0
    pico_orig_total: int = 0
    pico_orig_total_ventana: int = 0
    pico_dest_llenas_fisicas_serie: int = 0
    pico_dest_llenas_fisicas_ventana: int = 0
    pico_dest_llenas_res: int = 0
    pico_dest_vacias: int = 0
    pico_dest_vacias_ventana: int = 0
    pico_dest_total: int = 0
    pico_dest_total_ventana: int = 0
    pico_base_vacias: int = 0
    min_base_vacias: int = 0
    area_orig_llenas_fisicas: float = 0.0
    area_orig_llenas: float = 0.0
    area_orig_total: float = 0.0
    area_dest_llenas_fisicas: float = 0.0
    area_dest_llenas: float = 0.0
    area_dest_total: float = 0.0
    area_base_vacias: float = 0.0
    area_sop_out_pcs: float = 0.0
    area_sop_in_pcs: float = 0.0
    pico_sop_out_total: int = 0
    pico_sop_out_total_ventana: int = 0
    pico_sop_in_total: int = 0
    pico_sop_in_total_ventana: int = 0
    espera_formacion_s: list = field(default_factory=list)
    espera_despacho_acopio_s: list = field(default_factory=list)
    espera_viaje_acopio_s: list = field(default_factory=list)
    espera_soporte_salida_s: list = field(default_factory=list)
    espera_esp_out_disp_s: list = field(default_factory=list)
    espera_esp_out_rec_s: list = field(default_factory=list)
    espera_esp_in_disp_s: list = field(default_factory=list)
    espera_soporte_entrada_s: list = field(default_factory=list)
    dif_acopio_vehiculo: int = 0
    dif_acopio_esp_lleno: int = 0
    dif_acopio_sin_vacia: int = 0
    dif_inter_ocupado: int = 0
    dif_inter_esp_lleno: int = 0
    dif_reparto_vehiculo: int = 0
    dif_reparto_sin_hueco: int = 0
    _flag_dif_acopio: str | None = None
    _flag_dif_inter: str | None = None
    _flag_dif_reparto: str | None = None

    def __post_init__(self) -> None:
        """Sitúa las cunas iniciales en el origen del enlace y el resto en la base."""
        self.orig_vacias = min(self.n_cunas, self.cap_extremo)
        self.base_vacias = self.n_cunas - self.orig_vacias
        self.pico_orig_vacias = self.orig_vacias
        self.pico_orig_total = self.orig_vacias
        self.pico_base_vacias = self.base_vacias
        self.min_base_vacias = self.base_vacias

    def total_cunas(self) -> int:
        """Devuelve el inventario físico total de cunas en este enlace."""
        return (
            len(self.orig_cunas)
            + self.orig_vacias
            + self.en_acopio_cunas
            + self.viaje_cargada
            + len(self.dest_cunas)
            + self.dest_vacias
            + self.en_reparto_cunas
            + self.viaje_vacia
            + self.base_vacias
        )

    def total_piezas(self) -> int:
        """Devuelve el número total de piezas alojadas o en tránsito en el enlace."""
        return (
            sum(c[0] for c in self.orig_cunas)
            + self.en_acopio_pcs
            + self.viaje_piezas
            + sum(abs(c[0]) for c in self.dest_cunas)
            + self.en_reparto_pcs
        )


class _SimuladorRepartoLocal:
    """Motor DES acoplado para CUL-01 con reparto local, soportes y atención finita."""

    def __init__(
        self,
        geometria: dict,
        referencia: dict,
        fases_cul01: dict,
        *,
        piezas: int,
        ventana: tuple[int, int],
        cap_soporte_local: int,
        n_medios_local: tuple[int, int, int, int],
        n_operarios: int | None,
        velocidad_m_s: float,
        t_pieza_local_s: float,
        comprobar: bool,
        parada: ParadaCULA | None = None,
        registrar_salidas: bool = False,
    ) -> None:
        """Inicializa máquinas, enlaces, personal, calendarios de corte y cola de eventos."""
        if piezas < 1 or cap_soporte_local < 1 or min(n_medios_local) < 1:
            raise ValueError(
                "Se requieren piezas, capacidad local y medios locales positivos"
            )
        if n_operarios is not None and n_operarios < 1:
            raise ValueError("La dotación de operarios debe ser positiva o None")
        if velocidad_m_s <= 0 or t_pieza_local_s < 0:
            raise ValueError(
                "Velocidad positiva y tiempo por pieza no negativo obligatorios"
            )

        self.geometria = geometria
        self.dist_borde = geometria["dist_borde"]
        self.dist_eje = geometria["dist_eje"]
        self.intervalo = referencia["intervalo_s"]
        self.piezas = piezas
        self.ventana = ventana
        self.cap_local = cap_soporte_local
        self.n_medios_local = n_medios_local
        self.n_operarios = n_operarios
        self.velocidad = velocidad_m_s
        self.t_pieza = t_pieza_local_s
        self.comprobar = comprobar

        self.inicio_med = ventana[0] * self.intervalo
        self.fin_med = ventana[1] * self.intervalo
        self.dur_win = self.fin_med - self.inicio_med
        self.cul_subs = tuple(
            paso.suboperaciones[0] for paso in referencia["rutas"]["CUL"][1:4]
        )
        self.fases_grupo = tuple(fases_cul01[sub.id] for sub in self.cul_subs)
        self.tiempos_full, self.tiempos_vacia = _tiempos_enlace_desde_distancias(
            geometria["distancias_traspaso"], velocidad_m_s
        )

        self.cncs = [
            [_CNC(idx, sid, g) for idx, sid in enumerate(geometria["slots"][cid])]
            for g, cid in enumerate(GRUPOS_CANONICOS)
        ]
        self.parada = parada
        self.instantes_salida: list[float] | None = [] if registrar_salidas else None
        self.cap_extremo = PLAZAS_EXTREMO + PLAZAS_VACIAS_EXTREMO
        self.enlaces = [
            _EnlaceEstado(
                "ESP-CUL-B-OUT",
                "ESP-CUL-A-IN",
                CUNAS_POR_ENLACE,
                self.cap_extremo,
                n_medios_local[0],
                n_medios_local[1],
            ),
            _EnlaceEstado(
                "ESP-CUL-A-OUT",
                "ESP-CUL-C-IN",
                CUNAS_POR_ENLACE,
                self.cap_extremo,
                n_medios_local[2],
                n_medios_local[3],
            ),
        ]

        self.pers_total = n_operarios if n_operarios is not None else 10**9
        self.pers_libres = self.pers_total
        self.pers_cola: deque[tuple[float, int, int]] = deque()
        self.pers_ocupados_area_s = 0.0
        self.pers_pico_serie = 0
        self.pers_pico_ventana = 0
        self.pers_demoras_ventana = 0
        self.pers_espera_total_ventana_s = 0.0
        self.pers_espera_grupo_s = [0.0, 0.0, 0.0]

        self.iniciadas = [0, 0, 0]
        self.procesadas = [0, 0, 0]
        self.cola_entrada = 0
        self.cola_entrada_area_s = 0.0
        self.cola_entrada_pico_serie = 0
        self.cola_entrada_pico_ventana = 0
        self.admitidas = 0
        self.entradas_med = 0
        self.salidas_med = 0

        self.wip_area_s = 0.0
        self.wip_min_ventana = inf
        self.wip_max_ventana = 0
        n_bloques = max(1, (ventana[1] - ventana[0] + 999) // 1000)
        self.salidas_bloques = [0] * n_bloques
        self.cortes_k = list(range(ventana[0], ventana[1] + 1, 1000))
        if self.cortes_k[-1] != ventana[1]:
            self.cortes_k.append(ventana[1])
        self.idx_corte = 0
        self.wip_cortes: dict[int, int] = {}
        self.cola_cortes: dict[int, int] = {}

        self.eventos: list = []
        self.secuencia = count()
        self.ahora = 0.0
        self._tour_cache: dict[
            tuple[str, str, tuple[str, ...]], tuple[float, float, tuple[str, ...]]
        ] = {}
        self.estado_cnt: list[list[int]] = [
            [len(self.cncs[g]), 0, 0, 0, 0, 0] for g in range(3)
        ]
        self.estado_s: list[list[float]] = [[0.0] * len(row) for row in self.estado_cnt]

    def _prog(self, t: float, fn, *args) -> None:
        """Encola un evento con orden FIFO para empates exactos de reloj."""
        heappush(self.eventos, (t, next(self.secuencia), fn, args))

    def _tour_cacheado(
        self, inicio: str, fin: str, paradas: tuple[str, ...]
    ) -> tuple[float, float, tuple[str, ...]]:
        """Cachea el tour óptimo para evitar recalcular permutaciones repetidas."""
        clave = (inicio, fin, paradas)
        res = self._tour_cache.get(clave)
        if res is None:
            res = tour_optimo(self.dist_borde, self.dist_eje, inicio, fin, paradas)
            self._tour_cache[clave] = res
        return res

    def _fijar_estado(self, m: _CNC, nuevo_estado: str, es_prep: bool = False) -> None:
        """Actualiza el estado de la máquina y los contadores agregados por grupo."""
        cnts = self.estado_cnt[m.grupo]
        cnts[m.estado_bucket] -= 1
        if nuevo_estado == "OCUPADA":
            nb = _ST_PREP if es_prep else _ST_PROC
        else:
            nb = _BUCKET_POR_ESTADO[nuevo_estado]
        m.estado = nuevo_estado
        m.estado_bucket = nb
        cnts[nb] += 1

    def _en_ventana(self, t0: float, t1: float) -> float:
        """Devuelve la fracción del intervalo ``[t0, t1)`` contenida en la ventana."""
        return max(0.0, min(t1, self.fin_med) - max(t0, self.inicio_med))

    def _en_punto_ventana(self, t: float) -> bool:
        """Indica si el instante ``t`` pertenece al tramo semiabierto de medida."""
        return self.inicio_med <= t < self.fin_med

    def _entrada(self) -> None:
        """Admite una nueva culata en la cola de entrada de CUL-BRUTO."""
        self.admitidas += 1
        self.cola_entrada += 1
        if self._en_punto_ventana(self.ahora):
            self.entradas_med += 1
        if self.admitidas < self.piezas:
            self._prog(self.admitidas * self.intervalo, self._entrada)

    def _despachar_personal(self) -> None:
        """Asigna operarios FCFS a las máquinas que esperan fase manual o reglaje."""
        while self.pers_libres > 0 and self.pers_cola:
            t_req, g, idx = self.pers_cola.popleft()
            m = self.cncs[g][idx]
            self.pers_libres -= 1
            ocupados = self.pers_total - self.pers_libres
            self.pers_pico_serie = max(self.pers_pico_serie, ocupados)
            if self._en_punto_ventana(self.ahora):
                self.pers_pico_ventana = max(self.pers_pico_ventana, ocupados)
            espera = self.ahora - t_req
            if espera > 1e-12:
                ev = self._en_ventana(t_req, self.ahora)
                if ev > 1e-12:
                    self.pers_espera_total_ventana_s += ev
                    self.pers_espera_grupo_s[g] += ev
                    self.pers_demoras_ventana += 1
            self._fijar_estado(
                m, "OCUPADA", es_prep=bool(m.fase_actual and m.fase_actual[2])
            )
            self._programar_fin_fase(m, m.fase_actual[0], True)

    def _avanzar_fase(self, g: int, idx: int) -> None:
        """Avanza a la fase siguiente de la máquina o libera/bloquea al terminar."""
        m = self.cncs[g][idx]
        if not m.fases_pend:
            m.fase_actual = None
            m.procesadas += 1
            self.procesadas[g] += 1
            if g == 2:
                if self.instantes_salida is not None:
                    self.instantes_salida.append(self.ahora)
                if self._en_punto_ventana(self.ahora):
                    self.salidas_med += 1
                    b_idx = min(
                        len(self.salidas_bloques) - 1,
                        int((self.ahora - self.inicio_med) // (1000 * self.intervalo)),
                    )
                    self.salidas_bloques[b_idx] += 1
                self._fijar_estado(m, "LIBRE")
                m.libre_desde = self.ahora
            elif m.out_buf < self.cap_local:
                m.out_buf += 1
                self.enlaces[g].sop_out_total += 1
                m.pico_out = max(m.pico_out, m.out_buf)
                m.out_unres_ts.append(self.ahora)
                self._fijar_estado(m, "LIBRE")
                m.libre_desde = self.ahora
            else:
                self._fijar_estado(m, "BLOQUEADA")
            return

        dur, manual, es_prep = m.fases_pend.popleft()
        m.fase_actual = (dur, manual, es_prep)
        if manual and dur > 0:
            self._fijar_estado(m, "ESPERANDO_PERSONAL", es_prep=es_prep)
            self.pers_cola.append((self.ahora, g, idx))
            self._despachar_personal()
        else:
            self._fijar_estado(m, "OCUPADA", es_prep=es_prep)
            self._programar_fin_fase(m, dur, False)

    def _programar_fin_fase(self, m: _CNC, duracion_s: float, manual: bool) -> None:
        """Programa el evento de finalización de la fase activa en ``m``."""
        m.fin_fase_s = self.ahora + duracion_s
        self._prog(m.fin_fase_s, self._fin_fase, m.grupo, m.idx, manual)

    def _fin_fase(self, g: int, idx: int, era_manual: bool) -> None:
        """Cierra la fase activa, libera al operario si procede y avanza."""
        m = self.cncs[g][idx]
        if m.fin_fase_s != self.ahora:
            return
        m.fin_fase_s = None
        if era_manual:
            self.pers_libres += 1
            self._despachar_personal()
        self._avanzar_fase(g, idx)

    def _parar_cul_a(self, m: _CNC, duracion_s: float) -> None:
        """Conserva la pieza y el trabajo automático pendiente durante la parada."""
        if (
            m.estado != "OCUPADA"
            or m.fase_actual is None
            or m.fase_actual[1]
            or m.fin_fase_s is None
            or m.fin_fase_s <= self.ahora
        ):
            raise ValueError(
                f"La parada requiere una fase automática activa en {m.slot_id}"
            )
        restante_s = m.fin_fase_s - self.ahora
        m.fin_fase_s = None
        m.fin_est_s += duracion_s
        self._fijar_estado(m, "PARADA")
        self._prog(self.ahora + duracion_s, self._reanudar_cul_a, m, restante_s)

    def _reanudar_cul_a(self, m: _CNC, restante_s: float) -> None:
        """Reanuda la fase automática suspendida en CUL-A tras finalizar la parada."""
        self._fijar_estado(m, "OCUPADA")
        self._programar_fin_fase(m, restante_s, False)

    def _iniciar_cnc(self, m: _CNC) -> None:
        """Arranca una pieza en ``m`` con reglaje de grupo cada 20 entradas."""
        g = m.grupo
        sub = self.cul_subs[g]
        fases: deque[tuple[float, bool, bool]] = deque()
        prep = (
            sub.preparacion_s
            if (self.iniciadas[g] % sub.lote_preparacion == 0)
            else 0.0
        )
        if prep > 0:
            fases.append((prep, True, True))
        for f in self.fases_grupo[g]:
            fases.append((f.duracion_s, f.manual, False))
        self.iniciadas[g] += 1
        m.fases_pend = fases
        m.fin_est_s = self.ahora + prep + sub.proceso_s
        self._avanzar_fase(g, m.idx)

    def _arrancar_cncs(self) -> None:
        """Alimenta centros libres desde la cola de entrada o desde su soporte local."""
        while self.cola_entrada > 0:
            libres0 = [m for m in self.cncs[0] if m.estado == "LIBRE"]
            if not libres0:
                break
            elegida = min(libres0, key=lambda x: (x.libre_desde, x.idx))
            self.cola_entrada -= 1
            self._iniciar_cnc(elegida)
        self.cola_entrada_pico_serie = max(
            self.cola_entrada_pico_serie, self.cola_entrada
        )
        if self._en_punto_ventana(self.ahora):
            self.cola_entrada_pico_ventana = max(
                self.cola_entrada_pico_ventana, self.cola_entrada
            )

        for g in (1, 2):
            if not self.enlaces[g - 1].sop_in_total or not self.estado_cnt[g][_ST_HAMB]:
                continue
            for m in self.cncs[g]:
                if m.estado == "LIBRE" and m.in_buf > 0:
                    m.in_buf -= 1
                    self.enlaces[g - 1].sop_in_total -= 1
                    t_drop = m.in_ts.popleft()
                    if self._en_punto_ventana(self.ahora):
                        self.enlaces[g - 1].espera_soporte_entrada_s.append(
                            self.ahora - t_drop
                        )
                    self._iniciar_cnc(m)

    def _acopio_recoger_pieza(
        self,
        li: int,
        m_idx: int,
        qty: int,
        lote_ts: list[float],
        t_disp: float,
        en_win_disp: bool,
    ) -> None:
        """Retira ``qty`` piezas del soporte de salida y desbloquea la CNC si procede."""
        m = self.cncs[li][m_idx]
        lk = self.enlaces[li]
        m.out_buf -= qty
        m.out_res -= qty
        lk.sop_out_total -= qty
        lk.en_acopio_pcs += qty
        if en_win_disp:
            for _ in range(qty):
                lk.espera_viaje_acopio_s.append(self.ahora - t_disp)
                lk.espera_soporte_salida_s.append(self.ahora - lote_ts.pop(0))
        if m.estado == "BLOQUEADA" and m.out_buf < self.cap_local:
            m.out_buf += 1
            lk.sop_out_total += 1
            m.pico_out = max(m.pico_out, m.out_buf)
            m.out_unres_ts.append(self.ahora)
            self._fijar_estado(m, "LIBRE")
            m.libre_desde = self.ahora

    def _acopio_depositar_cuna(self, li: int, qty: int, t_ini: float) -> None:
        """Deposita la cuna llena en ESP-OUT y libera el medio de acopio local."""
        lk = self.enlaces[li]
        lk.en_acopio_cunas -= 1
        lk.en_acopio_pcs -= qty
        lk.res_orig_full -= 1
        lk.orig_cunas.append([qty, self.ahora])
        lk.acopio_libres += 1
        lk.acopio_busy_s += self._en_ventana(t_ini, self.ahora)
        if self._en_punto_ventana(t_ini):
            lk.acopio_dur_ventana.append(self.ahora - t_ini)

    def _disponibles_acopio(self, li: int) -> list[tuple[int, float, int]]:
        """Lista las piezas disponibles en soportes de salida del grupo ``li``."""
        piezas_disp: list[tuple[int, float, int]] = []
        for m in self.cncs[li]:
            avail = m.out_buf - m.out_res
            for k in range(avail):
                urg_k = 0 if (k == 0 and m.estado == "BLOQUEADA") else 1
                piezas_disp.append((urg_k, m.out_unres_ts[k], m.idx))
        return piezas_disp

    def _motivo_bloqueo_acopio(
        self, lk: _EnlaceEstado, total_avail: int, fin_serie: bool
    ) -> str | None:
        """Devuelve el motivo por el que no puede despacharse un acopio o None."""
        if not (total_avail >= PIEZAS_CUNA or (fin_serie and total_avail > 0)):
            return "sin_lote"
        if lk.acopio_libres == 0:
            return "vehiculo"
        if len(lk.orig_cunas) + lk.res_orig_full >= PLAZAS_EXTREMO:
            return "esp_lleno"
        if lk.orig_vacias == 0 and lk.base_vacias == 0:
            return "sin_vacia"
        return None

    def _registrar_diferido_acopio(self, lk: _EnlaceEstado, motivo: str) -> None:
        """Contabiliza una única vez por transición el diferimiento de acopio en ventana."""
        if not self._en_punto_ventana(self.ahora) or lk._flag_dif_acopio == motivo:
            return
        lk._flag_dif_acopio = motivo
        if motivo == "vehiculo":
            lk.dif_acopio_vehiculo += 1
        elif motivo == "esp_lleno":
            lk.dif_acopio_esp_lleno += 1
        else:
            lk.dif_acopio_sin_vacia += 1

    def _programar_mision_acopio(
        self, li: int, lk: _EnlaceEstado, piezas_disp: list[tuple[int, float, int]]
    ) -> None:
        """Reserva piezas y programa el tour óptimo de recogida hasta ESP-OUT."""
        esp_out = lk.orig_name
        qty_target = min(PIEZAS_CUNA, len(piezas_disp))
        piezas_disp.sort()
        all_ts: list[float] = []
        por_maq_ts: dict[int, list[float]] = {}
        for _, _, m_idx in piezas_disp[:qty_target]:
            ts_p = self.cncs[li][m_idx].out_unres_ts.popleft()
            self.cncs[li][m_idx].out_res += 1
            all_ts.append(ts_p)
            por_maq_ts.setdefault(m_idx, []).append(ts_p)
        chosen = [(m_idx, len(ts_m), ts_m) for m_idx, ts_m in por_maq_ts.items()]

        lk.acopio_libres -= 1
        lk.res_orig_full += 1
        lk.en_acopio_cunas += 1
        lk.acopio_misiones_serie += 1
        en_win_disp = self._en_punto_ventana(self.ahora)
        if en_win_disp:
            lk.acopio_misiones_ventana += 1
            t_4 = max(all_ts)
            for t_ent in all_ts:
                lk.espera_formacion_s.append(max(0.0, t_4 - t_ent))
                lk.espera_despacho_acopio_s.append(max(0.0, self.ahora - t_4))

        t_ini = self.ahora
        t_cur = self.ahora
        dist_b_extra = 0.0
        dist_e_extra = 0.0
        if lk.orig_vacias == 0:
            lk.base_vacias -= 1
            lk.acopio_desde_base_serie += 1
            if en_win_disp:
                lk.acopio_desde_base_ventana += 1
            d_base_b = self.dist_borde[(esp_out, "BASE-MAN-CUL")]
            d_base_e = self.dist_eje[(esp_out, "BASE-MAN-CUL")]
            dist_b_extra += d_base_b
            dist_e_extra += d_base_e
            t_cur += d_base_b / self.velocidad + MANIOBRAS_ESP_S["recogida_vacia"]
            start_node = "BASE-MAN-CUL"
        else:
            lk.orig_vacias -= 1
            t_cur += MANIOBRAS_ESP_S["recogida_vacia"]
            start_node = esp_out

        por_sid = {
            self.cncs[li][m_idx].slot_id: (m_idx, q, ts_m) for m_idx, q, ts_m in chosen
        }
        d_tour_b, d_tour_e, perm = self._tour_cacheado(
            start_node, esp_out, tuple(por_sid)
        )
        if en_win_disp:
            lk.acopio_dist_borde_ventana.append(_r2(dist_b_extra + d_tour_b))
            lk.acopio_dist_eje_ventana.append(_r2(dist_e_extra + d_tour_e))
            lk.acopio_paradas_ventana.append(len(perm))
            lk.acopio_piezas_ventana.append(qty_target)

        prev = start_node
        for sid in perm:
            m_idx, q, ts_m = por_sid[sid]
            t_cur += self.dist_borde[(prev, sid)] / self.velocidad + q * self.t_pieza
            self._prog(
                t_cur,
                self._acopio_recoger_pieza,
                li,
                m_idx,
                q,
                ts_m,
                t_ini,
                en_win_disp,
            )
            prev = sid
        t_cur += (
            self.dist_borde[(prev, esp_out)] / self.velocidad
            + MANIOBRAS_ESP_S["entrega_llena"]
        )
        self._prog(t_cur, self._acopio_depositar_cuna, li, qty_target, t_ini)

    def _despachar_acopio(self) -> None:
        """Despacha recolectores de CNC a ESP-OUT al reunir 4 piezas o cerrar serie."""
        for li in range(2):
            lk = self.enlaces[li]
            fin_serie = self.procesadas[li] == self.piezas
            while True:
                if lk.sop_out_total < (1 if fin_serie else PIEZAS_CUNA):
                    lk._flag_dif_acopio = None
                    break
                piezas_disp = self._disponibles_acopio(li)
                motivo = self._motivo_bloqueo_acopio(lk, len(piezas_disp), fin_serie)
                if motivo == "sin_lote":
                    lk._flag_dif_acopio = None
                    break
                if motivo is not None:
                    self._registrar_diferido_acopio(lk, motivo)
                    break
                lk._flag_dif_acopio = None
                self._programar_mision_acopio(li, lk, piezas_disp)

    def _promover_vacias_dest(self, lk: _EnlaceEstado) -> None:
        """Promueve cunas vacías retenidas en dest_cunas si hay hueco reservable en intercambio."""
        while lk.dest_vacias + lk.res_dest_vacia < PLAZAS_VACIAS_EXTREMO:
            idx = next(
                (k for k, (pcs, _) in enumerate(lk.dest_cunas) if pcs == 0), None
            )
            if idx is None:
                break
            del lk.dest_cunas[idx]
            lk.dest_vacias += 1

    def _depositar_vacia_base(self, lk: _EnlaceEstado) -> None:
        """Completa el depósito en BASE-MAN-CUL de una cuna vacía al llegar allí."""
        lk.viaje_vacia -= 1
        lk.base_vacias += 1

    def _depositar_vacia_inter(self, lk: _EnlaceEstado, t_ret_o: float = 0.0) -> None:
        """Deposita la cuna vacía en ESP-OUT o programa su llegada real a BASE-MAN-CUL."""
        if len(lk.orig_cunas) + lk.res_orig_full + lk.orig_vacias < self.cap_extremo:
            lk.viaje_vacia -= 1
            lk.orig_vacias += 1
        else:
            self._prog(self.ahora + t_ret_o, self._depositar_vacia_base, lk)

    def _recoger_full_inter(
        self, li: int, cantidad: int, lleva_reserva: bool, en_win_disp: bool
    ) -> None:
        """Toma la cuna llena de ESP-OUT y deposita allí la reserva de base si la traía."""
        lk = self.enlaces[li]
        cuna_qty, t_drop = lk.orig_cunas.popleft()
        if cuna_qty != cantidad:
            raise AssertionError("Inconsistencia al recoger cuna llena en ESP-OUT")
        if en_win_disp:
            lk.espera_esp_out_rec_s.append(self.ahora - t_drop)
        lk.viaje_cargada += 1
        lk.viaje_piezas = cantidad
        if lleva_reserva:
            self._depositar_vacia_inter(lk, self.tiempos_vacia[li][3])

    def _entregar_full_inter(self, li: int, cantidad: int, t_ini: float) -> None:
        """Entrega la cuna llena en ESP-IN y acopla el retorno de vacía si hay disponible."""
        lk = self.enlaces[li]
        lk.res_dest -= 1
        lk.viaje_cargada -= 1
        lk.viaje_piezas = 0
        lk.dest_cunas.append([cantidad, self.ahora])
        lk.dest_llenas += 1
        t_pick_v, t_haul_v, t_drop_v, t_ret_o, t_ret_d = self.tiempos_vacia[li]
        if lk.dest_vacias > 0:
            lk.dest_vacias -= 1
            self._promover_vacias_dest(lk)
            lk.viaje_vacia += 1
            lk.viajes_vacia_acoplado_serie += 1
            if self._en_punto_ventana(self.ahora):
                lk.viajes_vacia_acoplado_ventana += 1
            t_dep = t_pick_v + t_haul_v + t_drop_v
            self._prog(self.ahora + t_dep, self._depositar_vacia_inter, lk, t_ret_o)
            self._prog(
                self.ahora + t_dep + t_ret_o, self._fin_servicio_inter, li, t_ini
            )
        else:
            self._prog(self.ahora + t_ret_d, self._fin_servicio_inter, li, t_ini)

    def _recoger_vacia_indep_inter(self, li: int, t_ini: float) -> None:
        """Recoge una cuna vacía en ESP-IN en retorno independiente y vuelve a ESP-OUT/base."""
        lk = self.enlaces[li]
        if lk.dest_vacias <= 0:
            raise AssertionError("Retorno independiente sin cuna vacía disponible")
        lk.dest_vacias -= 1
        self._promover_vacias_dest(lk)
        lk.viaje_vacia += 1
        _, t_haul_v, t_drop_v, t_ret_o, _ = self.tiempos_vacia[li]
        t_dep = t_haul_v + t_drop_v
        self._prog(self.ahora + t_dep, self._depositar_vacia_inter, lk, t_ret_o)
        self._prog(self.ahora + t_dep + t_ret_o, self._fin_servicio_inter, li, t_ini)

    def _fin_servicio_inter(self, li: int, t_ini: float) -> None:
        """Libera el par medio-conductor dedicado del enlace inter-esperas."""
        lk = self.enlaces[li]
        lk.inter_ocupado = False
        lk.inter_busy_s += self._en_ventana(t_ini, self.ahora)
        if self._en_punto_ventana(t_ini):
            lk.inter_dur_ventana.append(self.ahora - t_ini)

    def _despachar_inter_llena(self, li: int, lk: _EnlaceEstado) -> None:
        """Despacha una cuna llena inter-esperas y reserva vacía en base si procede."""
        lk._flag_dif_inter = None
        cantidad, t_drop = lk.orig_cunas[0]
        lk.inter_ocupado = True
        lk.res_dest += 1
        lk.inter_misiones_serie += 1
        en_win = self._en_punto_ventana(self.ahora)
        if en_win:
            lk.inter_misiones_ventana += 1
            lk.espera_esp_out_disp_s.append(self.ahora - t_drop)
        lleva_reserva = lk.orig_vacias == 0 and lk.base_vacias > 0
        t_extra = 0.0
        if lleva_reserva:
            lk.base_vacias -= 1
            lk.viaje_vacia += 1
            lk.viajes_reserva_base_serie += 1
            if en_win:
                lk.viajes_reserva_base_ventana += 1
            t_pick_v, _, t_drop_v, _, _ = self.tiempos_vacia[li]
            t_extra = t_pick_v + t_drop_v
        t_toma, t_entrega = self.tiempos_full[li]
        self._prog(
            self.ahora + t_toma + t_extra,
            self._recoger_full_inter,
            li,
            cantidad,
            lleva_reserva,
            en_win,
        )
        self._prog(
            self.ahora + t_entrega + t_extra,
            self._entregar_full_inter,
            li,
            cantidad,
            self.ahora,
        )

    def _evaluar_retorno_indep_inter(
        self, li: int, lk: _EnlaceEstado, dest_ll: int
    ) -> None:
        """Programa retorno independiente de cuna vacía si el origen lo requiere."""
        if not lk.dest_vacias:
            return
        hay_cero = len(lk.dest_cunas) > lk.dest_llenas
        vaciado_final = (
            self.procesadas[li] == self.piezas
            and not lk.orig_cunas
            and lk.en_acopio_cunas == 0
            and lk.viaje_cargada == 0
        )
        necesita_retorno = (lk.orig_vacias == 0) or (
            hay_cero and (dest_ll >= PLAZAS_EXTREMO or vaciado_final)
        )
        if necesita_retorno:
            lk._flag_dif_inter = None
            lk.inter_ocupado = True
            lk.inter_misiones_serie += 1
            lk.viajes_vacia_indep_serie += 1
            if self._en_punto_ventana(self.ahora):
                lk.inter_misiones_ventana += 1
                lk.viajes_vacia_indep_ventana += 1
            t_pick_v, _, _, _, t_ret_d = self.tiempos_vacia[li]
            self._prog(
                self.ahora + t_ret_d + t_pick_v,
                self._recoger_vacia_indep_inter,
                li,
                self.ahora,
            )

    def _despachar_inter(self) -> None:
        """Despacha los pares dedicados entre esperas con retorno y rescate de bloqueo."""
        for li in range(2):
            lk = self.enlaces[li]
            if lk.inter_ocupado:
                pendientes_orig = len(lk.orig_cunas) - (lk.res_dest - lk.viaje_cargada)
                if pendientes_orig > 0 and self._en_punto_ventana(self.ahora):
                    if lk._flag_dif_inter != "vehiculo":
                        lk._flag_dif_inter = "vehiculo"
                        lk.dif_inter_ocupado += 1
                elif pendientes_orig <= 0:
                    lk._flag_dif_inter = None
                continue

            dest_ll = len(lk.dest_cunas) + lk.res_dest + lk.res_dest_cero
            if dest_ll < PLAZAS_EXTREMO and lk.orig_cunas:
                self._despachar_inter_llena(li, lk)
                continue

            if lk.orig_cunas and dest_ll >= PLAZAS_EXTREMO:
                if (
                    self._en_punto_ventana(self.ahora)
                    and lk._flag_dif_inter != "esp_lleno"
                ):
                    lk._flag_dif_inter = "esp_lleno"
                    lk.dif_inter_esp_lleno += 1
            elif not lk.orig_cunas:
                lk._flag_dif_inter = None

            self._evaluar_retorno_indep_inter(li, lk, dest_ll)

    def _reparto_tomar_cuna(self, li: int, qty: int) -> None:
        """Retira de ESP-IN la cuna ya recogida tras los 15 s de maniobra inicial."""
        lk = self.enlaces[li]
        idx = next(k for k, (pcs, _) in enumerate(lk.dest_cunas) if pcs == -qty)
        del lk.dest_cunas[idx]
        lk.dest_llenas -= 1
        lk.en_reparto_cunas += 1
        lk.en_reparto_pcs += qty

    def _reparto_entregar_pieza(self, li: int, m_idx: int, qty: int) -> None:
        """Deposita ``qty`` piezas en el soporte de entrada de la CNC destino."""
        m = self.cncs[li + 1][m_idx]
        lk = self.enlaces[li]
        m.in_res -= qty
        m.in_buf += qty
        lk.sop_in_total += qty
        m.pico_in = max(m.pico_in, m.in_buf)
        for _ in range(qty):
            m.in_ts.append(self.ahora)
        lk.en_reparto_pcs -= qty

    def _reparto_llegar_esp_in(
        self, li: int, t_ini: float, b_base: float, e_base: float, en_win_disp: bool
    ) -> None:
        """Reserva plaza vacía en ESP-IN si cabe o desvía inmediatamente a BASE-MAN-CUL."""
        lk = self.enlaces[li]
        esp_in = lk.dest_name
        t_dep_vac = MANIOBRAS_ESP_S["deposito_vacia"]
        if lk.dest_vacias + lk.res_dest_vacia < PLAZAS_VACIAS_EXTREMO:
            lk.res_dest_vacia += 1
            if en_win_disp:
                lk.reparto_dist_borde_ventana.append(_r2(b_base))
                lk.reparto_dist_eje_ventana.append(_r2(e_base))
            self._prog(
                self.ahora + t_dep_vac,
                self._reparto_depositar_vacia_espin,
                li,
                True,
                t_ini,
            )
        elif len(lk.dest_cunas) + lk.res_dest + lk.res_dest_cero < PLAZAS_EXTREMO:
            lk.res_dest_cero += 1
            lk.retenciones_cero_dest_serie += 1
            if self._en_punto_ventana(self.ahora):
                lk.retenciones_cero_dest_ventana += 1
            if en_win_disp:
                lk.reparto_dist_borde_ventana.append(_r2(b_base))
                lk.reparto_dist_eje_ventana.append(_r2(e_base))
            self._prog(
                self.ahora + t_dep_vac,
                self._reparto_depositar_vacia_espin,
                li,
                False,
                t_ini,
            )
        else:
            lk.desvio_reparto_base_serie += 1
            if self._en_punto_ventana(self.ahora):
                lk.desvio_reparto_base_ventana += 1
            d_div_b = self.dist_borde[(esp_in, "BASE-MAN-CUL")]
            d_div_e = self.dist_eje[(esp_in, "BASE-MAN-CUL")]
            if en_win_disp:
                lk.reparto_dist_borde_ventana.append(_r2(b_base + 2.0 * d_div_b))
                lk.reparto_dist_eje_ventana.append(_r2(e_base + 2.0 * d_div_e))
            t_drop = self.ahora + d_div_b / self.velocidad + t_dep_vac
            self._prog(t_drop, self._reparto_depositar_base, li)
            self._prog(
                t_drop + d_div_b / self.velocidad, self._reparto_fin_desvio, li, t_ini
            )

    def _reparto_depositar_vacia_espin(
        self, li: int, en_vacia: bool, t_ini: float
    ) -> None:
        """Completa los 10 s de depósito de cuna vacía en ESP-IN y libera el repartidor."""
        lk = self.enlaces[li]
        lk.en_reparto_cunas -= 1
        if en_vacia:
            lk.res_dest_vacia -= 1
            lk.dest_vacias += 1
        else:
            lk.res_dest_cero -= 1
            n_antes = len(lk.dest_cunas)
            lk.dest_cunas.append([0, self.ahora])
            self._promover_vacias_dest(lk)
            if len(lk.dest_cunas) > n_antes:
                lk.retenciones_cero_dest_efectivas_serie += 1
                if self._en_punto_ventana(self.ahora):
                    lk.retenciones_cero_dest_efectivas_ventana += 1
        lk.reparto_libres += 1
        lk.reparto_busy_s += self._en_ventana(t_ini, self.ahora)
        if self._en_punto_ventana(t_ini):
            lk.reparto_dur_ventana.append(self.ahora - t_ini)

    def _reparto_depositar_base(self, li: int) -> None:
        """Deja la cuna vacía desviada en BASE-MAN-CUL."""
        lk = self.enlaces[li]
        lk.en_reparto_cunas -= 1
        lk.base_vacias += 1

    def _reparto_fin_desvio(self, li: int, t_ini: float) -> None:
        """Libera el repartidor tras retornar desde BASE-MAN-CUL hasta ESP-IN."""
        lk = self.enlaces[li]
        lk.reparto_libres += 1
        lk.reparto_busy_s += self._en_ventana(t_ini, self.ahora)
        if self._en_punto_ventana(t_ini):
            lk.reparto_dur_ventana.append(self.ahora - t_ini)

    def _candidatos_reparto(self, g_dst: int) -> list[tuple[tuple, int, int]]:
        """Ordena por prioridad las CNC con huecos disponibles en su soporte de entrada."""
        cands = []
        for m in self.cncs[g_dst]:
            if m.estado == "PARADA":
                continue
            huecos = self.cap_local - (m.in_buf + m.in_res)
            if huecos > 0:
                tq = m.in_buf + m.in_res
                prio = (
                    (0, m.libre_desde, m.idx)
                    if (m.estado == "LIBRE" and tq == 0)
                    else (1 + tq, m.fin_est_s, m.idx)
                )
                cands.append((prio, m.idx, huecos))
        return sorted(cands)

    def _repartir_huecos_cnc(
        self, cands: list[tuple[tuple, int, int]], qty: int
    ) -> dict[int, int]:
        """Asigna primero una pieza por máquina candidata y luego completa el resto."""
        alloc: dict[int, int] = {}
        rem = qty
        for _, m_idx, _huecos in cands:
            if rem == 0:
                break
            alloc[m_idx] = 1
            rem -= 1
        for _, m_idx, huecos in cands:
            if rem == 0:
                break
            extra = min(rem, huecos - alloc.get(m_idx, 0))
            if extra > 0:
                alloc[m_idx] = alloc.get(m_idx, 0) + extra
                rem -= extra
        return alloc

    def _registrar_diferido_reparto(self, lk: _EnlaceEstado, motivo: str) -> None:
        """Contabiliza un diferimiento de reparto en ventana al cambiar de estado."""
        if not self._en_punto_ventana(self.ahora) or lk._flag_dif_reparto == motivo:
            return
        lk._flag_dif_reparto = motivo
        if motivo == "vehiculo":
            lk.dif_reparto_vehiculo += 1
        else:
            lk.dif_reparto_sin_hueco += 1

    def _programar_mision_reparto(
        self,
        li: int,
        lk: _EnlaceEstado,
        idx: int,
        qty: int,
        t_arr: float,
        cands: list[tuple[tuple, int, int]],
    ) -> None:
        """Reserva huecos destino y programa el tour óptimo de reparto desde ESP-IN."""
        esp_in = lk.dest_name
        g_dst = li + 1
        alloc = self._repartir_huecos_cnc(cands, qty)
        lk.dest_cunas[idx] = [-qty, t_arr]
        for m_idx, q in alloc.items():
            self.cncs[g_dst][m_idx].in_res += q
        lk.reparto_libres -= 1
        lk.reparto_misiones_serie += 1
        en_win_disp = self._en_punto_ventana(self.ahora)
        if en_win_disp:
            lk.reparto_misiones_ventana += 1
            lk.espera_esp_in_disp_s.append(self.ahora - t_arr)

        t_ini = self.ahora
        t_cur = self.ahora + MANIOBRAS_ESP_S["recogida_llena"]
        self._prog(t_cur, self._reparto_tomar_cuna, li, qty)
        por_sid = {
            self.cncs[g_dst][m_idx].slot_id: (m_idx, q) for m_idx, q in alloc.items()
        }
        d_tour_b, d_tour_e, perm = self._tour_cacheado(esp_in, esp_in, tuple(por_sid))
        if en_win_disp:
            lk.reparto_paradas_ventana.append(len(perm))
            lk.reparto_piezas_ventana.append(qty)

        prev = esp_in
        for sid in perm:
            m_idx, q = por_sid[sid]
            t_cur += self.dist_borde[(prev, sid)] / self.velocidad + q * self.t_pieza
            self._prog(t_cur, self._reparto_entregar_pieza, li, m_idx, q)
            prev = sid
        t_cur += self.dist_borde[(prev, esp_in)] / self.velocidad
        self._prog(
            t_cur,
            self._reparto_llegar_esp_in,
            li,
            t_ini,
            d_tour_b,
            d_tour_e,
            en_win_disp,
        )

    def _despachar_reparto(self) -> None:
        """Despacha repartidores de ESP-IN hacia las entradas de CUL-A y CUL-CIERRES."""
        for li in range(2):
            lk = self.enlaces[li]
            g_dst = li + 1
            if not lk.dest_llenas:
                lk._flag_dif_reparto = None
                continue
            while True:
                idx = next(
                    (k for k, (pcs, _) in enumerate(lk.dest_cunas) if pcs > 0), None
                )
                if idx is None:
                    lk._flag_dif_reparto = None
                    break
                qty, t_arr = lk.dest_cunas[idx]
                if lk.reparto_libres == 0:
                    self._registrar_diferido_reparto(lk, "vehiculo")
                    break
                cands = self._candidatos_reparto(g_dst)
                if sum(x[2] for x in cands) < qty:
                    self._registrar_diferido_reparto(lk, "sin_hueco")
                    break
                lk._flag_dif_reparto = None
                self._programar_mision_reparto(li, lk, idx, qty, t_arr, cands)

    def _actualizar_picos_enlace(
        self, li: int, lk: _EnlaceEstado, en_ventana: bool
    ) -> None:
        """Actualiza picos de serie y comprueba cotas físicas del enlace ``li``."""
        orig_ll_fis = len(lk.orig_cunas)
        orig_ll_res = orig_ll_fis + lk.res_orig_full
        orig_tot = orig_ll_res + lk.orig_vacias
        dest_ll_fis = lk.dest_llenas
        dest_ll_res = len(lk.dest_cunas) + lk.res_dest + lk.res_dest_cero
        dest_vac_res = lk.dest_vacias + lk.res_dest_vacia
        dest_tot = dest_ll_res + dest_vac_res
        if self.comprobar:
            if dest_ll_fis != sum(1 for pcs, _ in lk.dest_cunas if pcs != 0):
                raise AssertionError(f"Descuadre de cunas llenas en enlace {li}")
            if lk.total_cunas() != CUNAS_POR_ENLACE:
                raise AssertionError(
                    f"No se conservan las cunas físicas en enlace {li}: {lk.total_cunas()}"
                )
        # El primer instante de la ventana cuenta aunque la ocupación no cambie.
        estado = (
            en_ventana, orig_ll_fis, orig_ll_res, orig_tot, dest_ll_fis, dest_ll_res,
            dest_vac_res, lk.base_vacias, lk.sop_out_total, lk.sop_in_total,
        )
        if estado == lk.estado_picos:
            return
        lk.estado_picos = estado
        if en_ventana:
            lk.pico_orig_llenas_fisicas_ventana = max(
                lk.pico_orig_llenas_fisicas_ventana, orig_ll_fis
            )
            lk.pico_orig_vacias_ventana = max(
                lk.pico_orig_vacias_ventana, lk.orig_vacias
            )
            lk.pico_orig_total_ventana = max(lk.pico_orig_total_ventana, orig_tot)
            lk.pico_dest_llenas_fisicas_ventana = max(
                lk.pico_dest_llenas_fisicas_ventana, dest_ll_fis
            )
            lk.pico_dest_vacias_ventana = max(lk.pico_dest_vacias_ventana, dest_vac_res)
            lk.pico_dest_total_ventana = max(lk.pico_dest_total_ventana, dest_tot)
            lk.pico_sop_out_total_ventana = max(
                lk.pico_sop_out_total_ventana, lk.sop_out_total
            )
            lk.pico_sop_in_total_ventana = max(
                lk.pico_sop_in_total_ventana, lk.sop_in_total
            )

        lk.pico_orig_llenas_fisicas_serie = max(
            lk.pico_orig_llenas_fisicas_serie, orig_ll_fis
        )
        lk.pico_orig_llenas_res = max(lk.pico_orig_llenas_res, orig_ll_res)
        lk.pico_orig_vacias = max(lk.pico_orig_vacias, lk.orig_vacias)
        lk.pico_orig_total = max(lk.pico_orig_total, orig_tot)
        lk.pico_dest_llenas_fisicas_serie = max(
            lk.pico_dest_llenas_fisicas_serie, dest_ll_fis
        )
        lk.pico_dest_llenas_res = max(lk.pico_dest_llenas_res, dest_ll_res)
        lk.pico_dest_vacias = max(lk.pico_dest_vacias, dest_vac_res)
        lk.pico_dest_total = max(lk.pico_dest_total, dest_tot)
        lk.pico_base_vacias = max(lk.pico_base_vacias, lk.base_vacias)
        lk.min_base_vacias = min(lk.min_base_vacias, lk.base_vacias)
        lk.pico_sop_out_total = max(lk.pico_sop_out_total, lk.sop_out_total)
        lk.pico_sop_in_total = max(lk.pico_sop_in_total, lk.sop_in_total)
        if not self.comprobar:
            return
        if orig_ll_res > PLAZAS_EXTREMO or orig_tot > self.cap_extremo:
            raise AssertionError(
                f"Rebasado ESP-OUT en enlace {li}: {orig_ll_res}/{orig_tot}"
            )
        if (
            dest_ll_res > PLAZAS_EXTREMO
            or dest_vac_res > PLAZAS_VACIAS_EXTREMO
            or dest_tot > self.cap_extremo
        ):
            raise AssertionError(
                f"Rebasado ESP-IN en enlace {li}: {dest_ll_res}+{dest_vac_res}={dest_tot}"
            )

    def _comprobar_invariantes_globales(self) -> None:
        """Verifica límites locales, estados de máquinas y conservación de piezas."""
        en_cnc = 0
        for g, maquinas in enumerate(self.cncs):
            cnts = [0] * len(self.estado_cnt[g])
            sop_out = sop_in = 0
            for m in maquinas:
                sop_out += m.out_buf
                sop_in += m.in_buf
                if m.in_buf + m.in_res > self.cap_local or m.out_buf > self.cap_local:
                    raise AssertionError(f"Rebasado soporte local en {m.slot_id}")
                cnts[m.estado_bucket] += 1
            if g < len(self.enlaces) and sop_out != self.enlaces[g].sop_out_total:
                raise AssertionError(f"Descuadre de contadores de soporte en enlace {g}")
            if g > 0 and sop_in != self.enlaces[g - 1].sop_in_total:
                raise AssertionError(
                    f"Descuadre de contadores de soporte en enlace {g - 1}"
                )
            if cnts != self.estado_cnt[g]:
                raise AssertionError(f"Descuadre de contadores de estado en grupo {g}")
            en_cnc += len(maquinas) - cnts[_ST_HAMB]
        total_pcs = self.procesadas[2] + self.cola_entrada + en_cnc
        for lk in self.enlaces:
            total_pcs += lk.sop_out_total + lk.sop_in_total + lk.total_piezas()
        if total_pcs != self.admitidas:
            raise AssertionError(
                f"No se conservan las piezas: {total_pcs} != {self.admitidas}"
            )

    def _actualizar_picos_y_comprobar(self, en_ventana: bool) -> None:
        """Actualiza picos de ocupación y verifica invariantes físicos."""
        if en_ventana:
            self.pers_pico_ventana = max(
                self.pers_pico_ventana, self.pers_total - self.pers_libres
            )
            self.cola_entrada_pico_ventana = max(
                self.cola_entrada_pico_ventana, self.cola_entrada
            )
        for li, lk in enumerate(self.enlaces):
            self._actualizar_picos_enlace(li, lk, en_ventana)
        if self.comprobar:
            self._comprobar_invariantes_globales()

    def _integrar_ventana(self, t_next: float) -> None:
        """Registra cortes WIP e integra tiempos de máquina, esperas y medios en ventana."""
        while (
            self.idx_corte < len(self.cortes_k)
            and self.cortes_k[self.idx_corte] * self.intervalo <= t_next
        ):
            k = self.cortes_k[self.idx_corte]
            self.wip_cortes[k] = self.admitidas - self.procesadas[2]
            self.cola_cortes[k] = self.cola_entrada
            if k == self.ventana[0]:
                # El estado anterior al primer evento de la ventana también cuenta.
                self._actualizar_picos_y_comprobar(en_ventana=True)
            self.idx_corte += 1

        dt = self._en_ventana(self.ahora, t_next)
        if dt <= 0:
            return

        wip_actual = self.admitidas - self.procesadas[2]
        self.wip_area_s += wip_actual * dt
        self.wip_min_ventana = min(self.wip_min_ventana, wip_actual)
        self.wip_max_ventana = max(self.wip_max_ventana, wip_actual)
        self.cola_entrada_area_s += self.cola_entrada * dt
        self.pers_ocupados_area_s += (self.pers_total - self.pers_libres) * dt

        for g in range(3):
            c = self.estado_cnt[g]
            acc = self.estado_s[g]
            acc[_ST_HAMB] += c[_ST_HAMB] * dt
            acc[_ST_PREP] += c[_ST_PREP] * dt
            acc[_ST_PROC] += c[_ST_PROC] * dt
            acc[_ST_ESP] += c[_ST_ESP] * dt
            acc[_ST_BLOQ] += c[_ST_BLOQ] * dt
            acc[_ST_PARADA] += c[_ST_PARADA] * dt

        for lk in self.enlaces:
            orig_ll_fis = len(lk.orig_cunas)
            orig_ll = orig_ll_fis + lk.res_orig_full
            dest_ll = len(lk.dest_cunas) + lk.res_dest + lk.res_dest_cero
            dest_tot = dest_ll + lk.dest_vacias + lk.res_dest_vacia
            lk.area_orig_llenas_fisicas += orig_ll_fis * dt
            lk.area_orig_llenas += orig_ll * dt
            lk.area_orig_total += (orig_ll + lk.orig_vacias) * dt
            lk.area_dest_llenas_fisicas += lk.dest_llenas * dt
            lk.area_dest_llenas += dest_ll * dt
            lk.area_dest_total += dest_tot * dt
            lk.area_base_vacias += lk.base_vacias * dt
            lk.area_sop_out_pcs += lk.sop_out_total * dt
            lk.area_sop_in_pcs += lk.sop_in_total * dt

    def _programar_parada_inicial(self) -> None:
        """Valida y programa la parada programada en CUL-A cuando existe."""
        if self.parada is None:
            return
        parada = self.parada
        m = next((cnc for cnc in self.cncs[1] if cnc.slot_id == parada.slot_id), None)
        if m is None:
            raise ValueError(f"El puesto {parada.slot_id} no pertenece a CUL-A")
        if not (
            isfinite(parada.duracion_s)
            and parada.duracion_s > 0
            and self.inicio_med
            < parada.inicio_s
            < parada.inicio_s + parada.duracion_s
            < self.fin_med
        ):
            raise ValueError(
                "La parada debe empezar y terminar dentro de la ventana de medida"
            )
        self._prog(parada.inicio_s, self._parar_cul_a, m, parada.duracion_s)

    def _verificar_vaciado_final(self) -> None:
        """Comprueba vaciado completo de máquinas, colas y cunas al finalizar la serie."""
        if self.procesadas[2] != self.piezas or self.cola_entrada != 0:
            raise RuntimeError("El flujo no vació todas las piezas admitidas")
        for g in range(3):
            for m in self.cncs[g]:
                if m.estado != "LIBRE" or m.in_buf != 0 or m.out_buf != 0:
                    raise RuntimeError(
                        f"Quedan piezas o bloqueo al vaciado en {m.slot_id}"
                    )
        for li, lk in enumerate(self.enlaces):
            if (
                len(lk.orig_cunas) != 0
                or len(lk.dest_cunas) != 0
                or lk.orig_vacias + lk.dest_vacias + lk.base_vacias != CUNAS_POR_ENLACE
            ):
                raise RuntimeError(
                    f"Balance final de cunas inconsistente en enlace {li}"
                )

    def correr(self) -> dict:
        """Ejecuta el DES completo hasta el vaciado y devuelve todas las métricas."""
        self._programar_parada_inicial()
        self._prog(0.0, self._entrada)
        while self.eventos:
            t_next = self.eventos[0][0]
            self._integrar_ventana(t_next)
            self.ahora = t_next
            while self.eventos and self.eventos[0][0] == self.ahora:
                _, _, fn, args = heappop(self.eventos)
                fn(*args)
            self._arrancar_cncs()
            self._despachar_acopio()
            self._despachar_inter()
            self._despachar_reparto()
            self._actualizar_picos_y_comprobar(self._en_punto_ventana(self.ahora))

        while self.idx_corte < len(self.cortes_k):
            k = self.cortes_k[self.idx_corte]
            self.wip_cortes[k] = self.admitidas - self.procesadas[2]
            self.cola_cortes[k] = self.cola_entrada
            self.idx_corte += 1

        self._verificar_vaciado_final()
        variacion_wip = self.entradas_med - self.salidas_med
        if (
            self.wip_cortes[self.ventana[1]] - self.wip_cortes[self.ventana[0]]
            != variacion_wip
        ):
            raise AssertionError(
                "Descuadre entre cortes WIP y entradas-salidas de ventana"
            )

        return self._resumir(variacion_wip)

    def _resumir_grupos_cnc(self, n_win: int, dur_win: float) -> dict:
        """Verifica identidades temporales y resume los tres grupos de CUL-01."""
        grupos_out = {}
        for g, nombre in enumerate(GRUPOS_CUL01):
            n_cnc = len(self.cncs[g])
            hamb_tot, prep_tot, proc_tot, esp_tot, bloq_tot, parada_tot = self.estado_s[
                g
            ]
            suma_tot = prep_tot + proc_tot + esp_tot + bloq_tot + hamb_tot + parada_tot
            esperado_tot = n_cnc * dur_win
            if abs(suma_tot - esperado_tot) > 1e-4:
                raise AssertionError(
                    f"Identidad temporal rota en {nombre}: {suma_tot} != {esperado_tot}"
                )
            if abs(esp_tot - self.pers_espera_grupo_s[g]) > 1e-4:
                raise AssertionError(f"Descuadre de espera personal en {nombre}")
            sub = self.cul_subs[g]
            carga_est = sub.proceso_s + sub.preparacion_s / sub.lote_preparacion
            grupos_out[nombre] = {
                "centros": n_cnc,
                "proceso_s_por_entrada": _r3(proc_tot / n_win),
                "preparacion_s_por_entrada": _r3(prep_tot / n_win),
                "espera_personal_s_por_entrada": _r3(esp_tot / n_win),
                "bloqueo_s_por_entrada": _r3(bloq_tot / n_win),
                "hambre_s_por_entrada": _r3(hamb_tot / n_win),
                "suma_estados_s_por_entrada": _r3(suma_tot / n_win),
                "margen_estatico_s_por_entrada": _r3(
                    n_cnc * self.intervalo - carga_est
                ),
                "utilizacion_activa_pct": _r2(
                    100.0 * (prep_tot + proc_tot) / esperado_tot
                ),
            }
            if g == 1 and self.parada is not None:
                if abs(parada_tot - self.parada.duracion_s) > 1e-7:
                    raise AssertionError(
                        "La parada de CUL-A no se registró íntegramente"
                    )
                grupos_out[nombre]["parada_s"] = _r3(parada_tot)
        return grupos_out

    def _resumir_atencion(self, n_win: int, dur_win: float) -> dict:
        """Resume la carga y esperas del grupo común de operarios directos."""
        return {
            "dotacion": "ilimitado" if self.n_operarios is None else self.n_operarios,
            "pico_simultaneo_serie": self.pers_pico_serie,
            "pico_simultaneo_ventana": self.pers_pico_ventana,
            "utilizacion_ventana_pct": (
                None
                if self.n_operarios is None
                else _r2(
                    100.0 * self.pers_ocupados_area_s / (self.n_operarios * dur_win)
                )
            ),
            "horas_persona_equivalentes_ventana": _r3(
                self.pers_ocupados_area_s / 3600.0
            ),
            "peticiones_demoradas_ventana": self.pers_demoras_ventana,
            "espera_total_ventana_s": _r3(self.pers_espera_total_ventana_s),
            "espera_media_peticion_demorada_s": (
                _r3(self.pers_espera_total_ventana_s / self.pers_demoras_ventana)
                if self.pers_demoras_ventana
                else 0.0
            ),
            "espera_por_grupo_s_entrada": {
                nombre: _r3(self.pers_espera_grupo_s[g] / n_win)
                for g, nombre in enumerate(GRUPOS_CUL01)
            },
        }

    def _resumir_medio_local(
        self,
        dotacion: int,
        busy_s: float,
        dur_win: float,
        m_serie: int,
        m_ventana: int,
        piezas: list[int],
        paradas: list[int],
        dist_eje: list[float],
        dist_borde: list[float],
        duraciones: list[float],
    ) -> dict:
        """Empaqueta las métricas de ocupación y recorrido de un medio local."""
        return {
            "dotacion": dotacion,
            "utilizacion_ventana_pct": _r2(100.0 * busy_s / (dotacion * dur_win)),
            "misiones_serie": m_serie,
            "misiones_ventana": m_ventana,
            "piezas_media_mision": _r2(sum(piezas) / len(piezas)) if piezas else 0.0,
            "paradas_media_mision": (
                _r2(sum(paradas) / len(paradas)) if paradas else 0.0
            ),
            "distancia_eje_media_m": (
                _r2(sum(dist_eje) / len(dist_eje)) if dist_eje else 0.0
            ),
            "distancia_borde_media_m": (
                _r2(sum(dist_borde) / len(dist_borde)) if dist_borde else 0.0
            ),
            "distancia_borde_min_m": _r2(min(dist_borde)) if dist_borde else 0.0,
            "distancia_borde_max_m": _r2(max(dist_borde)) if dist_borde else 0.0,
            "duracion_media_s": (
                _r2(sum(duraciones) / len(duraciones)) if duraciones else 0.0
            ),
            "duracion_max_s": _r2(max(duraciones)) if duraciones else 0.0,
        }

    def _resumir_enlace(self, li: int, lk: _EnlaceEstado, dur_win: float) -> tuple:
        """Construye los diccionarios de métricas de un enlace para el resumen final."""
        etiquetas_sop_out = ("CUL-BRUTO_a_ESP-CUL-B-OUT", "CUL-A_a_ESP-CUL-A-OUT")
        etiquetas_sop_in = ("ESP-CUL-A-IN_a_CUL-A", "ESP-CUL-C-IN_a_CUL-CIERRES")
        espera_orig = {
            "capacidad_llenas_plazas": PLAZAS_EXTREMO,
            "capacidad_vacias_intercambio": PLAZAS_VACIAS_EXTREMO,
            "capacidad_total_cunas": self.cap_extremo,
            "pico_llenas_fisicas_ventana": lk.pico_orig_llenas_fisicas_ventana,
            "pico_llenas_fisicas_serie": lk.pico_orig_llenas_fisicas_serie,
            "pico_llenas_o_reservadas": lk.pico_orig_llenas_res,
            "pico_vacias_ventana": lk.pico_orig_vacias_ventana,
            "pico_vacias_serie": lk.pico_orig_vacias,
            "pico_total_ventana": lk.pico_orig_total_ventana,
            "pico_total": lk.pico_orig_total,
            "media_llenas_fisicas_ventana": _r3(lk.area_orig_llenas_fisicas / dur_win),
            "media_llenas_ventana": _r3(lk.area_orig_llenas / dur_win),
            "media_total_ventana": _r3(lk.area_orig_total / dur_win),
        }
        espera_dest = {
            "capacidad_llenas_plazas": PLAZAS_EXTREMO,
            "capacidad_vacias_intercambio": PLAZAS_VACIAS_EXTREMO,
            "capacidad_total_cunas": self.cap_extremo,
            "pico_llenas_fisicas_ventana": lk.pico_dest_llenas_fisicas_ventana,
            "pico_llenas_fisicas_serie": lk.pico_dest_llenas_fisicas_serie,
            "pico_llenas_o_reservadas": lk.pico_dest_llenas_res,
            "pico_vacias_ventana": lk.pico_dest_vacias_ventana,
            "pico_vacias_serie": lk.pico_dest_vacias,
            "pico_total_ventana": lk.pico_dest_total_ventana,
            "pico_total": lk.pico_dest_total,
            "media_llenas_fisicas_ventana": _r3(lk.area_dest_llenas_fisicas / dur_win),
            "media_llenas_ventana": _r3(lk.area_dest_llenas / dur_win),
            "media_total_ventana": _r3(lk.area_dest_total / dur_win),
        }
        sop_out = {
            "capacidad_por_cnc": self.cap_local,
            "pico_por_cnc": max(m.pico_out for m in self.cncs[li]),
            "pico_piezas_total_ventana": lk.pico_sop_out_total_ventana,
            "pico_piezas_total_serie": lk.pico_sop_out_total,
            "media_piezas_total_ventana": _r3(lk.area_sop_out_pcs / dur_win),
        }
        sop_in = {
            "capacidad_por_cnc": self.cap_local,
            "pico_por_cnc": max(m.pico_in for m in self.cncs[li + 1]),
            "pico_piezas_total_ventana": lk.pico_sop_in_total_ventana,
            "pico_piezas_total_serie": lk.pico_sop_in_total,
            "media_piezas_total_ventana": _r3(lk.area_sop_in_pcs / dur_win),
        }
        demoras = {
            "soporte_salida": {
                "espera_formacion_lote_s": _stats_lista(lk.espera_formacion_s),
                "espera_despacho_s": _stats_lista(lk.espera_despacho_acopio_s),
                "espera_viaje_recogida_s": _stats_lista(lk.espera_viaje_acopio_s),
                "estancia_total_soporte_s": _stats_lista(lk.espera_soporte_salida_s),
            },
            "esp_out": {
                "espera_hasta_despacho_s": _stats_lista(lk.espera_esp_out_disp_s),
                "espera_hasta_recogida_s": _stats_lista(lk.espera_esp_out_rec_s),
            },
            "esp_in": {
                "espera_hasta_despacho_reparto_s": _stats_lista(
                    lk.espera_esp_in_disp_s
                ),
            },
            "soporte_entrada": {
                "espera_tras_entrega_cnc_s": _stats_lista(lk.espera_soporte_entrada_s),
            },
            "despachos_diferidos_ventana": {
                "acopio_vehiculo_ocupado": lk.dif_acopio_vehiculo,
                "acopio_esp_out_lleno": lk.dif_acopio_esp_lleno,
                "acopio_sin_cuna_vacia": lk.dif_acopio_sin_vacia,
                "inter_vehiculo_ocupado": lk.dif_inter_ocupado,
                "inter_esp_in_lleno": lk.dif_inter_esp_lleno,
                "reparto_vehiculo_ocupado": lk.dif_reparto_vehiculo,
                "reparto_sin_hueco_soporte": lk.dif_reparto_sin_hueco,
            },
        }
        medio_inter = {
            "dotacion": 1,
            "utilizacion_ventana_pct": _r2(100.0 * lk.inter_busy_s / dur_win),
            "misiones_serie": lk.inter_misiones_serie,
            "misiones_ventana": lk.inter_misiones_ventana,
            "duracion_media_s": (
                _r2(sum(lk.inter_dur_ventana) / len(lk.inter_dur_ventana))
                if lk.inter_dur_ventana
                else 0.0
            ),
            "duracion_max_s": (
                _r2(max(lk.inter_dur_ventana)) if lk.inter_dur_ventana else 0.0
            ),
        }
        medio_acopio = self._resumir_medio_local(
            self.n_medios_local[2 * li],
            lk.acopio_busy_s,
            dur_win,
            lk.acopio_misiones_serie,
            lk.acopio_misiones_ventana,
            lk.acopio_piezas_ventana,
            lk.acopio_paradas_ventana,
            lk.acopio_dist_eje_ventana,
            lk.acopio_dist_borde_ventana,
            lk.acopio_dur_ventana,
        )
        medio_reparto = self._resumir_medio_local(
            self.n_medios_local[2 * li + 1],
            lk.reparto_busy_s,
            dur_win,
            lk.reparto_misiones_serie,
            lk.reparto_misiones_ventana,
            lk.reparto_piezas_ventana,
            lk.reparto_paradas_ventana,
            lk.reparto_dist_eje_ventana,
            lk.reparto_dist_borde_ventana,
            lk.reparto_dur_ventana,
        )
        retornos = {
            "acoplados_serie": lk.viajes_vacia_acoplado_serie,
            "acoplados_ventana": lk.viajes_vacia_acoplado_ventana,
            "independientes_serie": lk.viajes_vacia_indep_serie,
            "independientes_ventana": lk.viajes_vacia_indep_ventana,
            "reserva_base_inter_serie": lk.viajes_reserva_base_serie,
            "reserva_base_inter_ventana": lk.viajes_reserva_base_ventana,
            "acopio_desde_base_serie": lk.acopio_desde_base_serie,
            "acopio_desde_base_ventana": lk.acopio_desde_base_ventana,
            "desvio_reparto_a_base_serie": lk.desvio_reparto_base_serie,
            "desvio_reparto_a_base_ventana": lk.desvio_reparto_base_ventana,
            "retenciones_0_piezas_dest_reservas_serie": lk.retenciones_cero_dest_serie,
            "retenciones_0_piezas_dest_reservas_ventana": lk.retenciones_cero_dest_ventana,
            "retenciones_0_piezas_dest_efectivas_serie": lk.retenciones_cero_dest_efectivas_serie,
            "retenciones_0_piezas_dest_efectivas_ventana": lk.retenciones_cero_dest_efectivas_ventana,
        }
        cunas = {
            "orig_vacias": lk.orig_vacias,
            "dest_vacias": lk.dest_vacias,
            "base_vacias": lk.base_vacias,
            "total": lk.orig_vacias + lk.dest_vacias + lk.base_vacias,
        }
        base_espera = {
            "pico_vacias": lk.pico_base_vacias,
            "min_vacias": lk.min_base_vacias,
            "media_vacias_ventana": _r3(lk.area_base_vacias / dur_win),
        }
        return (
            espera_orig,
            espera_dest,
            etiquetas_sop_out[li],
            sop_out,
            etiquetas_sop_in[li],
            sop_in,
            demoras,
            medio_inter,
            medio_acopio,
            medio_reparto,
            retornos,
            cunas,
            base_espera,
        )

    def _resumir(self, variacion_wip: int) -> dict:
        """Construye el diccionario estructurado de métricas del ensayo."""
        n_win = self.ventana[1] - self.ventana[0]
        dur_win = self.dur_win
        grupos_out = self._resumir_grupos_cnc(n_win, dur_win)
        atencion = self._resumir_atencion(n_win, dur_win)

        esperas_out = {}
        soportes_out = {}
        demoras_out = {}
        medios_inter = {}
        medios_locales = {}
        retornos_out = {}
        cunas_final = {}

        for li, lk in enumerate(self.enlaces):
            ltag = "L1_BRUTO_A" if li == 0 else "L2_A_CIERRES"
            (
                espera_orig,
                espera_dest,
                et_out,
                sop_out,
                et_in,
                sop_in,
                demoras,
                medio_inter,
                medio_acopio,
                medio_reparto,
                retornos,
                cunas,
                base_espera,
            ) = self._resumir_enlace(li, lk, dur_win)
            esperas_out[lk.orig_name] = espera_orig
            esperas_out[lk.dest_name] = espera_dest
            soportes_out[et_out] = sop_out
            soportes_out[et_in] = sop_in
            demoras_out[ltag] = demoras
            medios_inter[ltag] = medio_inter
            medios_locales[et_out] = medio_acopio
            medios_locales[et_in] = medio_reparto
            retornos_out[ltag] = retornos
            cunas_final[ltag] = cunas
            esperas_out[f"BASE-MAN-CUL:{ltag}"] = base_espera

        limites_respetados = all(
            lk.pico_orig_llenas_res <= PLAZAS_EXTREMO
            and lk.pico_orig_total <= self.cap_extremo
            and lk.pico_dest_llenas_res <= PLAZAS_EXTREMO
            and lk.pico_dest_vacias <= PLAZAS_VACIAS_EXTREMO
            and lk.pico_dest_total <= self.cap_extremo
            for lk in self.enlaces
        ) and all(s["pico_por_cnc"] <= self.cap_local for s in soportes_out.values())

        resultado = {
            "configuracion": {
                "layout_id": self.geometria["layout_id"],
                "parque": self.geometria["parque_total"],
                "centros": list(self.geometria["centros"]),
                "piezas_serie": self.piezas,
                "ventana": list(self.ventana),
                "cap_soporte_local": self.cap_local,
                "medios_locales": list(self.n_medios_local),
                "medios_inter_esperas": [1, 1],
                "operarios_directos": self.n_operarios,
                "velocidad_m_s": self.velocidad,
                "t_pieza_local_s": self.t_pieza,
            },
            "caudal_y_wip": {
                "entradas": self.entradas_med,
                "salidas": self.salidas_med,
                "deficit": max(0, self.entradas_med - self.salidas_med),
                "variacion_wip": variacion_wip,
                "salidas_por_bloque_1000": self.salidas_bloques,
                "wip_cortes_1000": {str(k): v for k, v in self.wip_cortes.items()},
                "wip_medio": _r3(self.wip_area_s / dur_win),
                "wip_min": int(self.wip_min_ventana),
                "wip_max": int(self.wip_max_ventana),
                "cola_entrada": {
                    "inicio_ventana": self.cola_cortes[self.ventana[0]],
                    "fin_ventana": self.cola_cortes[self.ventana[1]],
                    "media_ventana": _r3(self.cola_entrada_area_s / dur_win),
                    "pico_ventana": self.cola_entrada_pico_ventana,
                    "pico_serie": self.cola_entrada_pico_serie,
                },
                "vaciado_s": _r3(self.ahora),
            },
            "grupos_cnc": grupos_out,
            "atencion_directa": atencion,
            "demoras_manutencion": demoras_out,
            "ocupacion_esperas_y_soportes": {
                "esperas": esperas_out,
                "soportes_locales": soportes_out,
            },
            "medios_manutencion": {
                "inter_esperas": medios_inter,
                "reparto_local": medios_locales,
            },
            "retornos_vacias": retornos_out,
            "balance_vaciado": {
                "piezas_admitidas": self.admitidas,
                "piezas_terminadas": self.procesadas[2],
                "piezas_remanentes": self.admitidas - self.procesadas[2],
                "cunas_por_enlace_final": cunas_final,
                "limites_plazas_respetados": limites_respetados,
            },
        }
        if self.instantes_salida is not None:
            resultado["instantes_salida_s"] = self.instantes_salida
        return resultado


def simular_reparto_local(
    geometria: dict,
    referencia: dict,
    fases_cul01: dict,
    *,
    piezas: int = PIEZAS_SERIE,
    ventana: tuple[int, int] = VENTANA_DEFECTO,
    cap_soporte_local: int = CAP_SOPORTE_LOCAL,
    n_medios_local: tuple[int, int, int, int] = MEDIOS_LOCALES_BASE,
    n_operarios: int | None = OPERARIOS_COMUNES_CUL01,
    velocidad_m_s: float = VELOCIDAD_REF_M_S,
    t_pieza_local_s: float = T_PIEZA_LOCAL_S,
    comprobar: bool = True,
    parada: ParadaCULA | None = None,
    registrar_salidas: bool = False,
) -> dict:
    """Ejecuta una corrida completa del reparto local en CUL-01 y resume sus métricas."""
    motor = _SimuladorRepartoLocal(
        geometria,
        referencia,
        fases_cul01,
        piezas=piezas,
        ventana=ventana,
        cap_soporte_local=cap_soporte_local,
        n_medios_local=n_medios_local,
        n_operarios=n_operarios,
        velocidad_m_s=velocidad_m_s,
        t_pieza_local_s=t_pieza_local_s,
        comprobar=comprobar,
        parada=parada,
        registrar_salidas=registrar_salidas,
    )
    return motor.correr()


def _cargar_fases_cul01(referencia: dict) -> dict:
    """Extrae y valida desde SQLite las fases ordenadas activas de CUL-01."""
    catalogo = leer_catalogo()
    fases_todas = adaptar_fases(catalogo, referencia["rutas"])
    return {
        paso.suboperaciones[0].id: fases_todas[paso.suboperaciones[0].id]
        for paso in referencia["rutas"]["CUL"][1:4]
    }


def _especificacion_parametros() -> dict:
    """Documenta el origen, clasificación y reglas operativas del reparto local."""
    return {
        "datos_y_referencias_vigentes": {
            "ciclos_y_reglajes_cul01": {
                "clase": "dato_registrado_y_hipotesis_diseno_heredada",
                "fuente": f"{RUTA_CULATA_PATH}#/operaciones/1..6 + {RECUENTO_PATH}#/preparaciones_culata_hipotesis",
                "detalle": "Mecanizado (dato_registrado) y tramos/reglajes (hipotesis_diseno): CUL-BRUTO 410,708 s + prep 900 s/20; CUL-A 1090,726 s + prep 900 s/20; CUL-CIERRES 1033,440 s + prep 1200 s/20; contador de lote por grupo de amarre heredado de simulacion_determinista.py.",
            },
            "fases_atencion_directa": {
                "clase": "hipotesis_diseno_y_catalogo_vigente",
                "fuente": f"{FASES_PATH}#/operaciones/1..6",
                "detalle": "Carga y amarre 45 s, controles reservados íntegros por operación (90 s en CUL-BRUTO, 270 s en CUL-A, 360 s en CUL-CIERRES) y desamarre/descarga 45 s al final del amarre; tramos automáticos liberan operario.",
            },
            "dotacion_comun_cul01": {
                "clase": "referencia_verificada",
                "fuente": f"{PERSONAL_ESTOCASTICO_PATH}#/perfiles/dedicado_96 + docs/dimensionado-plantilla.md",
                "detalle": "26 operarios directos en grupo común habilitado en los tres amarres con desplazamiento nulo al operar contra soporte local.",
            },
            "geometria_enlaces_esp_y_base": {
                "clase": "referencia_verificada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45",
                "detalle": "I-45 y U-45 con los mismos pasillos, 4 esperas ESP-CUL-* de 3+1 plazas (4 cunas máx.), BASE-MAN-CUL, 8 cunas/enlace (16 totales) de 4 piezas y 2 pares dedicados inter-esperas a 1,5 m/s. Sensibilidad de 44 en CUL-A: CUL-A-D2_0_0 en I-45 y extremo este CUL-A-S_4_0 en U-45 (con sensibilidad de extremo oeste CUL-A-S_0_0).",
            },
            "criterio_soporte_local_8x8": {
                "clase": "referencia_verificada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45/frontera_atencion_operario_y_acopio_local",
                "detalle": "Cuna/soporte local en cada módulo 8×8 m (<= 1 m del puesto frente a 8–86 m por pasillo; INSST Guía MMC 2024 y RD 487/1997 para 14,2–15,6 kg/culata).",
            },
            "maniobras_cuna_en_suelo": {
                "clase": "referencia_verificada_y_hipotesis_conservada",
                "fuente": f"{ENCAJE_PATH}#/solucion_cul01_dedicado_45/decisiones_operativas_cerradas",
                "detalle": "15 s recogida llena / 15 s entrega llena (REF-FREE-LOGISTICS en suelo); 10 s recogida vacía / 10 s depósito vacía (hipótesis conservada de encaje-espacial-iu.json); +20 s en reposición desde base; velocidad 1,5 m/s bajo techo INSST NTP 714 <= 10 km/h.",
            },
        },
        "hipotesis_de_estudio_reparto_local": {
            "capacidad_soporte_local": {
                "clase": "hipotesis_de_estudio",
                "valor": CAP_SOPORTE_LOCAL,
                "unidad": "piezas_por_soporte",
                "justificacion": "2 piezas por soporte (~0,7×0,6 m = 0,42 m² dentro de la banda frontal de 2,0 m del módulo 8×8 m): soporte de salida en CUL-BRUTO, soportes de entrada y salida en CUL-A, soporte de entrada en CUL-CIERRES. Contraste de sensibilidad con capacidad 1.",
            },
            "dotacion_medios_locales": {
                "clase": "hipotesis_de_estudio",
                "valor": list(MEDIOS_LOCALES_BASE),
                "unidad": "pares_medio_conductor_por_interfaz",
                "justificacion": "4 pares dedicados locales (1 por interfaz: B->ESP-B-OUT, ESP-A-IN->A, A->ESP-A-OUT, ESP-C-IN->C), que junto a los 2 pares inter-esperas suman 6 pares en CUL-01. Sensibilidades (1, 2, 2, 1) en CUL-A y (1, 1, 1, 2) en CUL-CIERRES incluidas.",
            },
            "tiempo_transferencia_pieza_local": {
                "clase": "hipotesis_de_estudio",
                "valor": T_PIEZA_LOCAL_S,
                "unidad": "s_por_pieza",
                "justificacion": "15 s de manipulación asistida pieza a pieza entre carro/cuna de 4 piezas y soporte local frente al módulo 8×8 m (alineado con 15 s por maniobra en suelo; una cuna de 4 piezas suma 60 s en paradas frente a 45 s de carga/descarga de CNC).",
            },
            "metrica_distancia_e_itinerario": {
                "clase": "hipotesis_de_estudio",
                "valor": "puerto_fijo_por_modulo_y_tsp_exacto",
                "justificacion": "Cada módulo 8×8 m y cada espera opera a través de un único puerto frontal fijo sobre su pasillo vehicular óptimo hacia su espera de servicio (peso semiancho_pasillo hasta el borde), evitando cruzar módulos de esquina entre caras; recorrido multiparada exacto (TSP <= 4 paradas) minimizando distancia borde-a-borde y conservando el orden de prioridad del despacho en empates exactos.",
            },
        },
        "reglas_operativas": {
            "entrada_cul_bruto": "Asignación a la CNC libre con mayor tiempo ocioso (desempate por índice espacial).",
            "inicio_cnc_aguas_abajo": "Al quedar libre con in_buf > 0, la CNC toma 1 pieza de su soporte de entrada (liberando esa plaza inmediatamente para admitir la pieza en la máquina antes de reglaje o espera de operario) y solicita operario FCFS.",
            "liberacion_maquina": "Al finalizar desamarre_y_descarga, CUL-CIERRES descarga libre; CUL-BRUTO y CUL-A transfieren al soporte de salida si out_buf < cap_soporte_local, o quedan BLOQUEADA reteniendo máquina hasta que el recolector retire una pieza.",
            "acopio_local": "Despacho con >= 4 piezas no reservadas (o remanente al vaciado incluso con CNC BLOQUEADA), hueco en ESP-OUT (< 3) y cuna vacía en ESP-OUT o en BASE-MAN-CUL. Prioridad pieza a pieza: CNC BLOQUEADA en cabecera primero y FIFO global estricto por instante de disponibilidad; espera_despacho_s mide desde t_4 = max(ts lote) hasta el despacho.",
            "enlace_entre_esperas": "Misma política cerrada 3+1 de simular_cunas_cerradas (retorno independiente solo si orig_vacias == 0, más rescate de emergencia si una cuna de 0 piezas retenida bloquea ESP-IN lleno a 3 o al vaciado final); cuando ESP-OUT está lleno, la cuna vacía pasa a BASE-MAN-CUL tras recorrer el retorno hasta base (+t_ret_o).",
            "reparto_local": "Despacho con cuna llena en ESP-IN y >= qty huecos en soportes de entrada. Prioridad: CNC LIBRE vacía primero, luego menor ocupación y menor fin estimado al arranque, 1 pieza por máquina antes de segunda pasada. La cuna ocupa plaza en ESP-IN durante los 15 s de toma; al volver vacía, reserva y deposita en 10 s si ESP-IN < 4 o desvía directo a BASE-MAN-CUL.",
        },
    }


def calcular() -> dict:
    """Ejecuta referencia entre esperas, 4 casos principales y sensibilidades de reparto local."""
    encaje = ad.load(ROOT / ENCAJE_PATH)
    referencia = det.construir_referencia()
    fases_cul01 = _cargar_fases_cul01(referencia)

    geometrias = {
        (lid, p44): extraer_geometria_local(lid, parque_49=p44, encaje=encaje)
        for lid in ("I-45", "U-45")
        for p44 in (False, True)
    }
    geom_u45_44_oeste = extraer_geometria_local(
        "U-45", parque_49=True, encaje=encaje, drop_override=("CUL-A-S_0_0",)
    )

    referencia_esperas = recuperar_referencia_entre_esperas(encaje)

    casos_principales = {}
    sens_op_ilimitado = {}
    sens_soporte_1 = {}
    sens_medios_cul_a_2 = {}
    sens_medios_cul_c_2 = {}
    estabilidad_36000 = {}

    orden_casos = (
        ("I-45_45", "I-45", False),
        ("I-45_44", "I-45", True),
        ("U-45_45", "U-45", False),
        ("U-45_44", "U-45", True),
    )

    for clave, lid, p44 in orden_casos:
        geom = geometrias[(lid, p44)]
        casos_principales[clave] = simular_reparto_local(
            geom, referencia, fases_cul01, comprobar=True
        )
        sens_op_ilimitado[clave] = simular_reparto_local(
            geom, referencia, fases_cul01, n_operarios=None, comprobar=False
        )
        sens_soporte_1[clave] = simular_reparto_local(
            geom, referencia, fases_cul01, cap_soporte_local=1, comprobar=False
        )
        sens_medios_cul_a_2[clave] = simular_reparto_local(
            geom,
            referencia,
            fases_cul01,
            n_medios_local=(1, 2, 2, 1),
            comprobar=False,
        )
        sens_medios_cul_c_2[clave] = simular_reparto_local(
            geom,
            referencia,
            fases_cul01,
            n_medios_local=(1, 1, 1, 2),
            comprobar=False,
        )
        estabilidad_36000[clave] = simular_reparto_local(
            geom,
            referencia,
            fases_cul01,
            piezas=36_000,
            ventana=(2_000, 34_000),
            comprobar=False,
        )

    sens_poda_oeste = {
        "U-45_44_oeste": simular_reparto_local(
            geom_u45_44_oeste, referencia, fases_cul01, comprobar=False
        )
    }
    estabilidad_36000_u45_c2 = {
        clave: simular_reparto_local(
            geometrias[("U-45", p44)],
            referencia,
            fases_cul01,
            piezas=36_000,
            ventana=(2_000, 34_000),
            n_medios_local=(1, 1, 1, 2),
            comprobar=False,
        )
        for clave, p44 in (("U-45_45", False), ("U-45_44", True))
    }

    geometria_resumen = {
        f"{lid}_{45 if not p44 else 44}": {
            "layout_id": geom["layout_id"],
            "parque": geom["parque_total"],
            "centros": list(geom["centros"]),
            "slots_retirados_49": geom["slots_retirados_49"],
            "slots_comunes_cul_a": geom["slots_comunes_cul_a"],
            "resumen_distancias_locales_m": geom["resumen_distancias_locales_m"],
        }
        for (lid, p44), geom in geometrias.items()
    }
    geometria_resumen["U-45_44_oeste"] = {
        "layout_id": geom_u45_44_oeste["layout_id"],
        "parque": geom_u45_44_oeste["parque_total"],
        "centros": list(geom_u45_44_oeste["centros"]),
        "slots_retirados_49": geom_u45_44_oeste["slots_retirados_49"],
        "slots_comunes_cul_a": geom_u45_44_oeste["slots_comunes_cul_a"],
        "resumen_distancias_locales_m": geom_u45_44_oeste[
            "resumen_distancias_locales_m"
        ],
    }

    return {
        "estado": "contraste_reparto_local_culata_sin_averias_verificado",
        "alcance": (
            "Ensayo aislado determinista de CUL-01 (CUL-BRUTO -> CUL-A -> CUL-CIERRES con descarga libre), "
            f"9.000 llegadas al takt nominal de {referencia['intervalo_s']:.6f} s y medida en [1.000, 8.000), comparando 44 (8+18+18) "
            "y 45 (8+19+18) centros en I-45 y U-45 con reparto local, soportes finitos, 26 operarios en grupo común "
            "y retorno cerrado de cunas vacías. Excluye averías, sensibilidad +10 s en CUL-A, resto de la planta y nómina."
        ),
        "programa_ensayo": {
            "intervalo_nominal_s": referencia["intervalo_s"],
            "cadencia_objetivo_piezas_h_nominal": round(
                3600.0 / referencia["intervalo_s"], 6
            ),
            "piezas_serie": PIEZAS_SERIE,
            "ventana_medida": list(VENTANA_DEFECTO),
            "objetivo_salidas_ventana": VENTANA_DEFECTO[1] - VENTANA_DEFECTO[0],
        },
        "especificacion_reparto_local": _especificacion_parametros(),
        "geometria_modulos_y_distancias": geometria_resumen,
        "referencia_entre_esperas": referencia_esperas,
        "casos_reparto_local": casos_principales,
        "sensibilidades_diagnosticas": {
            "personal_ilimitado": sens_op_ilimitado,
            "soporte_local_1_pieza": sens_soporte_1,
            "dotacion_local_cul_a_2_pares": sens_medios_cul_a_2,
            "dotacion_local_cul_cierres_2_pares": sens_medios_cul_c_2,
            "poda_u45_44_extremo_oeste": sens_poda_oeste,
            "estabilidad_36000_entradas": estabilidad_36000,
            "estabilidad_36000_u45_cul_cierres_2_pares": estabilidad_36000_u45_c2,
        },
        "limites_abiertos": [
            "No incluye averías ni medición de retorno de ritmo / absorción de atraso tras fallo (corrida de referencia previa a esa fase).",
            "No ejecuta la sensibilidad de +10 s/entrada en CUL-A con reparto local ni el caso de 1 par compartido inter-esperas en I-45.",
            "El reglaje sigue el contador por grupo de simulacion_determinista.py.",
            "La capacidad de soporte local (2 piezas), 15 s/pieza en parada de reparto/acopio, 4 pares locales dedicados y el acceso frontal único por módulo 8×8 m son hipótesis de estudio sujetas a detalle de útil y oferta OEM.",
            "No sustituye la nómina oficial de dimensionado-plantilla.md; no edita TFG_Memoria/*.tex.",
        ],
    }


def main() -> None:
    """Ejecuta la simulación de reparto local, guarda el resultado en SQLite e imprime resumen."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=ROOT / DESTINO)
    args = parser.parse_args()

    resultado = calcular()
    ad.save(
        args.salida,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )

    print("Referencia entre esperas (v=1,5 m/s, 8 cunas/enlace, 3+1 plazas):")
    for clave, r in resultado["referencia_entre_esperas"].items():
        print(
            f"  {clave}: salidas={r['salidas']} dWIP={r['variacion_wip']:+d} "
            f"bloq={r['bloqueo_s_por_entrada']} vac_ind={r['viajes_vacia_independiente_ventana']}"
        )

    print(
        "\nCuatro casos con reparto local (cap=2, medios loc=(1,1,1,1), 26 operarios):"
    )
    for clave, r in resultado["casos_reparto_local"].items():
        cw = r["caudal_y_wip"]
        bloq = [r["grupos_cnc"][g]["bloqueo_s_por_entrada"] for g in GRUPOS_CUL01]
        hamb = [r["grupos_cnc"][g]["hambre_s_por_entrada"] for g in GRUPOS_CUL01]
        esp_p = [
            r["grupos_cnc"][g]["espera_personal_s_por_entrada"] for g in GRUPOS_CUL01
        ]
        u_loc = [
            m["utilizacion_ventana_pct"]
            for m in r["medios_manutencion"]["reparto_local"].values()
        ]
        u_int = [
            m["utilizacion_ventana_pct"]
            for m in r["medios_manutencion"]["inter_esperas"].values()
        ]
        print(
            f"  {clave:8s} | sal={cw['salidas']} dWIP={cw['variacion_wip']:+d} colaPk={cw['cola_entrada']['pico_ventana']} "
            f"| bloq={bloq} hamb={hamb} pers={esp_p} | u_int={u_int} u_loc={u_loc}"
        )


if __name__ == "__main__":
    main()
