"""Contrasta el plazo anual de U-45 con cobertura continua y las semillas de referencia.

Repite las doce trayectorias de ``validar_plazo_reparto_u45`` (tres semillas,
dos repartos de averías, con y sin bajas) sin cambiar cupos, ``cov4`` ni buffers.
El registro histórico de oleadas no se sobrescribe.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/validar_plazo_cobertura_continua_u45.py
"""

from concurrent.futures import ProcessPoolExecutor

import dimensionar_ajuste_minimo_u45 as ajuste
import validar_plazo_reparto_u45 as plazo

DESTINO = "data/fabricacion/resultados/plazo-cobertura-continua-u45.json"


def simular(tarea):
    return plazo.simular(tarea, cobertura_continua=True)


def ejecutar(nivel0=False):
    with ProcessPoolExecutor(max_workers=ajuste.PROCESOS_MAX) as pool:
        casos = dict(pool.map(simular, plazo.tareas(nivel0)))
    if any(caso["regimen_pausas"] != "cobertura_continua" for caso in casos.values()):
        raise ValueError("el contraste anual vigente exige cobertura continua")
    destino = DESTINO if not nivel0 else DESTINO.replace(".json", "-nivel0.json")
    return plazo.guardar({}, casos, nivel0=nivel0, destino=destino)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true")
    ejecutar(parser.parse_args().nivel0)
