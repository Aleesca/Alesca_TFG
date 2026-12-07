"""Identidades aritméticas, sensibilidad normativa, censo eléctrico y reproducibilidad del Bloque 4.2a."""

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
    assert fams["culata"]["capex_eur"] == pytest.approx(7295942.0)
    assert fams["culata"]["amortizacion_anual_eur"] == pytest.approx(875513.04)
    assert fams["culata"]["coste_eur_pieza_buena"] == pytest.approx(2.92)

    cul_desglose = {d["nombre"]: d for d in fams["culata"]["desglose"]}
    assert cul_desglose["CUL-01-BRUTO"]["unitario_eur"] == pytest.approx(159237.0)
    assert cul_desglose["CUL-01-BRUTO"]["capex_eur"] == pytest.approx(1273896.0)
    assert cul_desglose["CUL-01-A"]["unitario_eur"] == pytest.approx(162758.0)
    assert cul_desglose["CUL-01-A"]["capex_eur"] == pytest.approx(3092402.0)
    assert cul_desglose["CUL-01-CIERRES"]["unitario_eur"] == pytest.approx(162758.0)
    assert cul_desglose["CUL-01-CIERRES"]["capex_eur"] == pytest.approx(2929644.0)

    assert fams["tapa"]["unidades_activas"] == 5
    assert fams["tapa"]["capex_eur"] == pytest.approx(772145.0)
    assert fams["tapa"]["amortizacion_anual_eur"] == pytest.approx(92657.40)
    assert fams["tapa"]["coste_eur_pieza_buena"] == pytest.approx(0.31)
    tap_linea = fams["tapa"]["desglose"][0]
    assert tap_linea["unitario_eur"] == pytest.approx(154429.0)
    assert tap_linea["rfq_obligatoria"] is not None
    assert "R245-160Q40-12H" in tap_linea["rfq_obligatoria"]
    assert "RA200-114R38-13M" in tap_linea["rfq_obligatoria"]

    assert fams["ciguenal"]["unidades_activas"] == 1
    assert fams["ciguenal"]["alcance_parcial"] is True
    assert fams["ciguenal"]["capex_eur"] == pytest.approx(104995.0)
    assert fams["ciguenal"]["amortizacion_anual_eur"] == pytest.approx(12599.40)
    assert fams["ciguenal"]["coste_eur_pieza_buena"] == pytest.approx(0.04)

    assert tot["unidades_activas"] == 51
    assert tot["capex_eur"] == pytest.approx(8173082.0)
    assert tot["amortizacion_anual_eur"] == pytest.approx(980769.84)
    assert "coste_eur_pieza_buena" not in tot

    assert "hipótesis de trabajo" in calc["alcance"]
    assert "confirmado sin IVA" not in calc["alcance"]

    fuentes_ids = {f["id"]: f for f in calc["fuentes"]}
    assert "LAGUN-EXPORT-2024" in fuentes_ids
    assert "LAGUN-L2000-FICHA" in fuentes_ids
    assert "CORMAK-MILL1470-NL" in fuentes_ids
    assert "only for model L1600" in fuentes_ids["LAGUN-EXPORT-2024"]["valor"]
    assert "400 V 3F 50 Hz" not in fuentes_ids["LAGUN-L1600-FICHA"]["valor"]
    assert "Z=640/825" not in fuentes_ids["LAGUN-L1600-FICHA"]["valor"]

    wips = next(x for x in calc["partidas_rfq_y_frontera"]["excluidas_de_base_4_2a"] if "WIPS" in x["partida"])
    assert wips["motivo"] == "Opcional no de serie indivisible."

    assert calc["configuracion_flota_base"]["descuento_por_flota"]["estado"] == "no_evaluada_sin_evidencia_publica"
    usd = calc["contraste_usd_haas_st30l_no_adoptado"]
    assert usd["eur_a_tipo_bce_2026_12_07"] == pytest.approx(110441.79)
    assert usd["eur_a_tipo_bce_2026_12_04"] == pytest.approx(111096.19)


def test_sensibilidades_bloque_4_2a():
    calc = datos.load(mod.DESTINO)
    sens = calc["sensibilidades"]
    assert len(sens) == 7

    s1 = sens["1_periodo_maximo_lis_18_anos"]
    assert s1["coeficiente_exacto"] == "1/18"
    assert s1["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(454060.11)
    assert s1["delta_amort_eur_ano"] == pytest.approx(-526709.73)

    s2 = sens["2_multiturno_rd_634_2015_art_4_2"]
    assert s2["coeficiente_exacto"] == "56/225"
    assert s2["resultados"]["coeficiente_amortizacion"] == pytest.approx(56.0 / 225.0, abs=1e-6)
    assert s2["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(2034189.30)
    assert s2["delta_amort_eur_ano"] == pytest.approx(1053419.46)
    assert "forma continuada" in s2["condicion_literal_boe"]
    assert "LIS art. 11.3" in s2["descripcion"]

    s3 = sens["3_activacion_op20_res"]
    assert s3["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(8278077.0)
    assert s3["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(993369.24)
    assert s3["resultados"]["familias"]["ciguenal"]["coste_eur_pieza_buena"] == pytest.approx(0.08)
    assert s3["resultados"]["familias"]["ciguenal"]["nota_alcance"] == (
        "Alcance parcial en cigüeñal (solo OP-20-1 + OP-20-RES; resto del parque de cigüeñal en Bloque 4.2b)."
    )

    s4 = sens["4_dos_tallas_tap01_cormak_mill1470"]
    assert s4["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(7774687.0)
    assert s4["delta_capex_eur"] == pytest.approx(-398395.0)
    assert s4["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(932962.44)
    assert s4["delta_amort_eur_ano"] == pytest.approx(-47807.40)
    assert s4["resultados"]["familias"]["tapa"]["coste_eur_pieza_buena"] == pytest.approx(0.15)
    assert s4["referencia_contextual_cormak_nl_eur_ud"] == pytest.approx(71192.56)
    assert s4["delta_cormak_nl_vs_de_eur_ud"] == pytest.approx(-3557.44)

    s5 = sens["5_cuarto_eje_cul_bruto"]
    assert s5["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(8201250.0)
    assert s5["delta_capex_eur"] == pytest.approx(28168.0)
    assert s5["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(984150.00)
    assert s5["delta_amort_eur_ano"] == pytest.approx(3380.16)

    s6a = sens["6a_tsc_20bar_cul_cierres"]
    assert s6a["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(8298074.0)
    assert s6a["delta_capex_eur"] == pytest.approx(124992.0)
    assert s6a["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(995768.88)
    assert s6a["delta_amort_eur_ano"] == pytest.approx(14999.04)

    s6b = sens["6b_tsc_40bar_cul_cierres"]
    assert s6b["resultados"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(8413526.0)
    assert s6b["delta_capex_eur"] == pytest.approx(240444.0)
    assert s6b["resultados"]["total_bloque_4_2a"]["amortizacion_anual_eur"] == pytest.approx(1009623.12)
    assert s6b["delta_amort_eur_ano"] == pytest.approx(28853.28)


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
    assert resumen["suma_potencia_husillo_s1_vmc_kw"] == pytest.approx(750.0)
    assert resumen["suma_potencia_husillo_s6_vmc_kw"] == pytest.approx(1100.0)
    assert resumen["suma_potencia_husillo_max_torno_kw"] == pytest.approx(22.4)
    assert resumen["suma_potencia_acometida_base_sin_opciones_kw"] == pytest.approx(1400.0)
    assert resumen["maquinas_acometida_kw_pendiente"] == 1
    assert resumen["perifericos_y_acometidas_pendientes"]["tornos_op20_1_sin_fla_400v_kva"] == 1
    assert resumen["perifericos_y_acometidas_pendientes"]["transportadores_viruta_vmc_sin_kw_oem"] == 50
    assert resumen["perifericos_y_acometidas_pendientes"]["opciones_husillo_12000_rpm_sin_kw_oem"] == 50
    assert resumen["perifericos_y_acometidas_pendientes"]["accionamientos_4_eje_sin_kw_oem"] == 37
    assert resumen["aire_comprimido_conocido_l_min"] == pytest.approx(113.0)
    assert resumen["maquinas_aire_comprimido_pendiente"] == 50
