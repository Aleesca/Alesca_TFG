import math
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import calcular_maniobras_preliminares as motor
import diagnosticar_maniobras_implantaciones as diagnosis


@pytest.fixture(scope="module")
def full_diagnosis():
    return diagnosis.load(diagnosis.OUTPUT)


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


def test_split_route_preserves_all_articulations():
    spec = {"geometria": "b_double"}
    kwargs = {"link_axle_m": 7.5}
    first = ("giro", 15 * math.pi / 2, 1 / 15, 1)
    second = ("recta", 12, 0, 1)
    start = [0, 0, 0]
    _, _, _, _, _, _, _, rows, *_ = diagnosis.simulate_route(
        spec, {"start": start, "segments": [first]}, **kwargs
    )
    state = [*rows[0]["center"], *(row["heading_rad"] for row in rows)]
    assert abs(state[2] - state[3]) > 0.1
    _, _, _, _, _, _, _, resumed, *_ = diagnosis.simulate_route(
        spec, {"segments": [second]}, initial_state=state, **kwargs
    )
    _, _, _, _, _, _, _, uninterrupted, *_ = diagnosis.simulate_route(
        spec, {"start": start, "segments": [first, second]}, **kwargs
    )
    for a, b in zip(resumed, uninterrupted, strict=True):
        assert a["center"] == pytest.approx(b["center"], abs=1e-8)
        assert a["heading_rad"] == pytest.approx(b["heading_rad"], abs=1e-8)
    with pytest.raises(ValueError):
        diagnosis.simulate_route(spec, {"segments": []}, initial_state=[0, 0, 0], **kwargs)
