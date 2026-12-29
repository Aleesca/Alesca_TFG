"""Encaje de la contrapesada autónoma que carga el carro extraído de los hornos de revenido.

La carretilla entra por el oeste, porque la puerta abierta queda al este. Deja la cesta, retrocede
hasta librar el carro y gira un cuarto de vuelta hacia el troncal. La unión de poses discretas no
es un barrido certificado y no incluye campos de protección.
"""

import json

from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

import almacen_datos as datos
import distribucion_elegida

DESTINO = "data/distribucion-planta/resultados/carga-horno.json"
FICHAS = datos.ROOT / "visor/maquinas.json"
IMPLANTACION = datos.ROOT / "visor/implantacion.json"
INTRALOGISTICA = "data/fabricacion/resultados/intralogistica-automatizada.json"

# Modelo propio del horno, en m desde su esquina: x0, y0, x1, y1.
CUERPO = (0.0, 0.0, 1.98, 3.1)
PUERTA_ABIERTA = (1.916, -1.402, 2.404, 0.221)
CARRO = (0.49, -2.42, 1.78, 0.025)
# Cesta propia: fondo, lado largo y tara del modelo.
CESTA_FONDO_M, CESTA_LARGO_M, CESTA_TARA_KG = 0.952, 2.2, 248.0
# Carretilla: ficha del fabricante.
CAPACIDAD_KG, CENTRO_CARGA_M = 2000.0, 0.5
ANCHO_M, LARGO_M, HORQUILLA_FICHA_M, RADIO_TRASERO_M = 1.25, 3.35, 1.024, 1.718
PIVOTE_A_TALON_M = LARGO_M - HORQUILLA_FICHA_M - RADIO_TRASERO_M
# Supuestos: opción de horquilla y separación entre el talón y el carro o entre cuerpos en giro.
HORQUILLA_M = 1.2
SEPARACION_TALON_M, SEPARACION_GIRO_M = 0.03, 0.1


def capacidad_residual(centro_m, eje_a_horquilla_m=0.0):
    """Momento de vuelco constante; sin conocer el eje, cero es el lado seguro."""
    return CAPACIDAD_KG * (CENTRO_CARGA_M + eje_a_horquilla_m) / (centro_m + eje_a_horquilla_m)


def posiciones(avance_talon):
    """Eje de giro de la carretilla al girar y al entregar, desde la esquina del horno."""
    extremo = PIVOTE_A_TALON_M + avance_talon + CESTA_FONDO_M
    alcance = max(
        (extremo**2 + (CESTA_LARGO_M / 2) ** 2) ** 0.5,
        ((PIVOTE_A_TALON_M + HORQUILLA_M) ** 2 + (ANCHO_M / 2) ** 2) ** 0.5,
    )
    entrega = CARRO[0] - SEPARACION_TALON_M - PIVOTE_A_TALON_M
    return CARRO[0] - SEPARACION_GIRO_M - alcance, entrega


def retirada(horno, cesta, avance_talon):
    """Barrido desde la entrega hasta quedar mirando al troncal, con la cesta en las horquillas."""
    x0, y0 = horno
    y = y0 + cesta[1]
    giro, entrega = (x0 + x for x in posiciones(avance_talon))
    extremo = PIVOTE_A_TALON_M + avance_talon + CESTA_FONDO_M

    def poses(x):
        carretilla = box(
            x - RADIO_TRASERO_M, y - ANCHO_M / 2, x + PIVOTE_A_TALON_M, y + ANCHO_M / 2
        )
        carga = box(
            x + PIVOTE_A_TALON_M + avance_talon,
            y - CESTA_LARGO_M / 2,
            x + extremo,
            y + CESTA_LARGO_M / 2,
        )
        return carretilla, carga

    chasis = [
        box(giro - RADIO_TRASERO_M, y - ANCHO_M / 2, entrega + PIVOTE_A_TALON_M, y + ANCHO_M / 2)
    ]
    conjunto = unary_union(poses(giro))
    vueltas = [affinity.rotate(conjunto, -grados, origin=(giro, y)) for grados in range(91)]
    return unary_union(chasis + vueltas)


def avance_en_horquilla(cesta):
    """Del talón a la cara de la cesta: lo que sobresale el carro y la separación."""
    return SEPARACION_TALON_M + cesta[0] - CESTA_FONDO_M / 2 - CARRO[0]


def calcular():
    ficha = json.loads(FICHAS.read_text(encoding="utf-8"))["nabertherm-w2200"]
    cesta = [
        v / 1000
        for m in ficha["amarres"]
        if m["modelo"] == "cesta-revenido"
        for v in m["lugar"]["desplaza_mm"]
    ]
    hornos = [
        (m["x_m"], m["y_m"])
        for m in json.loads(IMPLANTACION.read_text(encoding="utf-8"))
        if m["modelo"] == "nabertherm-w2200"
    ]
    zonas = {
        e["id"]: box(e["x_m"], e["y_m"], e["x_m"] + e["ancho_m"], e["y_m"] + e["alto_m"])
        for e in distribucion_elegida.cargar()["layout"]["elementos"]
    }
    espera, troncal = zonas["WIP-CIG-2A"], zonas["TRUNK-CIG-M"]
    avance_talon = avance_en_horquilla(cesta)
    dibujadas = [x / 1000 for x, _ in ficha["puesto"]["carretilla_mm"]]
    if any(abs(a - b) > 1e-3 for a, b in zip(posiciones(avance_talon), dibujadas, strict=True)):
        raise ValueError("El simulador no coloca la carretilla donde se comprueba")
    centro = avance_talon + CESTA_FONDO_M / 2
    neto = datos.load(INTRALOGISTICA)["detalle_termico_op80"]["masa_neta_cesta_kg"]
    barridos = []
    for i, horno in enumerate(hornos):
        barrido = retirada(horno, cesta, avance_talon)
        obstaculos = [
            affinity.translate(box(*pieza), *otro)
            for otro in hornos
            for pieza in (CUERPO, PUERTA_ABIERTA)
        ] + [affinity.translate(box(*CARRO), *otro) for otro in hornos if otro != horno]
        barridos.append(
            {
                "horno": i + 1,
                "limites_m": [round(v, 3) for v in barrido.bounds],
                "separacion_hornos_m": round(min(barrido.distance(o) for o in obstaculos), 3),
                "separacion_wip_cig_2a_m": round(barrido.distance(espera), 3),
                "invasion_wip_cig_2a_m2": round(barrido.intersection(espera).area, 3),
                "troncal_libre_m": round(barrido.bounds[1] - troncal.bounds[1], 3),
            }
        )
    return {
        "centro_carga_real_m": round(centro, 3),
        "horquilla_necesaria_m": round(avance_talon + CESTA_FONDO_M, 3),
        "horquilla_supuesta_m": HORQUILLA_M,
        "bruto_modelo_kg": round(neto + CESTA_TARA_KG, 1),
        "capacidad_por_vuelco_kg": round(capacidad_residual(centro), 1),
        "tara_maxima_por_vuelco_kg": round(capacidad_residual(centro) - neto, 1),
        "barridos": barridos,
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
