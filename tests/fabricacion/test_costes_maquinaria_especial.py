import calcular_costes_maquinaria_especial as mod


def test_capex_maquinaria_especial_base():
    modelo = mod.calcular_modelo(mod.leer_entradas())
    lineas = modelo["base"]["lineas"]
    assert sum(p["unidades"] for p in lineas if p["familia"] != "planta") == 28
    assert sum(p["unidades"] for p in lineas if p["id"] == "OP-60/110") == 3
    assert all(p["id"] != "OP-95" for p in lineas)
    assert modelo["base"]["familias"]["planta"]["capex_eur"] == 22104
