"""Protect the current municipality-to-site calendar attribution."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "calendario_emplazamiento", ROOT / "scripts/calcular_calendario_emplazamiento.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def configuracion():
    return json.loads(
        (ROOT / "data/emplazamiento/calendario-2025.json").read_text("utf-8")
    )


def test_subconjunto_con_calendario_propio():
    config = configuracion()
    assert config["espacios"] == {
        "ESP-CYL-01": ["Magaz de Pisuerga"],
        "ESP-ARA-01": ["Teruel"],
        "ESP-ARA-03": ["Zaragoza"],
        "ESP-CYL-04": ["Soria"],
    }
    municipios_asignados = {
        municipio
        for municipios in config["espacios"].values()
        for municipio in municipios
    }
    assert "Vigo" not in municipios_asignados
    assert "As Neves" not in municipios_asignados
    assert config["municipios"]["Vigo"]["fechas"] == [
        "2025-03-04",
        "2025-03-28",
    ]


def test_pont_caldelas_festivos_y_correccion_dog():
    config = configuracion()
    ponte = config["municipios"]["Ponte Caldelas"]
    assert ponte["fechas"] == ["2025-04-21", "2025-09-03"]
    assert ponte["fuentes"] == ["galicia_locales", "galicia_locales_correccion"]
    assert config["fuentes"]["galicia_locales_correccion"].endswith(
        "AnuncioG0767-100125-0002_gl.html"
    )


def test_cuatro_cadencias_base_sin_atribuciones_duplicadas():
    resultado = MODULE.calcular(configuracion())
    filas = [
        fila
        for fila in resultado["calendarios"]
        if fila["escenario_calendario"] == "BASE"
    ]
    assert len(filas) == 4
    assert sum(fila["espacio_id"] == "ESP-CYL-04" for fila in filas) == 1
    assert not any(fila["espacio_id"] == "ESP-GAL-03" for fila in filas)
    soria = next(fila for fila in filas if fila["espacio_id"] == "ESP-CYL-04")
    assert soria["municipio_posible"] == "Soria"
    assert soria["municipio_atribuido"] is True
    assert {"2025-06-26", "2025-10-02"} <= set(soria["sin_apertura_laborables"])
