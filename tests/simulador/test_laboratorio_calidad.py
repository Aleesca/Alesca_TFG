"""Laboratorio, retención de fin de línea, desecho y retornos de calidad."""

from ayudas_motor import fines, paso, simular_turnos

from simulador import motor


def test_el_corte_de_aire_permite_trasladar_muestras_y_reanuda_la_cmm_al_volver():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 1, 0)],
        ventana=(0, 100),
        corte_electrico=(5, 50),
        corte_cmm=True,
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 1, 5, 1),)},
        tiempo_traslado_grupo_lab_s=20,
    )
    assert fines(res) == [60]
    assert res.trabajo_tecnico_lab_s == 21


def test_traslado_incompleto_se_libera_durante_el_vaciado():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 3, 20)],
        ventana=(0, 100),
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 1, 5, 1),)},
        agrupacion_traslado_lab=4,
        tiempo_traslado_grupo_lab_s=10,
    )
    assert res.terminadas["CUL"] == 3
    assert res.viajes_lab == 1
    assert not any(res.pendiente.values())
    assert max(fines(res)) < 130


def test_el_tecnico_lleva_las_muestras_y_no_ensaya_mientras_tanto():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"a": 2},
        ventana=(0, 100),
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 1, 5, 5),)},
        tiempo_traslado_grupo_lab_s=30,
    )
    # Recoge la primera muestra (10-40), la ensaya (40-45) y vuelve a por la otra (45-75).
    assert fines(res) == [45, 80]
    assert res.trabajo_tecnico_lab_s == 70


def test_auditoria_final_bloquea_descarga_y_separa_desechos_del_balance():
    res = simular_turnos(
        {"TAP": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("TAP", 4, 10)],
        ventana=(0, 100),
        auditorias={("TAP", 1): (motor.Auditoria("CMM", 1, 30, 1),)},
        agrupacion_traslado_lab=4,
        retencion_max={"TAP": 1},
        desecho_cada={"TAP": 2},
    )
    assert res.pico_retencion["TAP"] == 1
    assert res.bloqueo_retencion_s["TAP"] > 0
    assert res.terminadas["TAP"] == 4
    assert res.desechadas_al_corte["TAP"] == 1
    assert res.desechadas_por_familia["TAP"] == 2


def test_retrabajos_respetan_la_cola_maxima_con_piezas_en_vuelo():
    res = simular_turnos(
        {"CUL": (paso("a", 5), paso("b", 50), paso("c", 1))},
        {"a": 1, "b": 1, "c": 1},
        [motor.Llegadas("CUL", 8, 0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g", 1, 30, 1, 0, 0),)},
        flota={"g": 1},
        cola_max={"b": 1},
        ventana=(0, 5000),
        retornos_calidad=(motor.RetornoCalidad("CUL", 2, 1, 2, 1.0, 0.0),),
    )
    assert res.terminadas["CUL"] == 8
    assert sum(res.retrabajos_por_puerta.values()) == 4
    # Una pieza en vuelo de más acabaría esperando junto a otra delante de 'b'.
    assert res.pico_cola_recurso["b"] <= 1


def test_un_lote_que_espera_para_descargar_se_cuenta_una_vez_en_la_puerta():
    res = simular_turnos(
        {"CUL": (paso("lavadora", 5, piezas=2), paso("banco", 100))},
        {"lavadora": 1, "banco": 1},
        [motor.Llegadas("CUL", 8, 0)],
        cadenas={("CUL", 1): (motor.Tramo("s", "e", "g", 2, 1, 1, 0, 0),)},
        flota={"g": 1},
        plazas={"s": 2, "e": 2},
        ventana=(0, 5000),
        retornos_calidad=(motor.RetornoCalidad("CUL", 1, 0, 5, 20.0, por_lote=True),),
    )
    # Son cuatro lotes y solo volvería el quinto.
    assert res.terminadas["CUL"] == 8
    assert sum(res.bloqueo_s.values()) > 0
    assert not sum(res.retrabajos_por_puerta.values())


def test_el_lote_apartado_repite_entero_sin_mezclarse_con_el_que_se_forma():
    res = simular_turnos(
        {"CUL": (paso("lavadora", 5, piezas=4), paso("banco", 0.001))},
        {"lavadora": 1, "banco": 4},
        [motor.Llegadas("CUL", 8, 10)],
        ventana=(0, 1000),
        retornos_calidad=(motor.RetornoCalidad("CUL", 1, 0, 1, 20.0, por_lote=True),),
    )
    # El primer lote sale a los 35 s y vuelve a los 55, cuando ya esperan dos piezas del segundo,
    # que se completa a los 70.
    assert [round(t) for t in fines(res)] == [60] * 4 + [100] * 4


def test_rechazo_se_clasifica_antes_de_la_salida_fisica():
    r = simular_turnos(
        {"TAP": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("TAP", 1, 10)],
        cadenas={("TAP", 1): (motor.Tramo("o", "d", "g", 1, 20, 1, 1, 1),)},
        flota={"g": 1},
        ventana=(0, 60),
        cortes_s=[15],
        desecho_cada={"TAP": 1},
        registrar_eventos=True,
    )
    (e,) = r.eventos["clasificaciones"]
    assert e["rechazo"] and e["clasificacion_s"] == 10
    assert r.instantaneas_cortes[0].wip_por_familia["TAP"] == 1
    assert r.salidas_piezas["TAP"][0][2] > 15
