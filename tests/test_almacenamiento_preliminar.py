"""Comprueba capacidad fisica y recuento de calles del escenario de almacen."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "almacenamiento", ROOT / "scripts/calcular_almacenamiento_preliminar.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def config():
    return json.loads(
        (ROOT / "data/emplazamiento/almacenamiento-preliminar.json").read_text("utf-8")
    )["disposicion"]


@pytest.mark.parametrize("cantidad", [1, 101, 1406, 1607])
@pytest.mark.parametrize("niveles", [1, 2, 3])
def test_conserva_cargas_y_acceso_sin_duplicar_calles(cantidad, niveles):
    cfg = config()
    plano = MODULE.disponer(cantidad, 2, niveles, 3.8, cfg)
    assert plano["capacidad_bastidores"] >= 2 * cantidad
    pares = 2 * plano["pares_filas_por_familia"]
    assert plano["pasillos_longitudinales"] == pares + 1
    largo, ancho = plano["lados_m"]
    assert largo == pytest.approx(plano["posiciones_por_fila"] * 1.1 + 7.6)
    assert ancho == pytest.approx(2 * pares * 1.3 + (pares + 1) * 3.8)
    assert plano["superficie_m2"] == pytest.approx(largo * ancho, abs=0.001)
    assert max(largo, ancho) / min(largo, ancho) <= 2


def test_restriccion_de_almacen_y_niveles_no_desaparece():
    cfg = config()
    suelo = MODULE.disponer(1406, 2, 1, 3.8, cfg)
    elevado = MODULE.disponer(1406, 2, 3, 3.8, cfg)
    assert suelo["superficie_m2"] > 8744
    assert 3374.4 / 3 < elevado["superficie_m2"] < 6000
    assert (
        MODULE.disponer(1607, 2, 3, 3.8, cfg)["superficie_m2"]
        > elevado["superficie_m2"]
    )
    assert (
        MODULE.disponer(1406, 2, 3, 4.2, cfg)["superficie_m2"]
        > elevado["superficie_m2"]
    )


def test_cero_reserva_no_crea_almacen_ficticio():
    assert MODULE.disponer(0, 2, 1, 3.8, config())["superficie_m2"] == 0


def test_resultado_no_declara_admisibilidad_ni_inventa_catastral():
    cfg = json.loads(
        (ROOT / "data/emplazamiento/almacenamiento-preliminar.json").read_text("utf-8")
    )
    reserva = json.loads((ROOT / cfg["reserva"]).read_text("utf-8"))
    inmuebles = json.loads((ROOT / cfg["inmuebles"]).read_text("utf-8"))
    resultado = MODULE.calcular(cfg, reserva, inmuebles)
    assert len(resultado["resultados"]) == 36
    for fila in resultado["resultados"]:
        assert "admisibilidad" not in fila
        assert "ESP-ARA-01" not in {p["id"] for p in fila["cribado_area_bruta"]}
