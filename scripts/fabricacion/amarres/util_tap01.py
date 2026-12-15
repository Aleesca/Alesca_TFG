"""Cotas del útil de estudio de TAP-01 en marco máquina (preforma girada 8° en X), mm.

Son hipótesis constructivas del estudio, no un útil ni unas bridas de proveedor.
Las usan la comprobación 3D en Fusion y el cálculo de los brazos.
"""

import math

import almacen_datos as datos
from _comun import ROOT
from calcular_ciclo_tapa import (
    DCX_MM,
    MARGEN_ZAPATA_MM,
    RADIO_ZAPATA_MM,
    calcular_arco_abierto,
)

AMARRE = ROOT / "data/fabricacion/amarres-tapa-culata-2026-11-07.json"
# JA2 revisado para ampliar el paso del cabezal (marco CAD).
JA2_REVISADO_CAD_MM = (160.0, -43.24166081343789, 87.51090529048092)
ANGULO_CUNA_DEG = 8.0
Z_JUNTA_BRUTA, Z_JUNTA_ACABADA = 80.641, 82.141
# Carrera lineal común de retirada en Y.
CARRERA_RETIRADA_MM = 85.0
# Sección (ancho, espesor) de los brazos de 2.500 N y de 7.500 N.
SECCION_JA_MM, SECCION_JI_MM = (16.0, 16.0), (24.0, 20.0)


def a_maquina(punto):
    """Gira un punto CAD +8° sobre X."""
    c, s = math.cos(math.radians(ANGULO_CUNA_DEG)), math.sin(math.radians(ANGULO_CUNA_DEG))
    return (punto[0], punto[1] * c - punto[2] * s, punto[1] * s + punto[2] * c)


def brazos():
    """Brazos retráctiles de los aprietes del lado herramienta.

    La cara de cada guía queda fuera del barrido de la fresa: la de JI1 respecto a
    la pasada residual y las demás respecto a la primera fase de planeado.
    """
    amarre = datos.load(AMARRE)
    puntos = {
        a["nombre"]: a["punto_mm"]
        for grupo in ("aprietes_taladros", "aprietes_junta_trasladados")
        for a in amarre[grupo]
    }
    puntos["JA2"] = JA2_REVISADO_CAD_MM
    arco = calcular_arco_abierto()
    alcance = DCX_MM / 2 + MARGEN_ZAPATA_MM
    centro_y = next(iter(arco["lineas_planeado_xy_mm"]))[1][1]
    fase1_y = [p[1] for s in arco["lineas_planeado_xy_mm"] for p in s]
    j1y = a_maquina(puntos["JI1"])[1]
    y_min_fase1 = min(min(fase1_y), centro_y, j1y) - alcance
    y_max_fase1 = max(max(fase1_y), j1y + arco["radio_arco_mm"]) + alcance
    y_min_residual = min(p[1] for p in arco["segmento_tras_traslado_xy_mm"]) - alcance
    cara_menos = math.floor(y_min_fase1 * 2) / 2
    cara_mas = math.ceil(y_max_fase1 * 2) / 2
    caras = {
        "JA1": (cara_mas, 1),
        "JA2": (cara_menos, -1),
        "JA3": (cara_menos, -1),
        "JI1": (math.floor(y_min_residual * 2) / 2, -1),
        "JI2": (cara_menos, -1),
    }
    salida = {}
    for nombre, (y_cara, sentido) in caras.items():
        x, y, z = a_maquina(puntos[nombre])
        ancho, espesor = SECCION_JI_MM if nombre.startswith("JI") else SECCION_JA_MM
        salida[nombre] = {
            "contacto_xy_mm": (x, y),
            # JI2 apoya sobre la junta ya planeada; los demás, sobre la junta bruta.
            "contacto_z_mm": Z_JUNTA_ACABADA if nombre == "JI2" else z,
            "brazo_z_mm": (Z_JUNTA_BRUTA - espesor, Z_JUNTA_BRUTA),
            "ancho_mm": ancho,
            "espesor_mm": espesor,
            "radio_zapata_mm": RADIO_ZAPATA_MM,
            "y_cara_guia_mm": y_cara,
            "sentido_retirada": sentido,
            "voladizo_mm": abs(y_cara - y),
            "recorrido_minimo_mm": abs(y_cara - y) + RADIO_ZAPATA_MM,
            "fuerza_n": 7500.0 if nombre.startswith("JI") else 2500.0,
        }
    return salida
