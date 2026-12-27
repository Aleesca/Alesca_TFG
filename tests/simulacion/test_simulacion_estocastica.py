"""Déficit frente a una serie nominal."""

from simulacion_estocastica.resultados import deficit_maximo


def test_el_deficit_descarta_empates_transitorios_y_agrupa_salidas_simultaneas():
    nominal = [1, 2, 4, 4, 6]
    parada = [2, 2, 5, 5, 6]
    assert deficit_maximo(nominal, parada, 2, 4) == 0
    assert deficit_maximo(nominal, parada, 2) == 2
