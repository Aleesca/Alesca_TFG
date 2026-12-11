"""Demanda única y sensibilidades de recursos sin acreditar capacidad."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]


def test_demanda_unica_y_rendimiento_de_diseno(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    module = importlib.import_module("calcular_escenarios_produccion")
    config = datos.load(ROOT / module.CONFIG)
    rows = module.calcular(config)["escenarios"]
    assert len(rows) == 1
    base = rows[0]
    assert base["dotacion_acreditada"] is None
    fractions = base["lavado_ciguenal_fraccion_requerida_por_recursos"]
    assert fractions[1]["fraccion_efectiva_minima"] == pytest.approx(
        fractions[0]["fraccion_efectiva_minima"] / 2
    )
