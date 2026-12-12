import calcular_costes_estanterias_manutencion as mod


def test_refuerzo_de_celda_solo_valora_los_dos_vehiculos_adicionales():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo["vehiculos_con_tarifa"] == 23
    assert modelo["sensibilidades"]["refuerzo_celda"]["delta_eur"] == 34000
