from contrastar_flujo_culata import simular_cunas_cerradas
from simulacion_determinista import simulacion_determinista as det

LLENA = ((15, 45),) * 2
VACIA = ((5, 15, 5, 10, 10),) * 2


def test_la_falta_de_plazas_de_cuna_retiene_cnc_y_la_ultima_parcial_se_vacia():
    referencia = det.construir_referencia()

    ajustado, holgado = (
        simular_cunas_cerradas(referencia, (9, 20, 20), 9, plazas, 4, LLENA, VACIA, comprobar=True)
        for plazas in (1, 2)
    )

    assert ajustado["terminadas"] == holgado["terminadas"] == 9
    assert ajustado["viajes_llenas"] == holgado["viajes_llenas"] == (3, 3)
    assert ajustado["pico_dest_plazas"] == (1, 1)
    assert ajustado["bloqueo_s"][1] > 0
    assert holgado["bloqueo_s"] == (0, 0, 0)
