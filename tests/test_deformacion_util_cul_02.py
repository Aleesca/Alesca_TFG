"""Invariantes físicos del reparto de precarga, sin ejecutar el solver."""

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "cul02", ROOT / "scripts/calcular_deformacion_util_cul_02.py"
)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)
SPEC_CUT = importlib.util.spec_from_file_location(
    "cut_cul02", ROOT / "scripts/preparar_corte_util_cul_02.py"
)
CUT = importlib.util.module_from_spec(SPEC_CUT)
SPEC_CUT.loader.exec_module(CUT)
SPEC_VALIDATE = importlib.util.spec_from_file_location(
    "validate_cul02", ROOT / "scripts/validar_precarga_util_cul_02.py"
)
VALIDATE = importlib.util.module_from_spec(SPEC_VALIDATE)
SPEC_VALIDATE.loader.exec_module(VALIDATE)


def test_disk_integral_preserves_force_and_zero_moment():
    # Cuadrado de 40 mm, mayor que el disco: la intersección debe ser el disco.
    vertices = np.array([[-20.0, -20.0], [20.0, -20.0], [20.0, 20.0], [-20.0, 20.0]])
    weights = np.zeros(4)
    for ids in ((0, 1, 2), (0, 2, 3)):
        weights[list(ids)] += MODEL.disk_triangle_weights(vertices[list(ids)], 6)
    expected = 180 * 6**2 * math.sin(2 * math.pi / 180) / 2
    np.testing.assert_allclose(weights.sum(), expected, rtol=1e-12)
    np.testing.assert_allclose(weights @ vertices, np.zeros(2), atol=1e-10)
    assert np.all(weights >= 0)
    forces = weights / weights.sum() * 2500
    np.testing.assert_allclose(forces.sum(), 2500, atol=1e-10)
    np.testing.assert_allclose(forces @ vertices, np.zeros(2), atol=1e-8)


def test_documented_normal_supports_remove_exactly_six_rigid_modes():
    definition = MODEL.load(ROOT / "data/fabricacion/rigidez-amarres.json")
    sampling = MODEL.load(ROOT / "results/definicion-piezas/muestreo-rigidez-cad.json")
    pads = MODEL.documented_pads(definition, sampling)
    rows = []
    for pad in pads:
        if pad["grupo"] in ("contactos", "apoyo_adicional"):
            n = np.array(pad["normal_exterior"])
            rows.append(np.r_[n, np.cross(pad["punto_mm"], n)])
    assert len(rows) == 10
    assert np.linalg.matrix_rank(rows) == 6
    assert len(pads) == 21


def test_quadratic_disk_mean_reproduces_r_squared():
    vertices = np.array([[-20.0, -20.0], [20.0, -20.0], [20.0, 20.0], [-20.0, 20.0]])
    area, first, second = 0.0, np.zeros(2), 0.0
    for ids in ((0, 1, 2), (0, 2, 3)):
        corners = vertices[list(ids)]
        nodes = np.vstack((corners, (corners[[0, 1, 0]] + corners[[1, 2, 2]]) / 2))
        weights = MODEL.disk_tri6_weights(corners, 6)
        area += weights.sum()
        first += weights @ nodes
        second += weights @ np.sum(nodes**2, axis=1)
    expected = 36 * (2 + math.cos(2 * math.pi / 180)) / 6
    np.testing.assert_allclose(first, np.zeros(2), atol=1e-10)
    np.testing.assert_allclose(second / area, expected, rtol=1e-12)


def test_removing_aluminum_compliance_retains_positive_fixture_stiffness():
    definition = MODEL.load(ROOT / "data/fabricacion/rigidez-amarres.json")
    study = MODEL.load(ROOT / "data/fabricacion/estudio-fabricacion.json")
    part, steel = [study["materiales_hipotesis"][key] for key in ("aluminio", "acero")]
    for normal in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        spring = MODEL.fixture_compliance(
            "culata", True, steel, part, 6, np.array(normal), definition
        )
        c_al = (1 - part["nu"] ** 2) / (12 * part["E_MPa"])
        c_external = 1 / spring["k_N_mm"] - c_al
        assert c_external > 0
        np.testing.assert_allclose(c_external + c_al, 1 / spring["k_N_mm"], rtol=1e-14)


def test_distributed_cut_preserves_all_six_resultants_about_same_center():
    angles = np.arange(24) * 2 * np.pi / 24
    points = np.array(
        [[3 * np.cos(a), 3 * np.sin(a), z] for z in (-2.0, 2.0) for a in angles]
    )
    weights = np.linspace(0.5, 1.5, len(points))
    center = np.array([0.2, -0.3, 0.7])
    target = np.diag(np.array([1000.0, 1000.0, 600.0, 50000.0, 50000.0, 50000.0]))
    forces, checks = CUT.wrench_forces(points, weights, center, target)
    np.testing.assert_allclose(forces.sum(axis=0), target[:3], atol=1e-10)
    moments = sum(
        (CUT.skew(p - center) @ f for p, f in zip(points, forces, strict=True)),
        start=np.zeros((3, 6)),
    )
    np.testing.assert_allclose(moments, target[3:], atol=1e-9)
    assert checks["residuo_resultantes_relativo_max"] < 1e-12


def test_node_fields_survive_calculix_f20_reader(tmp_path):
    xyz = np.array(
        [
            [0.0, 0.0, 0.0],
            [-420.7003277434, -5.3616811916199193e-15, 1.208604427],
            [80.55914617237852, 1e-20, -0.000001],
        ]
    )
    path = tmp_path / "geometry.inp"
    MODEL.write_geometry(path, np.array([1, 2]), xyz, np.empty((0, 11), dtype=int))
    for line in path.read_text(encoding="ascii").splitlines()[1:3]:
        fields = line.split(",")
        assert all(len(field) <= 20 for field in fields[1:])
        parsed = [float(field[:20]) for field in fields[1:]]
        np.testing.assert_allclose(parsed, xyz[int(fields[0])], rtol=1e-12, atol=1e-32)


def curved_face_fixture():
    xyz = np.zeros((25, 3))
    corners = np.array(
        [[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.0, 2.0, 0.0], [0.0, 0.0, 2.0]]
    )
    edges = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
    coordinates = np.vstack(
        (corners, [(corners[a] + corners[b]) / 2 for a, b in edges])
    )
    xyz[1:11] = coordinates
    xyz[[5, 6, 7], 2] = 0.2
    return xyz, np.arange(1, 11)[None], np.array([1, 2, 3, 5, 6, 7])


def test_curved_t6_surface_and_adaptive_band_conserve_wrench():
    xyz, tet, nodes = curved_face_fixture()
    targets = np.eye(6)
    full = CUT.surface_load_basis(xyz, tet, nodes, np.array([0.5, 0.5, 0.1]), targets)
    band = CUT.surface_load_basis(
        xyz,
        tet,
        nodes,
        np.array([0.5, 0.5, 0.1]),
        targets,
        np.array([0.0, 0.0, 1.0]),
        0.1,
    )
    assert full[4]["area_integrada_T6_mm2"] > 2
    assert 0 < band[4]["area_integrada_T6_mm2"] < full[4]["area_integrada_T6_mm2"]
    assert 0 < band[4]["cota_error_axial_recorte_mm"] <= 1e-5
    for ids, forces, _, _, check in (full, band):
        recovered = np.vstack(
            (
                forces.sum(axis=0),
                sum(
                    (
                        CUT.skew(point - np.array([0.5, 0.5, 0.1])) @ force
                        for point, force in zip(xyz[ids], forces, strict=True)
                    ),
                    start=np.zeros((3, 6)),
                ),
            )
        )
        np.testing.assert_allclose(recovered, targets, atol=1e-12)
        assert check["residuo_resultantes_relativo_max"] < 1e-12


def test_internal_t6_interface_does_not_receive_external_cut():
    xyz, first, nodes = curved_face_fixture()
    second = np.array([[1, 2, 3, 11, 5, 6, 7, 12, 13, 14]])
    xyz[15:25] = xyz[1:11] + [5, 0, 0]
    third = np.arange(15, 25)[None]
    outer = np.array([15, 16, 17, 19, 20, 21])
    ids, _, _, facets, check = CUT.surface_load_basis(
        xyz,
        np.vstack((first, second, third)),
        np.r_[nodes, outer],
        np.array([5.5, 0.5, 0.1]),
        np.eye(6),
    )
    assert facets == 1 and check["facetas_internas_descartadas"] == 1
    assert not set(ids) & set(nodes)


def test_header_or_nonfinite_displacements_are_not_a_solution(tmp_path):
    path = tmp_path / "test.dat"
    ids = np.array([1, 2])
    for text in (
        "displacements\n",
        "displacements\n1 0 0 0\n",
        "displacements\n1 0 0 0\n2 nan 0 0\n",
    ):
        path.write_text(text, encoding="ascii")
        with pytest.raises(AssertionError):
            VALIDATE.read_displacements(path, ids)


@pytest.mark.parametrize("compression", [True, False])
def test_pastix_selection_requires_equilibrium_and_compression(
    tmp_path, monkeypatch, compression
):
    monkeypatch.setattr(VALIDATE, "ROOT", tmp_path)
    monkeypatch.setattr(VALIDATE, "OUT", tmp_path / "results")
    monkeypatch.setattr(VALIDATE, "EXPORT", tmp_path / "export")
    source = tmp_path / "validator.py"
    source.write_text("# Fuente de la prueba de validacion\n", encoding="ascii")
    monkeypatch.setattr(VALIDATE, "__file__", str(source))
    name = "malla4-10mm"
    folder = tmp_path / "results" / name
    folder.mkdir(parents=True)
    (tmp_path / "export").mkdir()
    np.savez(tmp_path / "export" / f"{name}-calculix.npz", node_ids=np.array([1, 2]))
    attempt = "precarga-t6-campo20-pastix"
    job = folder / f"{attempt}.inp"
    job.write_text("*HEADING\nPrueba de validacion\n", encoding="ascii")
    sign = 1 if compression else -1
    MODEL.save(
        folder / "precarga-t6-campo20-modelo.json",
        {
            "discos": [
                {
                    "id": "P00",
                    "node_ids": [1, 2],
                    "pesos": [0.5, 0.5],
                    "normal_exterior": [1, 0, 0],
                    "punto_mm": [0, 0, 0],
                }
            ],
            "resortes": [{"id": "P00", "k_externo_N_mm": 1000}],
            "fuerza_aplicada_N": [10 * sign, 0, 0],
            "momento_aplicado_origen_Nmm": [0, 0, 0],
        },
    )
    MODEL.save(
        folder / f"{attempt}.resultado.json",
        {"resuelto": True, "entrada_sha256": MODEL.sha(job)},
    )
    (folder / f"{attempt}.dat").write_text(
        f"displacements\n1 {sign * 0.01} 0 0\n2 {sign * 0.01} 0 0\n", encoding="ascii"
    )
    if compression:
        result = VALIDATE.validate(name, attempt)
        assert result["precarga_acreditada_en_modelo_lineal"]
        assert result["intento"] == attempt
    else:
        with pytest.raises(AssertionError):
            VALIDATE.validate(name, attempt)
        result = MODEL.load(folder / "precarga-validacion.json")
        assert result["equilibrio_verificado"]
        assert not result["precarga_acreditada_en_modelo_lineal"]
