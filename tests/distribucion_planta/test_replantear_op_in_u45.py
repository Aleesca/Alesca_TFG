"""Regresiones del replanteo de OP-IN y del carril de vacíos de preforma."""

import replantear_op_in_u45 as op_in


def test_el_replanteo_cabe_y_absorbe_un_camion_con_90_min_de_retraso():
    r = op_in.calcular()  # Falla si una zona se sale de OP-IN o pisa a otra.
    assert r["posiciones_llenos"] >= op_in.PUERTAS * op_in.LLENOS_POR_PUERTA
    ocupacion = r["ocupacion_vacios"]["retraso_90_min"]["por_familia"]
    assert max(ocupacion.values()) <= r["posiciones_vacios_por_familia"]


def test_un_corte_de_24_h_acumula_su_consumo_y_desborda_el_carril():
    r = op_in.calcular()
    corte = op_in.ocupacion_carril(24 * 60)["por_familia"]
    assert min(corte.values()) > r["posiciones_vacios_por_familia"]
    assert r["retraso_maximo_sin_desbordar_min"] < 24 * 60
