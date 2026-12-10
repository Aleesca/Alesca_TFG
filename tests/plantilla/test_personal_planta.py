"""Verifica personal limitado sin alterar ciclos, lotes ni parque publicados."""

from dataclasses import replace
from itertools import pairwise

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.personal_planta import (
    FaseAtencion,
    MotorPersonal,
    fases_reserva,
    pico_reserva,
)


def paso(recurso="m", proceso=30, piezas=1, preparacion=0, lote=1):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion("op", proceso, preparacion, lote, "grupo"),),
    )


def test_automatico_libera_persona_y_reduccion_cambia_cuello():
    rutas = {"CUL": (paso(),)}
    fases = {
        "op": (
            FaseAtencion(20, True, "ensayo sintetico"),
            FaseAtencion(10, False, "ensayo sintetico"),
        )
    }
    fines = []
    for dotacion in (1, 2, 3):
        motor = MotorPersonal(rutas, {"m": 2}, {"m": dotacion}, fases)
        resultado = motor.correr([det.Llegadas("CUL", 24, 0)], comprobar=True)
        fines.append(resultado.makespan_s)
        assert resultado.terminadas["CUL"] == 24
        assert resultado.proceso_s["m"] == 24 * 30
        assert motor.reserva_personal_s["m"] == 480
        assert motor.espera_personal_s["m"] == (240 if dotacion == 1 else 0)
        for persona in range(dotacion):
            tramos = [t for t in motor.traza_personal if t["persona"] == persona]
            assert all(a["fin_s"] <= b["inicio_s"] for a, b in pairwise(tramos))
    assert fines == [490, 360, 360]


def test_reserva_sin_espera_repite_intervalos_de_cestas_y_preparacion():
    rutas = {"CUL": (paso(proceso=30, piezas=4, preparacion=10, lote=8),)}
    parque = {"m": 2}
    llegadas = [det.Llegadas("CUL", 16, 3)]
    esperado = det.simular(rutas, parque, llegadas, comprobar=True)
    motor = MotorPersonal(rutas, parque, parque, fases_reserva(rutas))
    obtenido = motor.correr(llegadas, comprobar=True)
    assert obtenido == esperado
    assert motor.reserva_personal_s["m"] == sum(esperado.proceso_s.values()) + sum(
        esperado.preparacion_s.values()
    )
    assert esperado.preparacion_s["m"] == 20
    assert pico_reserva(motor.traza_personal, parque) == {"m": 2}


def test_espera_de_persona_retiene_maquina_y_concilia_residencia():
    rutas = {"CUL": (paso(proceso=10),)}
    motor = MotorPersonal(rutas, {"m": 2}, {"m": 1}, fases_reserva(rutas))
    resultado = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    assert resultado.makespan_s == 20
    assert resultado.proceso_s["m"] == 20
    assert motor.espera_personal_s["m"] == 10
    assert resultado.espera_media_s["CUL"] == 0
    assert resultado.intervalos[("CUL", 1)][0][1:3] == (0, 20)


def test_rechaza_fases_incompletas_y_paradas_no_admitidas():
    rutas = {"CUL": (paso(),)}
    with pytest.raises(ValueError, match="faltan fases"):
        MotorPersonal(rutas, {"m": 1}, {"m": 1}, {})
    with pytest.raises(ValueError, match="concilian"):
        MotorPersonal(
            rutas, {"m": 1}, {"m": 1}, {"op": (FaseAtencion(31, True, "hipotesis"),)}
        )
    with pytest.raises(ValueError, match="incompleta"):
        MotorPersonal(rutas, {"m": 1}, {}, fases_reserva(rutas))
    motor = MotorPersonal(rutas, {"m": 1}, {"m": 1}, fases_reserva(rutas))
    with pytest.raises(ValueError, match="calendarios"):
        motor.correr([det.Llegadas("CUL", 1, 0)], [det.Parada("m", 0, 1)])


def test_pico_sin_falso_solape_en_relevos_de_instante():
    traza = [
        {"recurso": "m", "inicio_s": 0, "fin_s": 10},
        {"recurso": "m", "inicio_s": 10, "fin_s": 20},
    ]
    assert pico_reserva(traza, {"m": 2}) == {"m": 1}


@pytest.mark.slow
def test_referencia_completa_conserva_rutas_lotes_y_parque():
    caso = det.construir_referencia()
    rutas, parque = caso["rutas"], caso["parque"]
    llegadas = [det.Llegadas(familia, 540, caso["intervalo_s"]) for familia in rutas]
    esperado = det.simular(rutas, parque, llegadas, comprobar=True)
    motor = MotorPersonal(rutas, parque, parque, fases_reserva(rutas))
    obtenido = motor.correr(llegadas, comprobar=True)
    # La división preparación/fase cambia el redondeo de sumas flotantes.
    assert replace(obtenido, intervalos={}) == replace(esperado, intervalos={})
    assert obtenido.intervalos.keys() == esperado.intervalos.keys()
    for clave, intervalos in esperado.intervalos.items():
        for original, personal in zip(
            intervalos, obtenido.intervalos[clave], strict=True
        ):
            assert original[0] == personal[0]
            assert original[3] == personal[3]
            assert personal[1:3] == pytest.approx(original[1:3], abs=1e-8)
    assert obtenido.terminadas == {f: 540 for f in rutas}
    assert not any(motor.espera_personal_s.values())
    picos = pico_reserva(motor.traza_personal, parque)
    assert picos == {**parque, "centro_culata": 41}


def test_preparacion_compartida_entre_suboperaciones_se_conserva():
    sub = det.Suboperacion("a", 5, 10, 2, "grupo")
    rutas = {"CUL": (det.Paso("m", 1, (sub, replace(sub, id="b"))),)}
    parque = {"m": 2}
    llegadas = [det.Llegadas("CUL", 4, 0)]
    esperado = det.simular(rutas, parque, llegadas)
    obtenido = MotorPersonal(rutas, parque, parque, fases_reserva(rutas)).correr(
        llegadas
    )
    assert obtenido == esperado
