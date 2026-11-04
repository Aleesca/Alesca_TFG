"""Balances físicos y límites del cálculo térmico de baño y horno."""

import copy
import importlib.util
import math
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/calcular_bano_horno.py"
SPEC = importlib.util.spec_from_file_location("bano_horno", SCRIPT)
thermal = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(thermal)


def test_dilution_reference_supports_capacity_and_rejects_invalid_conversion():
    bath = copy.deepcopy(thermal.leer(thermal.CONDICIONES)["bano"])
    ref = thermal.comprobar_referencia_fluido(bath)
    assert ref["rho_cp_inferior_referencia_J_m3K"] == pytest.approx(3960000)
    assert ref["factor_capacidad_referencia_sobre_diseno"] > 1.15
    bath["referencia_propiedades"]["cp_inferior_redondeado_J_kgK"] = 4200
    with pytest.raises(ValueError, match="redondeo"):
        thermal.comprobar_referencia_fluido(bath)
    bath["referencia_propiedades"]["cp_inferior_redondeado_J_kgK"] = 3000
    with pytest.raises(ValueError, match="capacidad"):
        thermal.comprobar_referencia_fluido(bath)


def test_tank_balance_matches_a_single_known_heat_pulse():
    rows = [{"zona": 1, "energia_diseno_J": 10000.0}]
    pulse = thermal.balance_tanque(rows, 2000, 30, 500, 0, 10, 5, pulso=True)
    uniform = thermal.balance_tanque(rows, 2000, 30, 500, 0, 10, 5)
    assert pulse["temperatura_max_tanque_C"] == pytest.approx(35)
    assert uniform["temperatura_max_tanque_C"] == pytest.approx(32.5)
    assert pulse["temperatura_final_C"] == pytest.approx(31.25)
    assert uniform["temperatura_final_C"] == pytest.approx(31.25)
    assert pulse["energia_extraida_J"] == pytest.approx(7500)
    assert abs(pulse["residuo_balance_J"]) < 1e-6


def test_warm_opening_fails_coupled_limits_and_start_interlock_preserves_them():
    conditions = copy.deepcopy(thermal.leer(thermal.CONDICIONES))
    result = thermal.calcular(zones(), 3.587, 13.102, condiciones=conditions)["bano"]
    dynamic = result["balance_dinamico_tanque"]
    boundary = dynamic["contraejemplo_apertura_a_35_C"]
    assert not boundary["cumple_limite_tanque"]
    assert not boundary["cumple_limite_retorno_medio"]
    accepted = dynamic["comprobacion_inicio_max_sin_enfriador"]
    assert accepted["temperatura_max_tanque_C"] <= 35
    assert all(
        row["temperatura_media_retorno_10s_C"] <= 40 for row in accepted["zonas"]
    )
    conditions["bano"]["temperatura_max_inicio_bloque_C"] = 35
    with pytest.raises(ValueError, match="inicio del bloque"):
        thermal.calcular(zones(), 3.587, 13.102, condiciones=conditions)


def test_tank_outage_matches_adiabatic_energy_and_bounds_the_cooled_cases():
    result = thermal.calcular(zones(), 3.587, 13.102)["bano"]
    uniform, pulse, outage = result["balance_dinamico_tanque"]["escenarios"]
    assert outage["temperatura_final_C"] == pytest.approx(
        30 + result["alza_tanque_sin_enfriador_por_pieza_K"]
    )
    assert uniform["temperatura_max_tanque_C"] <= pulse["temperatura_max_tanque_C"]
    assert pulse["temperatura_max_tanque_C"] < outage["temperatura_max_tanque_C"] < 35
    assert outage["energia_extraida_J"] == 0


def zones():
    return [
        {
            "familia": "apoyo" if index < 5 else "munequilla",
            "diametro_nominal_mm": 64 if index < 5 else 60,
            "diametro_pre_rectificado_mm": 64.6 if index < 5 else 60.6,
            "ancho_mm": 69 if index == 0 else 38,
        }
        for index in range(9)
    ]


def test_ramps_match_exact_newton_solution_and_reject_asymptote():
    capacity, conductance = 17000, 12
    for initial, final, ambient in ((20, 160, 174), (180, 50, 20)):
        expected = (
            capacity
            / conductance
            * abs(math.log((ambient - initial) / (ambient - final)))
        )
        actual = thermal.tiempo_rampa(
            initial,
            final,
            ambient,
            capacity,
            lambda _: conductance,
        )
        assert actual == pytest.approx(expected, rel=1e-12)
    with pytest.raises(ValueError, match="asíntota|ambiente"):
        thermal.tiempo_rampa(20, 174, 174, capacity, lambda _: conductance)


def test_bath_covers_peak_and_whole_piece_energy_without_cooler():
    result = thermal.calcular(zones(), 3.587, 13.102)["bano"]
    conditions = thermal.leer(thermal.CONDICIONES)["bano"]
    cvol = conditions["rho_min_diseno_kg_m3"] * conditions["cp_min_diseno_J_kgK"]
    available = result["volumen_util_diseno_L"] / 1000 * cvol * 5
    assert available >= result["energia_diseno_J"]
    delivered = result["caudal_termico_de_diseno_L_min"] / 60000 * 10 * cvol * 5
    assert delivered >= max(row["energia_diseno_J"] for row in result["zonas"])
    assert result["alza_media_retorno_en_10s_peor_zona_K"] <= 5
    assert result["enfriador_util_diseno_kW"] * 1000 * 180 >= result["energia_diseno_J"]


def test_furnace_includes_all_five_terms_and_has_physical_sensitivity():
    result = thermal.calcular(zones(), 3.587, 13.102)["horno"]
    segments = result["tramos_R_s"]
    assert len(segments) == 5 and all(value > 0 for value in segments.values())
    assert result["R_estudio_s"] == pytest.approx(sum(segments.values()))
    assert 160 < result["temperatura_fin_permanencia_aire_min_C"] < 174
    assert result["Biot_V_A_con_h_max_sin_reduccion"] < 0.1
    low_cp, slow_air, full_transfer = result["sensibilidad"]
    assert low_cp["calentamiento_s"] / segments["calentamiento_s"] == pytest.approx(
        460 / 600
    )
    assert slow_air["calentamiento_s"] > segments["calentamiento_s"]
    assert full_transfer["calentamiento_s"] < segments["calentamiento_s"]


def test_air_heat_transfer_increases_with_velocity_and_low_re_is_rejected():
    air = thermal.leer(thermal.CONDICIONES)["aire"]
    low = thermal.transferencia(100, 174, 0.22, 2, air)
    high = thermal.transferencia(100, 174, 0.22, 5, air)
    assert high["h_W_m2K"] > low["h_W_m2K"] > 0
    with pytest.raises(ValueError, match="Re Pr"):
        thermal.transferencia(100, 174, 0.22, 1e-8, air)


def test_cooling_station_speed_does_not_change_the_furnace_heating():
    conditions = copy.deepcopy(thermal.leer(thermal.CONDICIONES))
    base = thermal.calcular(zones(), 3.587, 13.102, condiciones=conditions)["horno"]
    conditions["horno"]["velocidad_aire_enfriamiento_m_s"] = 2.0
    slow = thermal.calcular(zones(), 3.587, 13.102, condiciones=conditions)["horno"]
    assert (
        slow["tramos_R_s"]["calentamiento_s"] == base["tramos_R_s"]["calentamiento_s"]
    )
    assert slow["tramos_R_s"]["enfriamiento_s"] > base["tramos_R_s"]["enfriamiento_s"]


def test_inverse_heating_margin_reaches_150_at_the_allocated_time():
    conditions = thermal.leer(thermal.CONDICIONES)
    oven, air = conditions["horno"], conditions["aire"]
    result = thermal.calcular(zones(), 3.587, 13.102, condiciones=conditions)
    h = result["horno"]
    critical = h["factor_conductancia_min_para_150_al_fin_calentamiento"]
    capacity = (h["masa_pieza_con_reserva_kg"] + 5) * oven["cp_diseno_J_kgK"]
    arrival = thermal.tiempo_rampa(
        20,
        150,
        174,
        capacity,
        lambda t: (
            thermal.transferencia(t, 174, h["diametro_reynolds_m"], 5, air)["h_W_m2K"]
            * h["area_exterior_con_reserva_m2"]
            * critical
        ),
    )
    assert 0 < critical < oven["factor_transferencia"]
    assert arrival == pytest.approx(h["tramos_R_s"]["calentamiento_s"], rel=1e-12)
    distribution = result["bano"]["distribucion"]
    assert (
        distribution["ejemplo_nominal_con_incertidumbre_5pct_L_min"] * 0.95
        >= distribution["caudal_peor_zona_min_L_min"]
    )
