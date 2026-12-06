"""Identidades aritméticas, superficies y reproducibilidad del sub-bloque 4.1."""

import pytest

import almacen_datos as datos
import calcular_costes_emplazamiento_nave as mod


def test_identidades_superficies_amortizacion_y_reproducibilidad():
    entradas = mod._extraer_entradas()
    calculado = mod.calcular_modelo(entradas)
    guardado = datos.load(mod.DESTINO)

    assert calculado == guardado

    nave = calculado["parametros_internos_nivel_1"]["nave_u45"]
    assert nave["nave_industrial_pb_m2"] + nave["sup08_pb_m2"] == pytest.approx(nave["huella_pb_m2"])
    assert nave["huella_pb_m2"] + nave["sup08_p2_m2"] + nave["sup08_p3_m2"] == pytest.approx(
        nave["superficie_construida_total_m2"]
    )

    imp = calculado["parametros_internos_nivel_1"]["implantacion_tipo_a"]
    assert imp["base"]["exterior_urbanizado_m2"] + nave["huella_pb_m2"] == pytest.approx(
        imp["base"]["caja_m2"]
    )
    assert imp["sensibilidad"]["exterior_urbanizado_m2"] + nave["huella_pb_m2"] == pytest.approx(
        imp["sensibilidad"]["caja_m2"]
    )

    assert all(v == 0.0 for v in calculado["partidas"]["1_suelo"]["amortizacion_anual_eur"].values())
    assert calculado["partidas"]["1_suelo"]["nota_fiscal_separada"]["incluido_en_capex"] is False
    assert calculado["partidas"]["1_suelo"]["capex_eur"]["central"] == pytest.approx(4520000.0)
    assert imp["suelo_no_urbanizado_v300000_base_m2"] == pytest.approx(
        imp["reserva_ampliacion_m2"] + imp["remanente_adicional_fuera_reserva_base_m2"]
    )

    # Comprobación independiente de COACM 2026 (ap. 2 y 7) y base PEM del ICIO
    nave_c = calculado["partidas"]["2_nave_industrial"]["escenarios"]["central"]
    assert nave_c["Ch_obra_nueva"] == 1.0
    assert nave_c["C_gp_gran_promocion"] == 0.90
    assert nave_c["Cc"] == 1.0
    assert nave_c["pem_eur_m2"] == pytest.approx(480.0 * 1.00 * 0.95 * 1.00 * 1.00 * 0.90, abs=0.01)
    assert nave_c["icio_eur"] == pytest.approx(nave_c["pem_eur"] * 0.03, abs=0.01)

    sup_c = calculado["partidas"]["3_bloque_social_sup08"]["escenarios"]["central"]
    assert sup_c["C_gp_gran_promocion"] == 0.90
    assert sup_c["pem_eur_m2"] == pytest.approx(480.0 * 1.60 * 0.95 * 1.00 * 1.00 * 0.90, abs=0.01)
    assert sup_c["icio_eur"] == pytest.approx(sup_c["pem_eur"] * 0.03, abs=0.01)

    for esc in mod.ESCENARIOS:
        bloque = calculado["totales_planta_base"][esc]
        capex = bloque["capex_eur"]
        amort = bloque["amortizacion_anual_eur"]
        assert capex["urbanizacion_interior"] == pytest.approx(
            capex["urbanizacion_interior_pem"] * 1.19, abs=0.01
        )
        assert capex["icio_urbanizacion"] == pytest.approx(
            capex["urbanizacion_interior_pem"] * 0.03, abs=0.01
        )
        amortizable = (
            capex["nave_industrial"]
            + capex["bloque_social_sup08"]
            + capex["urbanizacion_interior"]
            + capex["muelles_carga"]
            + capex["icio_total"]
        )
        assert capex["inversion_amortizable_total"] == pytest.approx(amortizable, abs=0.01)
        assert capex["total_planta"] == pytest.approx(
            capex["suelo"] + capex["inversion_amortizable_total"], abs=0.01
        )
        assert amort["suelo"] == 0.0
        assert amort["total_planta"] == pytest.approx(
            amort["nave_industrial_con_icio"]
            + amort["bloque_social_sup08_con_icio"]
            + amort["urbanizacion_interior_con_icio"]
            + amort["muelles_carga"],
            abs=0.01,
        )

    # Consistencia de los deltas centrales de todas las sensibilidades cuantitativas
    base_c = calculado["totales_planta_base"]["central"]
    for sens in calculado["sensibilidades"].values():
        if "resultados" not in sens:
            continue
        sens_c = sens["resultados"]["central"]
        if "delta_vs_base_central_capex_eur" in sens:
            assert sens["delta_vs_base_central_capex_eur"] == pytest.approx(
                sens_c["capex_eur"]["total_planta"] - base_c["capex_eur"]["total_planta"],
                abs=0.01,
            )
        assert sens["delta_vs_base_central_amort_eur_ano"] == pytest.approx(
            sens_c["amortizacion_anual_eur"]["total_planta"]
            - base_c["amortizacion_anual_eur"]["total_planta"],
            abs=0.01,
        )
