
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
    if not _datos_sqlite.is_file(diagnosis.OUTPUT):
        pytest.skip(
            "Falta en SQLite el registro regenerable del diagnóstico completo de maniobras"
        )
    return diagnosis.load(diagnosis.OUTPUT)


def test_resumen_de_maniobras_conserva_el_veredicto_base(full_diagnosis):
    full = full_diagnosis
    saved = _datos_sqlite.load(diagnosis.SUMMARY)
    assert saved == diagnosis.implantation_verdict(full["alternativas"])


def test_route_stages_are_continuous_and_final_semi_tail_targets_dock():
    vehicles = diagnosis.load(diagnosis.VEHICLES)
    routes = diagnosis.load(diagnosis.ROUTES)["alternativas"]
    spec = vehicles["vehiculos_estudio"][0]
    assert set(routes) == {
        "M2-08-12",
        "M2-09-12",
        "ESP-ARA-01",
        "ESP-ARA-03",
        "ESP-CYL-04",
    }
    for case_id, route in routes.items():
        assert {dock["id"] for dock in route["muelles"]} == {"entrada", "salida"}
        for dock in route["muelles"]:
            assert dock["segments"][-1][0] == "retroceso_muelle"
            heading = dock["rumbo_atraque_rad"]
            ux, uy = math.cos(heading), math.sin(heading)
            target_x, target_y = dock["target_xy_m"]
            axle_x = target_x + 11.625 * ux
            axle_y = target_y + 11.625 * uy
            state = [*dock["start"][:2], dock["start"][2], dock["start"][2]]
            tractor, chain, _ = motor.make_vehicle(spec)
            for _name, length, curvature, direction in dock["segments"]:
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
                    state[2] = motor.wrap_angle(state[2])
                    state[3] = motor.wrap_angle(state[3])
            assert math.isclose(state[0], axle_x, abs_tol=0.02), (case_id, dock["id"])
            assert math.isclose(state[1], axle_y, abs_tol=0.02), (case_id, dock["id"])
            assert abs(motor.wrap_angle(state[2] - heading)) < 1e-6, (
                case_id,
                dock["id"],
            )


def test_diagnostic_never_claims_full_access_success_without_public_access_model(
    full_diagnosis,
):
    result = full_diagnosis
    assert len(result["alternativas"]) >= 4
    assert result["tolerancia_posicional_m"] == 0.1
    for case in result["alternativas"]:
        assert {dock["id"] for dock in case["muelles"]} == {"entrada", "salida"}
        operative = case["comprobaciones_operativas"]
        assert operative["espera"]["geometria_de_espera_guardada"] is False
        assert operative["desacople_coloca_la_cola"] is False
        assert operative["simultaneidad"]["operacion_simultanea_validada"] is False
        assert operative["emergencia"]["emergencia_autorizada"] is False
        assert case["barrido_articulado_certificado"] is False
        assert case["operacion_real_autorizada"] is False
        assert len(case["vehiculos"]) == 7
        assert len(case["muelle_salida"]["vehiculos"]) == 7
        for vehicle in case["vehiculos"]:
            checks = vehicle["barrido"]
            assert checks["entrada_publica_resuelta"] is False
            assert checks["exito_geometrico_completo"] is False
            assert checks["barrido_articulado_certificado"] is False
            assert checks["operacion_real_autorizada"] is False
            assert checks["area_fuera_parcela_exacta_m2"] >= 0
            assert (
                vehicle["entrada_marcha_atras"]["objetivo_en_perimetro_de_almacen"]
                is True
            )
            assert (
                checks["convergencia_malla_0_1_vs_0_05"][
                    "distancia_hausdorff_barridos_m"
                ]
                >= 0
            )
            assert vehicle["trayectoria"]["cola_semi_posterior_final_xy_m"]
            assert vehicle["barrido_completo_geojson"]["type"] in {
                "Polygon",
                "MultiPolygon",
            }


def test_ems_sensitivities_are_explicit_and_dock_pose_is_measured(full_diagnosis):
    result = full_diagnosis
    plaza = next(x for x in result["alternativas"] if x["espacio_id"] == "ESP-ARA-03")
    conventional = next(
        v for v in plaza["vehiculos"] if v["geometria"] == "convencional"
    )
    b_double = [v for v in plaza["vehiculos"] if v["geometria"] == "b_double"]
    duo = [v for v in plaza["vehiculos"] if v["geometria"] == "duo"]
    assert len(b_double) == len(duo) == 3
    assert conventional["barrido"]["area_fuera_parcela_exacta_m2"] > 0
    assert conventional["entrada_marcha_atras"]["resultado"] == "fallo"
    assert conventional["entrada_marcha_atras"]["radio_15_cabe_en_el_frente"] is False
    assert all(
        v["barrido"]["estabilidad_en_marcha_atras_validada"] is False for v in duo
    )
    assert all("reservar espacio" in v["pendiente_duo"] for v in duo)
    assert all(
        v["barrido"]["alerta_articulacion_mayor_90deg_sin_significado_normativo"]
        == any(item["maximo_absoluto_deg"] > 90 for item in v["articulaciones"])
        for v in duo
    )
