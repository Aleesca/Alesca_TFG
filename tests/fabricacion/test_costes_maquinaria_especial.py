import calcular_costes_maquinaria_especial as mod


def test_capex_maquinaria_especial_base():
    modelo = mod.calcular_modelo(mod.leer_entradas())
    lineas = modelo["base"]["lineas"]
    assert sum(p["unidades"] for p in lineas if p["familia"] != "planta") == 28
    assert sum(p["unidades"] for p in lineas if p["id"] == "OP-60/110") == 3
    assert all(p["id"] != "OP-95" for p in lineas)
    assert modelo["base"]["familias"]["planta"]["capex_eur"] == 22104
    for extremo, escenario in modelo["con_integracion"].items():
        puestos = escenario["puestos"]
        assert sum(p["unidades"] for p in puestos.values()) == 28
        sin_flete = {"OP-30-50", "OP-70", "OP-90"} if extremo == "min" else set()
        assert {k for k, p in puestos.items() if "transporte" not in p["costes_eur"]} == sin_flete
        assert escenario["capex_eur"] > modelo["con_laboratorio"]["capex_eur"]


def test_laboratorio_segrega_cabinas_y_comparte_medicion():
    lab = mod.datos.load(mod.LAB)["laboratorio_sup03"]
    resultado = mod.dimensionar_laboratorio(lab)
    equipos = resultado["equipos"]
    assert equipos["cabina_Al"]["unidades"] == equipos["cabina_Fe"]["unidades"] == 1
    assert equipos["CMM"]["unidades"] == equipos["balanza"]["unidades"] == 1
    assert resultado["medida_necesaria_mm"] == [826.7, 370, 310]
    assert not equipos.keys() & mod.AUXILIARES.keys()
    lab["calendario"]["horas_efectivas_anuales"] = 3000
    doble = mod.dimensionar_laboratorio(lab)
    assert doble["equipos"]["CMM"]["unidades"] == 2
    una = resultado["software_y_formacion"]["lista"]
    dos = doble["software_y_formacion"]["lista"]
    assert dos["licencias_eur"] > una["licencias_eur"]
    assert dos["formacion_eur"] == una["formacion_eur"]
