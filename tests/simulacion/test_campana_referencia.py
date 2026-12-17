"""Ventana de 540 entradas por familia del caso de referencia."""

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    caso_referencia,
    fallo_centro_culata,
    llegadas_de,
    replicas_necesarias,
)
from simulacion_estocastica.experimentos import ejecutar


def test_ventana_rechaza_lotes_incompletos_y_exceso_de_piezas():
    caso = caso_referencia()
    assert [serie.piezas for serie in llegadas_de(caso)] == [540, 540, 540]
    assert len(llegadas_de(caso, 18_000)) == 3
    with pytest.raises(ValueError, match="lotes"):
        llegadas_de(caso, 539)
    with pytest.raises(ValueError, match="piezas"):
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
    # El instante depende de la ruta, pero la reparación depende de la carga.
    caso["carga_modelo_s"]["centro_culata"] = 120
    fallo = fallo_centro_culata(caso)
    assert fallo.recurso == "centro_culata"
    assert fallo.unidad == 0
    assert fallo.inicio_s == pytest.approx(3857.067)
    assert fallo.reparacion_s == 120


def test_la_regla_de_replicas_respeta_el_piloto_y_el_tope():
    assert replicas_necesarias(0, 100) == 8
    assert replicas_necesarias(10, 100) == 18
    assert replicas_necesarias(1_000_000, 1) == 128
