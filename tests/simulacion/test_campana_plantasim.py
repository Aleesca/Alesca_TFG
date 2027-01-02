"""Campaña emparejada, reanudación y regeneración de una traza."""

import json

import pytest

import campana_plantasim as campana
import escenarios_plantasim as escenarios
import exportar_turno as exportar


def test_pares_y_regeneracion(tmp_path):
    cambios = {"tecnicos": {"poli": 3}, "intervalos_s": {"TAP": 68}}
    informe = campana.ejecutar({}, cambios, 2, tmp_path)
    datos = json.loads(informe.read_text(encoding="utf-8"))
    par = datos["pares"][1]
    turno = exportar.calcular(cambios=cambios, replica=1)
    for f, balance in turno["balance"].items():
        assert par["B"][f] == balance["buenas"]
    assert datos["manifiesto"]["tecnicos"]["B"]["poli"] == 3
    assert par["B"]["bloqueo_min"] == pytest.approx(
        sum(x["bloqueo_s"] for x in turno["resumen_motor"]["ventana"]["estaciones"].values()) / 60
    )
    primera = informe.parent / "replica-0.json"
    marca = primera.stat().st_mtime_ns
    (informe.parent / "replica-1.json").unlink()
    campana.ejecutar({}, cambios, 2, tmp_path)
    assert primera.stat().st_mtime_ns == marca
    assert json.loads(informe.read_text(encoding="utf-8")) == datos


def test_intervalo_sobre_diferencias_no_sobre_medias_independientes():
    pares = [{"A": {"TAP": n}, "B": {"TAP": n + 2}} for n in (100, 200, 300)]
    est = campana.comparar(pares)["TAP"]
    assert est["ic95_inf"] == est["ic95_sup"] == 2


@pytest.mark.parametrize(
    "cambios",
    [
        {"parque_extra": {"centro_tapa": 1}},
        {"intervalos_s": {"TAP": 0}},
        {"recarga_flota_pct": {"Al": 10}},
        {"dotacion": {"inventado": 3}},
        {"retencion_max": {"CUL": 100000}},
        {"retrabajo_cada": 1.5},
    ],
)
def test_rechaza_parametros_incoherentes(cambios):
    with pytest.raises(ValueError):
        escenarios.preparar(cambios)
