"""Check annual balance, overlapping holidays and aggregate container rounding."""

import importlib.util
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "reserva_cierre", ROOT / "scripts/fabricacion/calcular_reserva_cierre.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def entradas():
    config = _datos_sqlite.load(ROOT / "data/emplazamiento/entregas-cliente-2025.json")
    calendario = _datos_sqlite.load(ROOT / config["calendario_productivo"])
    return config, calendario


def test_balance_anual_y_festivo_dentro_del_cierre():
    continuadas, interrumpidas = MODULE.calcular(*entradas())["escenarios"]
    assert continuadas["jornadas_entrega"] == 249
    assert interrumpidas["jornadas_entrega"] == 235
    fechas = continuadas["fechas_entrega_durante_cierre"]
    assert len(fechas) == 14 and "2025-08-15" not in fechas
    assert continuadas["reserva_cierre"]["piezas_por_familia"] == pytest.approx(
        300000 * 14 / 249
    )
    assert (
        continuadas["reserva_cierre"]["piezas_enteras_necesarias_por_familia"] == 16868
    )
    assert continuadas["reserva_cierre"]["huella_ambas_familias_m2"] == 3374.4
    assert interrumpidas["reserva_cierre"]["piezas_por_familia"] == 0
    for fila in (continuadas, interrumpidas):
        assert fila["jornadas_entrega"] * fila[
            "piezas_por_jornada_media_y_familia"
        ] == pytest.approx(300000)


def test_redondeo_conjunto_no_suma_de_dias_ni_de_bloques():
    config, calendario = entradas()
    config["demanda_anual_por_familia"] = 100
    fila = MODULE.calcular(config, calendario)["escenarios"][0]
    assert fila["reserva_cierre"]["bastidores_por_familia"] == 1
    assert (
        fila["proteccion_reposicion"][0]["reserva_mas_proteccion_si_coinciden"][
            "bastidores_por_familia"
        ]
        == 1
    )


def test_cierre_invertido_se_rechaza():
    config, calendario = entradas()
    calendario["cierres"]["BASE"] = ["2025-08-21", "2025-08-01"]
    with pytest.raises(ValueError, match="Cierre inválido"):
        MODULE.calcular(config, calendario)
