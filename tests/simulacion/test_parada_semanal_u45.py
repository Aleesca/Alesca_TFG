import evaluar_parada_semanal_u45 as parada


def test_paradas_cuenta_fines_de_semana_y_festivos_sin_el_cierre_de_agosto():
    abiertas = [
        "2025-05-02",  # viernes
        "2025-05-05",  # lunes: 48 h
        "2025-05-07",  # festivo el martes: 24 h
        "2025-07-31",
        "2025-08-25",  # cierre de verano: no cuenta
    ]
    cierre = ("2025-08-01", "2025-08-22")
    assert parada.paradas(abiertas[:3], cierre) == {24: 1, 48: 1}
    assert parada.paradas(abiertas[3:], cierre) == {}


def test_la_cesta_parcial_solo_espera_si_los_hornos_van_justos():
    assert parada.espera_horno(5040, 3, 3000) == 0
    assert parada.espera_horno(5040, 3, 2400) == 240
    assert parada.espera_horno(5040, 2, 2400) == 2640
