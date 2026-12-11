"""Comprobaciones del balance nominal y sus límites de agrupación."""

import importlib.util
from decimal import Decimal
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "recuento", ROOT / "scripts/fabricacion/calcular_recuento_puestos.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def resultado():
    datos = {
        clave: _datos_sqlite.load(ROOT / ruta) for clave, ruta in MOD.ENTRADAS.items()
    }
    return MOD.calcular(**datos), datos


def test_cada_operacion_ocupa_un_solo_puesto():
    calculo, datos = resultado()
    ids = [op for fila in calculo["puestos"] for op in fila["operaciones"]]
    assert len(ids) == len(set(ids))
    assert set(ids) == {op["id"] for op in datos["ruta"]["operaciones"]} | {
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
