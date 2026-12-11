import calcular_costes_maquinaria_especial as mod


def test_capex_maquinaria_especial_base():
    modelo = mod.calcular_modelo(mod.leer_entradas())
    assert modelo["base"]["total"]["capex_eur"] == 232094
