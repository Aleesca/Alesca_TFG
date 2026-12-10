import math
import sys
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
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


def test_route_stages_are_continuous_and_final_semi_tail_targets_dock(full_diagnosis):
    vehicles = diagnosis.load(diagnosis.VEHICLES)
    encajes_cfg = diagnosis.load(diagnosis.CONFIG)
    spec = vehicles["vehiculos_estudio"][0]
    assert [case["espacio_id"] for case in encajes_cfg["casos"]] == [
        "ESP-AND-01",
        "ESP-CLM-01",
        "ESP-EXT-01",
        "ESP-CLM-02",
    ]
    assert [row["espacio_id"] for row in full_diagnosis["alternativas"]] == [
        "ESP-AND-01",
        "ESP-CLM-01",
        "ESP-EXT-01",
        "ESP-CLM-02",
    ]
    for case in encajes_cfg["casos"]:
        docks = diagnosis.docks_for(case, diagnosis.load(diagnosis.ROUTES))
        assert {dock["id"] for dock in docks} == {"entrada", "salida"}
        for dock in docks:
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
            assert math.isclose(state[0], axle_x, abs_tol=0.02), (
                case["espacio_id"],
                dock["id"],
            )
            assert math.isclose(state[1], axle_y, abs_tol=0.02), (
                case["espacio_id"],
                dock["id"],
            )
            assert abs(motor.wrap_angle(state[2] - heading)) < 1e-6, (
                case["espacio_id"],
                dock["id"],
            )


def test_diagnostic_covers_conv_ems_duo_and_never_claims_certification(
    full_diagnosis,
):
    result = full_diagnosis
    assert len(result["alternativas"]) == 4
    assert result["tolerancia_posicional_m"] == 0.1
    for case in result["alternativas"]:
        assert {dock["id"] for dock in case["muelles"]} == {"entrada", "salida"}
        operative = case["comprobaciones_operativas"]
        assert operative["espera"]["geometria_de_espera_guardada"] is True
        assert operative["espera"]["solape_silueta_reservada_con_barrido_m2"] == 0.0
        assert operative["desacople_coloca_la_cola"] is False
        assert operative["simultaneidad"]["operacion_simultanea_validada"] is False
        assert operative["simultaneidad"]["solape_huellas_atracadas_m2"] == 0.0
        assert operative["emergencia"]["emergencia_autorizada"] is False
        assert case["barrido_articulado_certificado"] is False
        assert case["operacion_real_autorizada"] is False
        assert len(case["vehiculos"]) == 7
        assert len(case["muelle_salida"]["vehiculos"]) == 7
        conv = next(v for v in case["vehiculos"] if v["geometria"] == "convencional")
        b_double = [v for v in case["vehiculos"] if v["geometria"] == "b_double"]
        duo = [v for v in case["vehiculos"] if v["geometria"] == "duo"]
        assert len(b_double) == len(duo) == 3
        assert conv["trayectoria"]["error_cola_a_cara_muelle_m"] == 0.0
        assert conv["barrido"]["area_fuera_parcela_exacta_m2"] == 0.0
        assert conv["entrada_marcha_atras"]["radio_15_cabe_en_el_frente"] is None
        assert (
            conv["entrada_marcha_atras"]["resultado"]
            == "retroceso_recto_contenido_alineacion_pendiente"
        )
        assert all(
            v["barrido"]["estabilidad_en_marcha_atras_validada"] is False for v in duo
        )
        assert all("reservar espacio" in v["pendiente_duo"] for v in duo)
        exits = {e["geometria"]: e for e in case["salidas_giro_r15_m"]}
        assert exits["convencional"]["cabe_en_fondo_patio"] is True
        es_i12 = case["espacio_id"] == "ESP-CLM-01"
        assert exits["b_double"]["cabe_en_fondo_patio"] is es_i12
        assert exits["duo"]["cabe_en_fondo_patio"] is es_i12
        if es_i12:
            assert exits["b_double"]["fondo_patio_m"] == 49.0
            assert exits["duo"]["fondo_patio_m"] == 49.0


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
