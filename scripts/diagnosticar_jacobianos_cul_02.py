"""Comprueba cinco C3D10 señalados por CalculiX, sin modificar la malla."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "results/definicion-piezas/mallas/export-calculix"
CASE = ROOT / "results/definicion-piezas/deformacion-util-cul-02/malla4-10mm"
IDS = (982388, 366307, 727664, 903314, 911295)
EDGES = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
GRAD = np.array([[-1.0, -1.0, -1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def evaluate(points, xyz):
    d = np.empty((len(points), 10, 3))
    shape = np.empty((len(points), 10))
    for i in range(4):
        d[:, i] = (4 * points[:, i, None] - 1) * GRAD[i]
        shape[:, i] = points[:, i] * (2 * points[:, i] - 1)
    for i, (j, k) in enumerate(EDGES, 4):
        d[:, i] = 4 * (points[:, j, None] * GRAD[k] + points[:, k, None] * GRAD[j])
        shape[:, i] = 4 * points[:, j] * points[:, k]
    # Restar un origen común mejora la estabilidad sin cambiar la derivada.
    det = np.linalg.det(np.einsum("ni,pnj->pij", xyz - xyz[0], d))
    ix = int(np.argmin(det))
    return {
        "min_mm3": float(det[ix]),
        "barycentrica": points[ix].tolist(),
        "posicion_mm": (shape[ix] @ xyz).tolist(),
        "negativos": int(np.sum(det < 0)),
        "ceros": int(np.sum(det == 0)),
        "puntos": len(points),
    }


def read_selected(path, wanted, compressed=False):
    found = {}
    opener = gzip.open if compressed else open
    with opener(path, "rt", encoding="ascii") as f:
        for line in f:
            if not line or not line[0].isdigit():
                continue
            fields = line.strip().split(",")
            try:
                key = int(fields[0])
            except ValueError:
                continue
            if key in wanted:
                found[key] = fields[1:]
    return found


def read_inp(path, nodes, elements):
    selected_nodes, selected_elements = {}, {}
    section = None
    with path.open(encoding="ascii") as f:
        for line in f:
            if line.startswith("*"):
                section = (
                    "nodes"
                    if line.upper().startswith("*NODE")
                    else "elements"
                    if line.upper().startswith("*ELEMENT")
                    else None
                )
                continue
            fields = line.strip().split(",")
            if not fields[0].isdigit():
                continue
            key = int(fields[0])
            if section == "nodes" and key in nodes:
                selected_nodes[key] = fields[1:]
            if section == "elements" and key in elements:
                selected_elements[key] = fields[1:]
    return selected_nodes, selected_elements


def main():
    npz = EXPORT / "malla4-10mm-calculix.npz"
    node_file = EXPORT / "malla4-10mm-nodos.csv.gz"
    elem_file = EXPORT / "malla4-10mm-tet10.csv.gz"
    inp = CASE / "geometria.inp"
    with np.load(npz) as data:
        node_ids, xyz, element_ids, tet = (
            data[k] for k in ("node_ids", "xyz", "element_ids", "tet10")
        )
    rows = {eid: tet[np.flatnonzero(element_ids == eid)[0]] for eid in IDS}
    nodes = {int(n) for row in rows.values() for n in row}
    orig_e = read_selected(elem_file, set(IDS), True)
    orig_n = read_selected(node_file, nodes, True)
    inp_n, inp_e = read_inp(inp, nodes, set(IDS))
    if (
        set(orig_e) != set(IDS)
        or set(inp_e) != set(IDS)
        or set(orig_n) != nodes
        or set(inp_n) != nodes
    ):
        raise ValueError("Faltan elementos o nodos en alguna fuente")
    vertices = np.eye(4)
    gauss = np.full((4, 4), 0.1381966011250105)
    np.fill_diagonal(gauss, 0.5854101966249685)
    n = 50
    lattice = (
        np.array(
            [
                (i, j, k, n - i - j - k)
                for i in range(n + 1)
                for j in range(n - i + 1)
                for k in range(n - i - j + 1)
            ],
            dtype=float,
        )
        / n
    )
    edge_points = lattice[np.count_nonzero(lattice, axis=1) <= 2]
    records = []
    for eid, row in rows.items():
        pts = xyz[np.searchsorted(node_ids, row)]
        source_pts = np.array([[float(v) for v in orig_n[int(node)]] for node in row])
        inp_pts = np.array([[float(v) for v in inp_n[int(node)]] for node in row])
        ccx_pts = np.array([[float(v[:20]) for v in inp_n[int(node)]] for node in row])
        safe_pts = np.array(
            [[float(format(v, ".12e")[:20]) for v in point] for point in source_pts]
        )
        records.append(
            {
                "elemento": eid,
                "nodos": row.tolist(),
                "conectividad_original_igual_npz": list(map(int, orig_e[eid]))
                == row.tolist(),
                "conectividad_inp_igual_original": list(map(int, inp_e[eid]))
                == list(map(int, orig_e[eid])),
                "coordenadas_npz_iguales_original": bool(
                    np.array_equal(pts, source_pts)
                ),
                "coordenadas_inp_igual_formato_15g": all(
                    inp_n[int(node)] == [format(x, ".15g") for x in point]
                    for node, point in zip(row, source_pts, strict=True)
                ),
                "error_inp_max_absoluto_mm": float(
                    np.max(np.abs(inp_pts - source_pts))
                ),
                "error_lectura_F20_max_absoluto_mm": float(
                    np.max(np.abs(ccx_pts - source_pts))
                ),
                "gauss_entrada_anterior_leida_F20": evaluate(gauss, ccx_pts),
                "gauss_formato_12e_leido_F20": evaluate(gauss, safe_pts),
                "campos_mayores_20_caracteres": [
                    {
                        "nodo": int(node),
                        "coordenada": axis,
                        "texto_inp": value,
                        "primeros_20_caracteres": value[:20],
                    }
                    for node in row
                    for axis, value in enumerate(inp_n[int(node)])
                    if len(value) > 20
                ],
                "gauss": evaluate(gauss, pts),
                "vertices": evaluate(vertices, pts),
                "aristas": evaluate(edge_points, pts),
                "malla_barycentrica": evaluate(lattice, pts),
            }
        )
    paths = (
        npz,
        node_file,
        elem_file,
        inp,
        Path(__file__).resolve(),
        ROOT / "data/emplazamiento/fuentes/definicion-piezas/calculix-2.22/nodes.f",
    )
    result = {
        "metodo": "C3D10 isoparamétrico; coordenadas baricéntricas L1..L4, con (r,s,t)=(L2,L3,L4). Retícula cerrada de paso 1/50; no demuestra el mínimo continuo.",
        "huellas_sha256": {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
        "elementos": records,
    }
    result["truncamiento_F20_reproduce_rechazo_en_los_cinco"] = all(
        r["gauss_entrada_anterior_leida_F20"]["negativos"] > 0
        and r["gauss_formato_12e_leido_F20"]["negativos"] == 0
        for r in records
    )
    out = CASE / "diagnostico-jacobianos.json"
    out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "archivo": str(out.relative_to(ROOT)),
                "truncamiento_F20_reproduce_rechazo_en_los_cinco": result[
                    "truncamiento_F20_reproduce_rechazo_en_los_cinco"
                ],
                "elementos": [
                    {
                        "id": r["elemento"],
                        "min_F20_anterior": r["gauss_entrada_anterior_leida_F20"][
                            "min_mm3"
                        ],
                        "min_F20_12e": r["gauss_formato_12e_leido_F20"]["min_mm3"],
                    }
                    for r in records
                ],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
