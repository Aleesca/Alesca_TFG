"""Muestreo reproducible con ``numpy.random.Generator``.

NumPy 2.5.3 ya está en el entorno bloqueado. No se añaden SimPy, salabim ni
SciPy. Cada réplica recibe flujos hijos de una ``SeedSequence`` para ciclo,
fallo y transporte, de modo que un fenómeno no desplace al otro.
"""

from __future__ import annotations

import math

import numpy as np

from .escenarios import Politica


def flujos(semilla: int, replicas: int):
    """Devuelve, por réplica, generadores de ciclo, fallo y transporte."""
    if semilla < 0 or isinstance(semilla, bool):
        raise ValueError("semilla")
    hijos = np.random.SeedSequence(semilla).spawn(replicas)
    for hijo in hijos:
        ciclo, fallo, transporte = hijo.spawn(3)
        yield (
            np.random.default_rng(ciclo),
            np.random.default_rng(fallo),
            np.random.default_rng(transporte),
        )


def duracion(rng, media: float, cv: float) -> float:
    """Lognormal de media ``media`` y coeficiente ``cv``.

    Con ``cv`` nulo o media nula devuelve la media y no consume el generador.
    Así el caso determinista repite los tiempos publicados.
    """
    if media < 0 or cv < 0:
        raise ValueError("duracion")
    if media == 0 or cv == 0:
        return media
    varianza = math.log1p(cv * cv)
    centro = math.log(media) - 0.5 * varianza
    return float(rng.lognormal(centro, math.sqrt(varianza)))


def exponencial(rng, media: float) -> float:
    if not media > 0:
        raise ValueError("media")
    return float(rng.exponential(media))


def exige_ciclo(politica: Politica, rng) -> None:
    if (politica.cv_proceso or politica.cv_preparacion) and rng is None:
        raise ValueError("falta el generador de ciclo")


def exige_fallo(politica: Politica, rng) -> None:
    if politica.ley is not None and rng is None:
        raise ValueError("falta el generador de fallo")
