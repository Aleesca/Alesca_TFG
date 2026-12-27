from dataclasses import replace
from itertools import pairwise

import pytest

from dimensionar_ajuste_minimo import politica_nominal
from piloto_integrado import (
    _absorcion_banda,
    _correr,
)
from simulacion_estocastica.muestreo import flujos
from simulador import planta
from simulador.motor import aplicar_pausa


def test_absorcion_descarta_recaida_en_el_limite_y_exige_dos_salidas():
    nominal = [0, 10, 20, 30, 40, 50, 60]
    paro = [6, 14, 23, 35, 44, 54, 63]
    assert _absorcion_banda(nominal, paro, 0, 5, 70, 1, ventana_permanencia_s=20) == (35, 0)
    assert _absorcion_banda(nominal, paro, 0, 55, 70, 1, ventana_permanencia_s=20) == (None, 0)


def test_parada_fijada_se_suma_a_las_averias_sin_cambiar_sus_sorteos():
    entradas = planta.entradas(paradas_preventivo=False, reparto_mec=1.0, semilla=20263041)
    maquina = "torno_pistas_OP20"
    politica = politica_nominal(entradas[1])
    # Una sola unidad que falla a menudo: un sorteo de más o de menos se notaría.
    leyes = {**politica.leyes_por_recurso}
    leyes[maquina] = replace(leyes[maquina], media_ttf_s=3600.0)
    politica = replace(politica, leyes_por_recurso=leyes)

    def correr(paradas):
        opciones = {**entradas[3], "paradas_fijadas": paradas}
        return _correr(
            (*entradas[:3], opciones),
            600,
            politica,
            next(flujos(20263041, 1)),
        )[0]

    base = correr(())
    # La segunda se pide con la máquina aún parada: espera a que acabe la primera.
    parada = correr(((maquina, 0, 3600.0, 8 * 3600.0), (maquina, 0, 7200.0, 8 * 3600.0)))
    antes, despues = base["mantenimiento_detalle"], parada["mantenimiento_detalle"]

    primera, segunda = parada["paradas_fijadas_hechas"]
    assert [primera[4], segunda[4]] == [8 * 3600.0] * 2
    # Cada una conserva el instante en que se pidió, aunque la segunda espere.
    assert [primera[2], segunda[2]] == [3600.0, 7200.0]
    assert segunda[3] >= primera[3] + 8 * 3600.0
    assert antes["fallos_por_recurso"][maquina] > 3
    assert despues["fallos_por_recurso"][maquina] == antes["fallos_por_recurso"][maquina]
    assert despues["reparacion_por_recurso_h"][maquina] == pytest.approx(
        antes["reparacion_por_recurso_h"][maquina] + 16.0, abs=0.002
    )


def test_paradas_preventivas_caben_en_el_ano_y_no_solapan_induccion():
    import dimensionar_ajuste_minimo as ajuste

    pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
    fin_s = aplicar_pausa(ajuste.HORAS * 3600.0, pausa)
    paradas = planta.entradas()[3]["paradas_fijadas"]

    for _, _, inicio, duracion, _ in paradas:
        assert 0 <= inicio and inicio + duracion <= fin_s + 1e-6
        assert inicio >= pausa[1] - 1e-6 or inicio + duracion <= pausa[0] + 1e-6
    induccion = sorted(
        (inicio, inicio + duracion)
        for recurso, _, inicio, duracion, _ in paradas
        if recurso == "celda_induccion_OP70"
    )
    assert all(fin <= siguiente for (_, fin), (siguiente, _) in pairwise(induccion))


def test_retirar_las_paradas_de_preventivo_deja_sus_horas_a_los_tecnicos():
    con = planta.entradas()[3]
    sin = planta.entradas(paradas_preventivo=False)[3]
    horas_paradas = sum(p[3] for p in con["paradas_fijadas"]) / 3600
    assert sin["paradas_fijadas"] == ()
    assert all(p[4] for p in con["paradas_fijadas"])
    assert sin["cobertura_mantenimiento"]["preventivo_lv_h"] - con["cobertura_mantenimiento"][
        "preventivo_lv_h"
    ] == pytest.approx(horas_paradas, rel=0.01)


def test_el_tiempo_parado_no_cuenta_dos_veces_las_paradas_encadenadas():
    from ensayar_recorridos_y_preventivo import tiempo_parado_s

    # Pedidas en 20 y 25 s; la segunda espera a que la primera acabe en 80 s.
    assert tiempo_parado_s([("a", 0, 20, 80, 30, False), ("a", 0, 25, 110, 30, False)]) == 90


def test_la_linea_llega_vacia_al_cierre_de_agosto_y_admite_todo_despues():
    entradas = planta.entradas(paradas_preventivo=False)
    cierre_s, reapertura_s = 48 * 3600.0, 72 * 3600.0
    resumen = _correr(
        entradas,
        3000,
        politica_nominal(entradas[1]),
        next(flujos(20263041, 1)),
        pausa_calendario=(cierre_s, reapertura_s),
    )[0]
    agosto = resumen["transicion_agosto"]
    assert set(agosto["wip_al_cierre_agosto"].values()) == {0}
    assert agosto["duracion_vaciado_agosto_h"] == 0
    # Lo que no entró antes del cierre entra a la vuelta.
    assert 0 < agosto["entradas_pre_agosto"]["CIG"] < 3000
    assert resumen["salidas_tras_vaciado"] == dict.fromkeys(("CUL", "TAP", "CIG"), 3000)
