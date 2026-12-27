"""Comprobaciones del balance nominal y sus límites de agrupación."""

from decimal import Decimal

import almacen_datos as datos
import calcular_recuento_puestos as MOD


def test_cada_operacion_ocupa_un_solo_puesto():
    entradas = {
        clave: datos.load(MOD.ROOT / ruta) for clave, ruta in MOD.ENTRADAS.items()
    }
    calculo = MOD.calcular(**entradas)
    ids = [op for fila in calculo["puestos"] for op in fila["operaciones"]]
    assert len(ids) == len(set(ids))
    assert set(ids) == {op["id"] for op in entradas["ruta"]["operaciones"]} | {
        "TAP-01 (E1 ATC validado DES)",
        "TAP-R",
        "TAP-02",
        "TAP-03",
        "TAP-04",
    }

def test_lote_y_redondeo_son_suficientes_y_minimos():
    # Un cociente entero no necesita otra máquina; un exceso sí.
    assert MOD.numero_unidades(Decimal("67.68"), 5640) == 1
    assert MOD.numero_unidades(Decimal("67.680001"), 5640) == 2
