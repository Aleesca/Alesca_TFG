"""El camino a pie del simulador va por el borde del pasillo y cruza el carril de frente."""

import numpy as np
import pytest
import shapely

from exportar_a_pie import MEDIO_CARRIL_M, red_por_el_borde

PASILLO = shapely.box(0, 0, 40, 6)
CARRIL = np.array([[(0.0, 3.0), (40.0, 3.0)]])


def camino(sitios):
    nodos, siguiente = red_por_el_borde(PASILLO, CARRIL, np.array(sitios))
    n, puntos = 0, [nodos[0]]
    while n != 1:
        n = siguiente[1][n]
        puntos.append(nodos[n])
    linea = shapely.LineString(puntos)
    return linea.length, linea.intersection(
        shapely.box(0, 3 - MEDIO_CARRIL_M, 40, 3 + MEDIO_CARRIL_M)
    )


def test_por_el_mismo_lado_no_se_pisa_el_carril():
    largo, dentro = camino([(1.0, 0.0), (39.0, 0.0)])
    assert largo == pytest.approx(38)
    assert dentro.length == 0


def test_al_otro_lado_se_cruza_casi_de_frente():
    _, dentro = camino([(1.0, 0.0), (39.0, 6.0)])
    assert dentro.length < 1.1 * 2 * MEDIO_CARRIL_M
