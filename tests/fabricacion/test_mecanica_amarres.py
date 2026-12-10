"""Independent mechanics checks; do not mirror fixture parameter values."""

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS / "fabricacion/amarres"))
spec = importlib.util.spec_from_file_location(
    "fixture_mechanics", SCRIPTS / "fabricacion/amarres/mecanica_secciones_amarres.py"
)
mechanics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mechanics)


def loop_circle(radius, center=(0, 0)):
    angles = np.linspace(0, 2 * math.pi, 721)
    return {
        "yz_mm": np.column_stack(
            (radius * np.cos(angles) + center[0], radius * np.sin(angles) + center[1])
        ).tolist()
    }


def test_torsion_circle_and_annulus():
    """Exact free-boundary solutions; an inner hole must not be grounded."""
    outer, inner = 10.0, 5.0
    solid = mechanics.torsion_section([loop_circle(outer)], 0.5)
    tube = mechanics.torsion_section([loop_circle(outer), loop_circle(inner)], 0.5)
    assert solid["J_mm4"] == pytest.approx(math.pi * outer**4 / 2, rel=0.02)
    assert tube["J_mm4"] == pytest.approx(
        math.pi * (outer**4 - inner**4) / 2, rel=0.025
    )
    assert tube["componentes_raster"] == 1


def test_square_convergence_and_translation():
    """Saint-Venant square J=0.140577 a^4, independent of section origin."""
    square = {"yz_mm": [[0, 0], [20, 0], [20, 20], [0, 20]]}
    coarse = mechanics.torsion_section([square], 2.0)
    fine = mechanics.torsion_section([square], 0.5)
    exact = 0.140577014955 * 20**4
    assert abs(fine["J_mm4"] - exact) < abs(coarse["J_mm4"] - exact)
    assert fine["J_mm4"] == pytest.approx(exact, rel=0.003)
    translated = {"yz_mm": (np.array(square["yz_mm"]) + [100, -70]).tolist()}
    moved = mechanics.torsion_section([translated], 0.5)
    assert moved["J_mm4"] == pytest.approx(fine["J_mm4"], rel=1e-8)


def test_disconnected_gauges_and_scaling():
    left = loop_circle(5, (-10, 0))
    right = loop_circle(5, (10, 0))
    separate = mechanics.torsion_section([left, right], 0.5)
    one = mechanics.torsion_section([left], 0.5)
    assert separate["componentes_raster"] == 2
    assert separate["J_mm4"] == pytest.approx(2 * one["J_mm4"], rel=1e-7)


def test_punch_compliance_series_and_dimensions():
    result = mechanics.flat_punch(1000, 5, 70000, 0.33, 210000, 0.3)
    part = (1 - 0.33**2) * 1000 / (2 * 5 * 70000)
    tool = (1 - 0.3**2) * 1000 / (2 * 5 * 210000)
    assert result["acercamiento_mm"] == pytest.approx(part + tool)
    doubled = mechanics.flat_punch(2000, 10, 70000, 0.33, 210000, 0.3)
    assert doubled["acercamiento_mm"] == pytest.approx(result["acercamiento_mm"])


def test_lame_thick_ring_and_unload():
    # Infinite body, plane stress: u(a)=p*a*(1+nu)/E.
    result = mechanics.thick_ring_pressure(5, 50000, 10, 70000, 0.3)
    assert result["cambio_diametro_mm"] == pytest.approx(
        2 * 10 * 5 * 1.3 / 70000, rel=1e-6
    )
    unloaded = mechanics.thick_ring_pressure(5, 15, 0, 70000, 0.3)
    assert unloaded["cambio_diametro_mm"] == 0


@pytest.mark.slow
def test_balanced_disk_has_no_center_reaction_and_refines():
    contacts = [
        (math.pi / 2, 100, 0.01),
        (-math.pi / 4, 100 / math.sqrt(2), 0.01),
        (-3 * math.pi / 4, 100 / math.sqrt(2), 0.01),
    ]
    coarse = mechanics.balanced_disk(32, 210000, 0.3, contacts, n_theta=96, n_radial=16)
    medium = mechanics.balanced_disk(
        32, 210000, 0.3, contacts, n_theta=192, n_radial=24
    )
    fine = mechanics.balanced_disk(32, 210000, 0.3, contacts, n_theta=256, n_radial=32)
    assert fine["reaccion_gauges_sobre_carga"] < 1e-6
    assert np.linalg.norm(fine["resultante_fuerza_N_mm"]) < 1e-6
    assert abs(fine["resultante_momento_N"]) < 1e-6
    assert abs(fine["redondez_pv_mm"] - medium["redondez_pv_mm"]) < abs(
        medium["redondez_pv_mm"] - coarse["redondez_pv_mm"]
    )
    assert abs(fine["redondez_pv_mm"] / medium["redondez_pv_mm"] - 1) < 0.05


def test_unbalanced_disk_is_rejected():
    with pytest.raises(ArithmeticError, match="Unbalanced"):
        mechanics.balanced_disk(
            30, 210000, 0.3, [(0, 100, 0.01)], n_theta=32, n_radial=4
        )
