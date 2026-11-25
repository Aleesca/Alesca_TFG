"""El corte de las tres pistas queda por debajo del proceso presupuestado."""

import math

from contrastar_tornos_op20 import tiempo_corte_s


def test_el_corte_de_tres_pistas_cabe_en_los_24_s_de_proceso():
    lento = tiempo_corte_s(69.0)
    rapido = tiempo_corte_s(64.8)
    assert math.isclose(lento, 17.34, abs_tol=0.01)
    assert math.isclose(rapido, 16.29, abs_tol=0.01)
    assert rapido < lento < 24.0
