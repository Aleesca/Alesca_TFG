"""Recorridos del tráiler de estudio por el patio, con la pose de la tractora y del semirremolque.

El acceso, el retroceso y la salida de cada muelle, la entrada y la salida de cada espera y el corredor hasta la calle
son los del plano de implantación de I-12, que guarda sus barridos en ``visor/patio.json``. ``MANIOBRAS`` da los
tramos de curvatura constante con los que el modelo cinemático del estudio reproduce cada barrido. El plano no
dibuja el enlace entre unos y otros, así que esos tramos siguen una directriz ilustrativa.
"""

import itertools
import json
import math

from shapely.geometry import LineString

import calcular_maniobras_preliminares as motor
import comprobar_maniobras as maniobras
from _comun import ROOT
from geometria_logistica import puertas

PASO_M = 0.1
CADA = 5  # pasos por pose guardada
RADIO_MINIMO_M = 7.0
RADIO_M = 11.0
MIRADA_M = 3.0
AJUSTE_M = 12.0  # tramo final en que se corrige el residuo hasta la pose de llegada
NORTE = math.pi / 2
# Tramos (metros, curvatura en 1/m) recorridos hacia delante. El retroceso es el suyo al revés.
MANIOBRAS = {
    "acceso": (
        *((18.67, 0), (14.08, 0.0608), (12.02, 0.0603), (49.57, 0)),
        *((13.72, -0.0581), (11.93, -0.0657), (104.43, 0)),
    ),
    "retroceso/1": ((2.0, 0), (10.05, 0.0666), (12.26, 0.0672), (2.25, 0.0348), (15.0, 0)),
    "retroceso/2": ((4.0, 0), (10.05, 0.0666), (12.26, 0.0672), (2.25, 0.0348), (15.0, 0)),
    "salida/1": ((0.02, 0), (16.5, 0.0554), (11.5, 0.0511), (3.76, 0.0103), (9.14, 0)),
    "salida/2": ((2.93, 0), (16.5, 0.0547), (12.0, 0.0521), (2.87, 0.0043), (9.65, 0)),
    "entrada": ((9.5, 0), (0.66, -0.1029), (11.5, -0.0557), (7.37, 0)),
    "fuera": ((0.36, 0), (7.04, -0.1343), (6.5, -0.0163), (5.3, 0)),
    "fuera/4": ((0.16, 0), (6.66, -0.1247), (0.5, 0.0918), (9.54, 0)),
}
INICIO_ACCESO = (55.0, -109.32)
# Pose con la que empieza la entrada a la primera plaza. Las demás son la misma, trasladada.
INICIO_ENTRADA = (-46.785, 15.99, 2.404)
# Los camiones paran en la reserva que el plano deja antes del vial de bomberos.
PARADA_Y_M = -13.4
# Al separarse del muelle, el conductor para y cierra las puertas de la caja.
SEPARACION_PUERTAS_M = 3.0
CARRIL_NORTE_X_M, GIRO_NORTE_M = -50.0, 44.0
# Marcha en el recinto: avance recto, avance en curva y retroceso, en m/s, y aceleración en m/s².
VELOCIDAD_M_S, EN_CURVA_M_S, RETROCESO_M_S, ACELERACION_M_S2 = 3.0, 1.8, 0.8, 0.4

TRACTOR, CADENA, _ = motor.make_vehicle(maniobras.VEHICULO)
LARGO_TRASERO, LARGO, ANCHO, _ = maniobras.unidades_estudio(TRACTOR, CADENA[0])
ENGANCHE = TRACTOR["hitch_from_rear_axle_m"]


def patio():
    return json.loads((ROOT / "visor/patio.json").read_text(encoding="utf-8"))


def esperas():
    """Pose del conjunto recto y centrado en cada plaza, con el morro hacia el norte."""
    poses = []
    for plaza in sorted(patio()["esperas"], key=lambda p: min(y for _, y in p)):
        (x0, y0), (x1, y1), _, (x3, y3) = plaza[:4]
        cx, cy = (x1 + x3) / 2, (y1 + y3) / 2
        rumbo = math.atan2(y3 - y0, x3 - x0)
        avance = LARGO / 2 - TRACTOR["front_m"]
        poses.append(
            [cx + avance * math.cos(rumbo), cy + avance * math.sin(rumbo), rumbo, rumbo],
        )
    return poses


def cuerpos(pose):
    """Contornos en planta de la tractora y del semirremolque."""
    filas = motor.pose_geometry(list(pose[:4]), TRACTOR, CADENA)
    return [motor.rectangle_for_pose(f) for f in filas]


def avanzar(pose, metros, curvatura, sentido):
    """Poses de un tramo de curvatura constante, cada ``PASO_M``."""
    n = max(1, round(metros / PASO_M))
    filas = []
    for _ in range(n):
        pose = motor.rk4_step(pose, metros / n, curvatura, sentido, CADENA, ENGANCHE)
        filas.append((*pose, curvatura, sentido))
    return filas


def redondear(puntos):
    """La directriz con un arco en cada esquina, del mayor radio que cabe hasta ``RADIO_M``."""
    curva = [puntos[0]]
    for a, p, b in zip(puntos, puntos[1:], puntos[2:], strict=False):
        entra, sale = (math.atan2(q[1] - o[1], q[0] - o[0]) for o, q in ((a, p), (p, b)))
        giro = motor.wrap_angle(sale - entra)
        if abs(giro) < 1e-3:
            continue
        medio = math.tan(abs(giro) / 2)
        corte = min(RADIO_M * medio, 0.48 * math.dist(a, p), 0.48 * math.dist(p, b))
        radio, signo = corte / medio, math.copysign(1, giro)
        cx = p[0] - corte * math.cos(entra) - signo * radio * math.sin(entra)
        cy = p[1] - corte * math.sin(entra) + signo * radio * math.cos(entra)
        n = math.ceil(abs(giro) / 0.05)
        for k in range(n + 1):
            rumbo = entra + giro * k / n
            curva.append(
                (cx + signo * radio * math.sin(rumbo), cy - signo * radio * math.cos(rumbo))
            )
    return [*curva, puntos[-1]]


def seguir(pose, directriz, llegada, redondeada=False):
    """Persigue la directriz con el eje trasero de la tractora hasta la altura de la llegada."""
    puntos = [tuple(pose[:2]), *directriz, tuple(llegada[:2])]
    linea = LineString(puntos if redondeada else redondear(puntos))
    a, b = linea.coords[-2:]
    prolonga = [q + (q - p) * 2 * MIRADA_M / math.dist(a, b) for p, q in zip(a, b, strict=True)]
    larga = LineString([*linea.coords, prolonga])
    s, filas = 0.0, []
    while s < linea.length - 1e-6:
        # Avance de la proyección sobre la directriz, sin saltar a otra rama.
        tramo = [s + k * PASO_M / 2 for k in range(5)]
        s = min(tramo, key=lambda v: math.dist(larga.interpolate(v).coords[0], pose[:2]))
        x, y = larga.interpolate(s + MIRADA_M).coords[0]
        desvio = motor.wrap_angle(math.atan2(y - pose[1], x - pose[0]) - pose[2])
        curvatura = 2 * math.sin(desvio) / math.dist((x, y), pose[:2])
        curvatura = max(-1 / RADIO_MINIMO_M, min(1 / RADIO_MINIMO_M, curvatura))
        pose = motor.rk4_step(pose, PASO_M, curvatura, 1, CADENA, ENGANCHE)
        filas.append((*pose, curvatura, 1))
        if len(filas) > 20 * linea.length / PASO_M:
            raise ValueError("La directriz no se puede seguir")
    return filas


def ajustar(filas, llegada):
    """Reparte el residuo final para enlazar con una maniobra ya calculada."""
    residuo = [b - a for a, b in zip(filas[-1][:4], llegada, strict=True)]
    residuo[2:] = [motor.wrap_angle(v) for v in residuo[2:]]
    if math.hypot(*residuo[:2]) > 0.3 or max(map(abs, residuo[2:])) > math.radians(7):
        raise ValueError(f"El recorrido no llega a su pose: {residuo}")
    n = round(AJUSTE_M / PASO_M)
    corregidas = []
    for i, fila in enumerate(filas):
        u = max(0.0, 1 - (len(filas) - 1 - i) / n)
        u = u * u * (3 - 2 * u)
        corregidas.append((*(a + u * r for a, r in zip(fila[:4], residuo, strict=True)), *fila[4:]))
    return corregidas


def tramos(pose, maniobra):
    filas = []
    for metros, curvatura in MANIOBRAS[maniobra]:
        filas += avanzar(list(filas[-1][:4]) if filas else pose, metros, curvatura, 1)
    return filas


def _en_muelle(puerta):
    return [-LARGO_TRASERO, puertas()[puerta], math.pi, math.pi]


def retroceso(puerta):
    """La maniobra hacia delante, desde el muelle, y la misma en el orden en que se hace."""
    pose = _en_muelle(puerta)
    fuera = [(*pose, 0.0, 1), *tramos(pose, f"retroceso/{puerta[-1]}")]
    return [(*fila[:5], -1) for fila in reversed(fuera)]


def hasta_muelle(origen, puerta, directriz):
    """Enlace hasta la pose previa del plano y retroceso."""
    atras = retroceso(puerta)
    previa = list(atras[0][:4])
    ida = ajustar(seguir(origen, directriz(previa), previa), previa)
    # La maniobra del plano puede contar los rumbos con alguna vuelta de más.
    vueltas = [math.tau * round((a - b) / math.tau) for a, b in zip(ida[-1], previa, strict=False)]
    return ida + [(*f[:2], f[2] + vueltas[2], f[3] + vueltas[3], *f[4:]) for f in atras[1:]]


def salida(puerta):
    pose = _en_muelle(puerta)
    fuera = [(*pose, 0.0, 1), *tramos(pose, f"salida/{puerta[-1]}")]
    corredor = [tuple(p) for p in patio()["corredores"][puerta] if p[1] < fuera[-1][1] - 8]
    return fuera + seguir(list(fuera[-1][:4]), corredor[:-1], corredor[-1], redondeada=True)


def calcular():
    """Poses de cada recorrido: ``x``, ``y``, rumbos de tractora y semirremolque, curvatura y sentido."""
    entero = tramos([*INICIO_ACCESO, NORTE, NORTE], "acceso")
    corte = next(k for k, f in enumerate(entero) if f[1] >= PARADA_Y_M and f[0] < 0)
    legs = {"acceso": entero[: corte + 1]}
    parada = list(entero[corte][:4])
    carril = parada[0]
    plazas = esperas()
    for k, plaza in enumerate(plazas, 1):
        paso = [plaza[i] - plazas[0][i] for i in (0, 1)]
        x, y, rumbo = INICIO_ENTRADA[0] + paso[0], INICIO_ENTRADA[1] + paso[1], INICIO_ENTRADA[2]
        inicio = [x, y, rumbo, rumbo]
        cruce = (carril, y - (carril - x) * abs(math.tan(rumbo)))
        entrada = ajustar(tramos(inicio, "entrada"), plaza)
        legs[f"espera/{k}"] = ajustar(seguir(parada, [cruce], inicio), inicio) + entrada
        fuera = tramos(plaza, "fuera/4" if k == 4 else "fuera")
        fin = list(fuera[-1][:4])
        for puerta in puertas():

            def enlace(previa, fin=fin):
                alto = max(fin[1] + 9, previa[1] + GIRO_NORTE_M)
                if alto > fin[1] + 25:
                    # Desde la plaza del sur hay que subir antes de girar hacia los muelles del norte.
                    x = fin[0] + 4.5
                    return [(x, fin[1] + 4.5 * math.tan(fin[2])), (x, alto), (previa[0], alto)]
                return [(previa[0], alto)]

            legs[f"espera/{k}/{puerta}"] = fuera + hasta_muelle(fin, puerta, enlace)
    for puerta in puertas():
        legs[f"directo/{puerta}"] = hasta_muelle(
            parada,
            puerta,
            lambda previa: [
                (carril, -2.0),
                (CARRIL_NORTE_X_M, 32.0),
                (CARRIL_NORTE_X_M, previa[1] + GIRO_NORTE_M),
                (previa[0], previa[1] + GIRO_NORTE_M),
            ],
        )
        legs[f"salida/{puerta}"] = salida(puerta)
    return legs


def parada_intermedia(nombre, filas):
    """Pose en que el conductor abre o cierra las puertas de la caja, o ``None``."""
    if nombre.startswith("salida"):
        return round(SEPARACION_PUERTAS_M / PASO_M)
    return next((k for k, f in enumerate(filas) if f[5] < 0), None)


def cronometrar(filas, parada):
    """Segundos de marcha hasta cada pose, con arranque y frenada en los extremos y en la parada."""
    v = [
        RETROCESO_M_S if f[5] < 0 else EN_CURVA_M_S if abs(f[4]) > 0.02 else VELOCIDAD_M_S
        for f in filas
    ]
    for k in {0, len(filas) - 1, parada or 0}:
        v[k] = 0.0
    paso = [math.dist(a[:2], b[:2]) for a, b in itertools.pairwise(filas)]
    for k, d in enumerate(paso):
        v[k + 1] = min(v[k + 1], math.sqrt(v[k] ** 2 + 2 * ACELERACION_M_S2 * d))
    for k, d in reversed(list(enumerate(paso))):
        v[k] = min(v[k], math.sqrt(v[k + 1] ** 2 + 2 * ACELERACION_M_S2 * d))
    tiempos = [0.0]
    for k, d in enumerate(paso):
        tiempos.append(tiempos[-1] + (2 * d / (v[k] + v[k + 1]) if d > 1e-9 else 0.0))
    return tiempos


def exportar():
    """Por recorrido, filas ``s, x, y, rumbo, rumbo del semirremolque, curvatura, metros rodados``."""
    rutas = {}
    for nombre, filas in calcular().items():
        parada = parada_intermedia(nombre, filas)
        tiempos = cronometrar(filas, parada)
        metros = [0.0]
        for a, b in itertools.pairwise(filas):
            metros.append(metros[-1] + b[5] * math.dist(a[:2], b[:2]))
        guardadas = sorted({*range(0, len(filas), CADA), len(filas) - 1, parada or 0})
        rutas[nombre] = {
            "poses": [
                [round(v, 4) for v in (tiempos[k], *filas[k][:5], metros[k])] for k in guardadas
            ],
            "parada": guardadas.index(parada) if parada else None,
        }
    return rutas
