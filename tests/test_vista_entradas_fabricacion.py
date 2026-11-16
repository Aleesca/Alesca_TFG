"""La vista conserva el significado de las cifras de origen."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import almacen_datos as datos
import vista_entradas_fabricacion as vista


def test_vista_reproduce_cargas_y_separa_lotes():
    registros = [datos.load(vista.ROOT / ruta) for ruta in (vista.CUL, vista.TAP, vista.CIG)]
    por_id = {fila[1]: fila for fila in vista.filas(*registros)}
    assert len(por_id) == 29
    assert por_id["CUL-R"][5:10] == (210, None, 900, 20, 45)
    assert por_id["TAP-01"][5] == pytest.approx(443.272)
    assert por_id["TAP-03"][3:7] == pytest.approx((210, 4, 53.1, 20))
    assert por_id["OP-80"][3:7] == pytest.approx((5040, 36, 140.6, 10))
    assert all("#/" in fila[-1] for fila in por_id.values())
