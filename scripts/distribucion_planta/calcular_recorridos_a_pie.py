"""Sitio del operario de cada máquina y distancia a pie entre todos, por la ruta más corta.

Se anda por los pasillos, entre los bancos de un bloque y por el frente de las máquinas. El suelo
libre sin rotular no es zona de paso, porque ahí se sitúan cargadores y reservas de vehículos.
Publica ``data/distribucion-planta/resultados/recorridos-a-pie.json``:

    bash scripts/uv.sh run --locked --group geometria python \\
        scripts/distribucion_planta/calcular_recorridos_a_pie.py
"""

from collections import defaultdict

import numpy as np
import shapely
from shapely.affinity import rotate, translate

import almacen_datos as datos
import distribucion_elegida
from cobertura_turno import bloques_de
from programa_anual import RECURSOS_MANUALES
from simulacion_determinista import simulacion_determinista as det
from simulador import planta

DESTINO = planta.RECORRIDOS_A_PIE
IMPLANTACION = datos.ROOT / "visor/implantacion.json"
FICHAS = datos.ROOT / "visor/maquinas.json"
# Máquinas instaladas que solo trabajan en los ensayos que las añaden al parque.
RESERVAS = {"torno_pistas_OP20": "OP-20-RES"}
ANCHO_PASO_M = 1.0
# Separación con que el plano dibuja bloques contiguos: es suelo, no un muro.
HOLGURA_DIBUJO_M = 0.2
# Semiplano delante de una máquina sin girar, mayor que cualquier bloque.
FRENTE = shapely.box(-1000, -1000, 1000, 0)


def en_planta(forma, maquina):
    """Lleva una forma de los ejes de la máquina a los del plano."""
    girada = rotate(forma, maquina["giro_grados"], origin=(0, 0))
    return translate(girada, maquina["x_m"], maquina["y_m"])


def puestos(elementos, implantacion, fichas):
    """Máquina del plano y sitio del operario de cada unidad del motor.

    Las unidades de un recurso se numeran en el orden de sus bloques y de las máquinas en el plano.
    """
    instaladas = defaultdict(list)
    for i, maquina in enumerate(implantacion):
        if "operario_mm" in fichas[maquina["modelo"]]:
            instaladas[maquina["bloque"]].append(i)
    parque = planta.parque_instalado(det.construir_referencia())
    filas = []
    for recurso, unidades in parque.items():
        bloques = [
            e["id"]
            for nombres in (bloques_de(recurso), (RESERVAS.get(recurso),))
            for e in elementos
            if e["canonical_id"] in nombres
        ]
        maquinas = [(b, i) for b in bloques for i in instaladas[b]]
        if len(maquinas) != unidades + (recurso in RESERVAS):
            raise ValueError(f"{recurso}: {len(maquinas)} máquinas en plano y {unidades} en motor")
        for unidad, (bloque, i) in enumerate(maquinas):
            x_mm, y_mm = fichas[implantacion[i]["modelo"]]["operario_mm"]
            sitio = en_planta(shapely.Point(x_mm / 1000, y_mm / 1000), implantacion[i])
            filas.append(
                {
                    "recurso": recurso,
                    "unidad": unidad,
                    "bloque": bloque,
                    "maquina": i,
                    "x_m": round(sitio.x, 3),
                    "y_m": round(sitio.y, 3),
                }
            )
    return filas


def suelo_transitable(elementos, implantacion, filas):
    """Pasillos y zona de trabajo de cada bloque, sin las máquinas ni los pasos estrechos."""
    zonas = {
        e["id"]: shapely.box(e["x_m"], e["y_m"], e["x_m"] + e["ancho_m"], e["y_m"] + e["alto_m"])
        for e in elementos
    }
    transitable = [zonas[e["id"]] for e in elementos if e["categoria"] == "aisle"]
    for fila in filas:
        zona = zonas[fila["bloque"]]
        if fila["recurso"] not in RECURSOS_MANUALES:
            zona &= en_planta(FRENTE, implantacion[fila["maquina"]])
        transitable.append(zona)
    maquinas = [shapely.box(*c) for m in implantacion for c in m["contornos_m"]]
    cierre = HOLGURA_DIBUJO_M / 2 + 1e-3
    unido = shapely.union_all(transitable).buffer(cierre, join_style="mitre")
    suelo = unido.buffer(-cierre, join_style="mitre") - shapely.union_all(maquinas)
    margen = ANCHO_PASO_M / 2 - 1e-3  # Un paso de la anchura justa también vale.
    return suelo.buffer(-margen, join_style="mitre").buffer(margen, join_style="mitre")


def red_a_pie(suelo, sitios):
    """Nodos del suelo, tramos rectos entre ellos y longitud del camino más corto, en metros.

    El camino más corto entre obstáculos solo cambia de dirección en sus esquinas. Un sitio pegado a
    la máquina empieza en el punto de suelo más próximo. Los primeros nodos son los sitios, y el
    último valor es lo que los separa del suelo.
    """
    entradas = shapely.shortest_line(suelo, shapely.points(sitios))
    hasta_suelo = shapely.length(entradas)
    if hasta_suelo.max() > ANCHO_PASO_M / 2:
        raise ValueError("Hay puestos fuera del suelo transitable")
    nodos = np.unique(shapely.get_coordinates(suelo).round(6), axis=0)
    nodos = np.vstack([shapely.get_coordinates(shapely.get_point(entradas, 0)), nodos])
    a, b = np.triu_indices(len(nodos), 1)
    holgado = suelo.buffer(1e-5)
    shapely.prepare(holgado)
    directo = shapely.covers(holgado, shapely.linestrings(np.stack([nodos[a], nodos[b]], axis=1)))
    metros = np.full((len(nodos),) * 2, np.inf)
    np.fill_diagonal(metros, 0.0)
    metros[a, b] = np.where(directo, np.hypot(*(nodos[a] - nodos[b]).T), np.inf)
    tramos = metros = np.minimum(metros, metros.T)
    for k in range(len(nodos)):
        metros = np.minimum(metros, metros[:, k, None] + metros[k])
    return nodos, tramos, metros, hasta_suelo


def distancias(suelo, sitios):
    """Longitud del camino más corto entre cada dos sitios sin salir del suelo."""
    _, _, metros, hasta_suelo = red_a_pie(suelo, sitios)
    metros = metros[: len(sitios), : len(sitios)] + np.add.outer(hasta_suelo, hasta_suelo)
    np.fill_diagonal(metros, 0.0)
    if not np.isfinite(metros).all():
        raise ValueError("Hay puestos a los que no se llega a pie")
    return metros


def calcular():
    elementos = distribucion_elegida.cargar()["layout"]["elementos"]
    implantacion = datos.json.loads(IMPLANTACION.read_text(encoding="utf-8"))
    fichas = datos.json.loads(FICHAS.read_text(encoding="utf-8"))
    filas = puestos(elementos, implantacion, fichas)
    suelo = suelo_transitable(elementos, implantacion, filas)
    metros = distancias(suelo, np.array([(f["x_m"], f["y_m"]) for f in filas]))
    return {
        "layout": distribucion_elegida.identificador(),
        "ancho_paso_m": ANCHO_PASO_M,
        "puestos": filas,
        # Una fila de texto por puesto, en el orden de ``puestos``: como lista ocuparía un
        # registro del almacén por distancia.
        "distancias_m": [" ".join(f"{m:.2f}" for m in fila) for fila in metros],
    }


if __name__ == "__main__":
    informe = calcular()
    datos.save(DESTINO, informe)
    print(f"{len(informe['puestos'])} puestos")
