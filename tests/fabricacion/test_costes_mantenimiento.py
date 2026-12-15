import calcular_costes_mantenimiento as mantenimiento


def test_preventivo_completo_y_reposicion_del_parque_valorado():
    modelo = mantenimiento.calcular()
    assert sum(modelo["activos_plan_con_capex"].values()) == 104
    assert modelo["auxiliares_sin_horas_asignadas"] == {"iniciales": 4, "adicionales_sup03": 6}
    # La reserva no suma ciclos de uso aunque sí figure entre los activos mantenidos.
    t300 = modelo["t300_fuera_total"]
    assert t300["parque"]["fisicos"] == 7
    assert t300["escenarios"]["diario"]["ciclos_flota_ano"] == 1410
    for escenario in modelo["escenarios"].values():
        partidas = escenario["partidas"]
        horas = partidas["preventivo_externo"]["lineas"]
        assert sum(linea["cantidad_anual"] for linea in horas.values()) == 4844
        assert partidas["taladrina"]["lineas"]["taladrado_l"]["unidades"] == 3
        assert partidas["repuestos"]["lineas"]["aceite_hrt450_l"]["unidades"] == 37
        assert partidas["portaherramientas"]["lineas"]["bot"]["unidades"] == 3


def test_sensibilidades_separan_concentracion_y_renovacion():
    modelo = mantenimiento.calcular()
    sensibilidad = modelo["sensibilidades_independientes"]
    concentracion = sensibilidad["concentracion_taladrina_5_a_10_pct"]
    volumen = sensibilidad["volumenes_taladrina_2_a_3"]
    assert concentracion["base_eur_ano"] == volumen["base_eur_ano"]
    assert concentracion["delta_eur_ano"] > volumen["delta_eur_ano"] > 0
    assert sensibilidad["vida_filtro_5_a_3_anos"]["base_eur_ano"] < modelo["escenarios"]["min"]["partidas"]["repuestos"]["eur_ano"]


def test_membranas_segregadas_y_margen_para_blancos():
    modelo = mantenimiento.calcular()
    filtros = modelo["membranas_sup03"]
    assert filtros["filtros_sin_blancos"] == {"Al": 2027, "Fe": 2024}
    diario, turno = (filtros["escenarios"][k] for k in ("diario", "por_turno"))
    assert diario["blancos"] == {"Al": 235, "Fe": 470}
    for escenario in modelo["escenarios"].values():
        lineas = escenario["partidas"]["membranas_sup03"]["lineas"]
        assert {k: v["cantidad_anual"] for k, v in lineas.items()} == {
            "pet_47_5um_Al": 23, "pet_47_5um_Fe": 25}
        assert escenario["partidas"]["membranas_sup03"]["eur_ano"] == diario["eur_ano_pet"]
    reinicio = filtros["escenarios"]["rearranques_tarancon"]
    assert reinicio["paquetes_100"] == {"Al": 21, "Fe": 22}
    assert reinicio["delta_4_4_eur_ano"] < 0 == diario["delta_4_4_eur_ano"] < turno["delta_4_4_eur_ano"]
    assert diario["saldo_margen_eventos_h"] > 0 > turno["saldo_margen_eventos_h"]
