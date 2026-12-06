"""Check municipality-to-site calendar attribution for the 2025 case."""

import importlib.util
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "calendario_emplazamiento", ROOT / "scripts/emplazamiento/calcular_calendario_emplazamiento.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def configuracion():
    return _datos_sqlite.load(ROOT / "data/emplazamiento/calendario-2025.json")


def test_subconjunto_con_calendario_propio():
    config = configuracion()
    assert config["espacios"] == {
        "ESP-ARA-01": ["Teruel"],
        "ESP-ARA-03": ["Zaragoza"],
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


def test_cadencias_base_sin_atribuciones_duplicadas():
    resultado = MODULE.calcular(configuracion())
    filas = [
        fila
        for fila in resultado["calendarios"]
        if fila["escenario_calendario"] == "BASE"
    ]
    assert len(filas) == 2
    assert sum(fila["espacio_id"] == "ESP-ARA-01" for fila in filas) == 1
    assert not any(fila["espacio_id"] == "ESP-GAL-03" for fila in filas)
    teruel = next(fila for fila in filas if fila["espacio_id"] == "ESP-ARA-01")
    assert teruel["municipio_posible"] == "Teruel"
    assert teruel["municipio_atribuido"] is True
