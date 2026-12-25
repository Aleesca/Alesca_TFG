import pytest

import evaluar_parada_semanal as parada
from simulador import planta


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


def test_revenido_excluye_preparacion_de_op80_en_la_antelacion_y_la_conserva_aparte():
    entradas = planta.entradas()
    (sub,) = entradas[0]["CIG"][parada.PASO_OP80].suboperaciones
    assert sub.preparacion_s > 0
    variantes = parada.revenido(entradas, 0.996)["variantes"]
    for fila in variantes.values():
        assert fila["antelacion_con_cambio_lote_min"] == pytest.approx(
            fila["antelacion_min"] + sub.preparacion_s / 60
        )
    # Con b2 sin cambio de lote la pérdida de CIG queda por debajo de la cota de CUL.
    b2 = variantes["b2_cargada_antes_de_cerrar"]["antelacion_min"]
    familias = parada.perdidas(entradas[0], b2)
    assert familias["CIG"]["perdida_total_min"] < familias["CUL"]["perdida_total_min"]
