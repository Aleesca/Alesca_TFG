from contrastar_flujo_culata import simular
from simulacion_determinista import simulacion_determinista as det


def test_el_limite_de_cunas_retiene_cnc_y_la_ultima_parcial_se_vacia():
    referencia = det.construir_referencia()

    ajustado = simular(referencia, (9, 20, 20), 9, 1, comprobar=True)
    holgado = simular(referencia, (9, 20, 20), 9, 2, comprobar=True)

    assert ajustado["terminadas"] == holgado["terminadas"] == 9
    assert ajustado["viajes"] == holgado["viajes"] == (3, 3)
    assert ajustado["pico_destino"] == (1, 1)
    assert ajustado["bloqueo_s"][1] > 0
    assert holgado["bloqueo_s"] == (0, 0, 0)
