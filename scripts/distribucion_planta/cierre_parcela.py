"""Cierre, portería, conexión con la calle y zonas verdes de la parcela, en metros de nave.

Es una propuesta de implantación para el visor. La garita y las dos barreras de 6 m son las de
``docs/costes-fabricacion.md``. El trazado parte del contorno y los barridos de ``visor/patio.json``.
"""

import math
import random
from itertools import pairwise

from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import substring, unary_union

import geometria_logistica as geometria
import recorridos_camion as recorridos

MODULO_M = 2.5  # paño entre postes
# Huecos del frente de calle, de oeste a este. El de camiones es el ancho de la boca del plano.
HUECOS_X_M = {"turismos": (168.9, 175.1), "peatones": (176.6, 177.8)}
# Entre la salida y la entrada solo cabe una isleta. La garita queda al este, junto al carril de entrada.
ISLETA_M = (52.15, -109.0, 53.25, -93.0)
GARITA_M = (60.0, -98.0, 62.4, -94.0)  # 4 × 2,4 m
ACERA_GARITA_M = (59.4, -100.0, 63.2, -92.5)
# El dúo-tráiler cabe entero entre la barrera de entrada y la calzada. La de salida va más al sur,
# donde la cola de los conjuntos largos ya sigue recta a la tractora.
BARRERAS_M = {"Entrada": (53.05, -94.0, 0), "Salida": (52.35, -106.0, 180)}
PLUMA_M = 6.0
FIRME_PORTERIA_M = (46.7, -104.0, 59.4, -92.5)
SENDA_M = (176.0, -107.0, 178.4, -60.0)
PASEO_M = (1.0, -10.45, 186.0, -6.02)
# Bandas de calle París desde el frente de la parcela, medidas en la ortofoto.
CALLE_M = {
    "acera": (0.0, 2.2),
    "aparcamiento": (2.2, 7.0),
    "calzada": (7.0, 16.0),
    "aparcamiento_sur": (16.0, 19.0),
    "acera_sur": (19.0, 21.3),
}
PROLONGA_CALLE_M = 220
# Distancia al frente por la que circula la tractora en la calle y radio de su giro. Los conjuntos
# largos abren el giro de salida hacia el oeste.
GIROS_M = {
    "entrada/este": (9.25, 13.0),
    "entrada/oeste": (13.4, 13.0),
    "salida/este": (13.4, 16.0),
    "salida/oeste": (9.25, 12.0),
}
ABRE_SALIDA_OESTE_M = {"ems": 0.5, "duo": 1.0}
PASO_ARBOL_M, PASO_SETO_M = 9.0, 0.9
VISION_GARITA_M = 11.0  # sin árboles alrededor de la garita
TRAZO_M, CADA_TRAZO_M = 3.5, 9.0


def _anillos(figura, menor_m2=0):
    return [
        {
            "contorno": [[round(v, 2) for v in p] for p in g.exterior.coords[:-1]],
            "huecos": [[[round(v, 2) for v in p] for p in h.coords[:-1]] for h in g.interiors],
        }
        for g in getattr(figura, "geoms", [figura])
        if g.area > menor_m2
    ]


def _partes(linea):
    return list(getattr(linea, "geoms", [linea]))


def _panos(linea):
    """Centro, giro y escala longitudinal de cada paño a lo largo de una línea quebrada."""
    panos = []
    for (ax, ay), (bx, by) in pairwise(linea.coords):
        largo = math.hypot(bx - ax, by - ay)
        n = max(1, round(largo / MODULO_M))
        giro = math.degrees(math.atan2(by - ay, bx - ax))
        for k in range(n):
            u = (k + 0.5) / n
            panos.append(
                [
                    round(v, 3)
                    for v in (ax + (bx - ax) * u, ay + (by - ay) * u, giro, largo / n / MODULO_M)
                ]
            )
    return panos


def _frente_y_lindero(parcela):
    """El frente de calle París es el lado sur, del vértice sureste al más meridional."""
    puntos = list(parcela.exterior.coords[:-1])
    sureste = max(range(len(puntos)), key=lambda i: puntos[i][0] - puntos[i][1])
    puntos = puntos[sureste:] + puntos[:sureste]
    sur = min(range(len(puntos)), key=lambda i: puntos[i][1])
    return LineString(puntos[: sur + 1]), LineString([*puntos[sur:], puntos[0]])


def _calle(frente):
    """Bandas y eje de la calle, paralelos al frente y prolongados para que no acaben en los linderos."""
    (ax, ay), (bx, by) = frente.coords[0], frente.coords[-1]
    (cx, cy), (dx, dy) = frente.coords[1], frente.coords[-2]

    def seguir(x, y, x0, y0):
        d = math.hypot(x - x0, y - y0)
        return x + (x - x0) / d * PROLONGA_CALLE_M, y + (y - y0) / d * PROLONGA_CALLE_M

    eje = LineString([seguir(ax, ay, cx, cy), *frente.coords, seguir(bx, by, dx, dy)])

    def hasta(d):
        # El frente va de este a oeste, así que la calle queda a su izquierda.
        return eje.buffer(d, single_sided=True, join_style="mitre") if d else Polygon()

    bandas = {k: hasta(b).difference(hasta(a)) for k, (a, b) in CALLE_M.items()}
    return bandas, eje.offset_curve(sum(CALLE_M["calzada"]) / 2, join_style="mitre")


def _orejas(entronque, banda):
    """Acera que avanza hasta la calzada a los lados de la boca, por detrás de sus bordillos curvos."""
    return banda.intersection(entronque.minimum_rotated_rectangle).difference(entronque)


def giros_calle():
    """Superficie barrida al entrar desde cada sentido de calle París y al salir hacia él."""
    parcela = Polygon(recorridos.patio()["parcela"][0])
    frente = _frente_y_lindero(parcela)[0].simplify(0.25)
    (bx, by), (ax, ay) = frente.coords[-2:]  # tramo de la boca, de oeste a este
    rumbo = math.atan2(by - ay, bx - ax)
    ux, uy = math.cos(rumbo), math.sin(rumbo)
    entra, sale = recorridos.INICIO_ACCESO[0], recorridos.patio()["corredores"]["OUT-1"][-1][0]
    vehiculos = {"articulado": (recorridos.TRACTOR, recorridos.CADENA), **recorridos.LARGOS}
    barridos = {}
    for giro, (fondo, radio) in GIROS_M.items():
        paso, sentido = giro.split("/")
        for nombre, (_, cadena) in vehiculos.items():
            d = fondo + (ABRE_SALIDA_OESTE_M.get(nombre, 0) if giro == "salida/oeste" else 0)
            # La entrada se abre 1,4 m para librar la isleta y vuelve al eje de su carril.
            x = entra + 1.4 if paso == "entrada" else sale
            s = (x - ax - d * uy) / ux
            esquina = (x, ay + s * uy - d * ux)
            lejos = 55 if sentido == "este" else -55
            calle = (esquina[0] + lejos * ux, esquina[1] + lejos * uy)
            puntos = (
                [calle, esquina, (entra, -86.0), (entra, -60.0)]
                if paso == "entrada"
                else [(sale, -60.0), esquina, calle]
            )
            linea = recorridos.redondear(puntos, radio)
            (px, py), (qx, qy) = linea[:2]
            pose = [px, py, *[math.atan2(qy - py, qx - px)] * (1 + len(cadena))]
            barridos[f"{giro}/{nombre}"] = recorridos.barrido_directriz(pose, linea, cadena)
    return barridos


def _separador(salida):
    """Línea entre el carril de salida y el de entrada, del patio a la isleta."""
    entrada = LineString([f[:2] for f in recorridos.acceso()])
    norte = -14.0  # al sur del paso de peatones y del vial de bomberos
    medios = []
    for x, y in salida:
        p = entrada.interpolate(entrada.project(Point(x, y)))
        medios.append(((x + p.x) / 2, (y + p.y) / 2))
    linea = LineString([p for p in medios if ISLETA_M[3] + 0.5 < p[1] < norte]).simplify(0.03)
    return [[round(v, 2) for v in p] for p in linea.coords]


def _plantas(verde, parcela, frente, azar):
    """Árboles junto al cierre y al aparcamiento, setos en el frente y matas en el prado del sur."""
    fila = parcela.buffer(-4.5).exterior
    candidatos = [
        fila.interpolate(k * PASO_ARBOL_M) for k in range(int(fila.length / PASO_ARBOL_M))
    ]
    candidatos += [Point(x, -64.5) for x in range(5, 190, 9)]
    candidatos += [
        Point(x + azar.uniform(-3, 3), y + azar.uniform(-2.5, 2.5))
        for x in range(68, 208, 15)
        for y in (-76, -88, -100)
    ]
    libre = verde.buffer(-2).difference(box(*GARITA_M).buffer(VISION_GARITA_M))
    arboles = []
    for p in candidatos:
        if libre.contains(p) and all(p.distance(otro) > 5.5 for otro in arboles):
            arboles.append(p)
    interior = frente.buffer(1.7).boundary.intersection(parcela)
    lineas = [*_partes(interior), LineString([(1, -61.7), (192, -61.7)])]
    setos = [
        linea.interpolate(k * PASO_SETO_M)
        for linea in lineas
        for k in range(int(linea.length / PASO_SETO_M))
    ]
    borde = verde.buffer(-0.4)
    setos = [p for p in setos if borde.contains(p)]
    _, y0, x1, _ = verde.bounds
    matas = [Point(azar.uniform(0, x1), azar.uniform(y0, -60)) for _ in range(6000)]
    matas = [p for p in matas if borde.contains(p)]
    return {
        nombre: [[round(p.x, 2), round(p.y, 2)] for p in lista]
        for nombre, lista in (("arboles", arboles), ("setos", setos), ("matas", matas))
    }


def calcular(calzada):
    """``calzada`` es el firme que cubre los recorridos de los camiones."""
    plano = recorridos.patio()
    parcela = Polygon(plano["parcela"][0])
    largo, ancho = geometria.calcular()["nave_m"]
    frente, lindero = (linea.simplify(0.25) for linea in _frente_y_lindero(parcela))
    entronque = Polygon(plano["entronque"][0])
    calle, eje = _calle(frente)
    a, _, b, _ = frente.intersection(entronque.buffer(0.2)).bounds
    bandas = {k: box(a, -140, b, -100) for k, (a, b) in {"camiones": (a, b), **HUECOS_X_M}.items()}
    tramos = _partes(frente.difference(unary_union(list(bandas.values()))))
    huecos = {k: LineString(sorted(frente.intersection(b).coords)) for k, b in bandas.items()}
    # La acera cruza los accesos a su cota y el vado sube por la banda de aparcamiento.
    accesos = unary_union([entronque, bandas["turismos"]])
    vados = calle["aparcamiento"].intersection(accesos)
    orejas = _orejas(entronque, calle["aparcamiento"])
    acera = unary_union([calle["acera"], orejas]).difference(parcela)
    aparcamiento = calle["aparcamiento"].difference(unary_union([accesos, orejas]))
    turismos = box(169, -108, 175, -59.9).intersection(parcela)
    porteria = box(*FIRME_PORTERIA_M).intersection(parcela)
    # El cierre morfológico une los firmes contiguos sin dejar juntas de milímetros.
    vial = Polygon(plano["vial"][0])
    firme = unary_union([vial, calzada.intersection(parcela), porteria, turismos])
    firme = firme.buffer(0.15).buffer(-0.15).difference(calle["acera"])
    senda = box(*SENDA_M).intersection(parcela)
    exterior_pci = max((Polygon(c) for c in plano["pci"]), key=lambda p: p.area)
    ocupado = unary_union(
        [
            firme,
            senda,
            exterior_pci,
            box(0, -60, largo, -8),
            box(0, 0, largo, ancho),
            box(*PASEO_M),
            box(*ACERA_GARITA_M),
            *(Polygon(c) for k in ("patio", "esperas", "ampliacion") for c in plano[k]),
        ]
    )
    verde = parcela.buffer(-0.5).difference(ocupado.buffer(0.35)).buffer(-0.5).buffer(0.5)
    # Un machón remata cada hueco y cada quiebro del cierre.
    esquinas = [p for t in tramos for p in (t.coords[0], t.coords[-1])] + list(lindero.coords)
    machones = [
        [round(g.centroid.x, 2), round(g.centroid.y, 2)]
        for g in MultiPoint(esquinas).buffer(0.05).geoms
    ]
    return {
        "frente": [p for t in tramos for p in _panos(t)],
        "lindero": _panos(lindero),
        "machones": machones,
        "huecos": {k: [[round(v, 3) for v in p] for p in h.coords] for k, h in huecos.items()},
        "barreras": {k: list(v) for k, v in BARRERAS_M.items()},
        "pluma_m": PLUMA_M,
        "isleta": ISLETA_M,
        "garita": GARITA_M,
        "acera_garita": ACERA_GARITA_M,
        "paseo": PASEO_M,
        "firme": _anillos(firme),
        "senda": _anillos(senda),
        "separador": _separador(plano["corredores"]["OUT-1"]),
        "acera": _anillos(acera, 1) + _anillos(calle["acera_sur"]),
        "calle": _anillos(calle["calzada"]),
        "vados": _anillos(vados, 1),
        "aparcamiento_calle": _anillos(aparcamiento, 1) + _anillos(calle["aparcamiento_sur"]),
        "trazos_calle": [
            [[round(v, 2) for v in p] for p in substring(eje, s, s + TRAZO_M).coords]
            for s in (CADA_TRAZO_M * k for k in range(int(eje.length / CADA_TRAZO_M)))
        ],
        "verde": _anillos(verde, 25),
        **_plantas(verde, parcela, frente, random.Random(174)),
    }
