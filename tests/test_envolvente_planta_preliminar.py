"""Comprueba el calculo reproducible de la envolvente preliminar de planta (A + almacen)."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "envolvente_planta", ROOT / "scripts/calcular_envolvente_planta_preliminar.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def cargar_entradas():
    cfg = json.loads(
        (ROOT / "data/emplazamiento/envolvente-planta-preliminar.json").read_text(
            "utf-8"
        )
    )
    almacen = json.loads(
        (ROOT / "results/emplazamiento/almacenamiento-preliminar.json").read_text(
            "utf-8"
        )
    )
    return cfg, almacen


def test_intervalo_bloques_a_y_escenario_referencia():
    cfg, almacen = cargar_entradas()
    res = MODULE.calcular(cfg, almacen)
    assert res["resumen_bloques_A"]["num_bloques"] == 8
    assert res["resumen_bloques_A"]["intervalo_A_m2"] == [2640.0, 4290.0]
    assert res["resumen_espacio_exterior_camiones"]["num_zonas_exteriores"] == 3
    assert res["resumen_espacio_exterior_camiones"]["intervalo_E_camiones_m2"] == [
        3200.0,
        4800.0,
    ]

    ref = res["escenario_referencia_entregas_continuadas"]
    assert ref["superficie_almacen_m2"] == pytest.approx(4811.06)
    assert ref["superficie_planta_total_intervalo_m2"] == [7451.06, 9101.06]
    assert ref["superficie_parcela_minima_total_intervalo_m2"] == [10651.06, 13901.06]

    assert res["sintesis_cribado"][
        "parcelas_compatibles_escenario_referencia_cota_estandar"
    ] == [
        "ESP-GAL-03",
        "ESP-ARA-01",
        "ESP-ARA-03",
    ]
    assert res["sintesis_cribado"][
        "parcelas_excedidas_escenario_referencia_incluso_cota_minima"
    ] == [
        "ESP-CYL-01",
        "ESP-CYL-02",
        "ESP-GAL-01",
    ]


def test_sensibilidad_entregas_interrumpidas_reduce_almacen():
    cfg, almacen = cargar_entradas()
    res = MODULE.calcular(cfg, almacen)
    sens = res["sensibilidad_entregas_interrumpidas"]
    assert sens["superficie_almacen_m2"] == pytest.approx(885.48)
    assert sens["superficie_planta_total_intervalo_m2"] == [3525.48, 5175.48]
    assert sens["superficie_parcela_minima_total_intervalo_m2"] == [6725.48, 9975.48]
    for p in sens["contraste_parcelas"]:
        assert p["cabe_cota_minima_A"] is True
        assert p["cabe_cota_estandar_A"] is True


def test_archivo_resultado_sincronizado():
    cfg, almacen = cargar_entradas()
    esperado = MODULE.calcular(cfg, almacen)
    guardado = json.loads(
        (ROOT / "results/emplazamiento/envolvente-planta-preliminar.json").read_text(
            "utf-8"
        )
    )
    assert guardado["resumen_bloques_A"] == esperado["resumen_bloques_A"]
    assert (
        guardado["resumen_espacio_exterior_camiones"]
        == esperado["resumen_espacio_exterior_camiones"]
    )
    assert (
        guardado["escenario_referencia_entregas_continuadas"]
        == esperado["escenario_referencia_entregas_continuadas"]
    )
    assert (
        guardado["sensibilidad_entregas_interrumpidas"]
        == esperado["sensibilidad_entregas_interrumpidas"]
    )
    assert guardado["sintesis_cribado"] == esperado["sintesis_cribado"]
