"""La vista conserva el significado de las cifras de origen."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import almacen_datos as datos
import vista_entradas_fabricacion as vista


def test_rechaza_grupo_desactualizado():
    registros = [
        datos.load(vista.ROOT / ruta)
        for ruta in (vista.CUL, vista.TAP, vista.CIG, vista.RECUENTO)
    ]
    registros[0]["operaciones"][0]["piezas_lote_preparacion"] += 1
    with pytest.raises(ValueError, match="desactualizado"):
        vista.filas(*registros)
