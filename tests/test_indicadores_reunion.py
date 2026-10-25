"""El cambio de indicador no hereda notas ni convierte ausencias en ventajas."""

import gzip
import importlib.util
import json
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "reunion", ROOT / "scripts/actualizar_indicadores_reunion.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def test_tasa_no_confunde_numero_de_delitos_con_exposicion():
    assert M.tasa_robos(20, 10000) == 2
    assert M.tasa_robos(200, 100000) == 2
    with pytest.raises(ValueError):
        M.tasa_robos(20, 0)


def test_servicio_desconocido_no_es_ausente_ni_confirmado():
    dims = [{"estado": "confirmado", "fuentes": ["artificial"]}] * 3 + [
        {"estado": "desconocido"}
    ]
    assert M.servicios_publicos(dims) == [75, 100]
    dims[-1] = {"estado": "ausencia_probada"}
    assert M.servicios_publicos(dims) == [75, 75]


def test_humedad_exige_periodo_completo_y_no_imputa_huecos():
    with gzip.open(ROOT / M.HUMIDITY, "rt", encoding="utf-8") as stream:
        response = json.load(stream)["responses"][0]
    assert M.humedad_media(response) == pytest.approx(67.062, abs=0.001)
    for value in (None, float("nan"), 101, True):
        invalid = deepcopy(response)
        invalid["daily"]["relative_humidity_2m_mean"][0] = value
        with pytest.raises(ValueError):
            M.humedad_media(invalid)
    invalid = deepcopy(response)
    invalid["daily"]["time"].pop()
    with pytest.raises(ValueError, match="incompleto"):
        M.humedad_media(invalid)


def test_sustituta_usa_su_serie_y_no_la_de_la_retirada():
    series = M.humedades_activas(["ESP-CYL-04"])
    path, _, response = series["ESP-CYL-04"]
    assert "valcorba" in path
    assert response["requested_point"]["espacio_id"] == "ESP-CYL-04"
    assert M.humedad_media(response) == pytest.approx(66.59034495345865)
    identities = ["ESP-CYL-01", "ESP-ARA-01", "ESP-ARA-03", "ESP-CYL-04"]
    assert list(M.humedades_activas(identities)) == identities


def test_no_reutiliza_serie_retirada_si_falta_la_nueva(monkeypatch):
    monkeypatch.setattr(M, "HUMIDITY_SOURCES", [M.HUMIDITY])
    with pytest.raises(ValueError, match="Falta una serie propia"):
        M.humedades_activas(["ESP-CYL-04"])
