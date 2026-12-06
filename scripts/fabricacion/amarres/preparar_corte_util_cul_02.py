"""Resultantes de corte conservativas para dos repartos de estudio de UTIL-CUL-02.

No representa un contacto medido de herramienta. Cada pared se carga por
separado. Los dos repartos conservan las mismas seis resultantes en el mismo
centro. Las fuerzas nodales se obtienen por mínimo cuadrático ponderado.
"""

import argparse
from pathlib import Path

import numpy as np

from calcular_deformacion_util_cul_02 import (
    EXPORT,
    FACES,
    OUT,
    ROOT,
    SUBTRI,
    clip_polygon,
    load,
    save,
    sha,
)


def skew(point):
    """Construye la matriz que representa el producto vectorial del punto."""
    x, y, z = point
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])


def wrench_forces(xyz, weights, center, targets):
    """Minimiza sum(|f_i|²/w_i) con fuerza y momento discretos exactos."""
    xyz, weights, center = map(np.asarray, (xyz, weights, center))
    assert len(weights) == len(xyz) and np.all(weights > 0)
    arm = xyz - center
    length = float(np.max(np.linalg.norm(arm, axis=1)))
    assert length > 0
    mapping = np.stack([np.vstack((np.eye(3), skew(p) / length)) for p in arm])
    gram = np.einsum("n,nai,nbi->ab", weights, mapping, mapping)
    assert np.linalg.matrix_rank(gram) == 6
    scaled = np.asarray(targets).copy()
    scaled[3:] /= length
    force = weights[:, None, None] * np.einsum(
        "nai,ab,bj->nij", mapping, np.linalg.inv(gram), scaled
    )
    recovered = np.einsum("nai,nij->aj", mapping, force)
    recovered[3:] *= length
    error = np.linalg.norm(recovered - targets, axis=0) / np.maximum(
        np.linalg.norm(targets, axis=0), 1
    )
    assert np.max(error) < 1e-10, error
    return force, {
        "residuo_resultantes_relativo_max": float(error.max()),
        "condicion_gram_escalada": float(np.linalg.cond(gram)),
        "longitud_escalado_mm": length,
    }


def triangle_weights(triangle, axis=None, axial_limit=None):
    """Integra pesos de área baricéntricos sobre el triángulo recortado."""
    polygon = triangle
    if axis is not None:
        polygon = clip_polygon(polygon, axis, axial_limit)
    result = np.zeros(3)
    if len(polygon) < 3:
        return result
    for index in range(1, len(polygon) - 1):
        a, b, c = polygon[[0, index, index + 1]]
        area = np.linalg.norm(np.cross(b - a, c - a)) / 2
        bary = np.linalg.lstsq(
            np.vstack((triangle.T, np.ones(3))), np.r_[(a + b + c) / 3, 1.0], rcond=None
        )[0]
        result += area * bary
    return result


def surface_weights(xyz, tet10, face_nodes, axis=None, limit=None):
    """Acumula los pesos nodales de las caras de malla seleccionadas."""
    member = np.zeros(len(xyz), dtype=bool)
    member[face_nodes] = True
    weights = np.zeros(len(xyz))
    count = 0
    for slots in FACES:
        faces = tet10[:, slots]
        selected = faces[np.all(member[faces], axis=1)]
        count += len(selected)
        for face in selected:
            for sub in SUBTRI:
                ids = face[list(sub)]
                weights[ids] += triangle_weights(xyz[ids], axis, limit)
    ids = np.flatnonzero(weights > 1e-12)
    assert len(ids) >= 3 and count > 0
    return ids, weights[ids], count


def tri6_shape(points):
    """Evalúa las funciones de forma y derivadas del triángulo de seis nodos."""
    bary = np.column_stack((1 - points.sum(axis=1), points))
    gradients = np.array([[-1.0, -1.0], [1.0, 0.0], [0.0, 1.0]])
    shape = np.empty((len(points), 6))
    deriv = np.empty((len(points), 6, 2))
    shape[:, :3] = bary * (2 * bary - 1)
    deriv[:, :3] = (4 * bary[:, :, None] - 1) * gradients[None]
    for slot, (a, b) in enumerate(((0, 1), (1, 2), (0, 2)), 3):
        shape[:, slot] = 4 * bary[:, a] * bary[:, b]
        deriv[:, slot] = 4 * (
            bary[:, a, None] * gradients[b] + bary[:, b, None] * gradients[a]
        )
    return shape, deriv


def band_reference_triangles(coords, axis, limit, tolerance=1e-5):
    """Recorte adaptativo de la proyección axial cuadrática, con cota explícita."""
    full = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    if axis is None:
        return [full], 0.0
    result, stack, maximum_error = [], [(full, 0)], 0.0
    while stack:
        tri, depth = stack.pop()
        middle = (tri[[0, 1, 0]] + tri[[1, 2, 2]]) / 2
        points = np.vstack((tri, middle))
        shape, _ = tri6_shape(points)
        axial = shape @ coords @ axis
        bernstein = np.r_[
            axial[:3], 2 * axial[3:] - (axial[[0, 1, 0]] + axial[[1, 2, 2]]) / 2
        ]
        if bernstein.max() <= limit:
            result.append(tri)
            continue
        if bernstein.min() > limit:
            continue
        error = float(
            2 * np.max(np.abs(axial[3:] - (axial[[0, 1, 0]] + axial[[1, 2, 2]]) / 2))
        )
        if error <= tolerance or depth == 8:
            maximum_error = max(maximum_error, error)
            coefficient = np.linalg.solve(np.column_stack((tri, np.ones(3))), axial[:3])
            polygon = clip_polygon(tri, coefficient[:2], limit - coefficient[2])
            for index in range(1, len(polygon) - 1):
                result.append(polygon[[0, index, index + 1]])
            continue
        a, b, c = tri
        ab, bc, ac = middle
        stack.extend(
            (np.array(child), depth + 1)
            for child in ((a, ab, ac), (ab, b, bc), (ac, bc, c), (ab, bc, ac))
        )
    assert maximum_error <= tolerance, maximum_error
    return result, maximum_error


def surface_load_basis(xyz, tet10, face_nodes, center, targets, axis=None, limit=None):
    """Integra la tracción mínima con funciones y geometría T6 de la cara FEM."""
    face_nodes = np.sort(face_nodes)
    member = np.zeros(len(xyz), dtype=bool)
    member[face_nodes] = True
    selected = []
    for slots in FACES:
        faces = tet10[:, slots]
        selected.append(faces[np.all(member[faces], axis=1)])
    candidates = np.concatenate(selected)
    _, first, counts = np.unique(
        np.sort(candidates[:, :3], axis=1),
        axis=0,
        return_index=True,
        return_counts=True,
    )
    faces = candidates[first[counts == 1]]
    length = float(np.max(np.linalg.norm(xyz[face_nodes] - center, axis=1)))
    gram = np.zeros((6, 6))
    influence = np.zeros((len(face_nodes), 3, 6))
    nodal_area = np.zeros(len(face_nodes))
    total_area = 0.0
    q_bary = np.array(
        [
            [1 / 3, 1 / 3, 1 / 3],
            [0.059715871789770, 0.470142064105115, 0.470142064105115],
            [0.470142064105115, 0.059715871789770, 0.470142064105115],
            [0.470142064105115, 0.470142064105115, 0.059715871789770],
            [0.797426985353087, 0.101286507323456, 0.101286507323456],
            [0.101286507323456, 0.797426985353087, 0.101286507323456],
            [0.101286507323456, 0.101286507323456, 0.797426985353087],
        ]
    )
    q_weight = np.array([0.225] + [0.132394152788506] * 3 + [0.125939180544827] * 3)
    axial_error = 0.0
    for face in faces:
        coords = xyz[face]
        triangles, bound = band_reference_triangles(coords, axis, limit)
        axial_error = max(axial_error, bound)
        local = np.searchsorted(face_nodes, face)
        for vertices in triangles:
            area_ref = (
                abs(
                    float(
                        np.linalg.det(
                            np.stack(
                                (vertices[1] - vertices[0], vertices[2] - vertices[0])
                            )
                        )
                    )
                )
                / 2
            )
            points = q_bary @ vertices
            shape, deriv = tri6_shape(points)
            physical = shape @ coords
            jac = np.einsum("qnd,ni->qid", deriv, coords)
            area_jac = np.linalg.norm(np.cross(jac[:, :, 0], jac[:, :, 1]), axis=1)
            weight = q_weight * area_ref * area_jac
            mapping = np.stack(
                [np.vstack((np.eye(3), skew(p - center) / length)) for p in physical]
            )
            gram += np.einsum("q,qai,qbi->ab", weight, mapping, mapping)
            influence[local] += np.einsum("q,qn,qbi->nib", weight, shape, mapping)
            nodal_area[local] += weight @ shape
            total_area += float(weight.sum())
    assert np.linalg.matrix_rank(gram) == 6
    scaled = targets.copy()
    scaled[3:] /= length
    forces = influence @ np.linalg.solve(gram, scaled)
    active = np.max(np.abs(forces), axis=(1, 2)) > 1e-12
    ids, forces = face_nodes[active], forces[active]
    recovered = np.vstack(
        (
            forces.sum(axis=0),
            sum(
                (skew(p - center) @ f for p, f in zip(xyz[ids], forces, strict=True)),
                start=np.zeros((3, 6)),
            ),
        )
    )
    error = np.linalg.norm(recovered - targets, axis=0) / np.maximum(
        np.linalg.norm(targets, axis=0), 1
    )
    assert error.max() < 1e-10, error
    return (
        ids,
        forces,
        nodal_area[active],
        len(faces),
        {
            "residuo_resultantes_relativo_max": float(error.max()),
            "condicion_gram_escalada": float(np.linalg.cond(gram)),
            "area_integrada_T6_mm2": total_area,
            "cota_error_axial_recorte_mm": axial_error,
            "facetas_internas_descartadas": int(np.sum(counts == 2)),
            "integracion": "Geometria y funciones T6; Dunavant de siete puntos en cada triangulo del recorte parametrico.",
        },
    )


def main():
    """Prepara cargas y restricciones de corte para la malla seleccionada."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--malla", choices=("malla4-10mm", "malla6-4mm"), required=True)
    args = parser.parse_args()
    definition = load(ROOT / "data/fabricacion/rigidez-amarres.json")
    study = load(ROOT / "data/fabricacion/estudio-fabricacion.json")
    interfaces = load(
        ROOT / "data/definicion-piezas/resultados/revision-culata-diseno.json"
    )["interfaces"]
    hypotheses = load(ROOT / "data/fabricacion/deformacion-util-cul-02.json")
    axes = definition["geometria_torsion"]["cilindros_funcionales_culata"]
    data = np.load(EXPORT / f"{args.malla}-calculix.npz")
    ids = data["node_ids"]
    xyz = np.full((int(ids.max()) + 1, 3), np.nan)
    xyz[ids] = data["xyz"]
    tet10 = data["tet10"]
    prefix = args.malla.split("-")[0]
    faces_path = EXPORT / f"{prefix}-caras-estaciones.json"
    groups = load(faces_path)["grupos"]
    util = study["culata_util"]
    scales = [util["FS_cargas"] * util["corte_tangencial_N"]] * 2
    scales += [util["FS_cargas"] * util["corte_normal_N"]]
    scales += [1000 * util["FS_cargas"] * util["momento_adicional_Nm"]] * 3
    targets = np.diag(np.array(scales, dtype=float))
    folder = OUT / args.malla / "corte"
    folder.mkdir(parents=True, exist_ok=True)
    records, exclusions = [], []
    for group in ("guias_d6", "cajas_escape_d31", "cajas_admision_d35"):
        radius = groups[group]["radio_nominal_mm"]
        for face in groups[group]["caras"]:
            face_id = face["face_id"]
            if face_id in (4596, 4597):
                exclusions.append(
                    {"cara": face_id, "motivo": "Exclusion expresa del plan."}
                )
                continue
            node_ids = np.array(face["node_ids"], dtype=int)
            points = xyz[node_ids]
            candidates = []
            for entry in axes:
                if abs(entry["radio_mm"] - radius) > 1e-5:
                    continue
                v = np.array(entry["direccion_eje"], dtype=float)
                v /= np.linalg.norm(v)
                difference = points - entry["origen_eje_mm"]
                radial = difference - np.outer(difference @ v, v)
                score = np.max(np.abs(np.linalg.norm(radial, axis=1) - radius))
                candidates.append((score, entry, v))
            score, entry, axis = min(candidates, key=lambda item: item[0])
            origin = np.array(entry["origen_eje_mm"])
            match = []
            for interface in interfaces:
                v = np.array(interface["eje_direccion"])
                diff = origin - interface["eje_origen_mm"]
                if (
                    abs(axis @ v) > 1 - 1e-6
                    and np.linalg.norm(diff - (diff @ v) * v) < 0.001
                ):
                    match.append(interface["eje"])
            if not match:
                exclusions.append(
                    {
                        "cara": face_id,
                        "motivo": "El eje no corresponde a las ocho interfaces guia-caja documentadas.",
                        "cara_cilindro_fuente": entry["cara_indice_0"],
                    }
                )
                continue
            assert len(match) == 1 and np.isfinite(score), (face_id, match, score)
            if axis[2] < 0:
                axis = -axis
            axial = points @ axis
            low, high = float(axial.min()), float(axial.max())
            center = origin + axis * ((low + high) / 2 - origin @ axis)
            for distribution in hypotheses["corte"]["repartos"]:
                is_band = distribution["id"] == "franja_entrada"
                width = distribution.get(
                    "ancho_guia_mm" if group == "guias_d6" else "ancho_caja_mm",
                    high - low,
                )
                node_set, forces, weights, facets, check = surface_load_basis(
                    xyz,
                    tet10,
                    node_ids,
                    center,
                    targets,
                    axis if is_band else None,
                    low + min(width, high - low) if is_band else None,
                )
                name = f"F{face_id}-{distribution['id']}"
                path = folder / f"{name}.npz"
                np.savez_compressed(
                    path,
                    node_ids=node_set,
                    forces=forces,
                    area_weights_mm2=weights,
                    center_mm=center,
                )
                records.append(
                    {
                        "id": name,
                        "cara": face_id,
                        "grupo": group,
                        "interfaz": match[0],
                        "reparto": distribution["id"],
                        "centro_reduccion_mm": center.tolist(),
                        "area_mm2": float(weights.sum()),
                        "nodos_con_carga": len(node_set),
                        "facetas": facets,
                        "error_radial_max_mm": float(score),
                        **check,
                        "archivo": str(path.relative_to(ROOT)),
                        "sha256": sha(path),
                    }
                )
                print(
                    f"{name}: {len(node_set)} nodos; area={weights.sum():.6f} mm2",
                    flush=True,
                )
    assert len(records) == 32, (
        "Se esperaban 16 paredes por dos repartos",
        len(records),
    )
    paths = [
        faces_path,
        EXPORT / f"{args.malla}-calculix.npz",
        ROOT / "data/fabricacion/rigidez-amarres.json",
        ROOT / "data/fabricacion/estudio-fabricacion.json",
        ROOT / "data/fabricacion/deformacion-util-cul-02.json",
        Path(__file__),
        ROOT / "scripts/fabricacion/amarres/calcular_deformacion_util_cul_02.py",
        ROOT / "data/definicion-piezas/resultados/revision-culata-diseno.json",
    ]
    save(
        folder / "cargas.json",
        {
            "estado": "segundos_miembros_preparados_sin_resolver",
            "columnas": [
                "Fx1000N",
                "Fy1000N",
                "Fz600N",
                "Mx50000Nmm",
                "My50000Nmm",
                "Mz50000Nmm",
            ],
            "casos": records,
            "exclusiones": exclusions,
            "huellas_sha256": {str(p.relative_to(ROOT)): sha(p) for p in paths},
            "limite": hypotheses["corte"]["limites"],
        },
    )


if __name__ == "__main__":
    main()
