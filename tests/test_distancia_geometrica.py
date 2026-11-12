import math

import pytest

from acotar_distancia_geometrica import acotar_distancia


def test_sin_cotas_no_inventa_intervalo_ni_incertidumbre():
    for cota in (None, 0.1):
        resultado = acotar_distancia(2, cota)
        assert resultado["intervalo_condicional_mm"] is None
        assert resultado["incertidumbre_expandida_mm"] is None


def test_cotas_cubren_traslaciones_adversas_de_ambas_superficies():
    # Dos puntos en una recta: perturbaciones opuestas alcanzan ambos extremos.
    intervalo = acotar_distancia(2, 0.1, 0.2)["intervalo_condicional_mm"]
    assert intervalo == pytest.approx([abs(0.1 - 1.8), abs(-0.1 - 2.2)])
    assert acotar_distancia(0.1, 0.1, 0.2)["intervalo_condicional_mm"][0] == 0


@pytest.mark.parametrize(
    "valores", [(-1,), (math.inf,), (None,), (1, -0.1), (1, 0, math.nan)]
)
def test_rechaza_datos_invalidos(valores):
    with pytest.raises(ValueError):
        acotar_distancia(*valores)
