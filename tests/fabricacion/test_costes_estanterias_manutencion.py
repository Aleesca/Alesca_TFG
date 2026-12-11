import calcular_costes_estanterias_manutencion as mod


def test_celda_no_adoptada_excluida_del_coste():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    celda = modelo["no_adoptadas"][0]
    assert celda["importe_eur"] == 0.0
