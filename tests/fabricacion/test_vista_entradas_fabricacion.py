"""La vista conserva el significado de las cifras de origen."""

import pytest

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
