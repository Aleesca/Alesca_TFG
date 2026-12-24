"""Traslados entre pasos, plazas, flota y límites de cola."""

import pytest
from ayudas_motor import colas_en, fines, paso, simular_turnos

from simulador import motor


@pytest.mark.parametrize("traslado", [0, 5])
def test_ultimo_lote_espera_a_la_transferencia_completa(traslado):
    res = simular_turnos(
        {"CUL": (paso("a", 1, 2), paso("b", 3, 4))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cortes_s=(2,),
        traslados={("CUL", 1): traslado},
        ventana=(0, 50),
        permitir_ultima_carga_parcial=True,
    )
    assert res.terminadas["CUL"] == 2
    assert fines(res) == [4 + traslado] * 2
    wip = colas_en(res, 2)["wip_etapas"]["CUL"]["etapas"][1]
    assert wip["wip_total"] == 2
    assert wip["en_vuelo"] == (2 if traslado else 0)


def test_reserva_en_vuelo_impide_segundo_viaje_hasta_consumo():
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={("CUL", 1): (motor.Tramo("origen", "entrada", "g", 1, 5, 1, 1, 1),)},
        flota={"g": 2},
        plazas={"entrada": 1},
        ventana=(0, 50),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 2
    assert res.manutencion["pico_reservado"]["entrada"] == 1
    assert res.manutencion["tramos"][("CUL", 1, 0)]["sin_destino_s"] == 6


def test_fases_y_fallo_conservan_piezas_en_transporte():
    res = motor.simular(
        {"CUL": (paso("a", 4), paso("b", 3))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("a", 0, 1, 2),)),
        cadenas={("CUL", 1): (motor.Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1),)},
        flota={"g": 1},
        plazas={"salida": 1, "entrada": 1},
        ventana=(0, 40),
        dotacion={"a": 1, "b": 1},
        fases={
            "a": (motor.FaseAtencion(4, True, "ensayo"),),
            "b": (motor.FaseAtencion(3, False, "ensayo"),),
        },
        comprobar=True,
    )
    assert res.fallos == 1
    assert res.terminadas["CUL"] == 2
    assert res.en_curso == 0


def test_enfriamiento_retiene_plaza_sin_retener_medio():
    tramo = motor.Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1, espera_destino_s=10)
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={("CUL", 1): (tramo,)},
        flota={"g": 1},
        plazas={"entrada": 1},
        ventana=(0, 30),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 2
    assert res.manutencion["flota_ocupacion_s"]["g"] == 8
    assert res.manutencion["tramos"][("CUL", 1, 0)]["sin_destino_s"] > 0


def test_una_carga_incompleta_sale_al_agotar_su_espera():
    # Una avería corta el suministro tras dos piezas y el horno pide lotes de cuatro.
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("horno", 100, piezas=4))},
        {"a": 1, "horno": 1},
        [motor.Llegadas("CUL", 6, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("a", 0, 20, 5000),)),
        cadenas={("CUL", 1): (motor.Tramo("s", "e", "g", 4, 5, 5, 0, 0),)},
        flota={"g": 1},
        plazas={"s": 8, "e": 4},
        espera_carga_max_s={("CUL", 1): 50},
        ventana=(0, 10_000),
    )
    # La primera pieza espera desde t=10: sale a los 60 s, llega a los 65 y no espera a más.
    assert fines(res)[:2] == [165, 165]
    assert fines(res)[2:] == [5065 + 100] * 4


def test_plaza_finita_bloquea_salida():
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "ent", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1},
        plazas={"a:sal": 1},
        nodos_medidos=("a:sal",),
        ventana=(0, 1000),
    )
    assert res.terminadas["CUL"] == 5
    assert res.pico_nodos_medidos["a:sal"] == 1
    assert res.bloqueo_s["a"] > 0


def test_cola_finita_propaga_bloqueo_sin_rebasar_limite():
    res = simular_turnos(
        {"CUL": (paso("a", 5), paso("b", 50))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g", 1, 1, 1, 0, 0),)},
        flota={"g": 1},
        cola_max={"b": 1},
        ventana=(0, 500),
    )
    assert res.terminadas["CUL"] == 5
    assert res.pico_cola_recurso["b"] <= 1
    assert res.bloqueo_s["a"] > 0
