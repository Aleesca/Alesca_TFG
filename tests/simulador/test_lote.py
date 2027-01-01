"""Ejecución por lotes nativos en C++: equivalencia bit a bit con ``simular`` y errores."""

import numpy as np
import pytest
from ayudas_motor import paso, simular_turnos

from simulador import motor


def test_simular_lote_coincide_bit_a_bit_con_simular_solo_rng():
    rutas = {"CUL": (paso("m", 10.0, preparacion_s=4.0, lote=5),)}
    parque = {"m": 2}
    llegadas = [motor.Llegadas("CUL", 40, 6.0)]
    politica = motor.Politica(
        cv_proceso=0.15,
        cv_preparacion=0.10,
        ley=motor.LeyFallo(media_ttf_s=80.0, media_reparacion_s=15.0, sigma_reparacion=0.5),
    )

    semillas = [101, 102, 103, 104]
    esperados = [
        motor.simular(
            rutas,
            parque,
            llegadas,
            politica=politica,
            rng_ciclos=np.random.default_rng(s),
            rng_fallos=np.random.default_rng(s + 1000),
            comprobar=True,
        )
        for s in semillas
    ]
    variantes = [
        {
            "rng_ciclos": np.random.default_rng(s),
            "rng_fallos": np.random.default_rng(s + 1000),
        }
        for s in semillas
    ]
    lote = motor.simular_lote(
        rutas, parque, llegadas, variantes, hilos=4, politica=politica, comprobar=True
    )

    assert len(lote) == len(esperados)
    for res_lote, res_esp in zip(lote, esperados, strict=True):
        assert res_lote.makespan_s == res_esp.makespan_s
        assert res_lote.eventos_procesados == res_esp.eventos_procesados
        assert res_lote.fallos == res_esp.fallos
        assert res_lote.reparacion_s == res_esp.reparacion_s
        assert res_lote.proceso_s == res_esp.proceso_s
        assert res_lote.preparacion_s == res_esp.preparacion_s
        assert res_lote.salidas_piezas == res_esp.salidas_piezas


def test_simular_lote_con_variantes_estructurales_distintas():
    rutas = {"CUL": (paso("m", 10.0),)}
    parque = {"m": 1}
    llegadas = [motor.Llegadas("CUL", 15, 5.0)]
    variantes = [
        {"politica": motor.Politica()},
        {"politica": motor.Politica(fallos=(motor.FalloExplicito("m", 0, 20.0, 12.0),))},
        {"politica": motor.Politica(fallos=(motor.FalloExplicito("m", 0, 40.0, 25.0),))},
    ]
    esperados = [motor.simular(rutas, parque, llegadas, **v) for v in variantes]
    lote = motor.simular_lote(rutas, parque, llegadas, variantes, hilos=3)
    assert [r.makespan_s for r in lote] == [r.makespan_s for r in esperados]
    assert [r.reparacion_s for r in lote] == [r.reparacion_s for r in esperados]


def test_simular_lote_vacio_y_limite_eventos_propaga_error():
    rutas = {"CUL": (paso("m", 10.0),)}
    parque = {"m": 1}
    llegadas = [motor.Llegadas("CUL", 10, 5.0)]
    assert motor.simular_lote(rutas, parque, llegadas, []) == []
    with pytest.raises(RuntimeError, match="límite de eventos"):
        motor.simular_lote(
            rutas,
            parque,
            llegadas,
            [{"limite_eventos": 100}, {"limite_eventos": 2}],
            hilos=2,
        )
