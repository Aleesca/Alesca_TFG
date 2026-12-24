"""Déficit y recuperación frente a una serie nominal."""


from simulacion_estocastica.resultados import deficit_maximo, recuperacion


def test_la_absorcion_descarta_empates_transitorios_y_agrupa_salidas_simultaneas():
    nominal = [1, 2, 4, 4, 6]
    parada = [2, 2, 5, 5, 6]
    assert deficit_maximo(nominal, parada, 2, 4) == 0
    assert deficit_maximo(nominal, parada, 2) == 2
    assert recuperacion(nominal, parada, t_reparacion=2, intervalo_s=1).absorcion_s == 5
    assert (
        recuperacion(nominal, parada[:-1], t_reparacion=2, intervalo_s=1).absorcion_s
        is None
    )
