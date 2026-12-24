from dataclasses import replace

import pytest

from ensayar_capacidad_reparto_u45 import _preparar_politica, configurar_entradas
from piloto_integrado_u45 import (
    _absorcion_banda,
    _correr,
    _entradas,
)
from reparto_u45 import DOTACION, ZONA_POR_RECURSO
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos


def paso(nombre):
    return det.Paso(nombre, 1, (det.Suboperacion(nombre, 10, 0, 1, nombre),))


def test_absorcion_descarta_recaida_en_el_limite_y_exige_dos_salidas():
    nominal = [0, 10, 20, 30, 40, 50, 60]
    paro = [6, 14, 23, 35, 44, 54, 63]
    assert _absorcion_banda(nominal, paro, 0, 5, 70, 1, ventana_permanencia_s=20) == (35, 0)
    assert _absorcion_banda(nominal, paro, 0, 55, 70, 1, ventana_permanencia_s=20) == (None, 0)


def test_lavado_dedicado_reparte_dos_personas_sin_cambiar_parque_ni_plazas():
    _, parque_base, takt_base, base = _entradas()
    _, parque_ajustado, takt_ajustado, ajustado = _entradas(lavado_dedicado=True)

    assert parque_ajustado == parque_base
    assert takt_ajustado == takt_base
    assert ajustado["dotacion"]["CUL"] == base["dotacion"]["CUL"] - 2
    assert ajustado["dotacion"]["lavado_culata"] == 2


def test_parada_fijada_se_suma_a_las_averias_sin_cambiar_sus_sorteos():
    entradas = configurar_entradas(DOTACION, ZONA_POR_RECURSO, semilla=20263041)
    maquina = "torno_pistas_OP20"
    politica = _preparar_politica(entradas[1])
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
    import dimensionar_ajuste_minimo_u45 as ajuste
    import ensayar_fase2_huecos_u45 as fase2
    import piloto_integrado_u45 as piloto

    plan = fase2.datos.load(
        piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado"
    )
    paradas = fase2.paradas_preventivo(_entradas()[1], plan)
    pausa_h = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0] / 3600

    for _, _, inicio, duracion in paradas:
        assert 0 <= inicio and inicio + duracion <= ajuste.HORAS
        assert inicio >= pausa_h or inicio + duracion <= pausa_h + 1e-9
    induccion = sorted(
        (inicio, inicio + duracion)
        for recurso, _, inicio, duracion in paradas
        if recurso == "celda_induccion_OP70"
    )
    assert all(fin <= siguiente for (_, fin), (siguiente, _) in zip(induccion, induccion[1:]))


def test_las_averias_preagosto_empiezan_antes_del_cierre_y_van_aparte():
    import ensayar_fase2_huecos_u45 as fase2

    cierre_s = fase2.ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0]
    extra = fase2.casos_preagosto()
    assert not {c["clave"] for c in extra} & {c["clave"] for c in fase2.casos()}
    for caso in extra:
        ((_, _, inicio_s, duracion_s),) = fase2.opciones_caso(caso, {})["paradas_fijadas"]
        assert inicio_s < cierre_s < inicio_s + 2 * duracion_s


def test_huella_fase2_cambia_con_sus_parametros(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    original = fase2.huella_fase2()
    monkeypatch.setattr(fase2, "CUARENTENA_S", fase2.CUARENTENA_S + 1)
    assert fase2.huella_fase2() != original


def test_colapso_en_agosto_es_un_resultado_del_caso(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    def colapsar(tarea):
        raise fase2.ajuste.ColapsoCierreAgostoError("sin vaciar")

    monkeypatch.setattr(fase2.fiab, "_simular_tarea_worker", colapsar)
    fila = fase2.simular_caso(fase2.casos()[0])
    assert fila["colapso_agosto"] and fila["margen_h"] is None


def test_recorridos_planta_desagrega_cul01_y_grupo_espacial_lo_respeta():
    import ensayar_fase2_huecos_u45 as fase2
    import piloto_integrado_u45 as piloto

    base = fase2.datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
    planta = fase2.recorridos_enteros(base, "planta")
    par = fase2.recorridos_enteros(base, "op20_op60")
    dists_planta = planta["distancias_entre_recursos_m"]

    assert "centro_culata" not in dists_planta
    assert "centro_culata" in par["distancias_entre_recursos_m"]
    for sz in fase2.SUBZONAS_CUL01:
        assert dists_planta[sz][sz] == pytest.approx(8.0)
        assert planta["tiempos_intra_celda_s"][sz] == base["tiempos_intra_celda_s"]["centro_culata"]
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] == dists_planta["CUL-01-A"]["CUL-01-BRUTO"]
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] > 40.0
    assert dists_planta["CUL-01-A"]["CUL-01-CIERRES"] > 30.0
    assert dists_planta[fase2.OP20][fase2.OP60_110] == pytest.approx(
        2 * base["distancias_entre_recursos_m"][fase2.OP20][fase2.OP60_110]
    )

    parque = dict.fromkeys(fase2.SUBZONAS_CUL01, 1)

    def a_pie(desplazamientos):
        opciones = piloto._opciones_motor(
            {}, parque, desplazamientos=desplazamientos, ventana=(0, 100)
        )
        return opciones["tiempos_a_pie_s"]

    # Con la matriz publicada, las tres bahías están en la misma zona.
    entre_bahias = "CUL-01-BRUTO", "CUL-01-A"
    assert a_pie(base)[entre_bahias] == pytest.approx(
        base["distancias_entre_recursos_m"]["centro_culata"]["centro_culata"]
        / piloto.VELOCIDAD_PEATON_M_S
    )
    assert a_pie(planta)[entre_bahias] == pytest.approx(
        dists_planta["CUL-01-BRUTO"]["CUL-01-A"] / piloto.VELOCIDAD_PEATON_M_S
    )
    assert a_pie(planta)["CUL-01-A", "CUL-01-A"] == pytest.approx(
        planta["tiempos_intra_celda_s"]["CUL-01-A"]
    )


def test_el_ensayo_preventivo_marca_todas_sus_paradas_como_aplazables():
    import ensayar_fase2_huecos_u45 as fase2

    caso = next(c for c in fase2.casos() if c["ensayo"] == "preventivo")
    paradas = fase2.opciones_caso(caso, _entradas()[1])["paradas_fijadas"]
    assert paradas and all(len(p) == 5 and p[4] is True for p in paradas)


def test_el_tiempo_parado_no_cuenta_dos_veces_las_paradas_encadenadas():
    from ensayar_fase2_huecos_u45 import tiempo_parado_s

    # Pedidas en 20 y 25 s; la segunda espera a que la primera acabe en 80 s.
    assert tiempo_parado_s([("a", 0, 20, 80, 30), ("a", 0, 25, 110, 30)]) == 90


def test_instante_cierre_y_huella_fase2_reflejan_entradas_y_recorridos(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    assert len(fase2.casos()) == 27
    cupos = fase2.ajuste.criterio_riesgo()["cupos_liberadas"]
    fin_min_h = min(cupos.values()) / fase2.fiab.diseno.CADENCIA
    fin_max_h = max(cupos.values()) / fase2.fiab.diseno.CADENCIA
    cierre = fase2.INSTANTES_H["cierre"]
    assert 5550.0 < cierre < fin_min_h < fin_max_h
    assert cierre == pytest.approx(fin_min_h - fase2.DURACIONES_H[0], abs=0.01)

    huella_base = fase2.huella_fase2()
    centroides_mod = fase2._centroides_recorridos_planta()
    centroides_mod["CUL-01-A"] = (centroides_mod["CUL-01-A"][0] + 5.0, centroides_mod["CUL-01-A"][1])
    monkeypatch.setattr(fase2, "_centroides_recorridos_planta", lambda: centroides_mod)
    assert fase2.huella_fase2() != huella_base
