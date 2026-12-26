"""Años con averías rutinarias y mayores, y averías de los vehículos, en la base y en la línea real.

Repite los años de la campaña de fiabilidad con las leyes de ``calcular_leyes_averia.py``: en la base,
en la planta adoptada, a la que aplica la regla de decisión de esa campaña, y en la línea real con cada
medida de mantenimiento. La planta adoptada se simula también con tres técnicos.

    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_averias_por_tipo.py
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_averias_por_tipo.py --anos 8
"""

from __future__ import annotations

import argparse
import math
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_prueba_conjunta as conjunta
import validar_plazo_reparto as plazo
from contrastar_disponibilidad_estocastica import (
    ESCENARIOS_POR_TIPO,
    LEYES_AVERIA,
    PLANTA_ADOPTADA,
)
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


def _lanzar(pool, escenario, semillas, reparto=fiab.REPARTO_BASE):
    """Pide un año por semilla; el resultado los devuelve en ese orden según acaban."""
    return pool.map(
        fiab._simular_tarea_worker,
        [
            {
                "bloque": "E",
                "clave": f"{escenario['id']}_{reparto}_s{s}",
                "reparto": reparto,
                "semilla": s,
                "escenario": escenario["id"],
                "cambios": escenario["cambios"],
            }
            for s in semillas
        ],
    )


def _recoger(resultados, semillas):
    filas = []
    for semilla, r in zip(semillas, resultados, strict=True):
        filas.append({**r["fila"], "semilla": semilla})
        print(r["clave"], r["fila"]["margen_h"], flush=True)
    return filas


def _decidir(pool, filas, semillas):
    """Aplica a la planta adoptada la regla de la campaña de fiabilidad."""

    def por_clave(filas, reparto):
        return {
            plazo.clave_caso(reparto, f["semilla"], True, fiab.MANTENIMIENTO): f
            for f in filas
        }

    adoptada = fiab.construir_resumen_bloque_a(
        por_clave(filas, fiab.REPARTO_BASE), semillas
    )
    peores = [
        f["semilla"]
        for f in sorted(
            filas, key=lambda f: -math.inf if f["margen_h"] is None else f["margen_h"]
        )[: fiab.TOP_PEORES_BLOQUE_A]
    ]
    todas_mecanicas = _recoger(
        _lanzar(pool, PLANTA_ADOPTADA, peores, fiab.REPARTO_CONTRASTE), peores
    )
    contraste = {
        "contraste_reparto_peores_a": por_clave(todas_mecanicas, fiab.REPARTO_CONTRASTE)
    }
    return {
        "fiabilidad": {c: v for c, v in adoptada.items() if c != "casos"},
        **contraste,
        "decision": fiab.evaluar_regla_decision(adoptada, contraste),
    }


def calcular(anos=None):
    semillas = fiab.SEMILLAS_BLOQUE_A[:anos]
    with ProcessPoolExecutor(
        ajuste.PROCESOS_MAX, initializer=fiab._init_worker
    ) as pool:
        pedidos = [(e, _lanzar(pool, e, semillas)) for e in ESCENARIOS_POR_TIPO]
        filas = {e["id"]: _recoger(r, semillas) for e, r in pedidos}
        decision = _decidir(pool, filas[PLANTA_ADOPTADA["id"]], semillas)
    with ProcessPoolExecutor(
        ajuste.PROCESOS_MAX,
        initializer=fiab._init_worker,
        initargs=(None, None, None, "cov3"),
    ) as pool:
        cov3 = _recoger(_lanzar(pool, PLANTA_ADOPTADA, semillas), semillas)
    return {
        "huella_planta": planta.huella(),
        "leyes": datos.load(LEYES_AVERIA),
        "escenarios": {
            e["id"]: _resumir(filas[e["id"]], e) for e in ESCENARIOS_POR_TIPO
        },
        "planta_adoptada": decision | {"cov3": _resumir(cov3, PLANTA_ADOPTADA)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anos", type=int, help="solo los primeros años, sin guardar")
    args = parser.parse_args()
    registro = calcular(args.anos)
    for escenario, resumen in registro["escenarios"].items():
        print(escenario, {c: v for c, v in resumen.items() if c != "casos"})
    print(registro["planta_adoptada"]["decision"])
    if args.anos is None:
        datos.save(DESTINO, registro, ensure_ascii=False, indent=2)
