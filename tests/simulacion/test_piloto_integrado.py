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


def test_las_averias_preagosto_empiezan_antes_del_cierre_y_van_aparte():
    import ensayar_recorridos_y_preventivo as ensayo_anual

    cierre_s = ensayo_anual.ajuste.cierre._calendario_anual()["pausa_calendario_s"][0]
    extra = ensayo_anual.casos_preagosto()
    assert not {c["clave"] for c in extra} & {c["clave"] for c in ensayo_anual.casos()}
    for caso in extra:
        ((_, _, inicio_s, duracion_s),) = ensayo_anual.cambios_caso(caso)["paradas_extra"]
        assert inicio_s < cierre_s < inicio_s + 2 * duracion_s


def test_huella_del_ensayo_anual_cambia_con_la_planta(monkeypatch):
    import ensayar_recorridos_y_preventivo as ensayo_anual

    def huella():
        ensayo_anual.fiab.huella_configuracion.cache_clear()
        return ensayo_anual.huella_ensayo()

    original = huella()
    with monkeypatch.context() as m:
        m.setattr(planta, "CUARENTENA_S", planta.CUARENTENA_S + 1)
        assert huella() != original
    with monkeypatch.context() as m:
        centroides = planta._centroides_recorridos()
        x, y = centroides["CUL-01-A"]
        m.setattr(
            planta, "_centroides_recorridos", lambda: {**centroides, "CUL-01-A": (x + 5.0, y)}
        )
        assert huella() != original
    assert huella() == original


def test_colapso_en_agosto_es_un_resultado_del_caso(monkeypatch):
    import ensayar_recorridos_y_preventivo as ensayo_anual

    def colapsar(tarea):
        raise ensayo_anual.ajuste.ColapsoCierreAgostoError("sin vaciar")

    monkeypatch.setattr(ensayo_anual.fiab, "_simular_tarea_worker", colapsar)
    fila = ensayo_anual.simular_caso(ensayo_anual.casos()[0])
    assert fila["colapso_agosto"] and fila["margen_h"] is None


def test_recorridos_planta_desagrega_cul01_y_grupo_espacial_lo_respeta():
    import almacen_datos as datos
    import ensayar_recorridos_y_preventivo as ensayo_anual
    import piloto_integrado as piloto

    base = datos.load(planta.COBERTURA_TURNO, pointer="/desplazamientos")
    entera = planta.recorridos_enteros()
    par = ensayo_anual.recorridos_op20_op60(base)
    dists_planta = entera["distancias_entre_recursos_m"]

    assert "centro_culata" not in dists_planta
    assert "centro_culata" in par["distancias_entre_recursos_m"]
    for bahia in planta.ESTACIONES_CUL01:
        assert dists_planta[bahia][bahia] == pytest.approx(8.0)
        assert (
            entera["tiempos_intra_celda_s"][bahia] == base["tiempos_intra_celda_s"]["centro_culata"]
        )
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] == dists_planta["CUL-01-A"]["CUL-01-BRUTO"]
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] > 40.0
    assert dists_planta["CUL-01-A"]["CUL-01-CIERRES"] > 30.0
    assert dists_planta[ensayo_anual.OP20][ensayo_anual.OP60_110] == pytest.approx(
        2 * base["distancias_entre_recursos_m"][ensayo_anual.OP20][ensayo_anual.OP60_110]
    )

    parque = dict.fromkeys(planta.ESTACIONES_CUL01, 1)

    def a_pie(desplazamientos):
        opciones = piloto._opciones_motor(parque, desplazamientos=desplazamientos, ventana=(0, 100))
        return opciones["tiempos_a_pie_s"]

    # Con la matriz publicada, las tres bahías están en la misma zona.
    entre_bahias = "CUL-01-BRUTO", "CUL-01-A"
    assert a_pie(base)[entre_bahias] == pytest.approx(
        base["distancias_entre_recursos_m"]["centro_culata"]["centro_culata"]
        / piloto.VELOCIDAD_PEATON_M_S
    )
    assert a_pie(entera)[entre_bahias] == pytest.approx(
        dists_planta["CUL-01-BRUTO"]["CUL-01-A"] / piloto.VELOCIDAD_PEATON_M_S
    )
    assert a_pie(entera)["CUL-01-A", "CUL-01-A"] == pytest.approx(
        entera["tiempos_intra_celda_s"]["CUL-01-A"]
    )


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
    assert tiempo_parado_s([("a", 0, 20, 80, 30), ("a", 0, 25, 110, 30)]) == 90


def test_el_instante_de_cierre_precede_al_fin_de_las_llegadas():
    import ensayar_recorridos_y_preventivo as ensayo_anual

    assert len(ensayo_anual.casos()) == 27
    cupos = ensayo_anual.ajuste.criterio_riesgo()["cupos_liberadas"]
    sin_admision_h = planta.ANTELACION_CIERRE_S / 3600
    fin_min_h = min(cupos.values()) / ensayo_anual.fiab.diseno.CADENCIA + sin_admision_h
    fin_max_h = max(cupos.values()) / ensayo_anual.fiab.diseno.CADENCIA + sin_admision_h
    cierre = ensayo_anual.INSTANTES_H["cierre"]
    assert 5550.0 < cierre < fin_min_h < fin_max_h
    assert cierre == pytest.approx(fin_min_h - ensayo_anual.DURACIONES_H[0], abs=0.01)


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
