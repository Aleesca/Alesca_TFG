"""La reconstrucción métrica no acredita un título ni sustituye la cabida del lote."""

import importlib
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

pytest.importorskip("shapely", reason="requiere --group geometria")  # noqa: TID251
pytest.importorskip("matplotlib", reason="requiere --group geometria")  # noqa: TID251
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def inputs(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    model = importlib.import_module("contrastar_identidad_platea")
    record = _datos_sqlite.load(ROOT / model.RECORD)
    config = _datos_sqlite.load(ROOT / model.CONFIG)
    return model, record, config


def test_cabidas_distintas_y_alineacion_sin_inventar_segregacion(inputs):
    model, record, config = inputs
    result = model.calculate(record, config)
    assert result["superficie_ficha_m2"] == 35200.36
    assert result["superficie_catastral_declarada_m2"] == 62380
    assert result["superficie_local_desde_cotas_m2"] == pytest.approx(35199.84)
    assert result["diferencia_cabidas_documentales_m2"] == pytest.approx(27179.64)
    assert result["ajuste_rigido_exploratorio"]["error_maximo_vertices_m"] < 0.05
    assert result["segregacion_o_adquisicion_acreditadas"] is False
    assert result["georreferenciacion_lote_verificada"] is False


def test_no_cambia_cabida_individual_por_la_unidad_mayor(inputs):
    model, record, config = inputs
    next(c for c in config["casos"] if c["espacio_id"] == "ESP-ARA-01")[
        "superficie_documental_m2"
    ] = 62380
    with pytest.raises(ValueError, match="cabida de ficha"):
        model.calculate(record, config)


def test_no_acepta_cualquier_unidad_catastral_para_alinear(inputs):
    model, record, config = inputs
    record["catastro"]["referencia"] = "OTRA"
    with pytest.raises(ValueError, match="Referencia catastral"):
        model.calculate(record, config)
