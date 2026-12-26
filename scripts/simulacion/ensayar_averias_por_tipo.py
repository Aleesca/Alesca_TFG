"""Años con averías rutinarias y mayores, y averías de los vehículos, en la base y en la línea real.

Repite los años de la campaña de fiabilidad con las leyes de ``calcular_leyes_averia.py`` y, en la
línea real, con cada medida de mantenimiento. Es una prueba corta: la base de la campaña no cambia.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_averias_por_tipo.py
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_averias_por_tipo.py --anos 8
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_prueba_conjunta as conjunta
from contrastar_disponibilidad_estocastica import ESCENARIOS_POR_TIPO, LEYES_AVERIA
from simulador import planta

DESTINO = "data/fabricacion/resultados/averias-por-tipo.json"


def _media_por_ano(filas, campo):
    """Averías de cada tipo en un año medio, por máquina o por subflota."""
    total = {}
    for fila in filas:
        for nombre, tipos in fila[campo].items():
            total.setdefault(nombre, Counter()).update(tipos)
    return {
        n: {t: x / len(filas) for t, x in tipos.items()} for n, tipos in total.items()
    }


def _resumir(filas, escenario):
    validas = [f for f in filas if f["margen_h"] is not None]
    return {
        **fiab.resumir_bloque_escenario(
            {f"s{f['semilla']}": f for f in filas}, escenario
        ),
        "cumplen_con_paradas_semanales": sum(
            f["cumple"] and f["margen_h"] >= conjunta.COTA_SEMANAL_H for f in validas
        ),
        "averias_por_ano": _media_por_ano(validas, "fallos_por_tipo"),
        "averias_vehiculos_por_ano": _media_por_ano(validas, "averias_por_flota"),
    }


def calcular(anos=None):
    semillas = fiab.SEMILLAS_BLOQUE_A[:anos]
    tareas = [
        {
            "bloque": "E",
            "clave": f"{esc['id']}_s{s}",
            "reparto": fiab.REPARTO_BASE,
            "semilla": s,
            "escenario": esc["id"],
            "cambios": esc["cambios"],
        }
        for esc in ESCENARIOS_POR_TIPO
        for s in semillas
    ]
    filas = {esc["id"]: [] for esc in ESCENARIOS_POR_TIPO}
    with ProcessPoolExecutor(
        ajuste.PROCESOS_MAX, initializer=fiab._init_worker
    ) as pool:
        for tarea, r in zip(
            tareas, pool.map(fiab._simular_tarea_worker, tareas), strict=True
        ):
            filas[tarea["escenario"]].append({**r["fila"], "semilla": tarea["semilla"]})
            print(r["clave"], r["fila"]["margen_h"], flush=True)
    return {
        "huella_planta": planta.huella(),
        "leyes": datos.load(LEYES_AVERIA),
        "escenarios": {
            e["id"]: _resumir(filas[e["id"]], e) for e in ESCENARIOS_POR_TIPO
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anos", type=int, help="solo los primeros años, sin guardar")
    args = parser.parse_args()
    registro = calcular(args.anos)
    for escenario, resumen in registro["escenarios"].items():
        print(escenario, {c: v for c, v in resumen.items() if c != "casos"})
    if args.anos is None:
        datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
