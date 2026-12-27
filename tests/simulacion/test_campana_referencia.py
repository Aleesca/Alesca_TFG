"""Ventana de 540 entradas por familia del caso de referencia."""

from simulacion_estocastica.campana import (
    replicas_necesarias,
)


def test_la_regla_de_replicas_respeta_el_piloto_y_el_tope():
    assert replicas_necesarias(0, 100) == 8
    assert replicas_necesarias(10, 100) == 18
    assert replicas_necesarias(1_000_000, 1) == 128
