"""Volumen variable sin convertir sensibilidad de recursos en capacidad probada."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]


def test_volumen_modifica_carga_y_almacen_sin_validar_encaje(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    module = importlib.import_module("calcular_escenarios_produccion")
    config = _datos_sqlite.load(ROOT / module.CONFIG)
    low, base, high = module.calcular(config)["escenarios"]
    assert (
        low["capacidad"]["intervalo_comun_exigente_s"]
        > base["capacidad"]["intervalo_comun_exigente_s"]
        > high["capacidad"]["intervalo_comun_exigente_s"]
    )
    assert (
        low["almacen_referencia_m2"]
        < base["almacen_referencia_m2"]
        < high["almacen_referencia_m2"]
    )
    assert base["superficie_interior_conceptual_m2"] == pytest.approx(
        [7451.06, 9679.12]
    )
    assert high["dotacion_acreditada"] is None
    assert all(
        alto["margen_escalar_sobre_extremo_holgado_m2"]
        < referencia["margen_escalar_sobre_extremo_holgado_m2"]
        for alto, referencia in zip(
            high["contraste_naves"], base["contraste_naves"], strict=True
        )
    )
    assert all(
        p["encaje_geometrico_de_este_escenario"].startswith("pendiente")
        for p in high["contraste_naves"]
    )
    # Dos recursos equivalentes reducen a la mitad la fraccion necesaria.
    fractions = high["lavado_ciguenal_fraccion_requerida_por_recursos"]
    assert fractions[1]["fraccion_efectiva_minima"] == pytest.approx(
        fractions[0]["fraccion_efectiva_minima"] / 2
    )
    for scenario in (low, base, high):
        levels = {
            r["niveles_incluido_suelo"]: r
            for r in scenario["sensibilidad_niveles_misma_politica"]
        }
        assert set(levels) == {1, 2, 3}
        assert len({r["bastidores_por_familia"] for r in levels.values()}) == 1
        assert levels[2]["superficie_almacen_m2"] > levels[3]["superficie_almacen_m2"]
        assert levels[2]["encaje_geometrico"].startswith("pendiente")
        assert levels[2]["superficie_interior_conceptual_m2"][1] == pytest.approx(
            levels[2]["superficie_almacen_m2"] + 4868.06, abs=0.01
        )
