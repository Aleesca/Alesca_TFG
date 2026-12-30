"""Conversación con `gemelo.mjs`, el proceso de Node que calcula cada instante del turno."""

import asyncio
import json
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[6]
RECURSOS = RAIZ / "build/plantasim/recursos"


class Gemelo:
    def __init__(self):
        self.proceso = subprocess.Popen(
            ["node", str(RAIZ / "visor/gemelo.mjs")],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        # Un solo hilo: las respuestas llegan en el orden de las peticiones.
        self.hilo = ThreadPoolExecutor(1)

    def _leer(self, n):
        datos = self.proceso.stdout.read(n)
        if len(datos) != n:
            raise EOFError
        return datos

    def _pedir(self, orden, datos):
        try:
            self.proceso.stdin.write(json.dumps({"orden": orden, **datos}).encode() + b"\n")
            self.proceso.stdin.flush()
            cabecera, binario = struct.unpack("<II", self._leer(8))
            texto, bloque = self._leer(cabecera), self._leer(binario)
        except (OSError, EOFError) as error:
            raise ValueError(
                "El cálculo de la planta se ha detenido. Vuelve a abrir la aplicación."
            ) from error

        def vector(d):
            return np.frombuffer(bloque, d["$"], d["n"], d["byte"]) if "$" in d else d

        respuesta = json.loads(texto, object_hook=vector)
        if "error" in respuesta:
            raise ValueError(respuesta["error"])
        return respuesta

    def pedir(self, orden, **datos):
        # Kit avanza asyncio una vez por ciclo: con una corrutina, la respuesta esperaría otro más.
        return asyncio.get_event_loop().run_in_executor(self.hilo, self._pedir, orden, datos)

    def cerrar(self):
        # Node no guarda nada, y puede estar a medias de una respuesta que ya nadie lee.
        self.proceso.terminate()
        self.hilo.shutdown(wait=False)
