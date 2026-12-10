"""Identidades aritméticas, superficies y reproducibilidad del sub-bloque 4.1."""

import pytest

import almacen_datos as datos
import calcular_costes_emplazamiento_nave as mod


def test_identidades_superficies_amortizacion_y_reproducibilidad():
    calculado = mod.calcular_modelo(mod._leer_entradas())
    publicado = datos.load(mod.DESTINO)
    assert {k: v for k, v in calculado.items() if k != "fuentes_internas_sha256"} == {
        k: v for k, v in publicado.items() if k != "fuentes_internas_sha256"
    }

    p = calculado["parametros_internos_nivel_1"]
    assert p["nave_pb_m2"] + p["sup08_pb_m2"] == pytest.approx(p["huella_pb_m2"])
    assert p["nave_pb_m2"] + p["sup08_m2"] == pytest.approx(p["construida_m2"])
    assert p["urb_base_m2"] + p["huella_pb_m2"] == pytest.approx(p["caja_base_m2"])
    assert p["urb_sens_m2"] + p["huella_pb_m2"] == pytest.approx(p["caja_sens_m2"])
    assert p["parcela_m2"] - p["caja_base_m2"] == pytest.approx(p["no_urbanizado_base_m2"])
    assert p["reserva_m2"] < p["no_urbanizado_base_m2"]
    assert p["suelo_eur"] == pytest.approx(4520000.0)
    assert p["muelles_base_ud"] == 4
    assert p["muelles_base_desglose"] == {"IN": 2, "OUT": 2}
    assert calculado["totales_planta_base"]["central"]["capex_eur"]["muelles_carga"] == pytest.approx(90000.0)

    # COACM 2026 (ap. 2 y 7) e ICIO estrictamente sobre PEM
    nave_c = calculado["edificacion_coacm_2026"]["nave_industrial"]["central"]
    sup_c = calculado["edificacion_coacm_2026"]["bloque_social_sup08"]["central"]
    assert nave_c["Ch"] == 1.0 and nave_c["C_gp"] == 0.90 and nave_c["Cc"] == 1.0
    assert nave_c["pem_eur_m2"] == pytest.approx(480.0 * 1.00 * 0.95 * 1.00 * 0.90, abs=0.01)
    assert sup_c["pem_eur_m2"] == pytest.approx(480.0 * 1.60 * 0.95 * 1.00 * 0.90, abs=0.01)
    assert nave_c["icio_eur"] == pytest.approx(nave_c["pem_eur"] * 0.03, abs=0.01)
    assert sup_c["icio_eur"] == pytest.approx(sup_c["pem_eur"] * 0.03, abs=0.01)

    for esc in mod.ESCENARIOS:
        b = calculado["totales_planta_base"][esc]
        c, a = b["capex_eur"], b["amortizacion_anual_eur"]
        assert c["urbanizacion_interior"] == pytest.approx(c["urbanizacion_pem"] * 1.19, abs=0.01)
        assert c["icio_urbanizacion"] == pytest.approx(c["urbanizacion_pem"] * 0.03, abs=0.01)
        assert c["inversion_amortizable"] == pytest.approx(
            c["nave_industrial"] + c["bloque_social_sup08"] + c["urbanizacion_interior"] + c["muelles_carga"] + c["icio_total"],
            abs=0.01,
        )
        assert c["total_planta"] == pytest.approx(c["suelo"] + c["inversion_amortizable"], abs=0.01)
        assert a["suelo"] == 0.0
        assert a["total_planta"] == pytest.approx(
            a["nave_industrial_con_icio"] + a["bloque_social_sup08_con_icio"] + a["urbanizacion_interior_con_icio"] + a["muelles_carga"],
            abs=0.01,
        )

    bc = calculado["totales_planta_base"]["central"]
    for sens in calculado["sensibilidades"].values():
        sc = sens["resultados"]["central"]
        assert sens["delta_central_capex_eur"] == pytest.approx(
            sc["capex_eur"]["total_planta"] - bc["capex_eur"]["total_planta"], abs=0.01
        )
        assert sens["delta_central_amort_eur_ano"] == pytest.approx(
            sc["amortizacion_anual_eur"]["total_planta"] - bc["amortizacion_anual_eur"]["total_planta"], abs=0.01
        )
