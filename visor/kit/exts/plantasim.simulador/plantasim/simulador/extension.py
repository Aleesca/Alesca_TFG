"""Arranque de la aplicación. Sin ventana, graba un vídeo o mide la escena y termina."""

import asyncio
import time
import traceback

import carb
import carb.settings
import omni.ext
import omni.kit.app

from .captura import grabar_turno, medir, medir_fluidez
from .gemelo import RECURSOS
from .interfaz import Interfaz
from .marco import oscurecer
from .simulador import Simulador


class PlantaSim(omni.ext.IExt):
    def on_startup(self, _):
        self.inicio = time.perf_counter()
        self.simulador = Simulador()
        self.interfaz = None
        self.tarea = asyncio.ensure_future(self._arrancar())

    async def _arrancar(self):
        orden = carb.settings.get_settings().get("/plantasim") or {}
        try:
            # La ventana gráfica se crea en los primeros cuadros.
            for _ in range(5):
                await omni.kit.app.get_app().next_update_async()
            oscurecer()
            await self.simulador.abrir(orden.get("archivo") or RECURSOS / "jornada.jsonl.gz")
            if "fluidez" in orden:
                await medir_fluidez(self.simulador, orden["fluidez"], self.inicio)
            elif "medir" in orden:
                await medir(self.simulador, orden)
            elif "video" in orden:
                await grabar_turno(self.simulador, orden)
            else:
                self.interfaz = Interfaz(self.simulador)
                await self.simulador.bucle()
            omni.kit.app.get_app().post_quit(0)
        except Exception:  # noqa: BLE001 - Kit se quedaría abierto y parado con cualquier fallo
            carb.log_error(traceback.format_exc())
            omni.kit.app.get_app().post_quit(1)

    def on_shutdown(self):
        self.tarea.cancel()
        if self.interfaz:
            self.interfaz.cerrar()
        self.simulador.cerrar()
