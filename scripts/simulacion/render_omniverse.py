"""Kit con `--exec`. Abre la escena USD, mide los nodos móviles y guarda imágenes o fotogramas."""

import argparse
import asyncio
import json
import sys
import traceback
from pathlib import Path

import carb
import omni.kit.app
import omni.timeline
import omni.usd
from omni.kit.capture.viewport import CaptureExtension, CaptureOptions, CaptureRangeType
from omni.kit.viewport.utility import (
    capture_viewport_to_file,
    get_active_viewport,
    next_viewport_frame_async,
)
from pxr import UsdGeom

ESPERA_IMAGEN = 60  # cuadros de la aplicación para que converja la imagen fija
MUESTRAS = 30


async def cuadros(n):
    for _ in range(n):
        await omni.kit.app.get_app().next_update_async()


def medir(etapa):
    """Matriz local de cada nodo de máquina, nula si está oculto, en instantes de todo el tramo."""
    datos = etapa.GetRootLayer().customLayerData
    fin = int(etapa.GetEndTimeCode())
    codigos = sorted({round(fin * i / MUESTRAS) for i in range(MUESTRAS + 1)})
    medidas = {}
    for codigo in codigos:
        nodos = medidas[codigo] = {}
        grupos = [etapa.GetPrimAtPath(f"/U45/_{g}").GetChildren() for g in ("Puestos", "Personal")]
        for puesto in (*grupos[0], *grupos[1]):
            for equipo in puesto.GetChildren():
                for nodo in (equipo, *equipo.GetChildren()):
                    if not nodo.IsA(UsdGeom.Xform):
                        continue
                    x = UsdGeom.Xformable(nodo)
                    visible = UsdGeom.Imageable(nodo).ComputeVisibility(codigo) != "invisible"
                    m = x.GetLocalTransformation(codigo)
                    ruta = "/".join(
                        p.GetMetadata("displayName") or p.GetName()
                        for p in ((puesto, equipo) if nodo == equipo else (puesto, equipo, nodo))
                    )
                    nodos[ruta] = [v for fila in m for v in fila] if visible else None
    # Las formas están ocultas en la escena; aquí interesa su tamaño en reposo.
    caja = UsdGeom.BBoxCache(0, ["default"], useExtentsHint=False, ignoreVisibility=True)
    cotas = {}
    for forma in etapa.GetPrimAtPath("/U45/Formas").GetChildren():
        rango = caja.ComputeUntransformedBound(forma).ComputeAlignedRange()
        cotas[forma.GetName()] = list(rango.GetSize())
    return {"escena": datos, "nodos": medidas, "cotas_mm": cotas}


async def ejecutar(args):
    contexto = omni.usd.get_context()
    ok, error = await contexto.open_stage_async(str(Path(args.escena).resolve()))
    if not ok:
        raise RuntimeError(error)
    etapa = contexto.get_stage()
    vista = get_active_viewport()
    vista.resolution = (args.ancho, args.ancho * 9 // 16)
    vista.camera_path = args.camara
    salida = Path(args.salida).resolve()
    salida.parent.mkdir(parents=True, exist_ok=True)
    if args.medir:
        salida.write_text(json.dumps(medir(etapa), ensure_ascii=False), "utf-8")
        return
    await cuadros(30)
    if args.codigos:
        reloj = omni.timeline.get_timeline_interface()
        for codigo in args.codigos:
            reloj.set_current_time(codigo / etapa.GetTimeCodesPerSecond())
            # Cuenta los cuadros dibujados: durante la carga, la aplicación avanza sin dibujar.
            await next_viewport_frame_async(vista, ESPERA_IMAGEN)
            archivo = salida.with_name(f"{salida.stem}_{codigo}.png")
            archivo.unlink(missing_ok=True)
            await capture_viewport_to_file(vista, str(archivo)).wait_for_result()
            while not archivo.exists():
                await cuadros(1)
        return
    opciones = CaptureOptions()
    opciones.camera = args.camara
    opciones.range_type = CaptureRangeType.FRAMES
    opciones.fps = int(etapa.GetTimeCodesPerSecond())
    opciones.start_frame = args.desde
    opciones.end_frame = int(etapa.GetEndTimeCode()) if args.hasta is None else args.hasta
    opciones.res_width, opciones.res_height = args.ancho, args.ancho * 9 // 16
    opciones.output_folder = str(salida.parent)
    opciones.file_name = salida.stem
    opciones.file_type = ".png"
    opciones.capture_every_Nth_frames = 1
    opciones.overwrite_existing_frames = True
    opciones.real_time_settle_latency_frames = args.espera
    captura = CaptureExtension.get_instance()
    captura.show_default_progress_window = False
    captura.options = opciones
    fin = asyncio.Event()
    captura.capture_finished_fn = fin.set
    if not captura.start():
        raise RuntimeError("No se pudo iniciar la captura")
    await fin.wait()
    await cuadros(30)


async def principal(argumentos):
    p = argparse.ArgumentParser()
    p.add_argument("escena")
    p.add_argument("salida")
    p.add_argument("--camara", default="/U45/Camaras/Recorrido")
    p.add_argument("--codigos", type=int, nargs="*")
    p.add_argument("--desde", type=int, default=0)
    p.add_argument("--hasta", type=int)
    p.add_argument("--ancho", type=int, default=1920)
    p.add_argument("--espera", type=int, default=1, help="cuadros por fotograma de vídeo")
    p.add_argument("--medir", action="store_true")
    codigo = 1
    try:
        await ejecutar(p.parse_args(argumentos))
        codigo = 0
    except BaseException:
        carb.log_error(traceback.format_exc())
        raise
    finally:
        omni.kit.app.get_app().post_quit(codigo)


# Kit solo deja aquí los argumentos del script mientras lo carga.
asyncio.ensure_future(principal(sys.argv[1:]))
