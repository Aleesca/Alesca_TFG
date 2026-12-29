"""Exporta al simulador los caminos a pie entre puestos.

Parte del suelo del motor y le quita los equipos de carga. Se anda por los bordes del pasillo y el
carril de los vehículos se cruza de frente. Cada puesto guarda el nodo siguiente desde cualquier
otro, así que sirve para todos los turnos. Necesita los pasillos de ``exportar_turno.py``.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import pairwise

import numpy as np
import shapely

import almacen_datos as datos
import calcular_recorridos_a_pie as pie
import comprobar_medios_carga as medios
import distribucion_elegida
from comprobar_carga_horno import ANCHO_M as ANCHO_VEHICULO_M

UI = datos.ROOT / "build/u45/app/ui"
DESTINO = UI / "a_pie.json"
# Medio cuerpo: quien camina no roza las esquinas de las máquinas ni el carril.
SEPARACION_M = 0.3
# El vehículo más ancho, la contrapesada, por el eje de su camino.
MEDIO_CARRIL_M = ANCHO_VEHICULO_M / 2 + SEPARACION_M
# Cada metro dentro del carril cuenta como dos. Así compensa cruzarlo de frente, no en diagonal.
RECARGO_CARRIL = 1.0
HILOS = 8


def enfrentados(puntos, tramos):
    """Puntos a los dos lados de cada carril recto, a la altura de otro punto que lo toca."""
    lado = MEDIO_CARRIL_M + 1e-3
    pares = []
    for tramo in tramos:
        a, b = np.sort(tramo, axis=0)
        largo = int(np.argmax(b - a))
        ancho = 1 - largo
        cerca = abs(puntos[:, ancho] - a[ancho]) < 3 * MEDIO_CARRIL_M
        entre = (puntos[:, largo] >= a[largo]) & (puntos[:, largo] <= b[largo])
        for signo in (-1, 1):
            p = puntos[cerca & entre].copy()
            p[:, ancho] = a[ancho] + signo * lado
            pares.append(p)
    return np.vstack(pares)


def dentro(suelo, rectas):
    """Cada hilo prepara su copia, porque una geometría preparada no admite dos a la vez."""
    copia = shapely.from_wkb(shapely.to_wkb(suelo))
    shapely.prepare(copia)
    return shapely.covers(copia, rectas)


def hasta_cada_sitio(tramo, sitios):
    """Coste mínimo desde todos los nodos hasta los primeros ``sitios``, con Dijkstra a la vez."""
    filas = np.arange(sitios)
    total = np.where(np.eye(sitios, len(tramo), dtype=bool), 0.0, np.inf)
    visto = np.zeros_like(total)
    for _ in range(len(tramo)):
        k = (total + visto).argmin(axis=1)
        visto[filas, k] = np.inf
        np.minimum(total, total[filas, k, None] + tramo[k], out=total)
    return total


def red_por_el_borde(suelo, tramos, sitios):
    """Nodos y nodo siguiente hacia cada sitio. Los primeros nodos son los sitios."""
    ejes = shapely.linestrings(tramos)
    carril = shapely.union_all(
        shapely.buffer(ejes, MEDIO_CARRIL_M, cap_style="flat", join_style="mitre")
    )
    borde = suelo - carril
    entradas = shapely.shortest_line(borde, shapely.points(sitios))
    if shapely.length(entradas).max() > pie.ANCHO_PASO_M / 2:
        raise ValueError("Hay puestos a los que solo se llega por el carril")
    entradas = shapely.get_coordinates(shapely.get_point(entradas, 0))
    esquinas = np.vstack([shapely.get_coordinates(suelo), shapely.get_coordinates(borde)])
    pasos = enfrentados(np.vstack([entradas, esquinas]), tramos)
    pasos = pasos[shapely.covers(borde, shapely.points(pasos))]
    nodos = np.vstack([entradas, np.unique(np.vstack([esquinas, pasos]).round(3), axis=0)])

    a, b = np.triu_indices(len(nodos), 1)
    rectas = shapely.linestrings(np.stack([nodos[a], nodos[b]], axis=1))
    with ThreadPoolExecutor(HILOS) as hilos:
        trozos = hilos.map(partial(dentro, suelo.buffer(2e-3)), np.array_split(rectas, HILOS))
        directo = np.concatenate(list(trozos))
    a, b, rectas = a[directo], b[directo], rectas[directo]
    coste = shapely.length(rectas)
    shapely.prepare(carril)
    cruza = shapely.intersects(carril, rectas)
    coste[cruza] += RECARGO_CARRIL * shapely.length(shapely.intersection(rectas[cruza], carril))
    tramo = np.full((len(nodos),) * 2, np.inf)
    tramo[a, b] = tramo[b, a] = coste
    total = hasta_cada_sitio(tramo, len(sitios))
    if not np.isfinite(total[:, : len(sitios)]).all():
        raise ValueError("Hay puestos a los que no se llega a pie")
    return nodos, [(tramo + t).argmin(axis=1) for t in total]


def calcular():
    elementos = distribucion_elegida.cargar()["layout"]["elementos"]
    implantacion = datos.load(pie.IMPLANTACION)
    fichas = datos.load(pie.FICHAS)
    filas = pie.puestos(elementos, implantacion, fichas)
    equipos = medios.huellas(filas, implantacion, fichas)
    suelo = medios.suelo_con_medios(elementos, implantacion, filas, equipos)
    vias = json.loads((UI / "pasillos.json").read_text(encoding="utf-8")).values()
    tramos = {tuple(sorted((tuple(a), tuple(b)))) for v in vias for a, b in pairwise(v)}
    nodos, siguiente = red_por_el_borde(
        suelo.buffer(-SEPARACION_M, join_style="mitre"),
        np.array(sorted(t for t in tramos if t[0] != t[1])),
        medios.accesos(filas, implantacion, fichas),
    )
    return {
        "nodos": nodos.round(3).tolist(),
        # La máquina del plano identifica el puesto. Su nodo es el de su misma posición en la lista.
        "maquinas": [f["maquina"] for f in filas],
        "siguiente": [s.tolist() for s in siguiente],
    }


if __name__ == "__main__":
    DESTINO.write_text(json.dumps(calcular(), separators=(",", ":")), encoding="utf-8")
    print(DESTINO)
