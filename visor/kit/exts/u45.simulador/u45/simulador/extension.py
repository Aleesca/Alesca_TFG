"""Arranque de la aplicación. Sin ventana, graba un vídeo o mide la escena y termina."""

import asyncio
import traceback

import carb
import carb.settings
import omni.ext
import omni.kit.app

from .captura import grabar_turno, medir
from .interfaz import Interfaz
from .simulador import Simulador


class SimuladorU45(omni.ext.IExt):
    def on_startup(self, _):
        self.simulador = Simulador()
        self.interfaz = None
        self.tarea = asyncio.ensure_future(self._arrancar())

    async def _arrancar(self):
        orden = carb.settings.get_settings().get("/u45") or {}
        sin_ventana = "medir" in orden or "video" in orden
        codigo = 1
        try:
            # La ventana gráfica se crea en los primeros cuadros.
            for _ in range(5):
                await omni.kit.app.get_app().next_update_async()
            await self.simulador.abrir()
            if "medir" in orden:
                await medir(self.simulador, orden)
            elif "video" in orden:
                await grabar_turno(self.simulador, orden)
            else:
                self.interfaz = Interfaz(self.simulador)
                await self.simulador.bucle()
            codigo = 0
        except asyncio.CancelledError:
            return
        except Exception:  # noqa: BLE001 - sin ventana, Kit se quedaría abierto con cualquier fallo
            carb.log_error(traceback.format_exc())
        finally:
            if sin_ventana:
                omni.kit.app.get_app().post_quit(codigo)

    def on_shutdown(self):
        self.tarea.cancel()
        if self.interfaz:
            self.interfaz.cerrar()
        self.simulador.cerrar()
