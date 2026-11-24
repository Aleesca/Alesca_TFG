from contrastar_flujo_culata import simular, simular_cunas_cerradas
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


def test_cunas_cerradas_conservacion_acoplado_y_escasez():
    referencia = det.construir_referencia()
    tiempos_full = ((40.0, 67.0), (27.0, 54.0))
    tiempos_vacia = ((10.0, 12.0, 10.0, 25.0, 18.0), (10.0, 12.0, 10.0, 12.0, 12.0))

    fluido = simular_cunas_cerradas(
        referencia,
        (9, 21, 20),
        100,
        3,
        4,
        tiempos_full,
        tiempos_vacia,
        compartido=False,
        comprobar=True,
    )
    assert fluido["terminadas"] == 100
    assert fluido["viajes_llenas"] == (25, 25)
    assert fluido["viajes_vacia_acoplado"] == (24, 24)
    assert fluido["viajes_vacia_independiente"] == (0, 0)
    assert fluido["viajes_vacia_independiente_ventana"] == (0, 0)
    assert fluido["viajes_reserva_base"] == (0, 0)
    assert fluido["bloqueo_s"] == (0.0, 0.0, 0.0)
    assert fluido["pico_orig_total"] <= (4, 4)
    assert fluido["pico_dest_total"] <= (4, 4)
    assert fluido["pico_dest_vacias"] <= (1, 1)
    assert fluido["pico_base_vacias"] == (0, 0)

    con_base = simular_cunas_cerradas(
        referencia,
        (9, 20, 20),
        120,
        3,
        8,
        tiempos_full,
        tiempos_vacia,
        compartido=False,
        comprobar=True,
    )
    assert con_base["terminadas"] == 120
    assert con_base["bloqueo_s"] == (0.0, 0.0, 0.0)
    assert con_base["pico_orig_total"] <= (4, 4)
    assert con_base["pico_dest_total"] <= (4, 4)
    assert con_base["pico_dest_vacias"] <= (1, 1)
    assert con_base["pico_base_vacias"] == (4, 4)

    retenido = simular_cunas_cerradas(
        referencia,
        (9, 20, 20),
        60,
        2,
        4,
        tiempos_full,
        tiempos_vacia,
        plazas_vacias_extremo=1,
        compartido=False,
        comprobar=True,
    )
    assert retenido["terminadas"] == 60
    assert retenido["pico_orig_total"] <= (3, 3)
    assert retenido["pico_dest_total"] <= (3, 3)
    assert retenido["pico_dest_vacias"] <= (1, 1)
    assert retenido["pico_base_vacias"] >= (1, 1)

    p10 = det.Paso("culata", 1, (det.Suboperacion("estudio", 10, 0, 20, "estudio"),))
    p20 = det.Paso("culata", 1, (det.Suboperacion("estudio", 20, 0, 20, "estudio"),))
    ref_sint = {"intervalo_s": 1, "rutas": {"CUL": (None, p10, p10, p20)}}
    res_base_a = simular_cunas_cerradas(
        ref_sint,
        (1, 1, 1),
        8,
        1,
        4,
        ((5.0, 10.0), (5.0, 10.0)),
        ((5.0, 20.0, 5.0, 5.0, 5.0), (5.0, 20.0, 5.0, 5.0, 5.0)),
        compartido=False,
        comprobar=True,
    )
    res_base_b = simular_cunas_cerradas(
        ref_sint,
        (1, 1, 1),
        8,
        1,
        4,
        ((5.0, 10.0), (5.0, 10.0)),
        ((15.0, 0.0, 15.0, 5.0, 5.0), (15.0, 0.0, 15.0, 5.0, 5.0)),
        compartido=False,
        comprobar=True,
    )
    assert res_base_a["viajes_vacia_independiente"] == (0, 0)
    assert res_base_b["viajes_vacia_independiente"] == (0, 0)
    assert res_base_a["viajes_vacia_acoplado"] == (1, 1)
    assert res_base_b["viajes_vacia_acoplado"] == (1, 1)
    assert res_base_a["viajes_reserva_base"] == (1, 1)
    assert res_base_b["viajes_reserva_base"] == (1, 1)
    assert res_base_b["vaciado_s"] - res_base_a["vaciado_s"] == 20.0

    escaso = simular_cunas_cerradas(
        referencia,
        (9, 21, 20),
        9,
        1,
        1,
        tiempos_full,
        tiempos_vacia,
        compartido=False,
        comprobar=True,
    )
    assert escaso["terminadas"] == 9
    assert escaso["bloqueo_s"][0] > 0.0
    assert escaso["viajes_vacia_independiente"][0] > 0
    assert escaso["viajes_vacia_independiente_ventana"] == escaso["viajes_vacia_independiente"]

    escaso_ventana = simular_cunas_cerradas(
        referencia,
        (9, 21, 20),
        9,
        1,
        1,
        tiempos_full,
        tiempos_vacia,
        ventana=(0, 5),
        compartido=False,
        comprobar=True,
    )
    assert escaso_ventana["viajes_vacia_independiente"][0] > 0
    assert (
        escaso_ventana["viajes_vacia_independiente_ventana"][0]
        < escaso_ventana["viajes_vacia_independiente"][0]
    )
