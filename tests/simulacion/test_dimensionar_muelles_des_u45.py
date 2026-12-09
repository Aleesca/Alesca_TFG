"""Pruebas de verificación, invariantes físicos y reproducibilidad del DES de muelles."""

import numpy as np
import pytest

import almacen_datos as datos
import dimensionar_muelles_des_u45 as mod


def _camion_prueba(
    vid: int,
    flujo: str,
    llegada: float,
    *,
    cita: float | None = None,
    elegible: float | None = None,
    setup: float = 2.0,
    manip: float = 10.0,
    cierre: float = 2.0,
    man: float = 5.0,
    es_sin_cita: bool = False,
) -> mod.Camion:
    return mod.Camion(
        vid=vid,
        flujo=flujo,
        familia="culata",
        cita_min=llegada if cita is None else cita,
        llegada_min=llegada,
        elegible_min=llegada if elegible is None else elegible,
        bastidores=22,
        es_sin_cita=es_sin_cita,
        t_setup=setup,
        t_manip=manip,
        t_cierre=cierre,
        t_man_in=man,
        t_man_out=man,
    )


def test_verificacion_determinista_y_paradas_in_out():
    entradas = mod.leer_entradas_repositorio()
    verif = mod.verificar_casos_deterministas(entradas)

    d0 = verif["D0_citas_base_1IN_1OUT"]
    assert d0["espera_elegible_max_min"] == pytest.approx(0.0)
    assert d0["cola_max_veh"] == 0
    assert d0["ultima_salida_min"] == pytest.approx(d0["esperado_referencia_min"])

    d1 = verif["D1_solape_y_servicio_prolongado"]
    assert d1["1IN_1OUT_4_plazas"]["cola_fisica_max_veh"] == 4
    assert d1["1IN_1OUT_4_plazas"]["camiones_desviados_externo"] == 0
    assert d1["1IN_1OUT_4_plazas"]["espera_elegible_max_min"] == pytest.approx(205.0)

    d1_2pl = d1["1IN_1OUT_2_plazas_retencion"]
    assert d1_2pl["cola_fisica_max_veh"] == 2
    assert d1_2pl["demanda_externa_max_veh"] >= 2
    assert d1_2pl["cola_elegible_max_veh"] == 4
    assert d1_2pl["camiones_desviados_externo"] > 0
    assert d1_2pl["reintentos_externos_totales"] > 0
    assert d1_2pl["espera_elegible_max_min"] >= 205.0

    assert d1["2IN_2OUT_2_plazas"]["cola_fisica_max_veh"] <= 2
    assert d1["2IN_2OUT_2_plazas"]["camiones_desviados_externo"] == 0

    for clave_parada in ("D2_parada_aislada_8h_muelle_IN", "D2_parada_aislada_8h_muelle_OUT"):
        d2 = verif[clave_parada]
        assert d2["1IN_1OUT"]["cola_elegible_max_veh"] >= 5
        assert d2["1IN_1OUT"]["espera_elegible_max_min"] >= 450.0
        assert d2["1IN_1OUT"]["fue_diferida_por_camion_ocupado"] is True
        assert d2["1IN_1OUT"]["duracion_parada_efectiva_min"] == pytest.approx(480.0)
        assert (
            d2["1IN_1OUT"]["duracion_cierre_entradas_min"]
            > d2["1IN_1OUT"]["duracion_parada_efectiva_min"]
        )
        assert d2["2IN_2OUT"]["cola_elegible_max_veh"] == 0
        assert d2["2IN_2OUT"]["espera_elegible_max_min"] == pytest.approx(0.0)

    # La configuración asimétrica 2IN_1OUT absorbe la parada IN, pero colapsa en parada OUT;
    # la simétrica inversa 1IN_2OUT absorbe la parada OUT, pero colapsa en parada IN.
    assert verif["D2_parada_aislada_8h_muelle_IN"]["2IN_1OUT"]["cola_elegible_max_veh"] == 0
    assert verif["D2_parada_aislada_8h_muelle_OUT"]["2IN_1OUT"]["cola_elegible_max_veh"] >= 5
    assert verif["D2_parada_aislada_8h_muelle_OUT"]["2IN_1OUT"]["espera_elegible_max_min"] >= 450.0
    assert verif["D2_parada_aislada_8h_muelle_OUT"]["1IN_2OUT"]["cola_elegible_max_veh"] == 0
    assert verif["D2_parada_aislada_8h_muelle_IN"]["1IN_2OUT"]["cola_elegible_max_veh"] >= 5
    assert verif["D2_parada_aislada_8h_muelle_IN"]["1IN_2OUT"]["espera_elegible_max_min"] >= 450.0


def test_retencion_y_reintento_externo_conserva_espera_original():
    # Llegan 4 camiones IN simultáneos en t=0 con 1 muelle IN y 2 plazas físicas de espera:
    # c0 entra directo al muelle; c1 y c2 llenan las 2 plazas; c3 es retenido fuera y reintenta cada 10 min.
    cams = [_camion_prueba(i, "IN", 0.0, manip=10.0, man=5.0) for i in range(4)]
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
    # Espera original desde t=0 (incluye retención externa + espera física hasta entrar en playa)
    assert res["espera_elegible_max_min"] == pytest.approx(cams[3].entrada_playa_min)
    assert cams[3].entrada_playa_min >= 3 * 24.0


def test_prioridad_salida_ante_empate_exacto_y_averia_diferida():
    # c0 (IN) entra en t=0: atraque=5, setup=2 (5..7), manip=10 (7..17), cierre=5 -> fin_cierre EXACTO en t=22.0.
    # c_blk (OUT) llega en t=18 y ocupa la playa en [18, 22) (man=4), liberando playa EXACTO en t=22.0.
    # c1 (IN) llega EXACTO en t=22.0 (empate triple de instante entre liberación, salida lista y llegada).
    # Por prioridad de salida ante empate, c0 sale en [22, 27), y la avería puntual (t=10, dur=30) se activa en [27, 57).
    c0 = _camion_prueba(0, "IN", 0.0, manip=10.0, cierre=5.0, man=5.0)
    c_blk = _camion_prueba(1, "OUT", 18.0, manip=20.0, man=4.0)
    c1 = _camion_prueba(2, "IN", 22.0, manip=10.0, man=5.0)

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
    assert det_av["inicio_cierre_entradas_min"] == pytest.approx(10.0)
    assert det_av["inicio_parada_efectiva_min"] == pytest.approx(27.0)
    assert det_av["duracion_cierre_entradas_min"] == pytest.approx(47.0)
    assert det_av["duracion_parada_efectiva_min"] == pytest.approx(30.0)


def test_pausas_realmente_escalonadas_y_crn_reproducible():
    # Ambos operarios ocupados de t=130 a t=175 mientras se disparan ambas pausas (t=140 y t=165):
    # aunque las dos pausas queden pendientes al terminar en t=175, nunca deben solaparse (>1 en pausa).
    c_a = _camion_prueba(0, "IN", 123.0, setup=2.0, manip=45.0, man=5.0)  # manip [130, 175)
    c_b = _camion_prueba(1, "OUT", 123.0, setup=2.0, manip=45.0, man=5.0)  # playa [128,133) -> manip [135, 180)
    # Un camión llega durante el primer tramo de pausa diferida [175, 195): el segundo operario debe atenderlo sin esperar la pausa.
    c_c = _camion_prueba(2, "IN", 173.0, setup=2.0, manip=10.0, man=5.0)  # fin_setup en 180 -> operario libre en 180

    res_p = mod.simular_muelles(
        [c_a, c_b, c_c],
        n_in=2,
        n_out=2,
        n_operarios=2,
        plazas_espera=4,
        dias_warmup=0,
        dias_medicion=1,
        incluir_pausas=True,
    )
    assert res_p["pendientes_fin_campana"] == 0
    assert res_p["max_operarios_en_pausa_simultaneos"] == 1
    assert c_c.inicio_manip_min - c_c.fin_setup_min == pytest.approx(0.0)

    esc = mod.ESCENARIOS[1]
    ss1 = np.random.SeedSequence(mod.SEMILLA).spawn(3)
    cams_a = mod.generar_camiones_campana(
        esc,
        6,
        np.random.default_rng(ss1[0]),
        np.random.default_rng(ss1[1]),
        np.random.default_rng(ss1[2]),
    )
    ss2 = np.random.SeedSequence(mod.SEMILLA).spawn(3)
    cams_b = mod.generar_camiones_campana(
        esc,
        6,
        np.random.default_rng(ss2[0]),
        np.random.default_rng(ss2[1]),
        np.random.default_rng(ss2[2]),
    )
    assert [(c.llegada_min, c.t_manip) for c in cams_a] == [
        (c.llegada_min, c.t_manip) for c in cams_b
    ]

    entradas = mod.leer_entradas_repositorio()
    carga_res = entradas["carga_residual_agv"]
    res = mod.simular_muelles(
        cams_a,
        n_in=2,
        n_out=2,
        n_operarios=2,
        carga_s01_por_camion_min=carga_res["s01_min_por_lote_camion_out"],
        carga_s02_por_camion_min=carga_res["s02_min_por_lote_camion_in"],
        carga_aux_planta_dia_min=carga_res["carga_auxiliar_planta_min_por_jornada"],
        lotes_aux_dia=carga_res["lotes_auxiliares_planta_por_jornada"],
        plazas_espera=4,
        dias_warmup=1,
        dias_medicion=5,
        incluir_pausas=True,
    )
    assert res["pendientes_fin_campana"] == 0
    assert res["max_operarios_en_pausa_simultaneos"] == 1
    assert res["utilizacion_operarios_con_pausas_pct"] > res["utilizacion_operarios_total_pct"]


def test_visitas_cita_sin_salir_y_cola_elegible_0000():
    # c0 con cita antes de medianoche (1430) llega tarde después de las 00:00 (1450) -> visita sin salir en 00:00, cola elegible 0.
    # c1 ya atracado antes de 00:00 y c2 esperando en cola elegible en t=1440.
    c0_tardio = _camion_prueba(0, "IN", 1450.0, cita=1430.0, elegible=1450.0, manip=10.0, man=5.0)
    c1_ocupando = _camion_prueba(1, "OUT", 1420.0, cita=1420.0, elegible=1420.0, manip=30.0, man=5.0)
    c2_en_cola = _camion_prueba(2, "OUT", 1435.0, cita=1435.0, elegible=1435.0, manip=10.0, man=5.0)

    res = mod.simular_muelles(
        [c0_tardio, c1_ocupando, c2_en_cola],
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


def test_alineacion_agv_sin_l01_l03a_y_no_ic_degenerado():
    entradas = mod.leer_entradas_repositorio()
    carga_res = entradas["carga_residual_agv"]
    assert carga_res["flujos_excluidos_automatizados"] == ["L-01", "L-03A", "ciclos_5N"]
    assert carga_res["s01_min_por_jornada"] == pytest.approx(
        carga_res["s01_horas_anuales"] * 60.0 / entradas["dias_base_235"], abs=1e-2
    )
    assert carga_res["carga_auxiliar_planta_min_por_jornada"] == pytest.approx(
        carga_res["residuos_cuantificados_min_por_jornada"]
        + carga_res["reserva_w03b_consumibles_incidencias_min_por_jornada"],
        abs=1e-2,
    )

    fila_cero = {
        k: 0.0
        for k in (
            "espera_elegible_media_min",
            "espera_elegible_p95_min",
            "espera_elegible_max_min",
            "espera_total_media_min",
            "espera_total_p95_min",
            "pct_camiones_espera_gt_15_min",
            "pct_camiones_espera_gt_30_min",
            "espera_salida_apron_media_min",
            "espera_operario_media_min",
            "espera_operario_p95_min",
            "estancia_total_media_min",
            "estancia_total_p95_min",
            "cola_media_veh",
            "cola_fisica_media_veh",
            "demanda_pendiente_externa_media_veh",
            "cola_elegible_media_veh",
            "cola_p95_veh",
            "cola_p99_veh",
            "cola_elegible_p95_veh",
            "cola_max_veh",
            "cola_fisica_max_veh",
            "demanda_pendiente_externa_max_veh",
            "cola_elegible_max_veh",
            "cola_in_max_veh",
            "cola_out_max_veh",
            "camiones_desviados_externo",
            "pct_camiones_desviados_externo",
            "reintentos_externos_totales",
            "pct_tiempo_espera_fisica_llena",
            "pct_tiempo_demanda_externa",
            "pct_dias_desvio_externo",
            "pct_tiempo_overflow_2_plazas",
            "pct_tiempo_overflow_4_plazas",
            "pct_tiempo_in_gt_1_plaza",
            "pct_tiempo_out_gt_1_plaza",
            "pct_dias_cola_gt_2_plazas",
            "pct_dias_cola_gt_4_plazas",
            "pct_dias_cola_elegible_gt_2_plazas",
            "pct_dias_cola_elegible_gt_4_plazas",
            "pct_dias_desfase_24h",
            "pct_dias_cola_2300",
            "pct_dias_cola_elegible_0000",
            "cola_elegible_0000_media_veh",
            "cola_elegible_0000_max_veh",
            "pct_dias_visitas_cita_sin_salir_0000",
            "visitas_cita_sin_salir_0000_media_veh",
            "visitas_cita_sin_salir_0000_max_veh",
            "utilizacion_muelles_in_pct",
            "utilizacion_muelles_out_pct",
            "indisponibilidad_media_muelles_pct",
            "cierre_entradas_medio_muelles_pct",
            "averias_diferidas_en_ocupado",
            "utilizacion_playa_pct",
            "utilizacion_operarios_total_pct",
            "utilizacion_operarios_muelle_pct",
            "utilizacion_operarios_s01_s02_pct",
            "utilizacion_operarios_residuos_apoyo_pct",
            "utilizacion_operarios_auxiliar_pct",
            "utilizacion_operarios_con_pausas_pct",
            "max_operarios_en_pausa_simultaneos",
            "max_muelles_in_simultaneos",
            "max_muelles_out_simultaneos",
            "pico_bastidores_op_in",
            "pico_bastidores_op_out",
        )
    }
    resumen_cero = mod.resumir_replicas([dict(fila_cero) for _ in range(24)])
    m = resumen_cero["camiones_desviados_externo"]
    assert m["media"] == 0.0
    assert m["replicas_cero"] == 24
    assert m["todos_cero_observado"] is True
    assert m["ic95_degenerado_omitido"] is True
    assert m["ic95_inf"] is None
    assert m["ic95_sup"] is None
    assert m["cota_sup_95_regla_del_tres_replicas"] == pytest.approx(3.0 / 24.0)


def test_resultado_canonico_y_coherencia_u45():
    guardado = datos.load(mod.DESTINO)
    assert guardado["entradas_repositorio"] == mod.leer_entradas_repositorio()

    esp = guardado["verificacion_espacial_u45"]
    assert esp["validacion_layout_completa"] is False
    assert esp["balance_detallado_acopios_verificado"] is False
    assert esp["cribado_cinematico_salidas_4_muelles"]["area_fuera_patio_max_m2"] == 0.0
    assert esp["cribado_cinematico_salidas_4_muelles"]["profundidad_maxima_m"] == pytest.approx(
        31.5876
    )
    assert esp["cribado_cinematico_salidas_4_muelles"]["holgura_atracados_min_m"] == pytest.approx(
        2.266, abs=1e-3
    )
    assert len(esp["pendiente_validacion_cinematica"]) >= 3

    dec = guardado["decision_recomendada"]
    assert dec["muelles_totales"] == 4
    assert dec["desglose_muelles"] == {"IN": 2, "OUT": 2}
    assert dec["validacion_layout_completa"] is False
    assert dec["plazas_espera_recomendadas"] == 4
    assert dec["operarios_muelle_almacen_por_turno"] == 2
    assert dec["sin_redibujo_layout_u45"] is True
    assert dec["coherente_con_plantilla_u45_sin_cambio_bloque2"] is True

    # Conserva las 5 configuraciones (incluidas 2IN_1OUT y 1IN_2OUT) en 2 y 4 plazas físicas
    esperadas = {"1IN_1OUT", "2IN_1OUT", "1IN_2OUT", "2IN_2OUT", "3IN_3OUT"}
    for esc_id, esc_data in guardado["escenarios_estocasticos"].items():
        assert set(esc_data["configuraciones"].keys()) == esperadas
        for cfg_id, cfg in esc_data["configuraciones"].items():
            assert cfg["cola_fisica_max_veh"]["max"] <= 2, (esc_id, cfg_id)

    for esc_id, esc_data in guardado["escenarios_estocasticos_4_plazas"].items():
        assert set(esc_data["configuraciones"].keys()) == esperadas
        for cfg_id, cfg in esc_data["configuraciones"].items():
            assert cfg["cola_fisica_max_veh"]["max"] <= 4, (esc_id, cfg_id)
        cfg22 = esc_data["configuraciones"]["2IN_2OUT"]
        assert cfg22["camiones_desviados_externo"]["media"] == 0.0
        assert cfg22["camiones_desviados_externo"]["todos_cero_observado"] is True
        assert cfg22["camiones_desviados_externo"]["ic95_inf"] is None
        assert cfg22["pct_dias_cola_elegible_0000"]["media"] < 1.5, esc_id
