import calcular_costes_mantenimiento as mantenimiento


def test_preventivo_completo_y_reposicion_del_parque_valorado():
    modelo = mantenimiento.calcular()
    assert sum(modelo["activos_plan_con_capex"].values()) == 104
    for escenario in modelo["escenarios"].values():
        partidas = escenario["partidas"]
        horas = partidas["preventivo_externo"]["lineas"]
        assert sum(linea["cantidad_anual"] for linea in horas.values()) == 4844
        assert partidas["taladrina"]["lineas"]["taladrado_l"]["unidades"] == 3
        assert partidas["repuestos"]["lineas"]["aceite_hrt450_l"]["unidades"] == 37
        assert partidas["portaherramientas"]["lineas"]["bot"]["unidades"] == 3
