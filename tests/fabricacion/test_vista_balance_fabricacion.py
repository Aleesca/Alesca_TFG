"""Comprueba el margen sobre recursos y la base de producción compartida."""

import pytest

import almacen_datos as datos
import vista_balance_fabricacion as balance


def test_rechaza_calendarios_distintos():
    recuento, ciguenal = [
        datos.load(balance.ROOT / ruta) for ruta in (balance.RECUENTO, balance.CIG)
    ]
    ciguenal["programa"]["horas_nominales_anuales"] += 1
    with pytest.raises(ValueError, match="calendarios"):
        balance.filas(recuento, ciguenal)
