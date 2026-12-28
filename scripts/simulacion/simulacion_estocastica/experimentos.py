"""Réplicas independientes con semilla común."""

from __future__ import annotations

from simulador.motor import Politica, Resultado, simular

from .muestreo import flujos_rango


def ejecutar(
    rutas,
    parque,
    llegadas,
    *,
    politica: Politica | None = None,
    semilla: int = 20261116,
    desde: int = 0,
    replicas: int = 1,
    **opciones,
) -> list[Resultado]:
    """Ejecuta las réplicas ``[desde, replicas)``, cada una con la semilla de su ordinal."""
    return [
        simular(
            rutas,
            parque,
            llegadas,
            politica=politica or Politica(),
            rng_ciclos=rng_ciclos,
            rng_fallos=rng_fallos,
            **opciones,
        )
        for rng_ciclos, rng_fallos, _ in flujos_rango(semilla, desde, replicas)
    ]
