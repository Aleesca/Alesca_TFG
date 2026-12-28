"""Construcción del grafo ortogonal multipuerto de pasillos y distancias Manhattan."""

from __future__ import annotations

import heapq
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise
from typing import NamedTuple


def _r2(val: float | Decimal) -> float:
    """Redondea a 2 decimales con criterio aritmético estándar (ROUND_HALF_UP)."""
    d = val if isinstance(val, Decimal) else Decimal(f"{val:.9f}")
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _aisle_centerline(a: dict) -> tuple[str, float, float, float]:
    """Devuelve orientación ('H'/'V'), coordenada axial y tramo del pasillo."""
    if a["ancho_m"] >= a["alto_m"]:
        ym = round(a["y_m"] + a["alto_m"] / 2.0, 3)
        return ("H", ym, round(a["x_m"], 3), round(a["x_m"] + a["ancho_m"], 3))
    xm = round(a["x_m"] + a["ancho_m"] / 2.0, 3)
    return ("V", xm, round(a["y_m"], 3), round(a["y_m"] + a["alto_m"], 3))


def _cross_edge_perpendicular(
    l1: tuple[str, float, float, float],
    a1: dict,
    l2: tuple[str, float, float, float],
    a2: dict,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Calcula los dos puntos de unión ortogonal entre un pasillo H y uno V."""
    t1, c1, _, _ = l1
    t2, c2, _, _ = l2
    hx, h_ais = (c2, c1) if t1 == "H" else (c1, c2)
    p1 = (
        round(min(max(hx, a1["x_m"]), a1["x_m"] + a1["ancho_m"]) if t1 == "H" else c1, 3),
        round(
            c1 if t1 == "H" else min(max(h_ais, a1["y_m"]), a1["y_m"] + a1["alto_m"]),
            3,
        ),
    )
    p2 = (
        round(min(max(hx, a2["x_m"]), a2["x_m"] + a2["ancho_m"]) if t2 == "H" else c2, 3),
        round(
            c2 if t2 == "H" else min(max(h_ais, a2["y_m"]), a2["y_m"] + a2["alto_m"]),
            3,
        ),
    )
    return p1, p2


def _build_aisle_crossings(
    lines: list[tuple[str, tuple[str, float, float, float], dict]],
    points_per_aisle: dict[str, set[tuple[float, float]]],
) -> list[tuple[tuple[float, float], tuple[float, float], float]]:
    """Registra intersecciones y uniones en T entre ejes de pasillos vehiculares."""
    cross_edges: list[tuple[tuple[float, float], tuple[float, float], float]] = []
    for i, (id1, l1, a1) in enumerate(lines):
        t1, c1, s1, e1 = l1
        for id2, l2, a2 in lines[i + 1 :]:
            t2, c2, s2, e2 = l2
            ox = min(a1["x_m"] + a1["ancho_m"], a2["x_m"] + a2["ancho_m"]) - max(
                a1["x_m"], a2["x_m"]
            )
            oy = min(a1["y_m"] + a1["alto_m"], a2["y_m"] + a2["alto_m"]) - max(a1["y_m"], a2["y_m"])
            if ox < -0.05 or oy < -0.05 or (ox <= 0.05 and oy <= 0.05):
                continue
            if t1 != t2:
                p1, p2 = _cross_edge_perpendicular(l1, a1, l2, a2)
            else:
                ov_s, ov_e = max(s1, s2), min(e1, e2)
                if ov_e < ov_s - 0.05:
                    continue
                mid = round((ov_s + ov_e) / 2.0, 3)
                p1 = (mid, c1) if t1 == "H" else (c1, mid)
                p2 = (mid, c2) if t2 == "H" else (c2, mid)
            points_per_aisle[id1].add(p1)
            points_per_aisle[id2].add(p2)
            cross_edges.append((p1, p2, abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])))
    return cross_edges


def _port_on_adjacent_aisle(
    b: dict,
    line: tuple[str, tuple[str, float, float, float], dict],
) -> tuple[float, float] | None:
    """Devuelve el punto puerto sobre un pasillo adyacente al bloque (>0,5 m) o None."""
    _, (typ, coord, seg_s, seg_e), a = line
    ax, ay, aw, ah = a["x_m"], a["y_m"], a["ancho_m"], a["alto_m"]
    tx_s, tx_e = max(b["x_m"], ax), min(b["x_m"] + b["ancho_m"], ax + aw)
    ty_s, ty_e = max(b["y_m"], ay), min(b["y_m"] + b["alto_m"], ay + ah)
    touch_lr = (abs(ax + aw - b["x_m"]) < 0.1 or abs(ax - (b["x_m"] + b["ancho_m"])) < 0.1) and (
        ty_e - ty_s
    ) > 0.5
    touch_tb = (abs(ay + ah - b["y_m"]) < 0.1 or abs(ay - (b["y_m"] + b["alto_m"])) < 0.1) and (
        tx_e - tx_s
    ) > 0.5
    if touch_lr:
        py = round((ty_s + ty_e) / 2.0, 3)
        if typ == "V":
            return (coord, round(min(max(py, seg_s), seg_e), 3))
        bx_edge = ax + aw if abs(ax + aw - b["x_m"]) < 0.1 else ax
        return (round(min(max(bx_edge, seg_s), seg_e), 3), coord)
    if touch_tb:
        px = round((tx_s + tx_e) / 2.0, 3)
        if typ == "H":
            return (round(min(max(px, seg_s), seg_e), 3), coord)
        by_edge = ay + ah if abs(ay + ah - b["y_m"]) < 0.1 else ay
        return (coord, round(min(max(by_edge, seg_s), seg_e), 3))
    return None


def _nearest_ped_port(
    b: dict,
    lines: list[tuple[str, tuple[str, float, float, float], dict]],
) -> tuple[str, tuple[float, float]]:
    """Proyecta el centroide de un bloque peatonal sobre el eje de pasillo más cercano."""
    cx = round(b["x_m"] + b["ancho_m"] / 2.0, 3)
    cy = round(b["y_m"] + b["alto_m"] / 2.0, 3)
    _, best_aid, best_pt = min(
        (
            abs(cx - (min(max(cx, s), e) if t == "H" else c))
            + abs(cy - (c if t == "H" else min(max(cy, s), e))),
            aid,
            (round(min(max(cx, s), e), 3), c) if t == "H" else (c, round(min(max(cy, s), e), 3)),
        )
        for aid, (t, c, s, e), _ in lines
    )
    return best_aid, best_pt


def _attach_block_ports(
    blocks: list[dict],
    lines: list[tuple[str, tuple[str, float, float, float], dict]],
    points_per_aisle: dict[str, set[tuple[float, float]]],
    layout_id: str,
) -> dict[str, tuple[dict, list[tuple[float, float]]]]:
    """Asocia cada bloque a todos los pasillos vehiculares con los que comparte borde."""
    block_ports_by_id: dict[str, tuple[dict, list[tuple[float, float]]]] = {}
    for b in blocks:
        b_ports: list[tuple[float, float]] = []
        for line in lines:
            port = _port_on_adjacent_aisle(b, line)
            if port is not None:
                points_per_aisle[line[0]].add(port)
                b_ports.append(port)
        if not b_ports and b["acceso_requerido"] == "ped_only":
            aid, pt = _nearest_ped_port(b, lines)
            points_per_aisle[aid].add(pt)
            b_ports.append(pt)
        assert b_ports, f"{layout_id} sin puertos para {b['id']}"
        block_ports_by_id[b["id"]] = (b, b_ports)
    return block_ports_by_id


def _add_direct_warehouse_gates(
    blocks: list[dict],
    block_ports_by_id: dict[str, tuple[dict, list[tuple[float, float]]]],
) -> tuple[list[tuple[tuple[float, float], tuple[float, float], float]], list[dict]]:
    """Añade pasos directos de 2,00 m entre almacén y playa contigua (>= 5 m)."""
    gate_edges: list[tuple[tuple[float, float], tuple[float, float], float]] = []
    puertas_directas: list[dict] = []
    warehouses = [x for x in blocks if x["categoria"] == "warehouse"]
    ops_blocks = [x for x in blocks if x["categoria"] == "ops"]
    for w in warehouses:
        for o in ops_blocks:
            ox_s = max(w["x_m"], o["x_m"])
            ox_e = min(w["x_m"] + w["ancho_m"], o["x_m"] + o["ancho_m"])
            oy_s = max(w["y_m"], o["y_m"])
            oy_e = min(w["y_m"] + w["alto_m"], o["y_m"] + o["alto_m"])
            touch_h = (
                abs(w["y_m"] + w["alto_m"] - o["y_m"]) < 0.05
                or abs(o["y_m"] + o["alto_m"] - w["y_m"]) < 0.05
            ) and (ox_e - ox_s) >= 5.0
            touch_v = (
                abs(w["x_m"] + w["ancho_m"] - o["x_m"]) < 0.05
                or abs(o["x_m"] + o["ancho_m"] - w["x_m"]) < 0.05
            ) and (oy_e - oy_s) >= 5.0
            if touch_h:
                gx = round((ox_s + ox_e) / 2.0, 3)
                gy = round(
                    w["y_m"] + w["alto_m"]
                    if abs(w["y_m"] + w["alto_m"] - o["y_m"]) < 0.05
                    else o["y_m"] + o["alto_m"],
                    3,
                )
                pw = (gx, round(gy - 1.0 if w["y_m"] < o["y_m"] else gy + 1.0, 3))
                po = (gx, round(gy + 1.0 if w["y_m"] < o["y_m"] else gy - 1.0, 3))
                contacto = _r2(ox_e - ox_s)
            elif touch_v:
                gy = round((oy_s + oy_e) / 2.0, 3)
                gx = round(
                    w["x_m"] + w["ancho_m"]
                    if abs(w["x_m"] + w["ancho_m"] - o["x_m"]) < 0.05
                    else o["x_m"] + o["ancho_m"],
                    3,
                )
                pw = (round(gx - 1.0 if w["x_m"] < o["x_m"] else gx + 1.0, 3), gy)
                po = (round(gx + 1.0 if w["x_m"] < o["x_m"] else gx - 1.0, 3), gy)
                contacto = _r2(oy_e - oy_s)
            else:
                continue
            block_ports_by_id[w["id"]][1].append(pw)
            block_ports_by_id[o["id"]][1].append(po)
            gate_edges.append((pw, po, 2.0))
            puertas_directas.append(
                {
                    "almacen": w["id"],
                    "playa": o["id"],
                    "contacto_m": contacto,
                    "paso_m": 2.0,
                }
            )
    return gate_edges, puertas_directas


def _build_graph_and_check_leaves(
    lines: list[tuple[str, tuple[str, float, float, float], dict]],
    points_per_aisle: dict[str, set[tuple[float, float]]],
    extra_edges: list[tuple[tuple[float, float], tuple[float, float], float]],
    layout_id: str,
) -> tuple[dict[tuple[float, float], list[tuple[tuple[float, float], float]]], list[dict]]:
    """Construye la lista de adyacencia y verifica ausencia de hojas en ramales BR-*."""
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

    for u, v, w in extra_edges:
        add_edge(u, v, w)

    aisle_nodes = set().union(*points_per_aisle.values())
    nodos_hoja = []
    for u, edges in sorted(graph.items()):
        if u not in aisle_nodes:
            continue
        nbrs = {v for v, _ in edges if v != u}
        if len(nbrs) == 1:
            aisle_ids = sorted(aid for aid, _, _ in lines if u in points_per_aisle[aid])
            nodos_hoja.append({"punto_m": [u[0], u[1]], "aisles": aisle_ids})
    bad_branch_leaves = [
        leaf for leaf in nodos_hoja if any(aid.startswith("BR-") for aid in leaf["aisles"])
    ]
    assert not bad_branch_leaves, (
        f"{layout_id} nodos hoja en ramal interno BR-*: {bad_branch_leaves}"
    )
    return graph, nodos_hoja


def _dijkstra_from_ports(
    graph: dict[tuple[float, float], list[tuple[tuple[float, float], float]]],
    s_ports: list[tuple[float, float]],
) -> dict[tuple[float, float], float]:
    """Ejecuta Dijkstra multipunto desde los puertos de un bloque origen."""
    dist_map = {sp: 0.0 for sp in s_ports}
    pq = [(0.0, sp) for sp in s_ports]
    heapq.heapify(pq)
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist_map[u] + 1e-9:
            continue
        for v, w in graph.get(u, []):
            nd = d + w
            if nd + 1e-9 < dist_map.get(v, 1e12):
                dist_map[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist_map


class Red(NamedTuple):
    """Red ortogonal multipuerto de los pasillos para vehículos (>=4,2 m) de un layout."""

    grafo: dict
    puertos: dict[str, list[tuple[list[tuple[float, float]], int]]]
    lineas: list
    puntos: dict[str, set[tuple[float, float]]]
    uniones: list
    nodos_hoja: list
    puertas_directas: list


def construir_red(layout: dict) -> Red:
    """Construye la red de pasillos con los puertos de cada bahía y los puntos de cada pasillo."""
    items = layout["elementos"]
    veh_aisles = [
        a for a in items if a["categoria"] == "aisle" and min(a["ancho_m"], a["alto_m"]) >= 4.19
    ]
    lines = [(a["id"], _aisle_centerline(a), a) for a in veh_aisles]
    points_per_aisle: dict[str, set[tuple[float, float]]] = {a["id"]: set() for a in veh_aisles}
    cross_edges = _build_aisle_crossings(lines, points_per_aisle)
    blocks = [r for r in items if r["categoria"] != "aisle"]
    block_ports_by_id = _attach_block_ports(blocks, lines, points_per_aisle, layout["id"])
    gate_edges, puertas_directas = _add_direct_warehouse_gates(blocks, block_ports_by_id)
    bay_ports: dict[str, list[tuple[list[tuple[float, float]], int]]] = {}
    for b, b_ports in block_ports_by_id.values():
        bay_ports.setdefault(b["canonical_id"], []).append(
            (list(dict.fromkeys(b_ports)), b["unidades_subbloque"] or 1)
        )
    uniones = cross_edges + gate_edges
    graph, nodos_hoja = _build_graph_and_check_leaves(
        lines, points_per_aisle, uniones, layout["id"]
    )
    return Red(graph, bay_ports, lines, points_per_aisle, uniones, nodos_hoja, puertas_directas)


def build_aisle_graph_and_distances(layout: dict) -> dict:
    """Construye la red de pasillos del layout y la distancia media entre bahías."""
    graph, bay_ports, _, _, _, nodos_hoja, puertas_directas = construir_red(layout)

    def shortest_between_ports(src_id: str, dst_id: str) -> float:
        """Devuelve la distancia media ponderada entre bahías origen y destino."""
        if src_id == dst_id:
            return 0.0
        src_list = bay_ports[src_id]
        dst_list = bay_ports[dst_id]
        total_w = 0.0
        weighted_d = 0.0
        dst_sum = sum(dw for _, dw in dst_list)
        for s_ports, sw in src_list:
            dist_map = _dijkstra_from_ports(graph, s_ports)
            for d_ports, dw in dst_list:
                best_d = min(dist_map[dp] for dp in d_ports if dp in dist_map)
                w_pair = sw * dw / dst_sum
                weighted_d += w_pair * best_d
                total_w += w_pair
        return _r2(weighted_d / total_w)

    return {
        "nodos_grafo": len(graph),
        "nodos_hoja_grafo_ejes": nodos_hoja,
        "ramales_maquina_sin_hojas_en_grafo_ejes": True,
        "puertas_transferencia_directa_almacen_playa": puertas_directas,
        "puertos": {
            cid: [[list(pt) for pt in ports] for ports, _ in bay_list]
            for cid, bay_list in bay_ports.items()
        },
        "distancia_fn": shortest_between_ports,
    }
