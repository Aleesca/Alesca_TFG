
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
    assert intervalo == pytest.approx([1.7, 2.3])
    assert acotar_distancia(0.1, 0.1, 0.2)["intervalo_condicional_mm"][0] == 0
