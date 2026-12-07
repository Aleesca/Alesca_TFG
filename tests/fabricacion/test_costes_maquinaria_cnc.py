"""Identidades aritméticas, sensibilidad normativa, censo eléctrico y reproducibilidad del Bloque 4.2a."""

import urllib.parse

import pytest

import almacen_datos as datos
import calcular_costes_maquinaria_cnc as mod


def test_reproducibilidad_y_entradas_nivel_1():
    entradas = mod._leer_entradas()
    calc = mod.calcular_modelo(entradas)
    censo = mod.calcular_censo_electrico(entradas)

    assert calc == datos.load(mod.DESTINO)
    assert censo == datos.load(mod.DESTINO_CENSO)

    assert len(calc["fuentes_internas_sha256"]) == 4
    p = calc["parametros_internos_nivel_1"]
    r = p["recuento_u45"]
    assert r["cul_01_bruto"] == 8
    assert r["cul_01_a"] == 19
    assert r["cul_01_cierres"] == 18
    assert r["cul_01_total"] == 45
    assert r["tap_01"] == 5
    assert r["op_20_1_activa"] == 1
    assert r["op_20_res_reserva"] == 1
    assert r["total_maquinas_activas_4_2a"] == 51
    assert r["superficie_plaza_vmc_u45_m2"] == pytest.approx(64.0)
    assert p["programa"]["buenas_por_familia"] == 300000
    assert p["programa"]["apertura_h_anuales"] == pytest.approx(5640.0)
    assert p["cul01_5g_exige_tsc"] is False


def test_base_capex_amortizacion_y_frontera():
    calc = datos.load(mod.DESTINO)
    base = calc["totales_base"]
    fams = base["familias"]
    tot = base["total_bloque_4_2a"]

    assert base["coeficiente_amortizacion"] == pytest.approx(0.12)
    assert fams["culata"]["unidades_activas"] == 45
    assert fams["culata"]["capex_eur"] == pytest.approx(6479775.0)
    assert fams["culata"]["amortizacion_anual_eur"] == pytest.approx(777573.0)
    assert fams["culata"]["coste_eur_pieza_buena"] == pytest.approx(2.59)

    cul_desglose = {d["nombre"]: d for d in fams["culata"]["desglose"]}
    assert cul_desglose["CUL-01-BRUTO"]["unitario_eur"] == pytest.approx(143995.0)
    assert cul_desglose["CUL-01-BRUTO"]["capex_eur"] == pytest.approx(1151960.0)
    assert cul_desglose["CUL-01-A"]["unitario_eur"] == pytest.approx(143995.0)
    assert cul_desglose["CUL-01-A"]["capex_eur"] == pytest.approx(2735905.0)
    assert cul_desglose["CUL-01-CIERRES"]["unitario_eur"] == pytest.approx(143995.0)
    assert cul_desglose["CUL-01-CIERRES"]["capex_eur"] == pytest.approx(2591910.0)

    assert fams["tapa"]["unidades_activas"] == 5
    assert fams["tapa"]["capex_eur"] == pytest.approx(719975.0)
    assert fams["tapa"]["amortizacion_anual_eur"] == pytest.approx(86397.0)
    assert fams["tapa"]["coste_eur_pieza_buena"] == pytest.approx(0.29)
    tap_linea = fams["tapa"]["desglose"][0]
    assert tap_linea["unitario_eur"] == pytest.approx(143995.0)
    assert tap_linea["rfq_obligatoria"] is not None
    assert "R245-160Q40-12H" in tap_linea["rfq_obligatoria"]
    assert "RA200-114R38-13M" in tap_linea["rfq_obligatoria"]

    assert fams["ciguenal"]["unidades_activas"] == 1
    assert fams["ciguenal"]["alcance_parcial"] is True
    assert fams["ciguenal"]["capex_eur"] == pytest.approx(104995.0)
    assert fams["ciguenal"]["amortizacion_anual_eur"] == pytest.approx(12599.40)
    assert fams["ciguenal"]["coste_eur_pieza_buena"] == pytest.approx(0.04)

    assert tot["unidades_activas"] == 51
    assert tot["capex_eur"] == pytest.approx(7304745.0)
    assert tot["amortizacion_anual_eur"] == pytest.approx(876569.40)
    assert "coste_eur_pieza_buena" not in tot

    assert "hipótesis de trabajo" in calc["alcance"]
    assert "confirmado sin IVA" not in calc["alcance"]

    fuentes_ids = {f["id"]: f for f in calc["fuentes"]}
    assert {
        "LAGUN-L2000-FICHA",
        "LANDRE-HAAS-VF6-40",
        "HAAS-VF6-40-TECH",
        "HAAS-HRT310-TECH",
        "MACHINESEEKER-ROTARY",
        "CORMAK-MILL1470",
        "CORMAK-MILL1470-NL",
        "CORMAK-MILL1780",
    } <= set(fuentes_ids)
    dominios_vivos = {
        "www.lagunmachinery.com",
        "www.landre.nl",
        "www.haas.co.uk",
        "www.machineseeker.com",
        "cormak.de",
        "www.cormak.nl",
        "haascnc.com",
        "www.haascnc.com",
        "machinetoolindex.com",
        "www.ecb.europa.eu",
        "www.boe.es",
    }
    assert {urllib.parse.urlparse(f["url"]).netloc for f in calc["fuentes"]} <= dominios_vivos

    wips = next(x for x in calc["partidas_rfq_y_frontera"]["excluidas_de_base_4_2a"] if "WIPS" in x["partida"])
    assert "sin tarifa pública EUR viva" in wips["motivo"]

    assert calc["configuracion_flota_base"]["descuento_por_flota"]["estado"] == "no_evaluada_sin_evidencia_publica"
    usd = calc["contraste_usd_haas_st30l_no_adoptado"]
    assert usd["eur_a_tipo_bce_2026_12_07"] == pytest.approx(110441.79)
    assert usd["eur_a_tipo_bce_2026_12_04"] == pytest.approx(111096.19)


def test_sensibilidades_bloque_4_2a():
    calc = datos.load(mod.DESTINO)
    sens = calc["sensibilidades"]
    assert len(sens) == 5

    s1 = sens["1_periodo_maximo_lis_18_anos"]
    assert s1["coeficiente_exacto"] == "1/18"
    assert s1["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(405819.17)
    assert s1["delta_amort_eur_ano"] == pytest.approx(-470750.23)

    s2 = sens["2_multiturno_rd_634_2015_art_4_2"]
    assert s2["coeficiente_exacto"] == "56/225"
    assert s2["resultados"]["coeficiente_amortizacion"] == pytest.approx(56.0 / 225.0, abs=1e-6)
    assert s2["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(1818069.87)
    assert s2["delta_amort_eur_ano"] == pytest.approx(941500.47)
    assert "forma continuada" in s2["condicion_literal_boe"]
    assert "LIS art. 11.3" in s2["descripcion"]

    s3 = sens["3_activacion_op20_res"]
    assert s3["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(7409740.0)
    assert s3["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(889168.80)
    assert s3["resultados"]["familias"]["ciguenal"]["coste_eur_pieza_buena"] == pytest.approx(0.08)
    assert s3["resultados"]["familias"]["ciguenal"]["nota_alcance"] == (
        "Alcance parcial en cigüeñal (solo OP-20-1 + OP-20-RES; resto del parque de cigüeñal en Bloque 4.2b)."
    )

    s4a = sens["4a_dos_tallas_tap01_cormak_mill1470"]
    assert s4a["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(6940732.20)
    assert s4a["delta_capex_eur"] == pytest.approx(-364012.80)
    assert s4a["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(832887.86)
    assert s4a["delta_amort_eur_ano"] == pytest.approx(-43681.54)
    assert s4a["resultados"]["familias"]["tapa"]["coste_eur_pieza_buena"] == pytest.approx(0.14)
    assert s4a["referencia_contextual_cormak_nl_eur_ud"] == pytest.approx(71192.56)
    assert s4a["delta_cormak_nl_vs_de_eur_ud"] == pytest.approx(0.12)

    s4b = sens["4b_contraste_vmc_economico_cormak_mill1780"]
    assert s4b["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(4539617.0)
    assert s4b["delta_capex_eur"] == pytest.approx(-2765128.0)
    assert s4b["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(544754.04)
    assert s4b["delta_amort_eur_ano"] == pytest.approx(-331815.36)

    no_eval = calc["sensibilidades_no_evaluadas_sin_tarifa_publica_viva"]
    assert no_eval["tsc_refrigeracion_interna"]["estado"] == "no_evaluada_sin_tarifa_publica_viva"
    assert no_eval["cuarto_eje_cul_bruto"]["estado"] == "no_evaluada_sin_tarifa_publica_viva"
    assert no_eval["descuento_por_flota"]["estado"] == "no_evaluada_sin_evidencia_publica"
    assert no_eval["contexto_sobredimensionado_no_adoptado"]["modelo"] == "Haas VR-8"
    assert no_eval["contexto_sobredimensionado_no_adoptado"]["precio_desde_landre_nl_eur"] == pytest.approx(364995.0)


def test_censo_electrico_parcial_bloque_3():
    censo = datos.load(mod.DESTINO_CENSO)
    equipos = {eq["id_puesto"]: eq for eq in censo["equipos"]}
    assert set(equipos) == {"CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES", "TAP-01", "OP-20-1", "OP-20-RES"}
    assert len({tuple(eq.keys()) for eq in censo["equipos"]}) == 1

    res_op20 = equipos["OP-20-RES"]
    assert res_op20["unidades_base"] == 0
    assert res_op20["unidades_reserva"] == 1
    assert res_op20["incluir_en_suma_base"] is False

    campos_energia = ("factor_carga", "factor_simultaneidad", "cos_phi", "horas_activas_ano", "consumo_kwh_ano", "tarifa_eur_kwh")
    for eq in equipos.values():
        for campo in campos_energia:
            assert eq[campo] is None

    resumen = censo["resumen_parcial_bloque_4_2a"]
    assert "suma_potencia_husillo_s1_kw" not in resumen
    assert "suma_potencia_acometida_conocida_kw" not in resumen
    assert resumen["unidades_base"] == 51
    assert resumen["unidades_reserva_excluidas_de_suma"] == 1
    assert resumen["suma_potencia_husillo_s1_vmc_kw"] == pytest.approx(925.0)
    assert resumen["suma_potencia_husillo_s6_vmc_kw"] == pytest.approx(1300.0)
    assert resumen["suma_potencia_husillo_max_torno_kw"] == pytest.approx(22.4)
    assert resumen["suma_potencia_acometida_base_sin_opciones_kw"] == pytest.approx(1800.0)
    assert resumen["maquinas_acometida_kw_pendiente"] == 1
    assert resumen["perifericos_y_acometidas_pendientes"]["tornos_op20_1_sin_fla_400v_kva"] == 1
    assert resumen["perifericos_y_acometidas_pendientes"]["transportadores_viruta_vmc_sin_kw_oem"] == 50
    assert resumen["perifericos_y_acometidas_pendientes"]["opciones_husillo_12000_rpm_sin_kw_oem"] == 50
    assert resumen["perifericos_y_acometidas_pendientes"]["accionamientos_4_eje_sin_kw_oem"] == 37
    assert resumen["aire_comprimido_conocido_l_min"] == pytest.approx(113.0)
    assert resumen["maquinas_aire_comprimido_pendiente"] == 50

    assert {f["id"] for f in censo["fuentes"]} == {
        "LAGUN-L2000-FICHA",
        "HAAS-VF6-40-TECH",
        "HAAS-ST30L-TECH",
        "HAAS-ST30L-PREINSTALL",
    }
