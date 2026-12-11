from dimensionar_plantilla import equivalencia_nomina

def test_cobertura_anual_no_triplica_turnos_ni_aplica_suplemento():
    # Caso inventado de 6.000 h de apertura y 2.000 h individuales.
    assert equivalencia_nomina(2, 6000, 2000)["personas_techo"] == 6
    assert equivalencia_nomina(2, 6000, 2000, 0.25)["personas_techo"] == 8
