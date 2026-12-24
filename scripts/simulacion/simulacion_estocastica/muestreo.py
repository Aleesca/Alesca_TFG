"""Muestreo reproducible con ``numpy.random.Generator``.

NumPy 2.5.3 ya está en el entorno bloqueado. No se añaden SimPy, salabim ni
SciPy. Cada réplica recibe flujos hijos de una ``SeedSequence`` para ciclo,
fallo y transporte, de modo que un fenómeno no desplace al otro.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np


def flujos(semilla: int, replicas: int):
    """Devuelve, por réplica, generadores de ciclo, fallo y transporte."""
    return flujos_rango(semilla, 0, replicas)


def flujos_rango(semilla: int, desde: int, hasta: int):
    """Devuelve generadores de ciclo, fallo y transporte para el rango [desde, hasta)."""
    if isinstance(semilla, bool) or not isinstance(semilla, int) or semilla < 0:
        raise ValueError("semilla")
    if (
        isinstance(desde, bool)
        or not isinstance(desde, int)
        or isinstance(hasta, bool)
        or not isinstance(hasta, int)
        or not 0 <= desde <= hasta
    ):
        raise ValueError("rango")

    def _generar():
        hijos = np.random.SeedSequence(semilla).spawn(hasta)[desde:]
        for hijo in hijos:
            ciclo, fallo, transporte = hijo.spawn(3)
            yield (
                np.random.default_rng(ciclo),
                np.random.default_rng(fallo),
                np.random.default_rng(transporte),
            )

    return _generar()


def duracion(rng, media: float, cv: float) -> float:
    """Lognormal de media ``media`` y coeficiente ``cv``.

    Con ``cv`` nulo o media nula devuelve la media y no consume el generador.
    Así el caso determinista repite los tiempos publicados.
    """
    if media < 0 or cv < 0:
        raise ValueError("duracion")
    if media == 0 or cv == 0:
        return media
    centro, sigma = _parametros_lognormales(media, cv)
    return float(rng.lognormal(centro, sigma))


@lru_cache(maxsize=256)
def _parametros_lognormales(media: float, cv: float) -> tuple[float, float]:
    """Comparte los parámetros de operaciones repetidas, nunca el valor sorteado."""
    varianza = math.log1p(cv * cv)
    centro = math.log(media) - 0.5 * varianza
    return centro, math.sqrt(varianza)
