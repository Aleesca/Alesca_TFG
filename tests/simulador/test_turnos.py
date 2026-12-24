"""Relevos, pausa de calendario y cortes de suministro."""

import pytest
from ayudas_motor import TURNO_S, colas_en, fines, paso, simular_turnos

from simulador import motor


def test_pausa_y_fin_de_serie_cierran_el_lote_que_ya_estaba_en_formacion():
    res = simular_turnos(
        {"CUL": (paso("m", 1, 2),)},
        {"m": 1},
        [motor.Llegadas("CUL", 6, 10)],
        ventana=(0, 130),
        pausa_calendario=(30, 90),
        permitir_ultima_carga_parcial=True,
    )
    assert res.fin_vaciado_pausa_s == 31
    assert fines(res) == [11, 11, 31, 101, 101, 111]


def test_la_admision_para_antes_del_cierre_para_que_la_planta_cierre_vacia():
    res = simular_turnos(
        {"CUL": (paso("a", 25, 2),)},
        {"a": 1},
        [motor.Llegadas("CUL", 8, 10)],
        ventana=(0, 300),
        pausa_calendario=(70, 200),
        antelacion_cierre_s=30,
        permitir_ultima_carga_parcial=True,
    )
    # Entran cuatro piezas hasta t=30. La quinta, prevista a los 40 s, espera a la reapertura.
    assert res.fin_vaciado_pausa_s == 60
    assert fines(res) == [35, 35, 60, 60, 235, 235, 260, 260]


def test_relevo_conserva_la_fase_activa_y_la_dotacion():
    res = simular_turnos(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0, TURNO_S - 5)],
        dotacion={"m": 1},
        tiempos_a_pie_s={("m", "m"): 1},
        ventana=(0, TURNO_S + 30),
        cortes_s=(TURNO_S + 1,),
    )
    colas = colas_en(res, TURNO_S + 1)
    assert colas["relevos"] == 1
    assert colas["personal"]["m"] == 1
    assert fines(res) == [TURNO_S + 5, TURNO_S + 16]


def test_pausa_calendario_vacia_y_rearranca_sin_perder_piezas():
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 17, 10)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g", 1, 1, 1, 12, 1),)},
        flota={"g": 1},
        plazas={"a:sal": 20, "b:ent": 20},
        ventana=(0, 300),
        pausa_calendario=(80, 140),
        # Siete piezas entran de 0 a 60 s y las diez restantes desde la reapertura:
        # el corte lleva la octava a 80 s, que es el inicio de la pausa.
        interrupcion_suministro={"CUL": [(70, 10, True)]},
        cortes_s=(1000,),
    )
    assert res.terminadas["CUL"] == 17
    assert res.en_curso == 0
    etapas = colas_en(res, 1000)["wip_etapas"]["CUL"]["etapas"]
    assert etapas[0]["entradas"] == 17
    assert etapas[1]["salidas"] == 17


def test_ultima_carga_parcial_vacia_lote_5_y_1_sin_descartar_piezas():
    res = simular_turnos(
        {
            "CUL": (paso("a", 10), paso("b", 10)),
            "TAP": (paso("c", 10), paso("d", 10)),
        },
        dict.fromkeys("abcd", 1),
        [motor.Llegadas("CUL", 17, 5), motor.Llegadas("TAP", 13, 5)],
        cadenas={
            ("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g1", 1, 1, 1, 12, 1),),
            ("TAP", 1): (motor.Tramo("c:sal", "d:ent", "g2", 1, 1, 1, 4, 1),),
        },
        flota={"g1": 1, "g2": 1},
        plazas={"a:sal": 20, "b:ent": 20, "c:sal": 20, "d:ent": 20},
        ventana=(0, 500),
        permitir_ultima_carga_parcial=True,
    )
    assert res.terminadas == {"CUL": 17, "TAP": 13, "CIG": 0}
    assert res.en_curso == 0


@pytest.mark.parametrize(
    ("cortes", "previas"),
    [
        ([(20, 20, True)], 4),
        ([(20, 10, True)], 5),
        ([(20, 10, True), (35, 10, True)], 4),
        ([(30, 30, False)], 3),
    ],
)
def test_corte_previo_a_pausa_ajusta_meta_y_completa_vaciado(cortes, previas):
    """Las llegadas desplazadas o agrupadas justo al cierre esperan a la reapertura."""
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 10, 10)],
        ventana=(0, 400),
        pausa_calendario=(60, 200),
        interrupcion_suministro={"CUL": cortes},
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 1, 5, 1),)},
        agrupacion_traslado_lab=5,
        tiempo_traslado_grupo_lab_s=5,
    )
    assert res.fin_vaciado_pausa_s is not None
    assert 60 <= res.fin_vaciado_pausa_s < 200
    assert sum(fin <= res.fin_vaciado_pausa_s for fin in fines(res)) == previas
    assert res.terminadas["CUL"] == 10


def test_cortes_de_suministro_se_encadenan_sobre_el_instante_ya_desplazado():
    con = motor.instante_con_cortes
    cortes = [(30.0, 18.0, True), (33.0, 18.0, True)]
    assert con(29.0, cortes) == 29.0
    assert con(30.0, cortes) == 66.0  # 48 cae tras el inicio del segundo corte
    assert con(50.0, [(30.0, 18.0, True), (90.0, 12.0, True)]) == 68.0
    assert con(40.0, [(30.0, 10.0, False)]) == 40.0
    assert con(35.0, [(30.0, 10.0, False)]) == 40.0


@pytest.mark.parametrize("reapertura", [200, 2 * TURNO_S])
def test_pausa_reabre_fuera_de_la_ventana_y_completa_llegadas(reapertura):
    res = simular_turnos(
        {"CUL": (paso("a", 2, 2),)},
        {"a": 1},
        [motor.Llegadas("CUL", 4, 30)],
        ventana=(0, 100),
        horizonte_s=reapertura + 100,
        pausa_calendario=(60, reapertura),
        permitir_ultima_carga_parcial=True,
    )
    assert res.terminadas["CUL"] == 4
    assert sorted(fines(res)) == [32, 32, reapertura + 32, reapertura + 32]
