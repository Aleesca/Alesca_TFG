"""Identidades aritméticas, sensibilidad normativa, censo eléctrico y reproducibilidad del Bloque 4.2a."""

from fractions import Fraction

import pytest

import almacen_datos as datos
import calcular_costes_maquinaria_cnc as mod


def _check_flota(res: dict, buenas: int) -> None:
    coef = Fraction(res["coeficiente_exacto"])
    fams = res["familias"]
    tot = res["total_bloque_4_2a"]

    for fam in fams.values():
        for linea in fam["desglose"]:
            assert linea["capex_eur"] == pytest.approx(linea["unidades"] * linea["unitario_eur"], abs=0.01)
            assert linea["amortizacion_anual_eur"] == pytest.approx(float(Fraction(str(linea["capex_eur"])) * coef), abs=0.01)
        assert fam["unidades_activas"] == sum(x["unidades"] for x in fam["desglose"])
        assert fam["capex_eur"] == pytest.approx(sum(x["capex_eur"] for x in fam["desglose"]), abs=0.01)
        assert fam["amortizacion_anual_eur"] == pytest.approx(float(Fraction(str(fam["capex_eur"])) * coef), abs=0.01)
        assert fam["coste_eur_pieza_buena"] == pytest.approx(fam["amortizacion_anual_eur"] / buenas, abs=0.01)

    assert fams["ciguenal"]["alcance_parcial"] is True
    assert tot["unidades_activas"] == sum(f["unidades_activas"] for f in fams.values())
    assert tot["capex_eur"] == pytest.approx(sum(f["capex_eur"] for f in fams.values()), abs=0.01)
    assert tot["amortizacion_anual_eur"] == pytest.approx(sum(f["amortizacion_anual_eur"] for f in fams.values()), abs=0.01)
    assert "coste_eur_pieza_buena" not in tot


def test_costes_maquinaria_cnc_y_sensibilidades():
    entradas = mod._leer_entradas()
    calc = mod.calcular_modelo(entradas)
    assert datos.mismo_resultado(datos.load(mod.DESTINO), calc)

    buenas = calc["parametros_internos_nivel_1"]["programa"]["buenas_por_familia"]
    base = calc["totales_base"]
    _check_flota(base, buenas)
    bt = base["total_bloque_4_2a"]
    assert bt["unidades_activas"] == 51
    assert bt["capex_eur"] == pytest.approx(7304745.0)
    assert bt["amortizacion_anual_eur"] == pytest.approx(876569.40)

    sens = calc["sensibilidades"]
    assert len(sens) == 5
    assert sens["1_periodo_maximo_lis_18_anos"]["resultados"]["coeficiente_exacto"] == "1/18"
    assert sens["2_multiturno_rd_634_2015_art_4_2"]["resultados"]["coeficiente_exacto"] == "56/225"
    assert sens["3_activacion_op20_res"]["resultados"]["total_bloque_4_2a"]["unidades_activas"] == 52
    for s in sens.values():
        _check_flota(s["resultados"], buenas)
        st = s["resultados"]["total_bloque_4_2a"]
        assert s["delta_capex_eur"] == pytest.approx(st["capex_eur"] - bt["capex_eur"], abs=0.01)
        assert s["delta_amort_eur_ano"] == pytest.approx(st["amortizacion_anual_eur"] - bt["amortizacion_anual_eur"], abs=0.01)

    usd = calc["contraste_usd_haas_st30l_no_adoptado"]
    assert usd["eur_a_tipo_bce_2026_12_07"] == pytest.approx(mod.PRECIO_HAAS_ST30L_USD_MTI / mod.BCE_EUR_USD["2026-12-07"], abs=0.01)
    assert usd["eur_a_tipo_bce_2026_12_04"] == pytest.approx(mod.PRECIO_HAAS_ST30L_USD_MTI / mod.BCE_EUR_USD["2026-12-04"], abs=0.01)


def test_censo_electrico_parcial_bloque_3():
    censo = mod.calcular_censo_electrico(mod._leer_entradas())
    assert censo == datos.load(mod.DESTINO_CENSO)

    equipos = {eq["id_puesto"]: eq for eq in censo["equipos"]}
    assert set(equipos) == {"CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "TAP-01", "OP-20-1", "OP-20-RES"}
    assert len({tuple(eq.keys()) for eq in censo["equipos"]}) == 1
    assert equipos["OP-20-RES"]["unidades_base"] == 0 and equipos["OP-20-RES"]["incluir_en_suma_base"] is False
    assert all(eq[k] is None for eq in equipos.values() for k in mod.CAMPOS_ENERGIA_PENDIENTES)

    res = censo["resumen_parcial_bloque_4_2a"]
    assert res["unidades_base"] == 51 and res["unidades_reserva_excluidas_de_suma"] == 1
    assert res["suma_potencia_husillo_s1_vmc_kw"] == pytest.approx(925.0)
    assert res["suma_potencia_husillo_s6_vmc_kw"] == pytest.approx(1300.0)
    assert res["suma_potencia_husillo_max_torno_kw"] == pytest.approx(22.4)
    assert res["suma_potencia_acometida_base_sin_opciones_kw"] == pytest.approx(1800.0)
    assert res["aire_comprimido_conocido_l_min"] == pytest.approx(113.0)
    assert res["maquinas_acometida_kw_pendiente"] == 1 and res["maquinas_aire_comprimido_pendiente"] == 50
