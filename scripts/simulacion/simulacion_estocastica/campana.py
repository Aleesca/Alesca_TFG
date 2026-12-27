"""Ventana de 540 entradas por familia y parada explícita del centro de culata.

540 entradas cierran los lotes de 20, 4 y 36. La parada alcanza una unidad del
centro de culata durante la carga de modelo de ese puesto, al cumplirse la
residencia en serie de la culata; es una hipótesis, no una medición.
"""

from __future__ import annotations

from simulacion_determinista import simulacion_determinista as determinista
from simulador.motor import FalloExplicito

PIEZAS_POR_FAMILIA = 540
SEMILLA = 20261116


def llegadas_de(caso):
    """Genera las llegadas de la ventana de referencia."""
    return [
        determinista.Llegadas(familia, PIEZAS_POR_FAMILIA, caso["intervalo_s"])
        for familia in determinista.FAMILIAS
    ]


def residencia_serie_culata(caso) -> float:
    """Suma de los procesos de culata, sin colas y sin la preparación."""
    return sum(sub.proceso_s for paso in caso["rutas"]["CUL"] for sub in paso.suboperaciones)


def fallo_centro_culata(caso) -> FalloExplicito:
    """Define el fallo explícito sobre la unidad 0 de ``centro_culata``."""
    return FalloExplicito(
        "centro_culata",
        0,
        residencia_serie_culata(caso),
        caso["carga_modelo_s"]["centro_culata"],
    )
