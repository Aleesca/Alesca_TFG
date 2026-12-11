"""Ventana de 540 entradas por familia del caso de referencia."""

import math

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    PIEZAS_POR_FAMILIA,
    caso_referencia,
    fallo_centro_culata,
    llegadas_de,
    replicas_necesarias,
    residencia_serie_culata,
)
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.resultados import critico_ic95


def test_la_ventana_cierra_los_lotes_cortos_y_no_los_de_campana():
    assert PIEZAS_POR_FAMILIA % 20 == 0
    assert PIEZAS_POR_FAMILIA % 4 == 0
    assert PIEZAS_POR_FAMILIA % 36 == 0
    assert PIEZAS_POR_FAMILIA % 200 != 0
    assert PIEZAS_POR_FAMILIA % 1000 != 0
    assert PIEZAS_POR_FAMILIA * 3 <= 54_000


def test_mas_de_dieciocho_mil_por_familia_no_cabe():
    caso = caso_referencia()
    assert len(llegadas_de(caso, 9000)) == 3
    with pytest.raises(ValueError):
        ejecutar(
            caso["rutas"],
            caso["parque"],
            [
                det.Llegadas(familia, 18_001, caso["intervalo_s"])
                for familia in det.FAMILIAS
            ],
        )


def test_el_fallo_sale_de_la_residencia_y_de_la_carga():
    caso = caso_referencia()
    fallo = fallo_centro_culata(caso)
    assert fallo.recurso == "centro_culata"
    assert fallo.unidad == 0
    assert fallo.inicio_s == pytest.approx(residencia_serie_culata(caso))
    assert fallo.reparacion_s == pytest.approx(caso["carga_modelo_s"]["centro_culata"])
    assert fallo.inicio_s == pytest.approx(3854.874)
    assert fallo.reparacion_s == pytest.approx(2684.874)


def test_la_regla_de_replicas_respeta_el_piloto_y_el_tope():
    assert replicas_necesarias(0, 100) == 8
    assert replicas_necesarias(10, 100) == 18
    assert critico_ic95(18) * 10 / math.sqrt(18) <= 5
    assert critico_ic95(17) * 10 / math.sqrt(17) > 5
    assert replicas_necesarias(1_000_000, 1) == 128
