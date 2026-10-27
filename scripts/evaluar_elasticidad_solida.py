"""Compara las dos mallas y separa cambio de diámetro, centro y giro del eje.

Lee los campos calculados; no resuelve otra vez ni modifica la geometría CAD.
La deformación al descargar tiene signo opuesto a la del estado de corte.
"""

import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import calcular_elasticidad_solida as model

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/definicion-piezas/elasticidad-solida.json"
OUT = ROOT / "results/definicion-piezas/elasticidad-solida-resumen.json"


def fit_bore(coords, field, triangles, feature, origin, axis):
    skin = triangles[model.cylinder_skin_mask(coords, triangles, feature)]
    nodes = np.unique(skin.ravel())
    if len(nodes) < 8:
        raise ValueError("Pared cilíndrica insuficientemente representada")
    axis = np.asarray(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    seed = (
        np.array([1.0, 0.0, 0.0]) if abs(axis[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    )
    tangent = np.cross(axis, seed)
    tangent /= np.linalg.norm(tangent)
    bitangent = np.cross(axis, tangent)
    relative = coords[nodes] - origin
    axial = relative @ axis
    radial = relative - axial[:, None] * axis
    direction = radial / np.linalg.norm(radial, axis=1)[:, None]
    angle = np.arctan2(direction @ bitangent, direction @ tangent)
    radial_move = np.einsum("ij,ij->i", field[nodes], direction)
    station = float(axial.mean())
    z = axial - station
    matrix = np.column_stack(
        (
            np.ones(len(z)),
            z,
            np.cos(angle),
            z * np.cos(angle),
            np.sin(angle),
            z * np.sin(angle),
            np.cos(2 * angle),
            np.sin(2 * angle),
        )
    )
    coef, _, rank, _ = np.linalg.lstsq(matrix, radial_move, rcond=None)
    if rank < 8:
        raise ValueError("Ajuste de diámetro/eje sin rango completo")
    residual = float(np.max(np.abs(radial_move - matrix @ coef)))
    oval = float(np.hypot(coef[6], coef[7]))
    endpoints = np.array([axial.min(), axial.max()])
    bound = 2 * (
        np.max(np.abs(coef[0] + coef[1] * (endpoints - station))) + oval + residual
    )
    sectors = len(np.unique(np.floor(((angle + np.pi) % (2 * np.pi)) / (np.pi / 2))))
    return {
        "nodos_pared": len(nodes),
        "sectores": sectors,
        "s_ref_mm": station,
        "intervalo_s_mm": endpoints.tolist(),
        "delta_diametro_medio_mm": float(2 * coef[0]),
        "cota_variacion_diametral_mm": float(bound),
        "ovalizacion_ajustada_mm": 4 * oval,
        "residuo_radial_max_mm": residual,
        "centro_componentes_mm": [float(coef[2]), float(coef[4])],
        "pendiente_centro": [float(coef[3]), float(coef[5])],
        "base_transversal": [tangent.tolist(), bitangent.tolist()],
    }


def center_at(fit, station):
    return np.array(fit["centro_componentes_mm"]) + (
        station - fit["s_ref_mm"]
    ) * np.array(fit["pendiente_centro"])


def coaxial_component(guide, box):
    return float(
        2
        * max(
            np.linalg.norm(center_at(box, s) - center_at(guide, s))
            for s in box["intervalo_s_mm"]
        )
    )


def mesh_triangles(path, coords):
    import gmsh

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Verbosity", 0)
        gmsh.open(str(path))
        tags, values, _ = gmsh.model.mesh.getNodes()
        distance, mapping = cKDTree(coords).query(values.reshape(-1, 3))
        if distance.max() > 1e-9 or len(np.unique(mapping)) != len(coords):
            raise ValueError("El MSH y el campo no conservan los mismos nodos")
        index = {int(tag): int(node) for tag, node in zip(tags, mapping, strict=True)}
        types, _, nodes = gmsh.model.mesh.getElements(2)
        return np.array([index[int(n)] for n in nodes[list(types).index(9)]]).reshape(
            -1, 6
        )
    finally:
        gmsh.finalize()


def main():
    result = model.load_json(SOURCE)
    if result["estado"] != "culata_calculada" or len(result["culata"]) != 2:
        raise ValueError("Faltan dos resoluciones completas de la culata")
    stale = [
        p for p, h in result["huellas_sha256"].items() if model.sha256(ROOT / p) != h
    ]
    if stale:
        raise ValueError(f"Revisar primero las entradas del cálculo: {stale}")
    spec = model.load_json(model.DATA)
    geometry = model.load_json(ROOT / "data/fabricacion/rigidez-amarres.json")[
        "geometria_torsion"
    ]
    guide, box, _ = model.choose_features(
        geometry["anillos_material_culata"], spec["estacion_islas_mm"]
    )
    axis = np.array(guide["direccion_eje"], dtype=float)
    axis /= np.linalg.norm(axis)
    origin = np.array(guide["origen_eje_mm"], dtype=float)
    offset = np.array(box["origen_eje_mm"]) - origin
    if (
        np.linalg.norm(np.cross(axis, box["direccion_eje"])) > 1e-6
        or np.linalg.norm(np.cross(offset, axis)) > 0.001
    ):
        raise ValueError("Guía y caja elegidas no tienen un eje nominal común")
    quotas = {row["id"]: row["cuota_mm"] for row in result["cuotas"]}
    hashes = {
        SOURCE.relative_to(ROOT).as_posix(): model.sha256(SOURCE),
        Path(__file__).relative_to(ROOT).as_posix(): model.sha256(Path(__file__)),
        "scripts/calcular_elasticidad_solida.py": model.sha256(Path(model.__file__)),
    }
    rows = []
    for mesh in result["culata"]:
        msh = ROOT / mesh["archivo"]
        fields_path = msh.with_suffix(".npz")
        for path in (msh, fields_path):
            hashes[path.relative_to(ROOT).as_posix()] = model.sha256(path)
        with np.load(fields_path, allow_pickle=False) as fields:
            coords = fields["coordenadas_mm"]
            triangles = mesh_triangles(msh, coords)
            cases = {}
            for name, prefix in (
                ("documentado", "u_"),
                ("brida_1000N", "u_hipotesis_"),
            ):
                guide_fit = fit_bore(
                    coords, fields[prefix + "guia_mm"], triangles, guide, origin, axis
                )
                box_fit = fit_bore(
                    coords, fields[prefix + "caja_mm"], triangles, box, origin, axis
                )
                preload_name = (
                    "u_precarga_mm"
                    if name == "documentado"
                    else "u_hipotesis_precarga_mm"
                )
                preload_guide = fit_bore(
                    coords, fields[preload_name], triangles, guide, origin, axis
                )
                preload_box = fit_bore(
                    coords, fields[preload_name], triangles, box, origin, axis
                )
                gap_key = prefix + "guia_ajuste_2um_mm"
                gap_fit = fit_bore(
                    coords, fields[gap_key], triangles, guide, origin, axis
                )
                cases[name] = {
                    "guia_corte_con_precarga": guide_fit,
                    "caja31_corte_con_precarga": box_fit,
                    "guia_solo_precarga": preload_guide,
                    "caja31_solo_precarga": preload_box,
                    "componente_coaxial_diametral_mm": coaxial_component(
                        guide_fit, box_fit
                    ),
                    "guia_ajuste_alterno_2um": gap_fit,
                    "cambio_ajuste_en_diametro_medio_guia_mm": gap_fit[
                        "delta_diametro_medio_mm"
                    ]
                    - guide_fit["delta_diametro_medio_mm"],
                    "pv_primaria_solo_precarga_mm": mesh[
                        "forma_cara_primaria_precarga"
                    ]["pv_uz_respecto_discos_mm"]
                    if name == "documentado"
                    else mesh["hipotesis_brida_1000N"]["pv_uz_respecto_discos_mm"],
                }
            rows.append(
                {
                    "malla": mesh["malla"]["nombre"],
                    "nodos": mesh["nodos"],
                    "tetraedros": mesh["tetraedros"],
                    "error_volumen_relativo": mesh["error_volumen"],
                    "jacobianos_no_positivos": mesh["calidad_malla"][
                        "tetraedros_jacobiano_no_positivo"
                    ],
                    "islas_por_corte": {
                        k: len(v["islas"]) for k, v in mesh["casos"].items()
                    },
                    "casos": cases,
                }
            )
    criteria = [
        (
            "guia_diametro",
            "CUL_guias_diametro",
            lambda c: c["guia_corte_con_precarga"]["cota_variacion_diametral_mm"],
        ),
        (
            "caja31_diametro",
            "CUL_cajas31_diametro",
            lambda c: c["caja31_corte_con_precarga"]["cota_variacion_diametral_mm"],
        ),
        (
            "coaxialidad_componente_ejes",
            "CUL_caja_guia_coaxialidad_diametral",
            lambda c: c["componente_coaxial_diametral_mm"],
        ),
        (
            "primaria_solo_precarga",
            "CUL_cierres_planitud",
            lambda c: c["pv_primaria_solo_precarga_mm"],
        ),
    ]
    comparisons = {}
    for name in ("documentado", "brida_1000N"):
        comparison = []
        for label, criterion, extract in criteria:
            values = [extract(row["casos"][name]) for row in rows]
            difference = abs(values[1] - values[0])
            comparison.append(
                {
                    "magnitud": label,
                    "criterio": criterion,
                    "valores_mm": values,
                    "diferencia_mallas_mm": difference,
                    "cuota_mm": quotas[criterion],
                    "diferencia_no_supera_cuota": difference <= quotas[criterion],
                    "ambas_estimaciones_en_cuota": max(values) <= quotas[criterion],
                }
            )
        comparisons[name] = comparison
    out = {
        "estado": "comparacion_de_estudio_sin_adoptar_util",
        "mallas": rows,
        "comparaciones": comparisons,
        "cuotas_mm": quotas,
        "lectura": "Se incluye la precarga en cada estado de corte. La descarga elástica cambia el signo, no la magnitud. El ajuste de ocho coeficientes separa diámetro, traslación y pendiente del eje; no usa nodos del volumen ni tapas.",
        "limites": [
            "La geometría de elementos es afín; la variación entre mallas controla esta aproximación solo para las magnitudes calculadas.",
            "La cota diametral suma ajuste y máximo residuo radial de los nodos; no es una dimensión medida ni una certificación de tolerancia.",
            "La coaxialidad calculada es la componente de separación de los ejes ajustados, no toda la zona funcional de la superficie.",
            "Solo se calculan la guía y la caja Ø31 de la estación elegida. No se extrapola a todas las estaciones ni a las cajas Ø35.",
            "La forma primaria guardada es la de precarga, fuera de los discos; no demuestra la planitud libre de una cara mecanizada con otro montaje.",
            "La sensibilidad de ajuste dispone de corte de guía, no de caja con ese ajuste; no cierra por sí sola la coaxialidad final.",
            "El sólido usa elasticidad lineal y los módulos de hipótesis; no demuestra ausencia de plastificación, rigidez real del contacto o repetibilidad.",
        ],
        "huellas_sha256": hashes,
    }
    OUT.write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {"archivo": OUT.relative_to(ROOT).as_posix(), "comparaciones": comparisons},
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
