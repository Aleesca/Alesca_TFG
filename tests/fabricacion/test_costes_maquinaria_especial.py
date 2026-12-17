import calcular_costes_maquinaria_especial as mod


def test_integracion_encarece_los_mismos_puestos_sin_transporte():
    modelo = mod.calcular_modelo(mod.leer_entradas())
    assert mod.datos.load(mod.DESTINO) == modelo
    lineas = modelo["base"]["lineas"]
    unidades = sum(p["unidades"] for p in lineas if p["familia"] != "planta")
    assert all(p["id"] != "OP-95" for p in lineas)
    for escenario in modelo["con_integracion"].values():
        puestos = escenario["puestos"]
        assert sum(p["unidades"] for p in puestos.values()) == unidades
        assert all("transporte" not in p["costes_eur"] for p in puestos.values())
        assert escenario["capex_eur"] > modelo["con_laboratorio"]["capex_eur"]


def test_laboratorio_segrega_cabinas_y_comparte_medicion():
    lab = mod.datos.load(mod.LAB)["laboratorio_sup03"]
    resultado = mod.dimensionar_laboratorio(lab)
    equipos = resultado["equipos"]
    assert equipos["cabina_Al"]["unidades"] == equipos["cabina_Fe"]["unidades"] == 1
    assert equipos["CMM"]["unidades"] == equipos["balanza"]["unidades"] == 1
    cabina = resultado["cabina_fe"]
    entrada = cabina["entrada_frontal_sin_util"]
    assert 0 < entrada["holgura_minima_centrada_mm"] < cabina["holgura_minima_por_cara_mm"]
    assert entrada["paso_xz_mm"][1] < cabina["proyeccion_xz_45_mm"] < entrada["paso_xz_mm"][0]
    assert not equipos.keys() & mod.AUXILIARES.keys()
    lab["calendario"]["horas_efectivas_anuales"] = 3000
    doble = mod.dimensionar_laboratorio(lab)
    assert doble["equipos"]["CMM"]["unidades"] == 2
    una = resultado["software_y_formacion"]["lista"]
    dos = doble["software_y_formacion"]["lista"]
    assert dos["licencias_eur"] > una["licencias_eur"]
    assert dos["formacion_eur"] == una["formacion_eur"]
