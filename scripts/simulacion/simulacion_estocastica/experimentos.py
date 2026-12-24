"""Réplicas independientes con semilla común."""

from __future__ import annotations

from simulador.motor import (
    LIMITE_EVENTOS_DEFECTO,
    Politica,
    Resultado,
    simular,
)

from .escenarios import validate_run_limits
from .muestreo import flujos_rango


def ejecutar(
    rutas,
    parque,
    llegadas,
    *,
    cola_max=None,
    politica: Politica | None = None,
    horizonte_s: float | None = None,
    semilla: int = 20261116,
    desde: int = 0,
    replicas: int = 1,
    comprobar: bool = False,
    limite_eventos: int = LIMITE_EVENTOS_DEFECTO,
    **opciones_motor,
) -> list[Resultado]:
    """Ejecuta las réplicas ``[desde, replicas)``, cada una con la semilla de su ordinal."""
    if not llegadas:
        raise ValueError("llegadas")
    validate_run_limits(
        replicas=replicas,
        piezas=sum(llegada.piezas for llegada in llegadas),
        horizonte_s=horizonte_s,
        limite_eventos=limite_eventos,
    )
    return [
        simular(
            rutas,
            parque,
            llegadas,
            politica=politica or Politica(),
            cola_max=cola_max,
            rng_ciclos=rng_ciclos,
            rng_fallos=rng_fallos,
            horizonte_s=horizonte_s,
            comprobar=comprobar,
            limite_eventos=limite_eventos,
            **opciones_motor,
        )
        for rng_ciclos, rng_fallos, _ in flujos_rango(semilla, desde, replicas)
    ]
