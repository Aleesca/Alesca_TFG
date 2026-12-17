import calcular_costes_emplazamiento_nave as mod


def test_el_suelo_aumenta_la_inversion_pero_no_se_amortiza():
    entradas = mod._leer_entradas()
    base = mod.calcular_modelo(entradas)["totales_planta_base"]["central"]
    entradas["suelo_eur"] += 1000
    caro = mod.calcular_modelo(entradas)["totales_planta_base"]["central"]
    assert caro["capex_eur"]["total_planta"] == base["capex_eur"]["total_planta"] + 1000
    assert caro["amortizacion_anual_eur"] == base["amortizacion_anual_eur"]
