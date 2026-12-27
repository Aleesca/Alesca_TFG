"""Pruebas de verificación, invariantes físicos y reproducibilidad del DES de muelles."""

import pytest

import dimensionar_muelles_des as mod


def _camion_prueba(vid, flujo, llegada, *, cita=None, manip=10.0, cierre=2.0, man=5.0):
    return mod.Camion(
        vid=vid,
        flujo=flujo,
        familia="culata",
        cita_min=llegada if cita is None else cita,
        llegada_min=llegada,
        elegible_min=llegada,
        bastidores=22,
        es_sin_cita=False,
        t_setup=2.0,
        t_manip=manip,
        t_cierre=cierre,
        t_man_in=man,
        t_man_out=man,
    )


def test_retencion_y_reintento_externo_conserva_espera_original():
    cams = [_camion_prueba(i, "IN", 0.0) for i in range(4)]
    res = mod.simular_muelles(
        cams,
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=2,
        reintento_externo_min=10.0,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )
    assert res["pendientes_fin_campana"] == 0
    assert res["cola_fisica_max_veh"] == 2
    assert res["demanda_pendiente_externa_max_veh"] == 1
    assert res["camiones_desviados_externo"] == 1
    assert res["reintentos_externos_totales"] >= 2
    assert cams[3].fue_desviado_externo is True
    assert cams[3].llegada_min == pytest.approx(0.0)
    assert cams[3].elegible_min == pytest.approx(0.0)
    assert res["espera_elegible_max_min"] == pytest.approx(cams[3].entrada_playa_min)


def test_prioridad_salida_ante_empate_exacto_y_averia_diferida():
    c0 = _camion_prueba(0, "IN", 0.0, cierre=5.0)
    c_blk = _camion_prueba(1, "OUT", 18.0, manip=20.0, man=4.0)
    c1 = _camion_prueba(2, "IN", 22.0)

    res = mod.simular_muelles(
        [c0, c_blk, c1],
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=2,
        dias_warmup=0,
        dias_medicion=1,
        averia_puntual=("IN", 0, 10.0, 30.0),
        incluir_pausas=False,
    )
    assert res["pendientes_fin_campana"] == 0
    assert c_blk.atraque_min == pytest.approx(22.0)
    assert c0.salida_min == pytest.approx(27.0)
    assert c1.entrada_playa_min == pytest.approx(57.0)
    assert res["averias_diferidas_en_ocupado"] == 1
    assert res["cierre_entradas_medio_muelles_pct"] > res["indisponibilidad_media_muelles_pct"]
    det_av = res["detalle_averia_puntual"]
    assert det_av["fue_diferida_por_camion_ocupado"] is True
    assert det_av["duracion_cierre_entradas_min"] > det_av["duracion_parada_efectiva_min"]


def test_visitas_cita_sin_salir_y_cola_elegible_0000():
    c0 = _camion_prueba(0, "IN", 1450.0, cita=1430.0)
    c1 = _camion_prueba(1, "OUT", 1420.0, manip=30.0)
    c2 = _camion_prueba(2, "OUT", 1435.0)

    res = mod.simular_muelles(
        [c0, c1, c2],
        n_in=1,
        n_out=1,
        n_operarios=2,
        plazas_espera=2,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=False,
    )
    assert res["pct_dias_cola_elegible_0000"] == pytest.approx(100.0)
    assert res["cola_elegible_0000_max_veh"] == 1
    assert res["pct_dias_visitas_cita_sin_salir_0000"] == pytest.approx(100.0)
    assert res["visitas_cita_sin_salir_0000_max_veh"] == 3


def test_un_camion_sin_cita_no_anade_la_carga_de_s01_s02():
    """Regresión: cada OUT sin cita sumaba el traslado completo de un camión citado."""
    usos = []
    for sin_cita in (False, True):
        camion = _camion_prueba(0, "OUT", 0.0)
        camion.es_sin_cita = sin_cita
        res = mod.simular_muelles(
            [camion],
            n_in=1,
            n_out=1,
            n_operarios=1,
            carga_out_por_camion_min=30.0,
            dias_warmup=0,
            dias_medicion=1,
            incluir_pausas=False,
        )
        usos.append(res["utilizacion_operarios_con_pausas_pct"])
    assert usos[0] - usos[1] == pytest.approx(100 * 30.0 / mod.JORNADA_MIN, abs=0.02)
