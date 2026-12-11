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
    assert solid["J_mm4"] == pytest.approx(15707.9633, rel=0.02)
    assert tube["J_mm4"] == pytest.approx(
        14726.2156, rel=0.025
    )
    assert tube["componentes_raster"] == 1


def test_square_convergence_and_translation():
    """Saint-Venant square J=0.140577 a^4, independent of section origin."""
    square = {"yz_mm": [[0, 0], [20, 0], [20, 20], [0, 20]]}
    coarse = mechanics.torsion_section([square], 2.0)
    fine = mechanics.torsion_section([square], 0.5)
    exact = 22492.3224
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


def test_unbalanced_disk_is_rejected():
    with pytest.raises(ArithmeticError, match="Unbalanced"):
        mechanics.balanced_disk(
            30, 210000, 0.3, [(0, 100, 0.01)], n_theta=32, n_radial=4
        )
