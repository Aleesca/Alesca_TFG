"""Procesos en paralelo para los cálculos largos, solo en los núcleos de rendimiento."""

import os
from concurrent.futures import ProcessPoolExecutor

from simulador.motor import fijar_nucleos_rendimiento as _fijar_nucleos

PROCESOS_MAX = 8


def limite_procesos() -> int:
    """Procesos efectivos, acotados por ``TFG_PROCESOS_MAX`` y ``PROCESOS_MAX``."""
    valor = os.environ.get("TFG_PROCESOS_MAX")
    return max(1, min(PROCESOS_MAX, int(valor))) if valor else PROCESOS_MAX


def abrir():
    """Grupo de hasta ``PROCESOS_MAX`` procesos (o el cupo de ``TFG_PROCESOS_MAX``)."""
    return ProcessPoolExecutor(limite_procesos(), initializer=_fijar_nucleos)


def mapear(funcion, tareas):
    """Resultados en el orden de ``tareas``."""
    with abrir() as pool:
        return list(pool.map(funcion, tareas))
