"""Procesos en paralelo para los cálculos largos, solo en los núcleos de rendimiento."""

import ctypes
import os
from concurrent.futures import ProcessPoolExecutor

PROCESOS_MAX = 8


def limite_procesos() -> int:
    """Procesos efectivos, acotados por ``TFG_PROCESOS_MAX`` y ``PROCESOS_MAX``."""
    valor = os.environ.get("TFG_PROCESOS_MAX")
    if not valor:
        return PROCESOS_MAX
    return max(1, min(PROCESOS_MAX, int(valor)))


def _fijar_nucleos():
    """En Windows limita el proceso a un hilo de cada núcleo rápido; en otros sistemas no hace nada."""
    if os.name != "nt":
        return
    kernel = ctypes.WinDLL("kernel32")
    largo = ctypes.c_ulong()
    kernel.GetSystemCpuSetInformation(None, 0, ctypes.byref(largo), None, 0)
    memoria = ctypes.create_string_buffer(largo.value)
    kernel.GetSystemCpuSetInformation(memoria, largo, ctypes.byref(largo), None, 0)
    # Registros de 32 bytes: hilo lógico en el 14, núcleo en el 15 y clase de rendimiento en el 18.
    registros = [memoria.raw[i : i + 32] for i in range(0, largo.value, 32)]
    rapida = max(r[18] for r in registros)
    hilos = {r[15]: r[14] for r in registros if r[18] == rapida}
    mascara = sum(1 << hilo for hilo in hilos.values())
    kernel.SetProcessAffinityMask(ctypes.c_void_p(-1), ctypes.c_size_t(mascara))


def abrir():
    """Grupo de hasta ``PROCESOS_MAX`` procesos (o el cupo de ``TFG_PROCESOS_MAX``)."""
    return ProcessPoolExecutor(limite_procesos(), initializer=_fijar_nucleos)


def mapear(funcion, tareas):
    """Resultados en el orden de ``tareas``."""
    with abrir() as pool:
        return list(pool.map(funcion, tareas))
