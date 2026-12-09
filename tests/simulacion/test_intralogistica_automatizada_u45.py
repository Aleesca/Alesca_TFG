"""Verifica el dimensionado de intralogística automatizada AGV/AMR en U-45-COM."""

import pytest

import almacen_datos as datos
import dimensionar_intralogistica_u45 as mod


@pytest.fixture(scope="module")
def res_calculada() -> dict:
    """Ejecuta calcular() y contrasta su reproducibilidad frente a SQLite."""
    return mod.calcular()


def test_intralogistica_5_subflotas_formula_base_y_proteccion_espacial(res_calculada):
    res = res_calculada
    assert datos.load(mod.DESTINO) == res
    p = res["parametros_base"]
    assert p["factor_capacidad_base_sin_apilar"] == pytest.approx(0.833, abs=1e-4)
    assert p["factor_capacidad_sensibilidad_apilado"] == pytest.approx(0.7497, abs=1e-4)

    r = res["resumen_parque_unico_3_turnos"]
    assert r["subflotas_automatizadas"] == 5
    assert r["agv_amr_activos_base"] == 18
    assert r["agv_amr_standby_fisico"] == 5
    assert r["agv_amr_parque_fisico_total"] == 23
    assert r["medios_fisicos_totales_mantenimiento_preventivo"] == 25
    assert r["conductores_tripulados_residuales_por_turno"] == 2
    assert r["antecedente_conductores_turno_tripulado"] == 16
    assert r["reduccion_conductores_turno"] == 14

    subflotas = {s["id"]: s for s in res["subflotas_agv_amr"]}
    assert set(subflotas) == {
        "ALM_5N_RETRACTIL",
        "TALLER_AL_HORIZ",
        "TALLER_FE_HORIZ",
        "TERMICO_OP80",
        "CUL01_CELDA",
    }
    assert subflotas["ALM_5N_RETRACTIL"]["activos_base"] == 4
    assert subflotas["TALLER_AL_HORIZ"]["activos_base"] == 3
    assert subflotas["TALLER_FE_HORIZ"]["activos_base"] == 4
    assert subflotas["TERMICO_OP80"]["activos_base"] == 1
    assert subflotas["CUL01_CELDA"]["activos_base"] == 6
    for s in subflotas.values():
        assert s["standby_fisico_n_mas_1"] == 1
        assert s["parque_fisico_total"] == s["activos_base"] + 1
        assert s["utilizacion_sobre_disponibilidad_pct"] < 85.0


def test_corredores_comunes_5n_termico_y_cul01_limites(res_calculada):
    desglose = res_calculada["desglose_cargas_y_flujos_u45"]
    corr = desglose["analisis_corredores_y_opcion_op_in"]
    assert corr["segregacion_por_y_valida"] is False
    assert set(corr["evidencia_no_segregacion"]["corredores_comunes_al_fe"]) == {
        "TRUNK-DIV-W",
        "TRUNK-MID1",
        "TRUNK-MID2",
        "TRUNK-SEP-FE",
    }
    op_in_e = corr["opcion_punto_transferencia_op_in_cabecera_este"]
    assert op_in_e["validado_en_grafo"] is True
    assert op_in_e["nodos_hoja_br_en_grafo"] == []
    assert op_in_e["distancia_l01_cabecera_este_m"] < 5.0
    assert op_in_e["distancia_l03a_cabecera_este_m"] < 30.0

    alm = desglose["almacenes_5n"]
    assert alm["alm_ent"]["distancia_media_este_taller_m"] > alm["alm_ent"]["distancia_media_muelle_m"]
    assert alm["alm_pt"]["distancia_media_este_taller_m"] > alm["alm_pt"]["distancia_media_muelle_m"]
    assert alm["alm_ent"]["conserva_minimo_tras_pd"] is True
    assert alm["alm_pt"]["conserva_minimo_tras_pd"] is True
    assert alm["calibracion_vacios_s02_75000_vs_75867"]["diferencia_bastidores_ano"] == 867

    ter = res_calculada["detalle_termico_op80"]
    assert ter["masa_neta_cesta_kg"] == pytest.approx(1094.87, abs=0.01)
    assert ter["masa_neta_cesta_kg"] + ter["tara_maxima_cesta_kg"] == pytest.approx(1500.0, abs=0.01)
    assert len(res_calculada["verificacion_pendiente_cul01"]) >= 3


def test_des_solo_reduccion_cola_buffers_no_validados_y_nucleo(res_calculada):
    vdes = res_calculada["verificacion_des"]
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
        # Afirma exclusivamente reducción de cola/espera frente a la baja sin reserva
        assert con_st["backlog_max_misiones"] <= sin_st["backlog_max_misiones"], sub_id
        assert (
            con_st["ventana_baja_240_264h"]["backlog_max_misiones"]
            < sin_st["ventana_baja_240_264h"]["backlog_max_misiones"]
        ), sub_id
        assert (
            con_st["ventana_baja_240_264h"]["espera_max_s"]
            < sin_st["ventana_baja_240_264h"]["espera_max_s"]
        ), sub_id

    assert des_sub["ALM_5N_RETRACTIL"]["baja_24h_con_standby_n_mas_1"]["retardo_activacion_reserva_s"] == 120.0
    nominal_5n = des_sub["ALM_5N_RETRACTIL"]["nominal_con_carga_y_disponibilidad"]
    zonas_5n = nominal_5n["detalle_por_zona"]
    ent_5n, pt_5n = zonas_5n["ALM_5N_ENT"], zonas_5n["ALM_5N_PT"]
    assert nominal_5n["vehiculos_fisicos"] == 5
    assert ent_5n["vehiculos_fisicos"] + pt_5n["vehiculos_fisicos"] == 6
    assert nominal_5n["utilizacion_efectiva_parque_pct"] == pytest.approx(47.2)
    sin_reserva_5n = des_sub["ALM_5N_RETRACTIL"]["baja_24h_sin_standby"]
    assert sin_reserva_5n["vehiculos_fisicos"] == 4
    assert sin_reserva_5n["utilizacion_efectiva_parque_pct"] == pytest.approx(59.0)
    assert des_sub["TALLER_FE_HORIZ"]["nominal_con_carga_y_disponibilidad"]["backlog_max_misiones"] == 47
    assert des_sub["TALLER_FE_HORIZ"]["baja_24h_sin_standby"]["backlog_max_misiones"] == 243
    assert des_sub["TALLER_FE_HORIZ"]["baja_24h_con_standby_n_mas_1"]["backlog_max_misiones"] == 51
    assert des_sub["TERMICO_OP80"]["nominal_con_carga_y_disponibilidad"]["backlog_max_misiones"] == 8
    assert des_sub["TERMICO_OP80"]["baja_24h_sin_standby"]["backlog_max_misiones"] == 111
    assert des_sub["TERMICO_OP80"]["baja_24h_con_standby_n_mas_1"]["backlog_max_misiones"] == 5
    # Confirma detección explícita de buffers físicos no validados (WIP-CIG-2B = 3 cestas < 5/8)
    assert des_sub["TERMICO_OP80"]["nominal_con_carga_y_disponibilidad"]["backlog_max_misiones"] > 3

    nucleo = vdes["contraste_nucleo_motor_manutencion"]["casos"]
    assert nucleo["agv_base_nucleo_3_4_1"]["bloqueo_maquina_total_s"] == 0.0
    assert nucleo["agv_base_nucleo_3_4_1"]["terminadas"]["CUL"] == 3000
    assert nucleo["baja_1_al_sin_standby_2_4_1"]["utilizacion_pct"]["Al"] > 90.0
    assert nucleo["baja_1_fe_sin_standby_4_3_1"]["utilizacion_pct"]["Fe"] > 80.0


def test_sensibilidades_sin_suelos_ocultos_calidad_y_residual_compatible(res_calculada):
    res = res_calculada
    sens = res["sensibilidades"]
    assert sens["3a_margenes_separados_10pct_carga_fuera_ociosidad"]["delta_fisicos"] == 1
    assert sens["3b_estres_combinado_margenes_separados_15pct_y_95pct"]["delta_fisicos"] == 2
    pool_5n = sens["4_almacen_5n_pool_y_retardo_110m"]
    assert pool_5n["activos_pool_unificado_sin_particion"] == 3
    assert pool_5n["activos_doble_ciclo_30pct_formula"] == 2
    assert pool_5n["activos_sin_retornables_formula"] == 2
    assert pool_5n["doble_ciclo_30pct_eq"] == pytest.approx(1.4907)
    assert pool_5n["sin_retornables_en_altura_eq"] == pytest.approx(1.5287)
    assert pool_5n["margen_s02_75867_eq"] == pytest.approx(0.0069)
    calibracion_s02 = res["desglose_cargas_y_flujos_u45"]["almacenes_5n"][
        "calibracion_vacios_s02_75000_vs_75867"
    ]
    assert calibracion_s02["margen_eq_5n"] == pool_5n["margen_s02_75867_eq"]
    assert sens["6_cul01_pool_teorico_y_sensibilidad_2_4_piezas"]["activos_formula_pool_sin_suelo"] == 5
    assert (
        sens["6_cul01_pool_teorico_y_sensibilidad_2_4_piezas"]["sensibilidad_tiempos_2_vs_4"][
            "mas_30pct"
        ]["activos_por_formula_base"]
        == 7
    )
    assert sens["9_tripulado_residual_3_conductores"]["conductores_turno"] == 3

    residual = res["operacion_tripulada_residual"]
    assert residual["dotacion_residual_base_por_turno"] == 2
    assert residual["contraste_frente_a_escenario_tripulado_anterior"]["reduccion_puestos_turno"] == 14
    rec_q = residual["reconciliacion_calidad_sup03"]
    assert rec_q["horas_transporte_1_a_1_cota_superior"] > rec_q["holgura_tecnico_sup03_h_anuales"]

    # Compatibilidad aguas abajo con dimensionar_muelles_des_u45.py
    flujos = {f["id"]: f for f in res["desglose_cargas_y_flujos_u45"]["flujos_od_medidos"]}
    assert flujos["S-01"]["viajes_anuales"] == 75000
    assert flujos["S-02"]["viajes_anuales"] == 75000
    res_out = residual["desglose_puestos_base"]["conductor_muelle_out_residuos_consumibles_incidencias"]
    assert res_out["viajes_residuos_cuantificados"] == 2660
    assert res_out["horas_estimadas_w03b_consumibles_incidencias"] == 1500.0
    assert res_out["cota_base_medida_sin_doble_conteo_eq"] < res_out["cota_conservadora_total_eq"]

    mant = res["mantenimiento_manutencion"]
    assert mant["medios_totales"] == 25
    assert mant["horas_totales_anuales"] == 875.0

    marco = res["marco_preservado_bloque_4_3"]
    assert marco["activos_para_futuro_bloque_4_3"]["total_agv_amr_fisicos"] == 23
    assert marco["activos_para_futuro_bloque_4_3"]["equipos_tripulados_residuales_genericos"] == 2
    assert marco["activos_para_futuro_bloque_4_3"]["estanterias_5n_huecos"] == {
        "ALM-ENT": 1280,
        "ALM-PT": 4860,
    }
