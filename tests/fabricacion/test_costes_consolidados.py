import copy

import pytest

import calcular_costes_consolidados as mod


@pytest.fixture(scope="module")
def entradas():
    return mod.leer_entradas()


@pytest.fixture(scope="module")
def modelo(entradas):
    return mod.calcular_modelo(entradas)


def test_relevo_se_cubre_con_horas_contratadas_fuera_de_la_brecha(modelo):
    laboral = modelo["subactividad"]["laboral_directo"]
    relevo = laboral["relevo_fuera_de_puesto_abierto"]
    assert relevo["horas_directas"] == 352.5
    assert relevo["margen_contratado_restante_h"] > 0
    brecha = laboral["valoracion_brecha_laboral_directa"]
    assert brecha["brecha_total_eur_ano"] == pytest.approx(
        brecha["pausas_reglamentarias_eur_ano"]
        + brecha["espera_sincronizacion_y_desplazamientos_eur_ano"]
    )


def test_reparto_uso_rec_al_invariante_al_centimo(entradas, modelo):
    lab_orig = entradas["costes"]["laboral"]["totales_base_a0"]["central"]
    b2 = next(
        b for b in modelo["consolidacion"]["base_valorada"]["capa_2_transformacion_bloques"]
        if b["id"] == "bloque_2_laboral"
    )
    directo_consolidado = round(sum(b2["eur_ano"][f] for f in mod.FAMILIAS), 2)
    assert directo_consolidado == pytest.approx(lab_orig["subtotal_directo_planta"]["coste_anual_eur"], abs=0.0)
    assert b2["eur_ano"]["culata"] > lab_orig["directo_por_familia"]["culata"]["coste_anual_eur"]
    assert b2["eur_ano"]["tapa"] < lab_orig["directo_por_familia"]["tapa"]["coste_anual_eur"]
    assert b2["eur_ano"]["ciguenal"] == lab_orig["directo_por_familia"]["ciguenal"]["coste_anual_eur"]
    assert b2["eur_ano"]["comun_planta"] == lab_orig["indirecto_bolsa_planta"]["subtotal_indirecto_planta"]["coste_anual_eur"]


def test_cuadre_exacto_bloques_y_totales_consolidados(entradas, modelo):
    cons = modelo["consolidacion"]
    escenarios = [
        ("base_valorada", cons["base_valorada"]),
        ("base_estricto_equipos", cons["base_estricto_equipos"]),
        ("min", cons["intervalo_min_max"]["min"]),
        ("max", cons["intervalo_min_max"]["max"]),
    ]
    for nombre, esc in escenarios:
        pre = esc["capa_1_preformas"]
        tra_bloques = esc["capa_2_transformacion_bloques"]
        tra_tot = esc["capa_2_transformacion_total"]
        fab_tot = esc["fabricacion_en_planta_total"]

        for fila in (pre, *tra_bloques, tra_tot, fab_tot):
            suma_h = round(sum(fila["eur_ano"][c] for c in (*mod.FAMILIAS, "comun_planta")), 2)
            assert suma_h == fila["eur_ano"]["total_planta"], f"Invarianza horizontal rota en {nombre}/{fila['id']}"

        for col in mod.COLUMNAS:
            assert round(sum(b["eur_ano"][col] for b in tra_bloques), 2) == tra_tot["eur_ano"][col]
            assert round(pre["eur_ano"][col] + tra_tot["eur_ano"][col], 2) == fab_tot["eur_ano"][col]

    # Verifica coincidencia exacta con los bloques origen en base_valorada.
    bv_bloques = {b["id"]: b["eur_ano"]["total_planta"] for b in cons["base_valorada"]["capa_2_transformacion_bloques"]}
    c = entradas["costes"]
    assert bv_bloques["bloque_2_laboral"] == c["laboral"]["totales_base_a0"]["central"]["total_planta"]["coste_anual_eur"]
    assert bv_bloques["bloque_3_energia"] == round(c["energia"]["total_alcance_cuantificado"]["coste_eur_ano"], 2)
    assert bv_bloques["bloque_4_1_nave"] == c["emplazamiento"]["totales_planta_base"]["central"]["amortizacion_anual_eur"]["total_planta"]
    assert bv_bloques["bloque_4_2a_cnc"] == c["cnc"]["complementos_4_2a"]["total_conciliado_amortizacion_anual_eur"]["min"]
    assert bv_bloques["bloque_4_2b_especial"] == c["especial"]["con_integracion"]["min"]["amortizacion_anual_eur"]
    assert bv_bloques["bloque_4_3_manutencion"] == round(
        c["manutencion"]["amortizacion_eur_ano"]["total"] + c["manutencion"]["licencia_eur_ano"], 2
    )
    assert bv_bloques["bloque_4_4_mantenimiento"] == c["mantenimiento"]["escenarios"]["min"]["eur_ano"]

    # Orden coherente entre estricto, base valorada e intervalo [min, max].
    delta_comp = round(
        cons["base_valorada"]["fabricacion_en_planta_total"]["eur_ano"]["total_planta"]
        - cons["base_estricto_equipos"]["fabricacion_en_planta_total"]["eur_ano"]["total_planta"],
        2,
    )
    delta_esperado = round(
        c["cnc"]["complementos_4_2a"]["complementos_amortizacion_anual_eur"]["min"]
        + (c["especial"]["con_integracion"]["min"]["amortizacion_anual_eur"] - c["especial"]["base"]["total"]["amortizacion_anual_eur"]),
        2,
    )
    assert delta_comp == delta_esperado
    for col in mod.COLUMNAS:
        assert (
            cons["intervalo_min_max"]["min"]["fabricacion_en_planta_total"]["eur_ano"][col]
            <= cons["base_valorada"]["fabricacion_en_planta_total"]["eur_ano"][col]
            <= cons["intervalo_min_max"]["max"]["fabricacion_en_planta_total"]["eur_ano"][col]
        )


def test_comun_planta_no_se_prorratea_en_unitarios(modelo):
    cons = modelo["consolidacion"]
    for esc in (cons["base_valorada"], cons["base_estricto_equipos"],
                cons["intervalo_min_max"]["min"], cons["intervalo_min_max"]["max"]):
        for fila in (esc["capa_1_preformas"], *esc["capa_2_transformacion_bloques"],
                     esc["capa_2_transformacion_total"], esc["fabricacion_en_planta_total"]):
            assert fila["eur_pieza_buena"]["comun_planta"] is None
            assert fila["eur_pieza_buena"]["total_planta"] is None
            for fam in mod.FAMILIAS:
                assert fila["eur_pieza_buena"][fam] == round(fila["eur_ano"][fam] / 300000, 2)


def test_subactividad_maquinaria_aditiva_sin_solapes(modelo):
    maq = modelo["subactividad"]["maquinaria_productiva"]
    for capa in ("base_estricto", "con_complementos_integracion_min", "con_complementos_integracion_max"):
        vdi = maq[capa]["vdi_3423_a996"]
        zf = maq[capa]["sensibilidad_zf_a980"]
        assert vdi["total_planta"]["unidades_activas"] == 79
        assert vdi["total_planta"]["unidades_vdi"] == 73
        assert vdi["total_planta"]["unidades_reserva_n_menos_1"] == 6

        for escenario in (vdi, zf):
            for p in escenario["por_puesto"]:
                suma_p = round(
                    p["util_piezas_buenas_eur_ano"]
                    + p["c1_rechazos_y_destructivas_eur_ano"]
                    + p["c2_averias_tecnicas_eur_ano"]
                    + p["c3_reserva_fisica_n_menos_1_eur_ano"]
                    + p["c4_holgura_ciclo_y_redondeo_eur_ano"],
                    2,
                )
                assert suma_p == p["amortizacion_total_eur_ano"]
            tot = escenario["total_planta"]
            causas = round(
                tot["c1_rechazos_y_destructivas_eur_ano"]
                + tot["c2_averias_tecnicas_eur_ano"]
                + tot["c3_reserva_fisica_n_menos_1_eur_ano"]
                + tot["c4_holgura_ciclo_y_redondeo_eur_ano"],
                2,
            )
            assert causas == tot["subactividad_total_eur_ano"]
            assert round(tot["util_piezas_buenas_eur_ano"] + causas, 2) == tot["amortizacion_total_eur_ano"]

        # El cambio de disponibilidad VDI -> ZF desplaza coste entre C2 y C4 sin alterar Útil, C1 ni C3.
        assert zf["total_planta"]["util_piezas_buenas_eur_ano"] == vdi["total_planta"]["util_piezas_buenas_eur_ano"]
        assert zf["total_planta"]["c1_rechazos_y_destructivas_eur_ano"] == vdi["total_planta"]["c1_rechazos_y_destructivas_eur_ano"]
        assert zf["total_planta"]["c3_reserva_fisica_n_menos_1_eur_ano"] == vdi["total_planta"]["c3_reserva_fisica_n_menos_1_eur_ano"]
        delta_c2 = round(zf["total_planta"]["c2_averias_tecnicas_eur_ano"] - vdi["total_planta"]["c2_averias_tecnicas_eur_ano"], 2)
        delta_c4 = round(zf["total_planta"]["c4_holgura_ciclo_y_redondeo_eur_ano"] - vdi["total_planta"]["c4_holgura_ciclo_y_redondeo_eur_ano"], 2)
        assert round(delta_c2 + delta_c4, 2) == 0.0


def test_incertidumbres_y_subactividad_laboral_coherentes(entradas, modelo):
    lab_sub = modelo["subactividad"]["laboral_directo"]
    # Regresión: preparaciones manuales excluyen la fracción automática de máquina.
    mh_reg = entradas["op"]["metodo_sup03"]["reglajes_familias"]["resumen_por_familia"]
    ent = int(entradas["op"]["dimensionado"]["programa"]["entradas_por_familia"])
    prep_total_h = sum(mh_reg[k]["amortizado_total_s_pieza"] for k in ("CUL", "TAP", "CIG")) * ent / 3600.0
    assert lab_sub["horas_anuales"]["preparaciones_humanas_anuales"] < prep_total_h
    assert lab_sub["valoracion_brecha_laboral_directa"]["brecha_total_eur_ano"] > 0.0

    # Regresión: +307 preformas mantiene fijos los certificados por lote (menor que escalar el coste medio completo).
    h1 = modelo["incertidumbres_criticas"]["solapamientos_preformas_y_hito_1"]["efecto_cierre_capacidad_hito_1_307_preformas"]
    cig_base = entradas["costes"]["preformas"]["familias"]["ciguenal"]["preforma_conformada"]["base"]["eur_ano"]
    escala_ingenua = round(cig_base / ent * h1["base"]["delta_preformas"], 2)
    assert h1["base"]["delta_eur_ano"] < escala_ingenua

    # OP-80 no debe figurar como potencia excluida al estar incluida en el Bloque 3.
    inv_excl = modelo["incertidumbres_criticas"]["cobertura_electrica_bloque_3"]["inventario_potencia_excluida"]
    assert "op80_calefaccion_instalada" not in inv_excl["maquinaria_especial_censada_kw"]

    sup03 = modelo["consolidacion"]["sensibilidad_parametrica_sup03_horas_lab"]
    assert round(sum(sup03["reparto_sup03_eur_ano"].values()), 2) == sup03["sup03_amortizacion_eur_ano"]
    rugo = sup03["auxiliares_iniciales_orientativos_eur_ano"]["rugosimetro_por_horas"]
    assert rugo["tapa"] == 0.0


def test_certificados_lote_y_muestras_destructivas_desacoplados(entradas, modelo):
    base_inc = modelo["incertidumbres_criticas"]["solapamientos_preformas_y_hito_1"]
    base_cert = base_inc["ciguenal"]["certificado_3_1_eur_ano"]
    base_h1 = base_inc["efecto_cierre_capacidad_hito_1_307_preformas"]["base"]

    # 1. Variar lotes de suministro de cigüeñal altera certificados pero no el coste de muestras destructivas (H1).
    e_lotes = copy.deepcopy(entradas)
    e_lotes["costes"]["preformas"]["familias"]["ciguenal"]["preforma_conformada"][
        "servicios_origen_frecuencias"
    ]["lotes_anuales_referencia"] = 608
    m_lotes = mod.calcular_modelo(e_lotes)
    inc_lotes = m_lotes["incertidumbres_criticas"]["solapamientos_preformas_y_hito_1"]
    assert inc_lotes["ciguenal"]["certificado_3_1_eur_ano"] == pytest.approx(base_cert * 2, abs=0.05)
    assert inc_lotes["efecto_cierre_capacidad_hito_1_307_preformas"]["base"]["lotes_certificado"] == 608
    assert inc_lotes["efecto_cierre_capacidad_hito_1_307_preformas"]["base"]["delta_eur_ano"] == pytest.approx(
        base_h1["delta_eur_ano"], abs=0.05
    )

    # 2. Variar frecuencia de muestras destructivas (y entradas H1) no altera los certificados de lote.
    e_muestras = copy.deepcopy(entradas)
    cig_cap = e_muestras["op"]["cierre_capacidad"]["balance_anual"]["por_familia"]["CIG"]
    cig_cap["muestras_destructivas"] = 608
    cig_cap["requerido"]["p_U"]["muestras_destructivas"] = 608
    cig_cap["requerido"]["p_U"]["entradas"] += 304
    m_muestras = mod.calcular_modelo(e_muestras)
    inc_muestras = m_muestras["incertidumbres_criticas"]["solapamientos_preformas_y_hito_1"]
    assert inc_muestras["ciguenal"]["certificado_3_1_eur_ano"] == base_cert
    assert inc_muestras["efecto_cierre_capacidad_hito_1_307_preformas"]["base"]["lotes_certificado"] == base_h1["lotes_certificado"]
    assert inc_muestras["efecto_cierre_capacidad_hito_1_307_preformas"]["base"]["delta_eur_ano"] > base_h1["delta_eur_ano"]
