"""Encaje en planta de los pórticos, las plumas ligeras y los soportes de piezas de cada puesto.

La huella de cada equipo está en su máquina (``visor/maquinas.json``). Solo cuenta lo que apoya en
el suelo: la viga del pórtico pasa por encima de quien camina. Se comprueba que cabe en la zona de
trabajo, que no pisa ninguna máquina y que deja un paso a pie hasta todos los puestos.
"""

import json
from collections import defaultdict
from itertools import chain

import numpy as np
import shapely

import almacen_datos as datos
import calcular_recorridos_a_pie as pie
import distribucion_elegida
import geometria_logistica as geometria
from simulacion_determinista import simulacion_determinista as det
from simulador import planta

DESTINO = "data/distribucion-planta/resultados/medios-carga.json"
# Sitio por el que se llega a un puesto con pórtico, por fuera de su cuna y en mm.
FRENTE_CUNA_MM = 350


def huellas(filas, implantacion, fichas):
    """Rectángulos apoyados en el suelo, en m del plano, con su puesto y su equipo."""
    rutas = planta.rutas_dedicadas(det.construir_referencia())
    operaciones = defaultdict(set)
    for paso in chain.from_iterable(rutas.values()):
        operaciones[paso.recurso] |= {s.id for s in paso.suboperaciones}
    return [
        {
            "maquina": fila["maquina"],
            "bloque": fila["bloque"],
            "equipo": anexo["modelo"],
            "forma": pie.en_planta(
                shapely.box(*(v / 1000 for v in caja)), implantacion[fila["maquina"]]
            ),
        }
        for fila in filas
        for anexo in fichas[implantacion[fila["maquina"]]["modelo"]].get("anexos", [])
        # Un equipo con operaciones solo está en los puestos que las hacen.
        if "operaciones" not in anexo
        or operaciones[fila["recurso"]].intersection(anexo["operaciones"])
        for caja in anexo.get("suelo_mm", [])
    ]


def suelo_con_medios(elementos, implantacion, filas, medios):
    """Suelo transitable del motor con los equipos de carga y los pilares como obstáculos."""
    a, b = (v / 2 for v in geometria.PILAR_M)
    pilares = [(x - a, y - b, x + a, y + b) for x, y in geometria.pilares().values()]
    obstaculos = [
        *implantacion,
        *({"contornos_m": [m["forma"].bounds]} for m in medios),
        {"contornos_m": pilares},
    ]
    return pie.suelo_transitable(elementos, obstaculos, filas)


def accesos(filas, implantacion, fichas):
    """Punto del suelo por el que se llega a cada puesto. Con un pórtico, delante de su cuna."""
    puntos = []
    for fila in filas:
        maquina = implantacion[fila["maquina"]]
        espera = fichas[maquina["modelo"]]["puesto"].get("espera_mm")
        if espera:
            x_mm, y_mm = espera
            sitio = shapely.Point(x_mm / 1000, (y_mm - FRENTE_CUNA_MM) / 1000)
            sitio = pie.en_planta(sitio, maquina)
            puntos.append((sitio.x, sitio.y))
        else:
            puntos.append((fila["x_m"], fila["y_m"]))
    return np.array(puntos)


def calcular():
    elementos = distribucion_elegida.cargar()["layout"]["elementos"]
    implantacion = datos.load(pie.IMPLANTACION)
    fichas = datos.load(pie.FICHAS)
    filas = pie.puestos(elementos, implantacion, fichas)
    medios = huellas(filas, implantacion, fichas)
    zonas = {
        e["id"]: shapely.box(e["x_m"], e["y_m"], e["x_m"] + e["ancho_m"], e["y_m"] + e["alto_m"])
        for e in elementos
    }
    maquinas = shapely.union_all([shapely.box(*c) for m in implantacion for c in m["contornos_m"]])
    por_equipo = {}
    for m in medios:
        zona = zonas[m["bloque"]]
        fila = por_equipo.setdefault(
            (m["bloque"], m["equipo"]),
            {"huellas": 0, "fuera_zona_m2": 0.0, "sobre_maquinas_m2": 0.0, "al_borde_m": np.inf},
        )
        fila["huellas"] += 1
        fila["fuera_zona_m2"] += m["forma"].difference(zona).area
        fila["sobre_maquinas_m2"] += m["forma"].intersection(maquinas).area
        fila["al_borde_m"] = min(fila["al_borde_m"], m["forma"].distance(zona.exterior))

    sitios = accesos(filas, implantacion, fichas)
    fuera = ~np.eye(len(filas), dtype=bool)
    antes = pie.distancias(pie.suelo_transitable(elementos, implantacion, filas), sitios)[fuera]
    # Falla si algún puesto queda sin un paso de ``ANCHO_PASO_M``.
    ahora = pie.distancias(suelo_con_medios(elementos, implantacion, filas, medios), sitios)[fuera]
    return {
        "layout": distribucion_elegida.identificador(),
        "ancho_paso_m": pie.ANCHO_PASO_M,
        "equipos": [
            {
                "bloque": bloque,
                "equipo": equipo,
                **{k: round(v, 3) for k, v in fila.items()},
            }
            for (bloque, equipo), fila in por_equipo.items()
        ],
        "camino_a_pie_m": {
            "medio_sin_medios": round(float(antes.mean()), 2),
            "medio_con_medios": round(float(ahora.mean()), 2),
            "mayor_aumento": round(float((ahora - antes).max()), 2),
        },
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
