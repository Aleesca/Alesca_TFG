"""Caché local de réplicas por huella exacta en ``build/cache-des/``."""

import numpy as np
import pytest
from ayudas_motor import paso, simular_turnos

from simulador import motor


def _caso_base(semilla=42, **extras):
    rutas = {"CUL": (paso("m", 10.0, preparacion_s=4.0, lote=5),)}
    parque = {"m": 2}
    llegadas = [motor.Llegadas("CUL", 30, 6.0)]
    politica = extras.pop(
        "politica",
        motor.Politica(
            cv_proceso=0.15,
            ley=motor.LeyFallo(media_ttf_s=80.0, media_reparacion_s=15.0, sigma_reparacion=0.5),
        ),
    )
    return (
        rutas,
        parque,
        llegadas,
        {
            "politica": politica,
            "rng_ciclos": np.random.default_rng(semilla),
            "rng_fallos": np.random.default_rng(semilla + 1000),
            **extras,
        },
    )


def test_cache_reutiliza_replica_identica_sin_recalcular(tmp_path, monkeypatch):
    monkeypatch.setenv("TFG_CACHE_DES_DIR", str(tmp_path))
    rutas, parque, llegadas, kw = _caso_base(semilla=77)
    res1 = motor.simular(rutas, parque, llegadas, usar_cache=True, **kw)
    archivos = list(tmp_path.rglob("*.f64"))
    assert len(archivos) == 1

    # Si intentase volver a C++, fallaría.
    def prohibido():
        raise AssertionError("No debería invocar el núcleo C++ en un acierto de caché")

    monkeypatch.setattr(motor, "_biblioteca", prohibido)
    _, _, _, kw2 = _caso_base(semilla=77)
    res2 = motor.simular(rutas, parque, llegadas, usar_cache=True, **kw2)
    assert res2.makespan_s == res1.makespan_s
    assert res2.eventos_procesados == res1.eventos_procesados
    assert res2.salidas_piezas == res1.salidas_piezas
    assert res2.fallos == res1.fallos


def test_cache_invalida_al_cambiar_parametros_o_codigo(tmp_path, monkeypatch):
    monkeypatch.setenv("TFG_CACHE_DES_DIR", str(tmp_path))

    def clave_de(**cambios):
        rutas, parque, llegadas, kw = _caso_base(**cambios)
        o = motor.Opciones(**kw)
        grupos = motor._validar(rutas, parque, tuple(llegadas), o)
        caso = motor._Caso(rutas, parque, tuple(llegadas), grupos, o)
        return motor._clave_cache(np.array(caso.datos, dtype=np.float64), caso.sorteos)

    base = clave_de(semilla=10)
    assert clave_de(semilla=11) != base
    assert clave_de(semilla=10, reposicion_herramienta={"m": (10, 5.0)}) != base
    assert (
        clave_de(
            semilla=10,
            politica=motor.Politica(
                cv_proceso=0.15,
                ley=motor.LeyFallo(media_ttf_s=79.0, media_reparacion_s=15.0, sigma_reparacion=0.5),
            ),
        )
        != base
    )
    assert clave_de(semilla=10, registrar_eventos=True) != base

    monkeypatch.setattr(motor, "_huella_nucleo", lambda: "0" * 64)
    assert clave_de(semilla=10) != base


def test_cache_desactivable_por_entorno_y_argumento(tmp_path, monkeypatch):
    monkeypatch.setenv("TFG_CACHE_DES_DIR", str(tmp_path))
    monkeypatch.setenv("TFG_CACHE_DES", "0")
    rutas, parque, llegadas, kw = _caso_base(semilla=99)
    motor.simular(rutas, parque, llegadas, usar_cache=True, **kw)
    assert list(tmp_path.rglob("*.f64")) == []

    monkeypatch.delenv("TFG_CACHE_DES")
    _, _, _, kw2 = _caso_base(semilla=99)
    motor.simular(rutas, parque, llegadas, usar_cache=False, **kw2)
    assert list(tmp_path.rglob("*.f64")) == []


def test_simular_lote_reutiliza_aciertos_parciales_de_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("TFG_CACHE_DES_DIR", str(tmp_path))
    rutas, parque, llegadas, kw0 = _caso_base(semilla=201)
    politica = kw0["politica"]
    # Precarga semilla 201 en caché
    res_201 = motor.simular(rutas, parque, llegadas, usar_cache=True, **kw0)

    llamadas_lote = []
    orig_ejecutar_lote = motor._ejecutar_lote

    def espia(arrays, sorteos_lista, hilos, claves_cache=()):
        llamadas_lote.append(len(arrays))
        return orig_ejecutar_lote(arrays, sorteos_lista, hilos, claves_cache)

    monkeypatch.setattr(motor, "_ejecutar_lote", espia)
    variantes = [
        {"rng_ciclos": np.random.default_rng(s), "rng_fallos": np.random.default_rng(s + 1000)}
        for s in (201, 202)
    ]
    res_lote = motor.simular_lote(
        rutas, parque, llegadas, variantes, hilos=2, usar_cache=True, politica=politica
    )
    assert llamadas_lote == [1]  # Solo calculó la semilla 202; 201 vino de caché.
    assert res_lote[0].makespan_s == res_201.makespan_s
    assert res_lote[0].salidas_piezas == res_201.salidas_piezas
