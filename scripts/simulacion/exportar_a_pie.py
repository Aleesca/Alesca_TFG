"""Exporta al simulador los caminos a pie entre puestos.

Parte del suelo del motor y le quita los equipos de carga y el carro extraído del horno. Se anda
por los bordes del pasillo y el carril de los vehículos se cruza de frente. Cada puesto guarda el
nodo siguiente desde cualquier otro, así que sirve para todos los turnos. Las puertas del
laboratorio, de residuos y del taller son otros tantos sitios. Añade el camino y la frecuencia media
de cada traslado de viruta. Necesita los pasillos de ``exportar_turno.py``.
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
from _encaje_iu_grafo import construir_red
from comprobar_carga_horno import ANCHO_M as ANCHO_VEHICULO_M
from comprobar_carga_horno import CARRO
from dimensionar_intralogistica import _mapear_nodo, _trazar_ruta_corta

RECURSOS = datos.ROOT / "build/plantasim/recursos"
DESTINO = RECURSOS / "a_pie.json"
# Medio cuerpo: quien camina no roza las esquinas de las máquinas ni el carril.
SEPARACION_M = 0.3
# El vehículo más ancho, la contrapesada, por el eje de su camino.
MEDIO_CARRIL_M = ANCHO_VEHICULO_M / 2 + SEPARACION_M
# Mientras transfiere la carga, un AGV puede no detectar a las personas. Nadie pasa a menos de 0,61 m
# de donde para, medidos desde el cuerpo.
AGV_M = (1.584, 0.91)
APARTADO_M = 0.61 + SEPARACION_M
# Cada metro dentro del carril cuenta como dos. Así compensa cruzarlo de frente, no en diagonal.
RECARGO_CARRIL = 1.0
HILOS = 8
# Puerta de cada recinto de apoyo: distancia a su esquina izquierda, sobre el pasillo norte.
PUERTAS_M = {"SUP-03": 11.7, "SUP-05-06": 47.0, "SUP-04": 31.0}
ENCAJE = datos.ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"


def paradas(vias):
    """Rectángulo que se evita alrededor de cada sitio donde un AGV recoge o deja."""
    formas = []
    for via in vias:
        for (x, y), (x1, y1) in ((via[0], via[1]), (via[-1], via[-2])):
            largo, ancho = (v / 2 + APARTADO_M for v in AGV_M)
            dx, dy = (largo, ancho) if abs(x1 - x) > abs(y1 - y) else (ancho, largo)
            formas.append(shapely.box(x - dx, y - dy, x + dx, y + dy))
    return shapely.union_all(formas)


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


def puertas(elementos):
    """Punto del pasillo norte delante de la puerta de cada recinto de apoyo."""
    zonas = {e["id"]: e for e in elementos}
    return [(zonas[k]["x_m"] + x, zonas[k]["y_m"] - SEPARACION_M) for k, x in PUERTAS_M.items()]


def traslados_de_viruta(plano):
    """Camino desde la zona de residuos y viajes diarios medios de cada flujo cuantificado."""
    red = construir_red(plano)
    flujos = datos.load(ENCAJE, pointer="/intralogistica_y_distancias/matriz_origen_destino")
    return {
        f["id"]: {
            "viajes_dia": f["viajes_diarios_medios"],
            "camino": _trazar_ruta_corta(
                red.grafo,
                red.puertos,
                red.puntos,
                f["destino"],
                _mapear_nodo(f["origen"].split(" ")[0], True, f["id"]),
            )["nodos"],
        }
        for f in flujos
        if f["grupo"] == "residuos" and f["viajes_anuales"] != "ND"
    }


def calcular():
    plano = distribucion_elegida.cargar()["layout"]
    elementos = plano["elementos"]
    implantacion = datos.load(pie.IMPLANTACION)
    fichas = datos.load(pie.FICHAS)
    filas = pie.puestos(elementos, implantacion, fichas)
    equipos = medios.huellas(filas, implantacion, fichas)
    # El carro del horno pasa fuera el tiempo entre dos cestas y nadie anda por encima.
    equipos += [
        {"forma": pie.en_planta(shapely.box(*CARRO), m)}
        for m in implantacion
        if "carretilla_mm" in fichas[m["modelo"]].get("puesto", {})
    ]
    suelo = medios.suelo_con_medios(elementos, implantacion, filas, equipos)
    vias = json.loads((RECURSOS / "pasillos.json").read_text(encoding="utf-8")).values()
    tramos = {tuple(sorted((tuple(a), tuple(b)))) for v in vias for a, b in pairwise(v)}
    nodos, siguiente = red_por_el_borde(
        suelo.buffer(-SEPARACION_M, join_style="mitre") - paradas(vias),
        np.array(sorted(t for t in tramos if t[0] != t[1])),
        np.vstack([medios.accesos(filas, implantacion, fichas), puertas(elementos)]),
    )
    return {
        "nodos": nodos.round(3).tolist(),
        # La máquina del plano identifica el puesto. Su nodo es el de su misma posición en la lista.
        "maquinas": [f["maquina"] for f in filas],
        # Detrás van las puertas de los recintos de apoyo.
        "puertas": {k: len(filas) + i for i, k in enumerate(PUERTAS_M)},
        "viruta": traslados_de_viruta(plano),
        "siguiente": [s.tolist() for s in siguiente],
    }


if __name__ == "__main__":
    DESTINO.write_text(json.dumps(calcular(), separators=(",", ":")), encoding="utf-8")
    print(DESTINO)
