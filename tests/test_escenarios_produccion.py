"""Demanda única y sensibilidades de recursos sin acreditar capacidad."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]


def test_demanda_unica_y_rendimiento_de_diseno(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    module = importlib.import_module("calcular_escenarios_produccion")
    config = datos.load(ROOT / module.CONFIG)
    rows = module.calcular(config)["escenarios"]
    assert len(rows) == 1
    calendario = datos.load(ROOT / "data/emplazamiento/calendario-2025.json")
    assert calendario["volumenes_por_familia"] == [300000]
    fuentes = datos.load(ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json")
    assert fuentes["media_adoptada"] is None
    assert set(fuentes["rendimiento_adoptado"].values()) == {1 - 164 / 17441}
    base = rows[0]
    assert base["dotacion_acreditada"] is None
    fractions = base["lavado_ciguenal_fraccion_requerida_por_recursos"]
    assert fractions[1]["fraccion_efectiva_minima"] == pytest.approx(
        fractions[0]["fraccion_efectiva_minima"] / 2
    )
    levels = {
        r["niveles_incluido_suelo"]: r
        for r in base["sensibilidad_niveles_misma_politica"]
    }
    assert set(levels) == {1, 2, 3}
    assert len({r["bastidores_por_familia"] for r in levels.values()}) == 1
    assert levels[2]["superficie_almacen_m2"] > levels[3]["superficie_almacen_m2"]
