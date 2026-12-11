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
) -> mod.Camion:
    return mod.Camion(
        vid=vid,
        flujo=flujo,
        familia="culata",
        cita_min=llegada if cita is None else cita,
        llegada_min=llegada,
        elegible_min=llegada if elegible is None else elegible,
        bastidores=22,
        es_sin_cita=False,
        t_setup=setup,
        t_manip=manip,
        t_cierre=cierre,
        t_man_in=man,
        t_man_out=man,
    )


def test_verificacion_determinista_y_paradas_in_out():
    verif = mod.verificar_casos_deterministas(mod.leer_entradas_repositorio())

    d0 = verif["D0_citas_base_1IN_1OUT"]
    assert d0["espera_elegible_max_min"] == pytest.approx(0.0)
    assert d0["cola_elegible_max_veh"] == 0
    assert d0["ultima_salida_min"] == pytest.approx(d0["esperado_referencia_min"])

    d1 = verif["D1_solape_y_servicio_prolongado"]
    assert d1["1IN_1OUT_4_plazas"]["camiones_desviados_externo"] == 0
    assert d1["1IN_1OUT_4_plazas"]["cola_fisica_max_veh"] <= 4
    d1_2pl = d1["1IN_1OUT_2_plazas_retencion"]
    assert d1_2pl["cola_fisica_max_veh"] == 2
    assert d1_2pl["demanda_externa_max_veh"] > 0
    assert d1_2pl["camiones_desviados_externo"] > 0
    assert d1_2pl["reintentos_externos_totales"] > 0
    assert d1_2pl["espera_elegible_max_min"] >= d1["1IN_1OUT_4_plazas"]["espera_elegible_max_min"]
    assert d1["2IN_2OUT_2_plazas"]["cola_fisica_max_veh"] <= 2
    assert d1["2IN_2OUT_2_plazas"]["camiones_desviados_externo"] == 0

    for clave_parada in ("D2_parada_aislada_8h_muelle_IN", "D2_parada_aislada_8h_muelle_OUT"):
        d2 = verif[clave_parada]
        assert d2["1IN_1OUT"]["cola_elegible_max_veh"] >= 5
        assert d2["1IN_1OUT"]["espera_elegible_max_min"] >= 450.0
        assert d2["1IN_1OUT"]["fue_diferida_por_camion_ocupado"] is True
        assert d2["1IN_1OUT"]["duracion_parada_efectiva_min"] == pytest.approx(480.0)
        assert d2["1IN_1OUT"]["duracion_cierre_entradas_min"] > d2["1IN_1OUT"]["duracion_parada_efectiva_min"]
        assert d2["2IN_2OUT"]["cola_elegible_max_veh"] == 0
        assert d2["2IN_2OUT"]["espera_elegible_max_min"] == pytest.approx(0.0)

    # Asimétricas: 2IN_1OUT absorbe parada IN pero colapsa en OUT; 1IN_2OUT hace lo inverso.
    assert verif["D2_parada_aislada_8h_muelle_IN"]["2IN_1OUT"]["cola_elegible_max_veh"] == 0
    assert verif["D2_parada_aislada_8h_muelle_OUT"]["2IN_1OUT"]["cola_elegible_max_veh"] >= 5
    assert verif["D2_parada_aislada_8h_muelle_OUT"]["1IN_2OUT"]["cola_elegible_max_veh"] == 0
    assert verif["D2_parada_aislada_8h_muelle_IN"]["1IN_2OUT"]["cola_elegible_max_veh"] >= 5


def test_retencion_y_reintento_externo_conserva_espera_original():
    cams = [_camion_prueba(i, "IN", 0.0, manip=10.0, man=5.0) for i in range(4)]
    res = mod.simular_muelles(
        cams, n_in=1, n_out=1, n_operarios=2, plazas_espera=2,
        reintento_externo_min=10.0, dias_warmup=0, dias_medicion=1, incluir_pausas=False,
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
    c0 = _camion_prueba(0, "IN", 0.0, manip=10.0, cierre=5.0, man=5.0)
    c_blk = _camion_prueba(1, "OUT", 18.0, manip=20.0, man=4.0)
    c1 = _camion_prueba(2, "IN", 22.0, manip=10.0, man=5.0)

    res = mod.simular_muelles(
        [c0, c_blk, c1], n_in=1, n_out=1, n_operarios=2, plazas_espera=2,
        dias_warmup=0, dias_medicion=1, averia_puntual=("IN", 0, 10.0, 30.0), incluir_pausas=False,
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


def test_pausas_escalonadas_y_crn_reproducible():
    c_a = _camion_prueba(0, "IN", 123.0, setup=2.0, manip=45.0, man=5.0)
    c_b = _camion_prueba(1, "OUT", 123.0, setup=2.0, manip=45.0, man=5.0)
    c_c = _camion_prueba(2, "IN", 173.0, setup=2.0, manip=10.0, man=5.0)

    res_p = mod.simular_muelles(
        [c_a, c_b, c_c], n_in=2, n_out=2, n_operarios=2, plazas_espera=4,
        dias_warmup=0, dias_medicion=1, incluir_pausas=True,
    )
    assert res_p["pendientes_fin_campana"] == 0
    assert res_p["max_operarios_en_pausa_simultaneos"] == 1
    assert c_c.inicio_manip_min - c_c.fin_setup_min == pytest.approx(0.0)

    esc = mod.ESCENARIOS[1]
    cams_a, cams_b = [
        mod.generar_camiones_campana(
            esc, 6, *[np.random.default_rng(s) for s in np.random.SeedSequence(mod.SEMILLA).spawn(3)]
        )
        for _ in range(2)
    ]
    assert [(c.llegada_min, c.t_manip) for c in cams_a] == [(c.llegada_min, c.t_manip) for c in cams_b]

    carga_res = mod.leer_entradas_repositorio()["carga_residual_agv"]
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
    c0 = _camion_prueba(0, "IN", 1450.0, cita=1430.0, elegible=1450.0, manip=10.0, man=5.0)
    c1 = _camion_prueba(1, "OUT", 1420.0, cita=1420.0, elegible=1420.0, manip=30.0, man=5.0)
    c2 = _camion_prueba(2, "OUT", 1435.0, cita=1435.0, elegible=1435.0, manip=10.0, man=5.0)

    res = mod.simular_muelles(
        [c0, c1, c2], n_in=1, n_out=1, n_operarios=2, plazas_espera=2,
        dias_warmup=0, dias_medicion=1, incluir_pausas=False,
    )
    assert res["pct_dias_cola_elegible_0000"] == pytest.approx(100.0)
    assert res["cola_elegible_0000_max_veh"] == 1
    assert res["pct_dias_visitas_cita_sin_salir_0000"] == pytest.approx(100.0)
    assert res["visitas_cita_sin_salir_0000_max_veh"] == 3


def test_alineacion_agv_y_no_ic_degenerado():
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

    fila_cero = dict.fromkeys(mod.METRICAS_RESUMEN, 0.0)
    resumen_cero = mod.resumir_replicas([dict(fila_cero) for _ in range(24)])
    m = resumen_cero["camiones_desviados_externo"]
    assert m["media"] == 0.0
    assert m["ic95_inf"] is None and m["ic95_sup"] is None
    assert m["cota_sup_95_regla_del_tres_replicas"] == pytest.approx(3.0 / 24.0)


def test_main_reutiliza_campana_y_actualiza_solo_el_informe(store, monkeypatch):
    repo, _ = store
    datos.import_repository()
    destino = repo / mod.DESTINO.relative_to(mod.ROOT)
    codigo = repo / "modelo.py"
    codigo.write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(mod, "ROOT", repo)
    monkeypatch.setattr(mod, "DESTINO", destino)
    monkeypatch.setattr(mod, "CODIGO_CAMPANA", (codigo,))
    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py"])
    monkeypatch.setattr(mod, "_imprimir_resumen", lambda resultado: None)

    entradas = {
        "dias_base_235": 235,
        "carga_residual_agv": {
            "s01_min_por_lote_camion_out": 1,
            "s02_min_por_lote_camion_in": 2,
            "carga_auxiliar_planta_min_por_jornada": 3,
            "lotes_auxiliares_planta_por_jornada": 4,
        },
        "fachada_op_in_m": 12,
        "fachada_op_out_m": 12,
        "op_in_m2": 100,
        "op_out_m2": 110,
        "cribado_salidas_cuatro_muelles": {},
        "fondo_playa_base_m": 20,
        "operarios_muelle_almacen_u45": 2,
        "sha256_fuentes": {"data/entrada.json": "1" * 64},
    }
    campanas = []

    def simular(entradas, **configuracion):
        campanas.append(configuracion)
        pico = {
            "pico_bastidores_op_in": {"max": 1},
            "pico_bastidores_op_out": {"max": 2},
        }
        return mod._componer_resultado(
            entradas,
            {
                "semilla": mod.SEMILLA,
                "horizonte_simulacion": configuracion,
                "verificacion_determinista_y_extremos": {},
                "escenarios_estocasticos": {},
                "escenarios_estocasticos_4_plazas": {
                    "S4_estres_combinado": {"configuraciones": {"2IN_2OUT": pico}}
                },
                "sensibilidades": {},
            },
        )

    monkeypatch.setattr(mod, "leer_entradas_repositorio", lambda: entradas)
    monkeypatch.setattr(mod, "ejecutar_campana", simular)
    mod.main()
    huella = datos.digest(destino)
    entradas["sha256_fuentes"]["data/entrada.json"] = "2" * 64
    mod.main()
    assert len(campanas) == 1
    assert datos.digest(destino) == huella

    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py", "--solo-imprimir"])
    entradas["op_in_m2"] = 101
    mod.main()
    assert len(campanas) == 1
    assert datos.digest(destino) == huella

    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py"])
    mod.main()
    assert len(campanas) == 1
    assert datos.load(destino)["verificacion_espacial_u45"]["playa_interior_op_in_m2"] == 101

    entradas["carga_residual_agv"]["s01_min_por_lote_camion_out"] += 1
    mod.main()
    mod.main()
    assert len(campanas) == 2
    huella_base = datos.digest(destino)
    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py", "--dias", "1"])
    mod.main()
    assert len(campanas) == 3
    assert campanas[-1]["dias_medicion"] == 1
    assert datos.digest(destino) == huella_base
    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py"])
    mod.main()
    assert len(campanas) == 3

    def simular_y_editar_informe(entradas_campana, **configuracion):
        resultado = simular(entradas_campana, **configuracion)
        entradas["op_in_m2"] = 102
        datos.save(repo / "data/encaje.json", {"superficie_m2": 102})
        return resultado

    monkeypatch.setattr(mod, "ejecutar_campana", simular_y_editar_informe)
    monkeypatch.setattr(mod.sys, "argv", ["dimensionar_muelles_des_u45.py", "--forzar"])
    mod.main()
    assert len(campanas) == 4
    assert datos.load(destino)["verificacion_espacial_u45"]["playa_interior_op_in_m2"] == 102


def test_resultado_canonico_y_coherencia_u45():
    guardado = datos.load(mod.DESTINO)
    entradas = mod.leer_entradas_repositorio()
    assert datos.mismo_resultado(
        {"entradas_repositorio": guardado["entradas_repositorio"]},
        {"entradas_repositorio": entradas},
    )

    esp = guardado["verificacion_espacial_u45"]
    assert esp["validacion_layout_completa"] is False
    assert esp["balance_detallado_acopios_verificado"] is False
    crib = esp["cribado_cinematico_salidas_4_muelles"]
    assert crib["area_fuera_patio_max_m2"] == 0.0
    assert 0.0 < crib["profundidad_maxima_m"] <= entradas["fondo_playa_base_m"]
    assert crib["holgura_atracados_min_m"] > 0.0

    dec = guardado["decision_recomendada"]
    assert dec["muelles_totales"] == 4
    assert dec["desglose_muelles"] == {"IN": 2, "OUT": 2}
    assert dec["validacion_layout_completa"] is False
    assert dec["plazas_espera_recomendadas"] == 4
    assert dec["operarios_muelle_almacen_por_turno"] == 2
    assert dec["sin_redibujo_layout_u45"] is True
    assert dec["coherente_con_plantilla_u45_sin_cambio_bloque2"] is True

    esperadas = {cfg["id"] for cfg in mod.CONFIGURACIONES_MUELLES}
    for clave, tope_plazas in (("escenarios_estocasticos", 2), ("escenarios_estocasticos_4_plazas", 4)):
        for esc_id, esc_data in guardado[clave].items():
            assert set(esc_data["configuraciones"]) == esperadas
            for cfg_id, cfg in esc_data["configuraciones"].items():
                assert cfg["cola_fisica_max_veh"]["max"] <= tope_plazas, (esc_id, cfg_id)

    for esc_id, esc_data in guardado["escenarios_estocasticos_4_plazas"].items():
        cfg22 = esc_data["configuraciones"]["2IN_2OUT"]
        assert cfg22["camiones_desviados_externo"]["media"] == 0.0
        assert cfg22["camiones_desviados_externo"]["ic95_inf"] is None
        assert cfg22["camiones_desviados_externo"]["cota_sup_95_regla_del_tres_replicas"] > 0.0
        assert cfg22["pct_dias_cola_elegible_0000"]["media"] < 1.5, esc_id
