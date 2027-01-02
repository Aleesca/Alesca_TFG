"""Ejecución del exportador desde el bucle de Kit en Windows."""

import asyncio
import subprocess
from collections import deque


def iniciar(orden, raiz):
    return subprocess.Popen(
        orden,
        cwd=raiz,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def detener(proceso):
    # PowerShell lanza uv, que a su vez lanza Python y el motor.
    if proceso.poll() is None:
        subprocess.run(
            ["taskkill", "/PID", str(proceso.pid), "/T", "/F"],
            creationflags=subprocess.CREATE_NO_WINDOW,
            capture_output=True,
            check=False,
        )
        proceso.wait(timeout=10)


async def exportar(orden, raiz, progreso, extension=".jsonl.gz"):
    bucle = asyncio.get_running_loop()
    inicio = bucle.run_in_executor(None, iniciar, orden, raiz)

    def leer(proceso):
        salida = deque(maxlen=10)
        with proceso.stdout:
            for linea in proceso.stdout:
                salida.append(linea.strip())
                if salida[-1] in ("Simulando", "Comprimiendo") or salida[-1].startswith(
                    "Replicas "
                ):
                    bucle.call_soon_threadsafe(progreso, salida[-1])
        if proceso.wait() or not salida or not salida[-1].endswith(extension):
            raise ValueError("Error al simular. " + " ".join(salida)[-350:])
        return salida[-1]

    try:
        proceso = await asyncio.shield(inicio)
        return await bucle.run_in_executor(None, leer, proceso)
    except asyncio.CancelledError:
        await bucle.run_in_executor(None, detener, await inicio)
        raise
