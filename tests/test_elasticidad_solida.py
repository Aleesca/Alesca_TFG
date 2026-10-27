"""Contrastes independientes del mallado de galerías y de las cargas 3D."""

import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("scipy")
SCRIPT = Path(__file__).resolve().parents[1] / "scripts/calcular_elasticidad_solida.py"
spec = importlib.util.spec_from_file_location("elasticidad_solida", SCRIPT)
elasticity = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = elasticity
spec.loader.exec_module(elasticity)


def test_cylinder_wall_is_meshed_without_spanning_the_bore():
    """Un tubo geométrico de Ø4 conserva su pared a lo largo de 100 mm."""
    gmsh = pytest.importorskip("gmsh")
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Verbosity", 0)
        gmsh.model.add("galeria")
        gmsh.model.occ.addCylinder(0, 0, 0, 100, 0, 0, 2)
        gmsh.model.occ.synchronize()
        for option in (
            "MeshSizeFromCurvature",
            "MeshSizeFromPoints",
            "MeshSizeExtendFromBoundary",
        ):
            gmsh.option.setNumber("Mesh." + option, 0)
        gmsh.option.setNumber("Mesh.MeshSizeMin", 0.5)
        gmsh.option.setNumber("Mesh.MeshSizeMax", 14)
        ids, _, galleries = elasticity.narrow_bore_fields(gmsh, 1, 14)
        assert len(galleries) == 1
        assert galleries[0]["h_mm"] == pytest.approx(1)
        gmsh.model.mesh.field.setAsBackgroundMesh(ids[0])
        gmsh.model.mesh.generate(2)
        checks = elasticity.check_gallery_triangles(gmsh, galleries)
        assert checks[0]["error_radial_vertices_mm"] < 1e-9
        assert checks[0]["angulo_max_arista_grados"] < 60
        _, coords, _ = gmsh.model.mesh.getNodes(2, galleries[0]["cara_gmsh"], True)
        assert np.ptp(coords.reshape(-1, 3)[:, 0]) == pytest.approx(100)
    finally:
        gmsh.finalize()


def test_surface_load_reproduces_an_arbitrary_force_and_moment():
    coordinates = np.array(
        [[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.0, 3.0, 0.0], [0.0, 0.0, 4.0]]
    )
    center = np.array([0.2, -0.7, 0.3])
    force = np.array([30.0, -40.0, 50.0])
    moment = np.array([-7.0, 13.0, 19.0])
    nodal, _ = elasticity.wrench_forces(
        coordinates, dict.fromkeys(range(4), 0.25), force, moment, center
    )
    actual_force = sum(nodal.values())
    actual_moment = sum(np.cross(coordinates[n] - center, f) for n, f in nodal.items())
    np.testing.assert_allclose(actual_force, force, atol=1e-11)
    np.testing.assert_allclose(actual_moment, moment, atol=1e-11)


def test_bore_diameter_uses_the_cylindrical_skin_and_excludes_bulk_nodes():
    coordinates = np.array(
        [
            [x, 5 * np.cos(a), 5 * np.sin(a)]
            for x in (0, 10)
            for a in np.arange(4) * np.pi / 2
        ]
        + [[5, 4.5, 0], [5, 0, 0]]
    )
    triangles = []
    for j in range(4):
        k = (j + 1) % 4
        triangles.extend([[j, k, j + 4], [k, k + 4, j + 4]])
    triangles.append([0, 1, 2])  # Tapa, no pared cilíndrica.
    feature = {
        "origen_eje_mm": [0, 0, 0],
        "direccion_eje": [1, 0, 0],
        "radio_mm": 5,
        "intervalo_axial_mm": [0, 10],
    }
    displacement = np.zeros_like(coordinates)
    displacement[:8, 1:] = coordinates[:8, 1:] * 0.002 / 5
    displacement[8:] = 1  # No debe contaminar el diámetro.
    result = elasticity.bore_measure(
        coordinates, displacement, feature, np.array(triangles)
    )
    assert result["nodos"] == 8
    assert result["diametro_resuelto"]
    assert result["delta_diametro_max_mm"] == pytest.approx(0.004)


def test_scaled_direct_solver_against_an_independent_dense_solution():
    if (
        not os.environ.get("AWP_ROOT261")
        or importlib.util.find_spec("pypardiso") is None
    ):
        pytest.skip("Requiere MKL de ANSYS y pypardiso")
    from scipy.sparse import csr_matrix

    elasticity.configure_direct_solver({"solver": {"metodo": "pardiso"}})
    matrix = np.array([[2e6, -1e3], [-1e3, 2.0]])
    load = np.array([10.0, 3.0])
    result, report = elasticity.solve_pardiso(csr_matrix(matrix), load)
    np.testing.assert_allclose(result, np.linalg.solve(matrix, load), rtol=1e-12)
    assert report["residuo_relativo"] < 1e-10
