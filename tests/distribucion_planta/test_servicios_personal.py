"""Invariantes de los servicios de personal (comedor, duchas, taquillas, aparcamiento y servicios diurnos)."""

import dimensionar_servicios_personal as servicios


def test_comedor_linea_continua_y_tandas_no_superan_aforo():
    comedor = servicios._comedor()
    aforo = comedor["aforo_sentada"]
    for alt in servicios.ALT_LISTA:
        caso = comedor["alternativas"][alt]
        assert caso["margen_2_sentadas_arranque"] < 0
        assert caso["punta_pausa_taller_y_mandos"] < aforo
        assert caso["linea_continua_fifo"]["max_ocupacion_simultanea"] <= aforo
        assert caso["linea_continua_fifo"]["cabe"]
        tandas = caso["tandas_factibles_45min"]
        assert tandas["cabe_todo"]
        assert tandas["max_ocupacion_simultanea"] <= aforo
        assert tandas["personas_salientes_asignadas"] == caso["turno_manana"]
        for t in tandas["salientes_turno_manana"]:
            assert t["ocupacion_max"] <= aforo
            assert t["cabe"]
    assert comedor["alternativas"][servicios.ALT_REF]["margen_2_sentadas_operacion"] < 0


def test_reespaciado_elimina_solape_duchas_y_usa_envolvente_por_sexo():
    dt = servicios._duchas_y_taquillas()
    for alt in servicios.ALT_LISTA:
        esc = dt["alternativas"][alt]["escenarios_grupos"]
        assert esc["ocho_actual_paso10"]["deficit_duchas_unisex"] > 0
        assert esc["ocho_sin_solape_paso8"]["deficit_duchas_unisex"] == 0
        assert esc["ocho_sin_solape_paso8"]["espera_opt_16_duchas_min"] == 0
        assert esc["ocho_sin_solape_paso8"]["tornos_margen_entrada"] > 0
        assert esc["ocho_sin_solape_paso8"]["tornos_margen_salida_opt"] > 0
        for cfg in esc.values():
            env = cfg["vestuario_plazas_envolvente_sexos"]
            max_h = max(v["punta_vestuario_h"] for v in cfg["por_sexo_sobre_16_duchas"].values())
            max_m = max(v["punta_vestuario_m"] for v in cfg["por_sexo_sobre_16_duchas"].values())
            assert env["max_h"] == max_h
            assert env["max_m"] == max_m
            assert env["total"] == max_h + max_m
        for sexo in esc["diez_sin_espera_sexo"]["por_sexo_sobre_16_duchas"].values():
            assert sexo["espera_max_h_min"] == 0
            assert sexo["espera_max_m_min"] == 0

    asig = dt["asignacion_referencia_tripulado_8g"]
    assert sum(g["total_personas"] for g in asig["grupos_titulares"]) == asig["titulares_total"]
    assert sum(g["entrega_presencial"] for g in asig["grupos_titulares"]) == 7
    assert max(g["entrega_presencial"] for g in asig["grupos_titulares"]) == 1
    assert max(g["por_competencia"].get("mandos_p03", 0) for g in asig["grupos_titulares"]) <= 2


def test_auditoria_taquillas_concilia_nomina_y_cabe_en_230_m2():
    aud = servicios._duchas_y_taquillas()["taquillas_auditoria_rd486"]
    assert sum(aud["desglose_exacto_tripulado"].values()) == aud["demanda_tripulado"]
    dobles = aud["colectivos"]["obligatoria_doble_en_vestuario_taller"]
    simples = aud["colectivos"]["individual_obligatoria_posible_simple_si_sin_suciedad"]
    assert dobles["subtotal"] + simples["subtotal"] == aud["demanda_tripulado"]
    assert sum(v for k, v in dobles.items() if k != "subtotal") == dobles["subtotal"]
    assert aud["huella_mixta_dobles_y_simples_2_alturas_m2"] < aud["huella_todas_dobles_m2"]
    assert aud["cabe_mobiliario_en_230_m2_con_8g_sin_solape"]


def test_aparcamiento_dinamico_absorbe_retrasos_y_reporta_primer_deficit():
    ap = servicios._aparcamiento()
    assert ap["cola_duchas_incluida"]
    assert ap["regla_estatica_dos_turnos_completos"][servicios.ALT_REF]["margen_273_op_085"] < 0
    for cfg in ("ocho_actual_paso10", "ocho_sin_solape_paso8"):
        sens = ap["sensibilidad_retrasos_salida_14h_tripulado"][cfg]
        assert sens["0"]["demanda"]["0.85"]["margen_273_arr"] > 0
        assert sens["0"]["demanda"]["1.0"]["margen_273_arr"] > 0
        puntas = [sens[str(d)]["punta_recinto"] for d in servicios.RETRASOS_SALIDA_MIN]
        assert puntas == sorted(puntas)
        assert sens["45"]["demanda"]["0.85"]["margen_273_arr"] > 0
        assert ap["primer_retraso_deficit_273_arranque_min"][cfg]["1.0"]["retraso_min"] >= 1
        assert ap["sensibilidad_comida_post_turno_45min"][cfg]["1.0"]["margen_273_arr"] < 0
    assert (
        ap["primer_retraso_deficit_273_arranque_min"]["ocho_sin_solape_paso8"]["1.0"]["retraso_min"]
        == 1
    )


def test_servicios_diurnos_cubre_recepcion_dentro_de_jornada_y_anfitriones():
    sd = servicios._servicios_diurnos()
    rec = sd["recepcion_pb"]
    cuad = rec["cuadrante_nominal_sin_ausencia"]
    assert cuad["dias_descubiertos_sin_ausencia"] == 0
    assert cuad["horas_anuales_por_recepcionista"] <= rec["jornada_anual_max_h"]
    assert rec["margen_anual_h"] > 0
    assert cuad["pb_cubierto_por_r1"] + cuad["pb_cubierto_por_r2"] == sd["dias_abiertos"]
    anf = sd["anfitriones_4_grupos"]
    assert anf["pools"]["servicios_sin_rec_mas_ing_base"]["prob_4_presentes_dia_pct"] >= 99.99
    assert anf["aseos_p2_con_arranque_y_4_anfitriones_de_p3"]["cabe"]
