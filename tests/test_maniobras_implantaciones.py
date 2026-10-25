import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import calcular_maniobras_preliminares as motor
import diagnosticar_maniobras_implantaciones as diagnosis


def test_route_stages_are_continuous_and_final_semi_tail_targets_dock():
    vehicles = diagnosis.load(diagnosis.VEHICLES)
    routes = diagnosis.load(diagnosis.ROUTES)["alternativas"]
    spec = vehicles["vehiculos_estudio"][0]
    for case_id, route in routes.items():
        assert len(route["segments"]) >= 4
        assert route["segments"][-1][0] == "retroceso_muelle"
        axle_x = route["target_wall_x"] + 12.0 - 0.375
        heading = route["start"][2]
        state = [*route["start"][:2], heading, heading]
        tractor, chain, _ = motor.make_vehicle(spec)
        for _name, length, curvature, direction in route["segments"]:
            count = max(1, math.ceil(length / 0.1))
            step = length / count
            for _ in range(count):
                state = motor.rk4_step(
                    state,
                    step,
                    curvature,
                    direction,
                    chain,
                    tractor["hitch_from_rear_axle_m"],
                )
        assert math.isclose(state[0], axle_x, abs_tol=0.02), case_id
        assert math.isclose(state[1], route["target_y"], abs_tol=0.02), case_id
        assert abs(motor.wrap_angle(state[2])) < 1e-6


def test_diagnostic_never_claims_full_access_success_without_public_access_model():
    result = diagnosis.load(diagnosis.OUTPUT)
    assert len(result["alternativas"]) >= 4
    assert result["tolerancia_posicional_m"] == 0.1
    for case in result["alternativas"]:
        assert len(case["vehiculos"]) == 7
        for vehicle in case["vehiculos"]:
            checks = vehicle["barrido"]
            assert checks["entrada_publica_resuelta"] is False
            assert checks["exito_geometrico_completo"] is False
            assert checks["area_fuera_parcela_exacta_m2"] > 0
            assert checks["convergencia_malla_0_1_vs_0_05"]["distancia_hausdorff_barridos_m"] >= 0
            assert vehicle["trayectoria"]["cola_semi_posterior_final_xy_m"]
            assert vehicle["barrido_completo_geojson"]["type"] in {"Polygon", "MultiPolygon"}


def test_ems_sensitivities_are_explicit_and_dock_pose_is_measured():
    result = diagnosis.load(diagnosis.OUTPUT)
    plaza = next(x for x in result["alternativas"] if x["espacio_id"] == "ESP-ARA-03")
    conventional = next(v for v in plaza["vehiculos"] if v["geometria"] == "convencional")
    b_double = [v for v in plaza["vehiculos"] if v["geometria"] == "b_double"]
    duo = [v for v in plaza["vehiculos"] if v["geometria"] == "duo"]
    assert len(b_double) == len(duo) == 3
    assert conventional["trayectoria"]["error_cola_a_cara_muelle_m"] > 0.1
    assert any(v["barrido"]["alerta_articulacion_mayor_90deg_sin_significado_normativo"] for v in duo)
    assert all(v["barrido"]["estabilidad_en_marcha_atras_validada"] is False for v in duo)
    assert all("reservar espacio" in v["pendiente_duo"] for v in duo)
