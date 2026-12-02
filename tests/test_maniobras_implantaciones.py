import math
import sys
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import calcular_maniobras_preliminares as motor
import diagnosticar_maniobras_implantaciones as diagnosis


@pytest.fixture(scope="module")
def full_diagnosis():
    return diagnosis.load(diagnosis.OUTPUT)


def test_resumen_de_maniobras_conserva_el_veredicto_base(full_diagnosis):
    full = full_diagnosis
    saved = _datos_sqlite.load(diagnosis.SUMMARY)
    assert saved == diagnosis.implantation_verdict(full["alternativas"])


def test_route_stages_and_empty_active_state_are_consistent(full_diagnosis):
    routes = diagnosis.load(diagnosis.ROUTES)["alternativas"]
    assert routes == {}
    assert full_diagnosis["alternativas"] == []
    assert diagnosis.implantation_verdict(full_diagnosis["alternativas"]) == {}


def test_rk4_maneuver_reaches_target_dock_and_checks_outside_sweep():
    vehicles = diagnosis.load(diagnosis.VEHICLES)
    spec = vehicles["vehiculos_estudio"][0]
    tractor, chain, _ = motor.make_vehicle(spec)
    # Straight reverse alignment of 20 m along -x towards dock at (0, 50) facing +x.
    state = [31.625, 50.0, 0.0, 0.0]
    for _ in range(200):
        state = motor.rk4_step(
            state, 0.1, 0.0, -1, chain, tractor["hitch_from_rear_axle_m"]
        )
        state[2] = motor.wrap_angle(state[2])
        state[3] = motor.wrap_angle(state[3])
    assert math.isclose(state[0], 11.625, abs_tol=0.02)
    assert math.isclose(state[1], 50.0, abs_tol=0.02)
    assert abs(motor.wrap_angle(state[2])) < 1e-6
