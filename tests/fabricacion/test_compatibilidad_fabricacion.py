"""Contrastes geométricos del cierre de compatibilidad de fabricación."""

import math
from itertools import pairwise

import numpy as np

from calcular_balance_tapa import evaluar_capacidad_tap01
from calcular_ciclo_tapa import calcular as calcular_ciclo_tapa
from calcular_ciclo_tapa import calcular_arco_abierto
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


def test_arco_abierto_R80_reduce_ciclo_y_da_ancho_brazo():
    base = calcular_ciclo_tapa()
    abierto = calcular_arco_abierto(80.0, 10.0)
    assert abierto["ancho_maximo_brazo_JI1_teorico_mm"] >= 24.0
    assert abierto["ciclo_e1_s"] < round(base["ciclo_s"] - 132.0, 3)


def test_tap01_cp_manual_salta_a_6_centros_y_4_operarios():
    ref_ok = evaluar_capacidad_tap01(303461, 5640, 302.242, 144.0, 1.2, 436.995)
    cierre_cp = evaluar_capacidad_tap01(303768, 5640, 302.242 + 30.0, 144.0 + 30.0, 1.2, 436.995)
    assert ref_ok["centros_vdi3423"] == 5
    assert ref_ok["operarios_locales_tap01"] == 3
    assert cierre_cp["centros_vdi3423"] == 6
    assert cierre_cp["operarios_locales_tap01"] == 4
    # Un puesto local adicional no cambia la bolsa agregada de 11 equivalentes manuales de tapa.
    assert ref_ok["equivalentes_manuales_ruta_total"] == cierre_cp["equivalentes_manuales_ruta_total"] == 11
