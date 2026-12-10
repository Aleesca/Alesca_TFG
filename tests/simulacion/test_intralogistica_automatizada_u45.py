"""Verifica invariantes y reproducibilidad de la intralogística automatizada en U-45-COM."""

import math

import pytest

import almacen_datos as datos
import dimensionar_intralogistica_u45 as mod


@pytest.fixture(scope="module")
def res_publicada() -> dict:
    """Lee una vez el resultado publicado en SQLite para comprobar invariantes."""
    return datos.load(mod.DESTINO)


def test_intralogistica_5_subflotas_formula_base_y_proteccion_espacial(res_publicada):
    res = res_publicada

    p = res["parametros_base"]
    f_base = mod.DISPONIBILIDAD_TEC_BASE * min(
        mod.TOPE_OCUPACION_BASE, 1.0 - mod.OPORTUNIDAD_CARGA_BASE
    )
    f_apil = mod.DISPONIBILIDAD_TEC_BASE * mod.TOPE_OCUPACION_BASE * (1.0 - mod.OPORTUNIDAD_CARGA_BASE)
    assert p["factor_capacidad_base_sin_apilar"] == pytest.approx(f_base, abs=1e-4)
    assert p["factor_capacidad_sensibilidad_apilado"] == pytest.approx(f_apil, abs=1e-4)

    subflotas = {s["id"]: s for s in res["subflotas_agv_amr"]}
    assert set(subflotas) == {
        "ALM_5N_RETRACTIL",
        "TALLER_AL_HORIZ",
        "TALLER_FE_HORIZ",
        "TERMICO_OP80",
        "CUL01_CELDA",
    }
    alm_5n = res["desglose_cargas_y_flujos_u45"]["almacenes_5n"]
    assert subflotas["ALM_5N_RETRACTIL"]["activos_base"] == (
        math.ceil(alm_5n["alm_ent"]["carga_equivalente_pares"] / f_base)
        + math.ceil(alm_5n["alm_pt"]["carga_equivalente_pares"] / f_base)
    )
    for sid in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ", "TERMICO_OP80"):
        assert subflotas[sid]["activos_base"] == math.ceil(subflotas[sid]["carga_ciclos_rjeb_eq"] / f_base)
    assert subflotas["CUL01_CELDA"]["activos_base"] == 6

    for s in subflotas.values():
        assert s["standby_fisico_n_mas_1"] == 1
        assert s["parque_fisico_total"] == s["activos_base"] + s["standby_fisico_n_mas_1"]
        assert s["utilizacion_sobre_disponibilidad_pct"] < 85.0

    r = res["resumen_parque_unico_3_turnos"]
    assert r["subflotas_automatizadas"] == len(subflotas) == 5
    assert r["agv_amr_activos_base"] == sum(s["activos_base"] for s in subflotas.values()) == 18
    assert r["agv_amr_standby_fisico"] == sum(s["standby_fisico_n_mas_1"] for s in subflotas.values()) == 5
    assert r["agv_amr_parque_fisico_total"] == r["agv_amr_activos_base"] + r["agv_amr_standby_fisico"] == 23
    assert r["conductores_tripulados_residuales_por_turno"] == 2
    assert r["medios_fisicos_totales_mantenimiento_preventivo"] == r["agv_amr_parque_fisico_total"] + 2 == 25
    assert r["reduccion_conductores_turno"] == (
        r["antecedente_conductores_turno_tripulado"] - r["conductores_tripulados_residuales_por_turno"]
    )


def test_corredores_comunes_5n_y_termico(res_publicada):
    desglose = res_publicada["desglose_cargas_y_flujos_u45"]
    corr = desglose["analisis_corredores_y_opcion_op_in"]
    assert corr["segregacion_por_y_valida"] is False
    ev = corr["evidencia_no_segregacion"]
    assert ev["y_max_flujos_al_m"] >= ev["y_min_flujos_fe_m"]
    assert len(ev["corredores_comunes_al_fe"]) >= 1

    op_in_e = corr["opcion_punto_transferencia_op_in_cabecera_este"]
    assert op_in_e["validado_en_grafo"] is True
    assert op_in_e["nodos_hoja_br_en_grafo"] == []
    assert op_in_e["distancia_l01_cabecera_este_m"] < op_in_e["distancia_l01_base_m"]
    assert op_in_e["distancia_l03a_cabecera_este_m"] < op_in_e["distancia_l03a_base_m"]
    assert op_in_e["ahorro_al_eq"] > 0.0 and op_in_e["ahorro_fe_eq"] > 0.0

    alm = desglose["almacenes_5n"]
    for zona in ("alm_ent", "alm_pt"):
        assert alm[zona]["distancia_media_este_taller_m"] > alm[zona]["distancia_media_muelle_m"]
        assert alm[zona]["conserva_minimo_tras_pd"] is True
    cal = alm["calibracion_vacios_s02_75000_vs_75867"]
    assert cal["diferencia_bastidores_ano"] == cal["in_preformas_anual"] - cal["s02_matriz_anual"] > 0

    ter = res_publicada["detalle_termico_op80"]
    assert ter["masa_neta_cesta_kg"] + ter["tara_maxima_cesta_kg"] == pytest.approx(
        ter["limite_bruto_horno_kg"], abs=0.01
    )


def test_des_solo_reduccion_cola_buffers_no_validados_y_nucleo(res_publicada):
    vdes = res_publicada["verificacion_des"]
    alc = vdes["alcance_y_aproximaciones"]
    assert alc["promesa_continuidad_retirada"] is True
    assert alc["buffers_fisicos_validados"] is False

    des_sub = vdes["subflotas_3_turnos_720h"]
    for sub_id, casos in des_sub.items():
        nom = casos["nominal_con_carga_y_disponibilidad"]
        sin_st = casos["baja_24h_sin_standby"]
        con_st = casos["baja_24h_con_standby_n_mas_1"]
        assert nom["reserva_excluida_en_operacion_normal"] is True
        assert nom["misiones_reserva_media"] == 0.0
        assert sin_st["misiones_reserva_media"] == 0.0
        assert con_st["misiones_reserva_media"] > 0.0
        assert con_st["vehiculos_fisicos"] == sin_st["vehiculos_fisicos"] + 1
        assert nom["misiones_medias_720h"] == con_st["misiones_medias_720h"]
        assert con_st["backlog_max_misiones"] <= sin_st["backlog_max_misiones"], sub_id
        assert (
            con_st["ventana_baja_240_264h"]["backlog_max_misiones"]
            < sin_st["ventana_baja_240_264h"]["backlog_max_misiones"]
        ), sub_id
        assert (
            con_st["ventana_baja_240_264h"]["espera_max_s"]
            < sin_st["ventana_baja_240_264h"]["espera_max_s"]
        ), sub_id

    con_st_5n = des_sub["ALM_5N_RETRACTIL"]["baja_24h_con_standby_n_mas_1"]
    assert con_st_5n["retardo_activacion_reserva_s"] == mod.RETARDO_ACTIVACION_5N_110M_S
    assert con_st_5n["vehiculos_fisicos"] == 5

    plazas_wip_2b = datos.load(mod.ENCAJE_COMERCIAL)["programa_comercial"]["wip_cig_2b_plazas_cesta"]
    assert des_sub["TERMICO_OP80"]["nominal_con_carga_y_disponibilidad"]["backlog_max_misiones"] > plazas_wip_2b

    nucleo = vdes["contraste_nucleo_motor_manutencion"]["casos"]
    assert nucleo["agv_base_nucleo_3_4_1"]["bloqueo_maquina_total_s"] == 0.0
    assert nucleo["agv_base_nucleo_3_4_1"]["terminadas"]["CUL"] == 3000
    assert nucleo["baja_1_al_sin_standby_2_4_1"]["utilizacion_pct"]["Al"] > 90.0
    assert nucleo["baja_1_fe_sin_standby_4_3_1"]["utilizacion_pct"]["Fe"] > 80.0


def test_sensibilidades_sin_suelos_ocultos_calidad_y_residual_compatible(res_publicada):
    res = res_publicada
    sens = res["sensibilidades"]
    assert sens["3a_margenes_separados_10pct_carga_fuera_ociosidad"]["delta_fisicos"] > 0
    assert (
        sens["3b_estres_combinado_margenes_separados_15pct_y_95pct"]["delta_fisicos"]
        >= sens["3a_margenes_separados_10pct_carga_fuera_ociosidad"]["delta_fisicos"]
    )
    pool_5n = sens["4_almacen_5n_pool_y_retardo_110m"]
    assert pool_5n["activos_pool_unificado_sin_particion"] < 4
    assert pool_5n["activos_doble_ciclo_30pct_formula"] <= pool_5n["activos_pool_unificado_sin_particion"]
    assert pool_5n["activos_sin_retornables_formula"] <= pool_5n["activos_pool_unificado_sin_particion"]
    assert (
        res["desglose_cargas_y_flujos_u45"]["almacenes_5n"]["calibracion_vacios_s02_75000_vs_75867"][
            "margen_eq_5n"
        ]
        == pool_5n["margen_s02_75867_eq"]
        > 0.0
    )
    cul_s = sens["6_cul01_pool_teorico_y_sensibilidad_2_4_piezas"]
    assert cul_s["activos_formula_pool_sin_suelo"] < 6
    assert cul_s["sensibilidad_tiempos_2_vs_4"]["mas_30pct"]["activos_por_formula_base"] > 6
    assert sens["9_tripulado_residual_3_conductores"]["conductores_turno"] == 3

    residual = res["operacion_tripulada_residual"]
    assert residual["dotacion_residual_base_por_turno"] == 2
    rec_q = residual["reconciliacion_calidad_sup03"]
    assert rec_q["horas_transporte_1_a_1_cota_superior"] > rec_q["holgura_tecnico_sup03_h_anuales"]

    flujos = {f["id"]: f for f in res["desglose_cargas_y_flujos_u45"]["flujos_od_medidos"]}
    assert flujos["S-01"]["viajes_anuales"] == flujos["S-02"]["viajes_anuales"] > 0
    res_out = residual["desglose_puestos_base"]["conductor_muelle_out_residuos_consumibles_incidencias"]
    assert res_out["viajes_residuos_cuantificados"] > 0
    assert res_out["horas_estimadas_w03b_consumibles_incidencias"] == mod.BOLSA_APOYO_SENS_H
    assert res_out["cota_base_medida_sin_doble_conteo_eq"] < res_out["cota_conservadora_total_eq"]

    mant = res["mantenimiento_manutencion"]
    assert mant["medios_totales"] == res["resumen_parque_unico_3_turnos"]["medios_fisicos_totales_mantenimiento_preventivo"]
    assert mant["horas_totales_anuales"] == pytest.approx(
        mant["medios_totales"] * (mod.PREVENTIVO_MANUT_LV_H_UD + mod.PREVENTIVO_MANUT_FUERA_H_UD)
    )


@pytest.mark.slow
def test_reproducibilidad_calcular_contra_sqlite(res_publicada):
    calculada = mod.calcular()
    assert {k: v for k, v in calculada.items() if k != "fuentes_sha256"} == {
        k: v for k, v in res_publicada.items() if k != "fuentes_sha256"
    }
