"""Audita las dos mallas Tet10 exportadas y prepara su geometría para CalculiX."""

import gzip
from pathlib import Path

import numpy as np

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data/definicion-piezas/resultados/mallas/export-calculix"
AXES = ROOT / "data/fabricacion/rigidez-amarres.json"
STEP = ROOT / "data/cad/entrega/culata-entrega.step"
FUSION = ROOT / "data/definicion-piezas/resultados/contactos-util-cul-02-step.json"
MECH = ROOT / "data/definicion-piezas/resultados/mallas/malla-culata-entrega.json"
MESHES = [
    ("malla4-10mm", "malla4", 1914096, 1253529),
    ("malla6-4mm", "malla6", 2295167, 1506666),
]
EDGES = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))


def sha(path):
    """Recupera la huella SHA-256 de una entrada de la auditoría de mallas."""
    return _datos_sqlite.digest(path)


def read(path, dtype):
    """Carga una matriz numérica desde un CSV comprimido con encabezado."""
    with gzip.open(path, "rt", encoding="ascii") as f:
        return np.loadtxt(f, dtype=dtype, delimiter=",", skiprows=1)


def derivatives():
    """Calcula derivadas de forma TET10 en los cuatro puntos de integración."""
    a, b = 0.5854101966249685, 0.1381966011250105
    ls = np.array([[a, b, b, b], [b, a, b, b], [b, b, a, b], [b, b, b, a]])
    grad = np.array(
        [[-1.0, -1.0, -1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    )
    d = np.empty((4, 10, 3))
    for i in range(4):
        d[:, i] = (4 * ls[:, i, None] - 1) * grad[i]
    for i, (j, k) in enumerate(EDGES, 4):
        d[:, i] = 4 * (ls[:, j, None] * grad[k] + ls[:, k, None] * grad[j])
    return d


def inventory(path, ids, xyz, axes):
    """Compara caras de la malla con los cilindros funcionales registrados."""
    groups = _datos_sqlite.load(path)["grupos"]
    result = {}
    for group in ("guias_d6", "cajas_escape_d31", "cajas_admision_d35"):
        g = groups[group]
        records = []
        nominal = g["radio_nominal_mm"]
        candidates = [a for a in axes if round(a["radio_mm"], 5) == nominal]
        for face in g["caras"]:
            nids = np.asarray(face["node_ids"], dtype=np.int64)
            ix = np.searchsorted(ids, nids)
            if np.any(ix >= len(ids)) or not np.array_equal(ids[ix], nids):
                raise ValueError("Referencias de cara inválidas")
            points = xyz[ix]
            options = []
            for axis in candidates:
                v = np.array(axis["direccion_eje"], dtype=float)
                v /= np.linalg.norm(v)
                diff = points - np.array(axis["origen_eje_mm"])
                r = np.linalg.norm(diff - np.outer(diff @ v, v), axis=1)
                options.append(
                    {
                        "cara_indice_0_fuente": axis["cara_indice_0"],
                        "error_radial_medio_absoluto_mm": float(
                            np.mean(np.abs(r - axis["radio_mm"]))
                        ),
                        "error_radial_maximo_absoluto_mm": float(
                            np.max(np.abs(r - axis["radio_mm"]))
                        ),
                    }
                )
            options.sort(key=lambda o: o["error_radial_medio_absoluto_mm"])
            fid = face["face_id"]
            records.append(
                {
                    "face_id_mechanical": fid,
                    "area_mm2": face["area_mm2"],
                    "nodos": len(nids),
                    "bbox_mm": face["bbox_mm"],
                    "excluida_de_guias": group == "guias_d6" and fid in (4596, 4597),
                    "comparacion_ejes_mejores_candidatos": options[:3],
                }
            )
        result[group] = {"num_caras_exportadas": len(records), "caras": records}
    result["nota"] = (
        "Las caras 4596 y 4597 se excluyen por sus áreas grandes; las demás R3 son candidatas, no una selección automática de guías. Ocho caras largas y 16 de área aproximada 65,55 mm² pertenecen a geometrías distintas. Las distancias radiales comparan nodos con cilindros guardados, sin umbral de clasificación; índices de cara de Fusion y Mechanical son independientes."
    )
    return result


def process(name, face_name, expected_nodes, expected_elems, axes):
    """Valida la conectividad y los jacobianos de una exportación de malla."""
    npth = DIR / (name + "-nodos.csv.gz")
    epth = DIR / (name + "-tet10.csv.gz")
    fpth = DIR / (face_name + "-caras-estaciones.json")
    print("Leyendo", name, flush=True)
    raw = read(npth, np.float64)
    ids = raw[:, 0].astype(np.int64)
    xyz = raw[:, 1:].copy()
    if (
        len(ids) != expected_nodes
        or not np.all(raw[:, 0] == ids)
        or np.any(ids <= 0)
        or not np.isfinite(xyz).all()
        or len(np.unique(ids)) != len(ids)
    ):
        raise ValueError("Nodos inválidos")
    del raw
    order = np.argsort(ids)
    ids = ids[order]
    xyz = xyz[order]
    del order
    data = read(epth, np.int64)
    eids = data[:, 0].copy()
    tet = data[:, 1:].copy()
    del data
    if (
        len(eids) != expected_elems
        or np.any(eids <= 0)
        or len(np.unique(eids)) != len(eids)
        or np.any(tet <= 0)
    ):
        raise ValueError("Elementos inválidos")
    d = derivatives()
    total = 0.0
    minimum = float("inf")
    negative = zero = negelem = 0
    for start in range(0, len(tet), 20000):
        block = tet[start : start + 20000]
        ix = np.searchsorted(ids, block)
        if np.any(ix >= len(ids)) or not np.array_equal(ids[ix], block):
            raise ValueError("Referencias de elementos inválidas")
        pts = xyz[ix]
        det = np.linalg.det(np.einsum("eni,gnj->egij", pts, d, optimize=True))
        if not np.isfinite(det).all():
            raise ValueError("Jacobiano no finito")
        total += float(det.sum() / 24)
        minimum = min(minimum, float(det.min()))
        negative += int((det < 0).sum())
        zero += int((det == 0).sum())
        negelem += int(np.any(det < 0, axis=1).sum())
    print(
        f"{name}: volumen={total:.6f} mm3; jac minimo={minimum:.9g} mm3; puntos negativos={negative}; elementos con negativos={negelem}; puntos cero={zero}",
        flush=True,
    )
    npz = DIR / (name + "-calculix.npz")
    np.savez_compressed(npz, node_ids=ids, xyz=xyz, element_ids=eids, tet10=tet)
    include = DIR / (name + "-geometria.inp")
    with include.open("w", encoding="ascii", newline="\n", buffering=1048576) as f:
        f.write("*NODE\n")
        for i, p in zip(ids, xyz, strict=True):
            f.write(f"{i},{p[0]:.12e},{p[1]:.12e},{p[2]:.12e}\n")
        f.write("*ELEMENT, TYPE=C3D10\n")
        for i, row in zip(eids, tet, strict=True):
            f.write(str(i) + "," + ",".join(map(str, row)) + "\n")
    return {
        "nodos": len(ids),
        "elementos": len(eids),
        "ids_nodos_unicos": True,
        "ids_elementos_unicos": True,
        "referencias_integros": True,
        "integracion": {
            "puntos_gauss_por_elemento": 4,
            "volumen_firmado_mm3": total,
            "min_determinante_jacobiano_mm3": minimum,
            "puntos_negativos": negative,
            "elementos_con_puntos_negativos": negelem,
            "puntos_cero": zero,
        },
        "archivos": {
            "npz": str(npz.relative_to(ROOT)).replace("\\", "/"),
            "include": str(include.relative_to(ROOT)).replace("\\", "/"),
        },
        "entrada_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): sha(p)
            for p in (npth, epth, fpth)
        },
        "inventario_caras": inventory(fpth, ids, xyz, axes),
    }


def main():
    """Audita las dos mallas exportadas y publica su contraste de geometría."""
    axes = _datos_sqlite.load(AXES)["geometria_torsion"]["cilindros_funcionales_culata"]
    results = {name: process(name, face, nn, ne, axes) for name, face, nn, ne in MESHES}
    fusion = _datos_sqlite.load(FUSION)["solido"]
    mech = _datos_sqlite.load(MECH)["cuerpo"]
    vf = float(fusion["volumen_mm3"])
    vm = float(mech["volumen_mm3"])
    comparison = {
        "fusion": {"caras": fusion["caras"], "volumen_mm3": vf},
        "mechanical": {"caras": mech["num_caras"], "volumen_mm3": vm},
        "mechanical_menos_fusion_mm3": vm - vf,
        "mechanical_menos_fusion_porcentaje": 100 * (vm - vf) / vf,
    }
    for name in results:
        v = results[name]["integracion"]["volumen_firmado_mm3"]
        comparison[name] = {
            "menos_fusion_mm3": v - vf,
            "menos_fusion_porcentaje": 100 * (v - vf) / vf,
            "menos_mechanical_mm3": v - vm,
            "menos_mechanical_porcentaje": 100 * (v - vm) / vm,
        }
    result = {
        "convencion_npz": {
            "node_ids": "ID originales ordenados; xyz[i] corresponde a node_ids[i]",
            "xyz": "coordenadas mm float64",
            "element_ids": "ID originales, orden de exportación",
            "tet10": "IDs de nodos originales, no índices; orden exportado C3D10",
        },
        "fuentes_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): sha(p)
            for p in (AXES, STEP, FUSION, MECH, Path(__file__).resolve())
        },
        "num_cilindros_fuente": len(axes),
        "comparacion_volumen": comparison,
        "mallas": results,
        "limitacion": "Jacobianos evaluados solo en cuatro puntos de Gauss; no se demuestra positividad en todo el elemento. Volumen firmado; no se atribuye causa a las discrepancias.",
    }
    result["huellas_sha256"] = dict(result["fuentes_sha256"])
    for mesh in results.values():
        result["huellas_sha256"].update(mesh["entrada_sha256"])
    path = DIR / "auditoria-mallas-calculix.json"
    _datos_sqlite.save(
        path, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print("Auditoría:", path, flush=True)


if __name__ == "__main__":
    main()
