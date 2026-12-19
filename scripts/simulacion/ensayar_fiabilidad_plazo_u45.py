"""Campaña histórica de 299 años de U-45 con bajas y pausas en oleadas.

Escenario fijado antes de ver el resultado: 54,5 pz/h, ``cov4``, averías
mecánicas al 100 % y las bajas del contraste de plazo. Cada año que no cumple
cuenta como fallo. La muestra no se sustituye ni se amplía. El registro se
escribe una vez, al terminar.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_u45.py
"""

from __future__ import annotations

import ctypes
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
from ctypes import wintypes

import almacen_datos as datos
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/fiabilidad-plazo-u45.json"
N_SEMILLAS = 299
SEMILLA_INICIAL = 20263001
SEMILLAS = tuple(range(SEMILLA_INICIAL, SEMILLA_INICIAL + N_SEMILLAS))
# Menor margen del contraste de seis años: reparto mecánico del 100 %.
REPARTO = 1.00
MANTENIMIENTO = "cov4"
PROCESOS = 8

_kernel = ctypes.WinDLL("kernel32", use_last_error=True)
_kernel.GetCurrentProcess.restype = wintypes.HANDLE
_kernel.SetProcessAffinityMask.argtypes = [wintypes.HANDLE, ctypes.c_size_t]
_kernel.SetProcessAffinityMask.restype = wintypes.BOOL
_kernel.GetProcessAffinityMask.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(ctypes.c_size_t),
    ctypes.POINTER(ctypes.c_size_t),
]
_kernel.GetProcessAffinityMask.restype = wintypes.BOOL
_kernel.GetSystemCpuSetInformation.argtypes = [
    ctypes.c_void_p,
    wintypes.ULONG,
    ctypes.POINTER(wintypes.ULONG),
    ctypes.c_void_p,
    wintypes.ULONG,
]
_kernel.GetSystemCpuSetInformation.restype = wintypes.BOOL

class _ConjuntoCpu(ctypes.Structure):
    _fields_ = [
        ("Size", wintypes.DWORD),
        ("Type", wintypes.DWORD),
        ("Id", wintypes.DWORD),
        ("Group", wintypes.WORD),
        ("LogicalProcessorIndex", wintypes.BYTE),
        ("CoreIndex", wintypes.BYTE),
        ("LastLevelCacheIndex", wintypes.BYTE),
        ("NumaNodeIndex", wintypes.BYTE),
        ("EfficiencyClass", wintypes.BYTE),
        ("AllFlags", wintypes.BYTE),
        ("SchedulingClass", wintypes.BYTE),
        ("Reserved", wintypes.BYTE * 3),
        ("AllocationTag", ctypes.c_uint64),
    ]


def leer_conjuntos_cpu():
    """Procesadores lógicos: índice, núcleo y clase de eficiencia."""
    need = wintypes.ULONG(0)
    _kernel.GetSystemCpuSetInformation(None, 0, ctypes.byref(need), None, 0)
    buf = ctypes.create_string_buffer(need.value)
    if not _kernel.GetSystemCpuSetInformation(buf, need, ctypes.byref(need), None, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    conjuntos = []
    rec_size = ctypes.sizeof(_ConjuntoCpu)
    off = 0
    while off < need.value:
        size = int.from_bytes(buf.raw[off : off + 4], "little")
        if size < rec_size:
            raise RuntimeError("registro de cpu incompleto")
        rec = _ConjuntoCpu.from_buffer_copy(buf.raw[off : off + rec_size])
        if rec.Group != 0:
            raise RuntimeError("hay nucleos fuera del grupo 0")
        conjuntos.append(
            (rec.LogicalProcessorIndex, rec.CoreIndex, rec.EfficiencyClass)
        )
        off += size
    if not conjuntos:
        raise RuntimeError("no hay conjuntos de cpu")
    return tuple(conjuntos)


def elegir_nucleos_rendimiento(conjuntos, n):
    """``n`` hilos de la clase más eficiente, uno por núcleo.

    Si sobran, quedan libres los de índice lógico más bajo.
    """
    if n < 1:
        raise ValueError(n)
    mejor = max(eficiencia for _, _, eficiencia in conjuntos)
    por_nucleo = {}
    for logico, nucleo, eficiencia in conjuntos:
        if eficiencia != mejor:
            continue
        previo = por_nucleo.get(nucleo)
        if previo is None or logico < previo:
            por_nucleo[nucleo] = logico
    ordenados = tuple(sorted(por_nucleo.values()))
    if len(ordenados) < n:
        raise RuntimeError(
            f"hay {len(ordenados)} nucleos de rendimiento y se piden {n}"
        )
    return ordenados[-n:]


def _mascara_afinidad():
    proceso = _kernel.GetCurrentProcess()
    mascara = ctypes.c_size_t()
    sistema = ctypes.c_size_t()
    if not _kernel.GetProcessAffinityMask(
        proceso, ctypes.byref(mascara), ctypes.byref(sistema)
    ):
        raise ctypes.WinError(ctypes.get_last_error())
    return mascara.value


_NUCLEOS = None
_LIBRES = None
_CANDADO = None
_BARRERA = None


def preparar(nucleos, libres, candado, barrera):
    """Comparte la lista de núcleos, las ranuras libres y la barrera con el trabajador."""
    global _NUCLEOS, _LIBRES, _CANDADO, _BARRERA
    _NUCLEOS = nucleos
    _LIBRES = libres
    _CANDADO = candado
    _BARRERA = barrera


def _tomar_nucleo():
    while True:
        with _CANDADO:
            for i, libre in enumerate(_LIBRES):
                if libre:
                    _LIBRES[i] = 0
                    return _NUCLEOS[i]
        time.sleep(0.01)


def _soltar_nucleo(cpu):
    with _CANDADO:
        _LIBRES[_NUCLEOS.index(cpu)] = 1


def _fijar_proceso(cpu):
    if not _kernel.SetProcessAffinityMask(_kernel.GetCurrentProcess(), 1 << cpu):
        raise ctypes.WinError(ctypes.get_last_error())
    mascara = _mascara_afinidad()
    if mascara != 1 << cpu:
        raise RuntimeError(
            f"afinidad {mascara:#x}; el proceso debia quedar en el nucleo {cpu}"
        )


def ocupar(segundos):
    """Ocupa un núcleo libre hasta que los demás también ocupen el suyo."""
    cpu = _tomar_nucleo()
    try:
        _fijar_proceso(cpu)
        _BARRERA.wait(timeout=60)
        time.sleep(segundos)
        _fijar_proceso(cpu)
        return cpu
    finally:
        _soltar_nucleo(cpu)


def simular_fijado(tarea):
    """Simula un año con el proceso fijo en un núcleo de rendimiento."""
    cpu = _tomar_nucleo()
    try:
        _fijar_proceso(cpu)
        print(f"nucleo {cpu}", flush=True)
        # La campaña publicada precede al cambio de calendario de P01.
        caso = plazo.simular(tarea, cobertura_continua=False)
        print(f"terminado semilla {tarea[1]}", flush=True)
        return caso
    finally:
        _soltar_nucleo(cpu)


def tareas():
    return [(REPARTO, semilla, True, False) for semilla in SEMILLAS]


def registrar(casos, duracion_s, nucleos):
    """Publica la campaña cerrada. No escribe si falta algún año."""
    if len(casos) != len(SEMILLAS):
        raise RuntimeError(f"se esperaban {len(SEMILLAS)} años y hay {len(casos)}")
    esperadas = {plazo.clave_caso(REPARTO, semilla, True) for semilla in SEMILLAS}
    if set(casos) != esperadas:
        raise RuntimeError("las claves no coinciden con la muestra fijada")
    if any(c["regimen_pausas"] != "oleadas_sin_cobertura" for c in casos.values()):
        raise ValueError("la campaña histórica solo admite pausas en oleadas")
    capacidad = plazo.espacio()
    for caso in casos.values():
        caso.update(plazo.comprobar_espacio(caso["espera_alm_ent_max"], capacidad))
    incumplidas = [clave for clave, caso in casos.items() if not caso["cumple"]]
    margenes = [caso["margen_h"] for caso in casos.values()]
    resultado = {
        "cadencia_pz_h": diseno.CADENCIA,
        "mantenimiento": MANTENIMIENTO,
        "reparto_mec": REPARTO,
        "con_bajas": True,
        "escenario_bajas": plazo.ESCENARIO,
        "dotacion": diseno.DOTACION,
        "semilla_inicial": SEMILLA_INICIAL,
        "n_semillas": len(SEMILLAS),
        "semillas": list(SEMILLAS),
        "fallos_admitidos": 0,
        "procesos": len(nucleos),
        "nucleos_rendimiento": list(nucleos),
        "duracion_total_s": duracion_s,
        "anos_incumplidos": len(incumplidas),
        "claves_incumplidas": incumplidas,
        "margen_minimo_h": min(margenes),
        "margen_maximo_h": max(margenes),
        "alm_ent": capacidad,
        "casos": casos,
    }
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    return resultado


def _pool(nucleos):
    ctx = multiprocessing.get_context("spawn")
    libres = ctx.Array("b", [1] * len(nucleos))
    return ProcessPoolExecutor(
        max_workers=len(nucleos),
        mp_context=ctx,
        initializer=preparar,
        initargs=(nucleos, libres, ctx.Lock(), ctx.Barrier(len(nucleos))),
    )


def ejecutar():
    nucleos = elegir_nucleos_rendimiento(leer_conjuntos_cpu(), PROCESOS)
    print(f"nucleos de rendimiento {nucleos}", flush=True)
    inicio = time.perf_counter()
    with _pool(nucleos) as pool:
        marca = time.perf_counter()
        vistos = tuple(sorted(pool.map(ocupar, (0.4,) * PROCESOS)))
        if vistos != tuple(sorted(nucleos)) or time.perf_counter() - marca > 1.5:
            raise RuntimeError(f"afinidad {vistos}; se pedian {nucleos}")
        print(f"afinidad comprobada {vistos}", flush=True)
        casos = dict(pool.map(simular_fijado, tareas(), chunksize=1))
    duracion = time.perf_counter() - inicio
    resultado = registrar(casos, duracion, nucleos)
    print(
        f"registrado {DESTINO}: {resultado['anos_incumplidos']} incumplidos, "
        f"margen minimo {resultado['margen_minimo_h']:.2f} h, "
        f"{duracion / 3600:.2f} h",
        flush=True,
    )
    return resultado


if __name__ == "__main__":
    ejecutar()
