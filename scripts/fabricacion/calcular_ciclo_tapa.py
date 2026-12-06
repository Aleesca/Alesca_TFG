"""Trayectoria funcional de estudio; no programa NC ni simulación de conjunto."""

import math
from itertools import pairwise


def distancia(a, b):
    """Mide la longitud recta entre dos puntos de trayectoria."""
    return math.dist(a, b)


def calcular():
    """Presupuesta el ciclo de tapa a partir de trayectorias y maniobras supuestas."""
    # Coordenadas de ejes medidas en Fusion, proyectadas en el plano de junta.
    ejes = [
        (179.375391, -80.375874),
        (179.375391, 125.624126),
        (-83.524609, 125.624126),
        (-83.524609, -80.375874),
        (-320.024609, -92.375874),
        (-320.024609, 157.624126),
        (-365.024609, 157.624126),
    ]
    j1 = (-114.1, -50.969634)
    j2 = (-9.7, -45.314900)
    radio_fresa, radio_exclusion = 80.0, 100.0
    y_inferior = -59.605783
    dx = math.sqrt(radio_exclusion**2 - (y_inferior - j1[1]) ** 2)
    lineas = [
        ((-455.024609, 115.611699), (271.875391, 115.611699)),
        ((271.875391, y_inferior), (j1[0] + dx, y_inferior)),
        ((-435.024609, y_inferior), (j1[0] - dx, y_inferior)),
        ((-435.024609, j1[1] + radio_exclusion), (271.875391, j1[1] + radio_exclusion)),
    ]
    entrada_arco = (j1[0], -187.375874)
    sur_arco = (j1[0], j1[1] - radio_exclusion)
    separacion = distancia(j1, j2)
    ux, uy = (j2[0] - j1[0]) / separacion, (j2[1] - j1[1]) / separacion
    huella = (
        (j1[0] - 320 * uy, j1[1] + 320 * ux),
        (j1[0] + 320 * uy, j1[1] - 320 * ux),
    )
    largo_taladros = sum(distancia(a, b) for a, b in pairwise(ejes))
    largo_avance = (
        sum(distancia(a, b) for a, b in lineas)
        + 2 * math.pi * radio_exclusion
        + 2 * distancia(entrada_arco, sur_arco)
        + distancia(*huella)
    )
    # Cada recorrido parte y vuelve al punto de acceso/cambio P=(0,0,0).
    # Es una hipótesis funcional que se debe trasladar al sistema real de máquina.
    plano_rapido, plano_corte = 55.641, 82.141
    p = (0, 0, 0)
    rapido_taladros = 3 * largo_taladros + 21 * (24.5 + 37.0)
    for inicio, fin in ((ejes[0], ejes[-1]), (ejes[-1], ejes[0]), (ejes[0], ejes[-1])):
        rapido_taladros += distancia(p, (*inicio, plano_rapido)) + distancia(
            (*fin, plano_rapido), p
        )
    recorridos = lineas + [(entrada_arco, entrada_arco), huella]
    rapido_fresa = sum(
        distancia(p, (*a, plano_rapido))
        + distancia((*b, plano_rapido), p)
        + 2 * (plano_corte - plano_rapido)
        for a, b in recorridos
    )
    bloques = {
        "manual_seis_intervenciones_originales": 180.0,
        "ajuste_a_9_6": 30.0,
        "cambio_a_fresa": 30.0,
        "retorno_barra_y_reglaje_a_8": 60.0,
        "verificacion_referencias_manual": 24.0,
        "mandrinado": sum(
            7 * 12.5 / ((200000 / (math.pi * d)) * 0.05) * 60 for d in (8, 9.6, 10)
        ),
        "avance_planeado": largo_avance / 6260 * 60,
        "rapidos_incluido_punto_acceso": (rapido_taladros + rapido_fresa) / 40000 * 60,
        "reserva_aceleracion_y_husillo": 25.0,
    }
    return {
        "estado": "ciclo_preliminar_condicionado_a_envolventes_y_validacion",
        "bloques_s": bloques,
        "ciclo_s": sum(bloques.values()),
        "manual_s": sum(
            v
            for k, v in bloques.items()
            if k
            in (
                "manual_seis_intervenciones_originales",
                "ajuste_a_9_6",
                "cambio_a_fresa",
                "retorno_barra_y_reglaje_a_8",
                "verificacion_referencias_manual",
            )
        ),
        "ejes_xy_mm": ejes,
        "longitud_ruta_abierta_mm": largo_taladros,
        "lineas_planeado_xy_mm": lineas,
        "centro_arco_xy_mm": j1,
        "radio_arco_mm": radio_exclusion,
        "entrada_arco_xy_mm": entrada_arco,
        "segmento_tras_traslado_xy_mm": huella,
        "longitud_avance_planeado_mm": largo_avance,
        "longitud_rapida_mm": rapido_taladros + rapido_fresa,
        "holgura_ideal_fresa_zapata_mm": radio_exclusion - radio_fresa - 6,
        "separacion_JI1_JI2_mm": separacion,
        "condiciones": [
            "Corte nominal Ø160 y zapata Ø12; exclusión revisada R100 tras detectar interferencia del modelo real en R90. El residual geométrico conservador es disco R20, no solo la huella R6.",
            "Tras traslado, segmento perpendicular a JI1-JI2; distancia mínima a JI2=104.553 mm. Entradas desde fuera de la caja material; no se propone penetración axial en metal.",
            "R100 admite envolvente R90 más zapata R6 y margen4; el modelo de fresa no intersecta la zapata en 12 posiciones ensayadas. No valida barrido continuo ni portafresa.",
            "JA2 se revisa a (160,-55) en el plano de junta para no exigir el estrecho frontal Ø18.6 del contacto anterior. Envolvente del cabezal supuesta Ø40, pendiente de contrastar con modelo real.",
            "Rápido 40 m/min, intervenciones de 30 s, verificación manual 24 s y reserva dinámica/husillo 25 s son hipótesis, no datos medidos.",
            "Punto de acceso/cambio hipotético P=(0,0,0); plano rápido z55.641; z de avance taladros 80.141 a92.641. Palpado manual incluido, no sonda en husillo sin presupuestar cambio.",
            "Cálculo con un solo cabezal y reglajes por pieza; no adopta la variante de cuatro conjuntos preajustados.",
        ],
    }
