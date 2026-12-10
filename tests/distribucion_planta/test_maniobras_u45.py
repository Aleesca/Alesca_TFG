"""Regresión de los dos trazados hipotéticos de la playa U-45-COM."""

import pytest

from comprobar_maniobras_u45 import salidas, salidas_cuatro_muelles


def test_salidas_y_retrocesos_inversos_con_otro_vehiculo_y_esperas():
    for result in salidas().values():
        assert result["area_fuera_patio_m2"] == 0
        assert result["profundidad_maxima_m"] == pytest.approx(28.588, abs=0.002)
        assert result["distancia_vehiculo_atracado_m"] > 14
        assert result["distancia_minima_esperas_m"] > 4
        assert result["error_retorno_eje_m"] < 0.001
        assert max(map(abs, result["error_retorno_angulos_deg"])) < 0.001


@pytest.mark.parametrize("hacia_sur", [False, True])
def test_salidas_cuatro_muelles_con_los_otros_tres_atracados(hacia_sur):
    salidas = salidas_cuatro_muelles(hacia_sur=hacia_sur)
    assert set(salidas) == {"IN-1", "IN-2", "OUT-1", "OUT-2"}
    for salida in salidas.values():
        assert salida["area_fuera_patio_m2"] == 0
        assert salida["profundidad_maxima_m"] < 32
        assert salida["holgura_atracados_min_m"] >= 2
        assert salida["holgura_esperas_min_m"] > 0
