"""Audita conectividad TET10 y rango de los apoyos de precarga, sin modificar la malla."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = (
    ROOT
    / "results/definicion-piezas/mallas/export-calculix/auditoria-continuidad-culata.json"
)
BASE = ROOT / "results/definicion-piezas/mallas/export-calculix"
MODEL = ROOT / "results/definicion-piezas/deformacion-util-cul-02"
FACES = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
EDGE = {(0, 1): 4, (1, 2): 5, (0, 2): 6, (0, 3): 7, (1, 3): 8, (2, 3): 9}


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def components(n, u, v):
    p = np.arange(n, dtype=np.int32)
    while True:
        while True:
            q = p[p]
            if np.array_equal(q, p):
                break
            p = q
        a, b = p[u], p[v]
        hi, lo = np.maximum(a, b), np.minimum(a, b)
        changed = hi != lo
        if not np.any(changed):
            break
        np.minimum.at(p, hi[changed], lo[changed])
    roots, labels, counts = np.unique(p, return_inverse=True, return_counts=True)
    return labels.astype(np.int32), counts


def audit(name):
    mesh = BASE / (name + "-calculix.npz")
    model = MODEL / name / "precarga-t6-campo20-modelo.json"
    with np.load(mesh) as z:
        ids, xyz, tet = z["node_ids"], z["xyz"], z["tet10"]
    assert (
        np.all(ids[1:] > ids[:-1])
        and tet.min() >= 0
        and tet.max() <= np.iinfo(np.uint32).max
    )
    tet = tet.astype(np.uint32)
    n = len(tet)
    # Las tres aristas se ordenan como (esquina0,1), (0,2), (1,2).
    faces = np.empty((4 * n, 6), dtype=np.uint32)
    for f, corners in enumerate(FACES):
        t = tet[:, corners]
        order = np.argsort(t, axis=1)
        target = faces[f * n : (f + 1) * n]
        target[:, :3] = np.take_along_axis(t, order, axis=1)
        lookup = np.zeros((3, 3), dtype=np.uint8)
        for i in range(3):
            for j in range(i + 1, 3):
                lookup[i, j] = lookup[j, i] = EDGE[
                    tuple(sorted((corners[i], corners[j])))
                ]
        for k, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))):
            target[:, 3 + k] = tet[np.arange(n), lookup[order[:, i], order[:, j]]]
    del t, order, target
    ix = np.lexsort((faces[:, 2], faces[:, 1], faces[:, 0]))
    faces = faces[ix]
    same = np.all(faces[1:, :3] == faces[:-1, :3], axis=1)
    starts = np.r_[0, np.flatnonzero(~same) + 1, len(faces)]
    sizes = np.diff(starts)
    mismatch = same & np.any(faces[1:, 3:] != faces[:-1, 3:], axis=1)
    u = (ix[:-1][same] % n).astype(np.int32)
    v = (ix[1:][same] % n).astype(np.int32)
    labels, counts = components(n, u, v)
    result = {
        "malla": name,
        "sha256_npz": sha(mesh),
        "sha256_modelo": sha(model),
        "elementos": n,
        "caras_exteriores": int(np.count_nonzero(sizes == 1)),
        "caras_compartidas_dos_elementos": int(np.count_nonzero(sizes == 2)),
        "caras_no_manifold": int(np.count_nonzero(sizes > 2)),
        "pares_caras_con_nodos_medios_distintos": int(np.count_nonzero(mismatch)),
        "componentes_por_caras": len(counts),
        "elementos_por_componente": sorted(counts.tolist(), reverse=True),
    }
    del faces, ix, same, starts, sizes, mismatch, u, v
    # Identificar componentes acopladas por cualquier nodo, incluso solo vértice/arista.
    if len(counts) > 1:
        flat = tet.ravel()
        nodeorder = np.argsort(flat, kind="stable")
        sorted_nodes = flat[nodeorder]
        sorted_comps = labels[nodeorder // 10]
        joins = (sorted_nodes[1:] == sorted_nodes[:-1]) & (
            sorted_comps[1:] != sorted_comps[:-1]
        )
        groups, group_counts = components(
            len(counts), sorted_comps[:-1][joins], sorted_comps[1:][joins]
        )
        # Número de nodos y esquinas compartidos entre componentes de caras.
        at = np.flatnonzero(joins)
        shared_nodes = np.unique(sorted_nodes[at])
        corners = np.unique(tet[:, :4])
        result["nodos_compartidos_entre_componentes_caras"] = len(shared_nodes)
        result["esquinas_compartidas_entre_componentes_caras"] = int(
            np.count_nonzero(np.isin(shared_nodes, corners))
        )
        result["grupos_por_cualquier_nodo"] = len(group_counts)
        result["componentes_caras_por_grupo_nodal"] = sorted(
            group_counts.tolist(), reverse=True
        )
        del flat, nodeorder, sorted_nodes, sorted_comps, joins, shared_nodes, corners
    else:
        groups = np.zeros(1, dtype=np.int32)
        group_counts = np.ones(1, dtype=np.int64)
        result.update(
            nodos_compartidos_entre_componentes_caras=0,
            esquinas_compartidas_entre_componentes_caras=0,
            grupos_por_cualquier_nodo=1,
            componentes_caras_por_grupo_nodal=[1],
        )
    # El mapa de nodo a grupo solo se necesita para conjuntos independientes.
    node_group = np.full(len(ids), -1, dtype=np.int32)
    for start in range(0, n, 100000):
        sl = slice(start, min(n, start + 100000))
        positions = np.searchsorted(ids, tet[sl])
        assert np.all(ids[positions] == tet[sl])
        node_group[positions] = groups[labels[sl], None]
    data = json.loads(model.read_text(encoding="utf-8"))
    springs = {s["id"] for s in data["resortes"]}
    disks = [d for d in data["discos"] if d["id"] in springs]
    assert len(springs) == len(disks) == 10
    rows = [[] for _ in group_counts]
    cross_group = []
    for d in disks:
        p = np.searchsorted(ids, d["node_ids"])
        assert np.all(ids[p] == d["node_ids"])
        weights = np.asarray(d["pesos"])
        assert abs(weights.sum() - 1) < 1e-8
        g = np.unique(node_group[p])
        if len(g) != 1 or g[0] < 0:
            cross_group.append(d["id"])
            continue
        center = weights @ xyz[p]
        normal = np.asarray(d["normal_exterior"], dtype=float)
        rows[g[0]].append((d["id"], normal, center))
    results = []
    for g, support in enumerate(rows):
        item = {
            "componentes_por_caras": int(group_counts[g]),
            "apoyos": [s[0] for s in support],
        }
        if group_counts[g] == 1 and not cross_group:
            # Centramos y escalamos las coordenadas para acondicionar el rango.
            if support:
                centers = np.array([s[2] for s in support])
                origin = centers.mean(axis=0)
                scale = max(
                    float(np.max(np.linalg.norm(centers - origin, axis=1))), 1.0
                )
                matrix = np.array(
                    [
                        np.r_[normal, np.cross((center - origin) / scale, normal)]
                        for _, normal, center in support
                    ]
                )
                sv = np.linalg.svd(matrix, compute_uv=False)
                item.update(
                    rango_modos_rigidos=int(np.linalg.matrix_rank(matrix)),
                    valores_singulares=sv.tolist(),
                    escala_mm=scale,
                )
            else:
                item.update(rango_modos_rigidos=0, valores_singulares=[])
        else:
            item["rango_modos_rigidos"] = None
            item["limitacion"] = (
                "El grupo contiene varias componentes de caras o hay un apoyo entre grupos; requiere matriz de compatibilidad ampliada."
            )
        results.append(item)
    result["apoyos_entre_grupos"] = cross_group
    result["rangos_apoyos_por_grupo_nodal"] = results
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mallas", nargs="*", default=["malla4-10mm", "malla6-4mm"])
    args = parser.parse_args()
    results = []
    for name in args.mallas:
        print("Auditando", name, flush=True)
        results.append(audit(name))
        print(json.dumps(results[-1], ensure_ascii=False), flush=True)
    result = {
        "metodo": "caras por tres esquinas y nodos medios ordenados por arista; grupos por cualquier nodo; rango de medias T6 de precarga",
        "limitaciones": [
            "No detecta interfaces geométricamente coincidentes con identificadores de esquina distintos.",
            "El rango de modos rígidos no comprueba otros modos de singularidad, convergencia ni capacidad del útil.",
        ],
        "resultados": results,
    }
    sources = [Path(__file__).resolve()]
    for item in results:
        sources.extend(
            (
                ROOT
                / "results/definicion-piezas/mallas/export-calculix"
                / (item["malla"] + "-calculix.npz"),
                ROOT
                / "results/definicion-piezas/deformacion-util-cul-02"
                / item["malla"]
                / "precarga-t6-campo20-modelo.json",
            )
        )
    result["huellas_sha256"] = {
        p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sources
    }
    OUT.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
