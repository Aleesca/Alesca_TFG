from contrastar_flujo_culata import simular
from simulacion_determinista import simulacion_determinista as det


def test_cuna_parcial_entrega_antes_del_retorno_y_respeta_medio_comun():
    ciclo = det.Suboperacion("estudio", 1, 0, 20, "estudio")
    paso = det.Paso("culata", 1, (ciclo,))
    referencia = {"intervalo_s": 1, "rutas": {"CUL": (None, paso, paso, paso)}}

    resultado = simular(referencia, (1, 1, 1), 1, 1, ventana=(106, 108), comprobar=True)

    assert resultado["viajes"] == (1, 1)
    assert resultado["salidas"] == 1  # Entrega a 106 s y último CNC hasta 107 s.
    assert resultado["variacion_wip"] == -1  # Sale una pieza admitida antes del corte.
    assert resultado["vaciado_s"] == 121  # El medio retorna después de esa salida.
    assert resultado["pico_wip"] == (1, 1)


def test_el_limite_de_cunas_retiene_cnc_y_la_ultima_parcial_se_vacia():
    referencia = det.construir_referencia()

    ajustado = simular(referencia, (9, 20, 20), 9, 1, comprobar=True)
    holgado = simular(referencia, (9, 20, 20), 9, 2, comprobar=True)

    assert ajustado["terminadas"] == holgado["terminadas"] == 9
    assert ajustado["viajes"] == holgado["viajes"] == (3, 3)
    assert ajustado["pico_destino"] == (1, 1)
    assert ajustado["bloqueo_s"][1] > 0
    assert holgado["bloqueo_s"] == (0, 0, 0)
