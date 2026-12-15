"""Contrastes geométricos del cierre de compatibilidad de fabricación."""

import math
from itertools import pairwise

import numpy as np

from comprobar_compatibilidad_fabricacion import corredores_libres, encaje_en_recinto


def arco(desde, hasta, radio=73.5):
    puntos = [
        (radio * math.cos(math.radians(a)), radio * math.sin(math.radians(a)))
        for a in range(desde, hasta + 1)
    ]
    return list(pairwise(puntos))


def test_un_arco_cerrado_no_deja_salida_al_brazo_y_uno_abierto_si():
    assert corredores_libres((0.0, 0.0), arco(0, 360), 63.5) == []
    abierto = corredores_libres((0.0, 0.0), arco(0, 180), 63.5)
    assert 270 in abierto
    assert 90 not in abierto


def test_una_pieza_mas_larga_que_el_recinto_cabe_girada():
    vertices = np.array(
        [[x, y, z] for x in (0.0, 726.7) for y in (0.0, 10.0) for z in (0.0, 10.0)]
    )
    mejor = encaje_en_recinto(vertices, (700.0, 600.0, 700.0), "XY")
    assert mejor["holgura_por_cara_mm"] > 0
    assert 0 < mejor["angulo_deg"] < 90
