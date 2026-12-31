"""Imagen, vídeo y medida de la escena. El vídeo se graba cuadro a cuadro, sin depender de la velocidad del equipo."""

import asyncio
import contextlib
import ctypes
import json
import random
import subprocess
import tempfile
import time
from itertools import pairwise
from pathlib import Path

import carb.settings
import omni.kit.app
from omni.kit.viewport.utility import (
    capture_viewport_to_buffer,
    capture_viewport_to_file,
    get_active_viewport,
    next_viewport_frame_async,
)
from pxr import UsdGeom

from .escena import FORMAS

FPS = 30
ARRANQUE = 60  # cuadros hasta que la imagen converge por primera vez
MUESTRAS = 31
MUESTRAS_PIXEL = 128  # de la imagen de presentación, una por cuadro
ESPERA_IMAGEN = 600  # cuadros que se dan al disco
_puntero = ctypes.pythonapi.PyCapsule_GetPointer
_puntero.restype, _puntero.argtypes = ctypes.c_void_p, [ctypes.py_object, ctypes.c_char_p]


async def guardar_imagen(ruta):
    await capture_viewport_to_file(get_active_viewport(), str(ruta)).wait_for_result()
    for _ in range(ESPERA_IMAGEN):
        if Path(ruta).exists():
            return
        await omni.kit.app.get_app().next_update_async()
    raise ValueError("No se ha podido guardar la imagen")


async def guardar_presentacion(ruta):
    """Imagen con trazado de caminos. Con la escena quieta da más calidad, y en movimiento se llena de ruido."""
    ajustes = carb.settings.get_settings()
    de_paso = {"/rtx/pathtracing/totalSpp": MUESTRAS_PIXEL, "/rtx/rendermode": "PathTracing"}
    previos = {k: ajustes.get(k) for k in de_paso}
    for k, valor in de_paso.items():
        ajustes.set(k, valor)
    try:
        await next_viewport_frame_async(get_active_viewport(), MUESTRAS_PIXEL + 10)
        await guardar_imagen(ruta)
    finally:
        for k, valor in previos.items():
            ajustes.set(k, valor)


def rotulos(simulador, carpeta, desde, ancho):
    """Franja con la hora y la leyenda de la vista. La hora sale de la marca de cada fotograma."""
    desde += simulador.turno["origen_s"]
    dia, margen = ("%d/%m  ", 330) if simulador.turno["jornada"] else ("", 200)
    k = ancho / 1920
    letra = "fontfile='C\\:/Windows/Fonts/segoeui.ttf':fontcolor=0x17242b"

    def texto(archivo, contenido, x, y, tamano):
        (carpeta / archivo).write_text(contenido, "utf-8")
        ruta = (carpeta / archivo).as_posix().replace(":", "\\:")
        return f"drawtext={letra}:textfile='{ruta}':x={x * k:.0f}:y=h-{y * k:.0f}:fontsize={tamano * k:.0f}"

    filtros = [
        f"drawbox=x=0:y=ih-{54 * k:.0f}:w=iw:h={54 * k:.0f}:color=white@0.85:t=fill",
        texto("hora.txt", f"%{{pts:gmtime:{desde}:{dia}%H\\:%M\\:%S}}", 24, 42, 38),
    ]
    x, lado = margen, f"{20 * k:.0f}"
    for i, marca in enumerate(simulador.leyenda()):
        filtros.append(
            f"drawbox=x={x * k:.0f}:y=ih-{37 * k:.0f}:w={lado}:h={lado}:color=0x{marca['tono']:06x}:t=fill"
        )
        filtros.append(texto(f"leyenda{i}.txt", marca["texto"], x + 28, 40, 22))
        x += 64 + 11 * len(marca["texto"])
    return ",\n".join([*filtros, f"settb=1/{FPS}", "setpts=N:strip_fps=1", "format=yuv420p"])


class Video:
    """Fotogramas que pasan de la memoria a ffmpeg."""

    def __init__(self, simulador, ruta, velocidad, espera=1):
        self.simulador, self.velocidad, self.espera = simulador, velocidad, espera
        self.vista = get_active_viewport()
        self.ancho, self.alto = (n - n % 2 for n in self.vista.resolution)
        ruta = Path(ruta)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        self.textos = tempfile.TemporaryDirectory()
        carpeta = Path(self.textos.name)
        filtros = carpeta / "rotulos.txt"
        filtros.write_text(rotulos(simulador, carpeta, simulador.t, self.ancho), "utf-8")
        orden = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            f"{self.ancho}x{self.alto}",
        ]
        orden += ["-r", f"{FPS}/{velocidad}", "-i", "-", "-/filter:v", str(filtros), "-r", str(FPS)]
        orden += ["-c:v", "libx264", "-crf", "20", "-movflags", "+faststart", str(ruta)]
        try:
            self.ffmpeg = subprocess.Popen(
                orden, stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW
            )
        except FileNotFoundError as error:
            raise ValueError("Para grabar vídeo hace falta instalar ffmpeg") from error
        self.primero = True

    async def fotograma(self):
        await next_viewport_frame_async(self.vista, ARRANQUE if self.primero else self.espera)
        self.primero = False
        listo = asyncio.get_event_loop().create_future()

        def recibir(datos, bytes_, ancho, alto, _formato):
            direccion = _puntero(datos, None)
            filas = memoryview((ctypes.c_ubyte * bytes_).from_address(direccion)).cast("B")
            # La imagen puede tener una fila o una columna más de las pares que admite el vídeo.
            util = b"".join(
                filas[y * 4 * ancho : y * 4 * ancho + 4 * self.ancho] for y in range(self.alto)
            )
            if not listo.done():
                listo.set_result(util)

        captura = capture_viewport_to_buffer(self.vista, recibir)
        await captura.wait_for_result()
        imagen = await listo
        await asyncio.get_event_loop().run_in_executor(None, self.ffmpeg.stdin.write, imagen)

    async def cerrar(self):
        # Si ffmpeg ha terminado antes de tiempo, el fallo se conoce por su código de salida.
        with contextlib.suppress(OSError):
            self.ffmpeg.stdin.close()
        fallo = await asyncio.get_event_loop().run_in_executor(None, self.ffmpeg.wait)
        self.textos.cleanup()
        if fallo:
            raise ValueError("ffmpeg no ha podido escribir el vídeo")


async def grabar(simulador, ruta, velocidad, seguir, recorrido=False):
    """Graba desde el instante actual mientras `seguir()` lo permita o hasta el fin del turno."""
    await simulador.vaciar()
    video = Video(simulador, ruta, velocidad)
    inicio, n = simulador.t, 0
    try:
        while True:
            t = inicio + n * velocidad / FPS
            if t > simulador.turno["fin_s"] or not seguir(t):
                return n
            if recorrido:
                simulador.encuadrar(await simulador.gemelo.pedir("recorrido", t=t))
            await simulador.dibujar(t)
            await video.fotograma()
            n += 1
    finally:
        await video.cerrar()


async def grabar_turno(simulador, orden):
    """Vídeo pedido desde la línea de órdenes, con vista o con el recorrido por la planta."""
    vista = get_active_viewport()
    vista.resolution = (1920, 1080)
    recorrido = orden["vista"] == "recorrido"
    if orden.get("puesto") is not None:
        simulador.seleccion = int(orden["puesto"])
    simulador.abierta = recorrido
    simulador.ver("planta" if recorrido else orden["vista"])
    await simulador.actualizar_vista()
    simulador.mover(float(orden.get("desde", simulador.turno["inicio_s"])))
    hasta = float(orden.get("hasta", simulador.turno["fin_s"]))
    await grabar(
        simulador, orden["video"], float(orden["velocidad"]), lambda t: t <= hasta, recorrido
    )


async def _medir_piezas(simulador, instantes):
    """Triángulos que se ven de cada malla en la vista Pieza, con un puesto distinto en cada instante."""
    medidas = []
    for k, t in enumerate(instantes):
        simulador.seleccion = k * 7 % len(simulador.turno["puestos"])
        simulador.ver("pieza")
        await simulador.dibujar(t)
        await next_viewport_frame_async(get_active_viewport(), 2)
        triangulos = []
        for m in simulador.escena.mallas.values():
            prim = simulador.escena.fabric.GetPrimAtPath(
                str(simulador.escena.instancias[m["primero"]].path)
            )
            if m["rutas"][0][0] == "Pieza" and prim.GetAttribute("_worldVisibility").Get():
                triangulos.append(len(m["malla"].attributes["faceVertexCounts"].default))
        medidas.append({"t": t, "puesto": simulador.seleccion, "triangulos": triangulos})
    return medidas


async def medir_fluidez(simulador, ruta, inicio):
    """Cuenta cuadros RTX y cambios visibles del gemelo durante la reproducción normal."""
    vista = get_active_viewport()
    simulador.ver("planta")
    await simulador.dibujar(simulador.turno["inicio_s"])
    await next_viewport_frame_async(vista, 1)
    datos = {
        "carga_extension_s": time.perf_counter() - inicio,
        "resolucion": list(vista.resolution),
        "modo": carb.settings.get_settings().get("/rtx/rendermode"),
        "velocidad": simulador.velocidad,
    }
    simulador.reproducir(True)
    tarea = asyncio.create_task(simulador.bucle())
    try:
        for tramo, n in (("arranque", ARRANQUE), ("continuo", 300)):
            anterior = simulador.cuadro
            cambios = 0
            marcas = [time.perf_counter()]
            for _ in range(n):
                await next_viewport_frame_async(vista, 1)
                marcas.append(time.perf_counter())
                cambios += anterior is not simulador.cuadro
                anterior = simulador.cuadro
            if tarea.done() or not cambios:
                raise RuntimeError("La simulación no avanza durante la medida")
            duracion = marcas[-1] - marcas[0]
            lapsos = sorted(1000 * (b - a) for a, b in pairwise(marcas))
            datos[tramo] = {
                "cuadros": n,
                "fps": n / duracion,
                "cambios_s": cambios / duracion,
                "p95_ms": lapsos[n * 95 // 100 - 1],
                "max_ms": lapsos[-1],
            }
    finally:
        tarea.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await tarea
    Path(ruta).write_text(json.dumps(datos, indent=2), "utf-8")


async def medir(simulador, orden):
    """Matriz y visibilidad de cada elemento, leídas de la escena en instantes desordenados del turno."""
    simulador.detalle_completo = True
    turno, etapa = simulador.turno, simulador.escena.etapa
    fabric = simulador.escena.fabric
    azar = random.Random(45)
    largo = turno["fin_s"] - turno["inicio_s"]
    instantes = [turno["inicio_s"] + largo * azar.random() for _ in range(MUESTRAS)]
    await simulador.dibujar(instantes[0])
    escena = simulador.escena

    async def nodos_en(t):
        await simulador.dibujar(t)
        # Fabric recalcula las posiciones absolutas al dibujar.
        await next_viewport_frame_async(get_active_viewport(), 2)
        rutas = {
            m["primero"] + k: "/".join(ruta[1:-1])
            for m in escena.mallas.values()
            for k, ruta in enumerate(m["rutas"])
            if ruta[0] == "Planta"
        }
        rutas |= {i: "/".join(ruta[1:]) for i, ruta in escena.de_modelo.items()}
        nodos = {}
        for i, ruta in rutas.items():
            prim = fabric.GetPrimAtPath(str(simulador.escena.instancias[i].path))
            matriz = None
            if prim.GetAttribute("_worldVisibility").Get():
                matriz = prim.GetAttribute("omni:fabric:worldMatrix").Get()
                matriz = [matriz[f][c] for f in range(4) for c in range(4)]
            # Las mallas de un nodo se mueven juntas. Si una va por su cuenta, el nodo no vale.
            if nodos.setdefault(ruta, matriz) != matriz:
                nodos[ruta] = []
        return {ruta: matriz for ruta, matriz in nodos.items() if matriz is not None}

    medidas, huecos, juntas = {}, {}, {}
    for t in instantes:
        medidas[t] = await nodos_en(t)
        huecos[t] = escena.logistica.contenido()
        juntas[t] = escena.personajes.separacion()
    formas = {}
    caja = UsdGeom.BBoxCache(0, ["default"], useExtentsHint=False, ignoreVisibility=True)
    for i, malla in simulador.escena.mallas.items():
        rango = caja.ComputeUntransformedBound(
            etapa.GetPrimAtPath(FORMAS.AppendChild(f"_{i}"))
        ).ComputeAlignedRange()
        formas["/".join(malla["rutas"][0][1:])] = [list(rango.GetMin()), list(rango.GetMax())]
    datos = {"ejecucion": turno["ejecucion"], "nodos": medidas, "formas": formas}
    datos |= {"huecos": huecos, "sitios": escena.logistica.posiciones()}
    datos["juntas"] = juntas
    datos["piezas"] = await _medir_piezas(simulador, instantes)
    Path(orden["medir"]).write_text(json.dumps(datos, ensure_ascii=False), "utf-8")
