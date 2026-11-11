"""Contraste de probabilidades, intervalo NIST y suficiencia del presupuesto."""

import math

import pytest

from modelo_rechazo_produccion import binomial_cdf, calcular, limite_superior


@pytest.mark.parametrize("k", [0, 3, 8, 19, 20])
def test_cdf_con_suma_directa(k):
    directa = sum(math.comb(20, j) * 0.3**j * 0.7 ** (20 - j) for j in range(k + 1))
    assert binomial_cdf(k, 20, 0.3) == pytest.approx(directa, abs=1e-12)


def test_limite_con_ejemplo_publicado_por_nist():
    assert limite_superior(4, 20, 0.05) == pytest.approx(0.401029, abs=1e-6)


def test_entradas_suficientes_y_minimas_con_riesgo_definido():
    m = calcular()
    n = m["entradas_planificadas_por_familia"]
    p = m["rechazo_limite_superior"]
    objetivo = 1 - m["alpha_produccion_por_familia"]
    assert n > m["entradas_esperadas_por_familia"]
    assert binomial_cdf(n - 300000, n, p) >= objetivo
    assert binomial_cdf(n - 1 - 300000, n - 1, p) < objetivo
    assert m["alpha_estimacion"] + 3 * (1 - objetivo) == pytest.approx(0.05)
