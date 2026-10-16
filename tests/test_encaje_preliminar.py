"""Verificaciones independientes de contencion y casos limite."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "encaje", ROOT / "scripts/calcular_encaje_preliminar.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def test_dependencia_almacen_desfasada():
    cfg = json.loads((ROOT / "data/emplazamiento/encaje-preliminar.json").read_text())
    cfg["almacen_estudio_m"] = [58.6, 82.2]
    with pytest.raises(ValueError, match="Dimensiones de almacen desfasadas"):
        M.calculate(cfg)


@pytest.mark.parametrize(
    "field,value", [("referencia_catastral", "OTRA"), ("epsg", 25830)]
)
def test_rechaza_identidad_gml_incompatible(field, value):
    cfg = json.loads((ROOT / "data/emplazamiento/encaje-preliminar.json").read_text())
    cfg[field] = value
    with pytest.raises(ValueError, match="Referencia o CRS"):
        M.calculate(cfg)


def test_rectangulo_inviable_y_retranqueo():
    poly = [[0, 0], [20, 0], [20, 20], [0, 20]]
    constraints = M.planes(poly, 0, 3, 2)
    assert not M.anchor_region(poly, constraints, 17, 16)
    region = M.anchor_region(poly, constraints, 16, 15)
    assert region
    assert all(abs(p[0] - 2) < 1e-7 and abs(p[1] - 3) < 1e-7 for p in region)


def test_reigosa_contencion_y_area():
    cfg = json.loads((ROOT / "data/emplazamiento/encaje-preliminar.json").read_text())
    result = M.calculate(cfg)
    assert result["pruebas"][0]["cabe_geometricamente"]
    assert not result["pruebas"][1]["cabe_geometricamente"]
    assert "franja_estudio" not in result["geometrias"]
    assert abs(result["geometrias"]["almacen_estudio"]["area_m2"] - 4811.06) < 1e-6
    assert abs(result["geometrias"]["base"]["area_m2"] - 12000) < 1e-6
    parcel = result["parcela_local_m"]
    for shape in result["geometrias"].values():
        for point in shape["vertices_locales_m"]:
            # Distancia de cada punto a cada borde con producto vectorial.
            for i, (a, b) in enumerate(
                zip(parcel, parcel[1:] + parcel[:1], strict=True)
            ):
                dx, dy = b[0] - a[0], b[1] - a[1]
                distance = (dx * (point[1] - a[1]) - dy * (point[0] - a[0])) / (
                    dx * dx + dy * dy
                ) ** 0.5
                assert distance >= (10 if i == 1 else 5) - 1e-7
    base = result["geometrias"]["base"]["vertices_locales_m"]
    for p in result["geometrias"]["almacen_estudio"]["vertices_locales_m"]:
        assert base[0][0] <= p[0] <= base[1][0]
        assert base[0][1] <= p[1] <= base[2][1]
