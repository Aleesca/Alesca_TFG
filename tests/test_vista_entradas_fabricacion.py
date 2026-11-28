"""La vista conserva el significado de las cifras de origen."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import almacen_datos as datos
import vista_entradas_fabricacion as vista


def test_vista_reproduce_cargas_y_separa_lotes():
    registros = [
        datos.load(vista.ROOT / ruta)
        for ruta in (vista.CUL, vista.TAP, vista.CIG, vista.RECUENTO)
    ]
    operaciones, grupos = vista.filas(*registros)
    por_id = {fila[1]: fila for fila in operaciones}
    assert len(por_id) == 29
    assert por_id["CUL-R"][5:7] == (210, None)
    assert por_id["TAP-01"][5] == pytest.approx(310.072)
    assert por_id["TAP-03"][3:7] == pytest.approx((210, 4, 52.5, 20))
    assert por_id["OP-80"][3:7] == pytest.approx((5040, 36, 140, 15))
    assert por_id["CUL-03"][3] == 200
    assert por_id["CUL-04"][3] == 630
    reglajes = [grupo for grupo in grupos if grupo[2] == "turn_mill_OP30_40_50"]
    assert len(reglajes) == 1
    assert reglajes[0][4:7] == (1800, 1000, 1.8)
    ciguenal = {op["op"]: op for op in registros[2]["operaciones"]}
    assert [ciguenal[op]["prep_lote_s"] for op in ("OP-30", "OP-40", "OP-50")] == [
        1800,
        0,
        0,
    ]
    assert ciguenal["OP-140"]["desglose_proceso_s"] == {
        "control_paso_brida": 30,
        "resto_control_final_y_proteccion": 48,
    }
    assert len({por_id[x][7] for x in ("CUL-01.2", "CUL-01.3", "CUL-01.4")}) == 1
    assert sum(g[6] for g in grupos if g[0] == "CUL" and g[2] == "centro_culata") == 150
    for recurso, carga in (
        ("centro_culata", 2684.874),
        ("centro_tapa", 311.272),
        ("horno_revenido_OP80", 140.6),
    ):
        ciclo = sum(op[5] for op in operaciones if op[2] == recurso)
        preparacion = sum(g[6] for g in grupos if g[2] == recurso)
        assert ciclo + preparacion == pytest.approx(carga)
    assert all("#/" in fila[-1] for fila in por_id.values())


def test_rechaza_grupo_desactualizado():
    registros = [
        datos.load(vista.ROOT / ruta)
        for ruta in (vista.CUL, vista.TAP, vista.CIG, vista.RECUENTO)
    ]
    registros[0]["operaciones"][0]["piezas_lote_preparacion"] += 1
    with pytest.raises(ValueError, match="desactualizado"):
        vista.filas(*registros)
