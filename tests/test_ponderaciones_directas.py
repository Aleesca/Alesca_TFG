"""Conservación de la importancia recibida al cambiar de jerarquía."""

import json
import runpy
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
script = runpy.run_path(str(REPO / "scripts/calcular_ponderaciones_emplazamiento.py"))
calcular = script["calcular"]
actualizar_inmuebles = script["actualizar_inmuebles"]


def test_priorities_are_allocated_once_and_unknowns_keep_their_weight():
    texto = (REPO / "data/emplazamiento/mis_valoraciones.md").read_text(
        encoding="utf-8-sig"
    )
    result = calcular(texto)
    assert result["suma_valoraciones"] == 10
    assert result["masa_admisibilidad"] == pytest.approx(0.01942)
    assert sum(result["pesos_indicadores"].values()) == pytest.approx(1)
    assert result["pesos_indicadores"]["L-01"] == pytest.approx(1.4078 / 9.8058)
    assert result["pesos_indicadores"]["E-01"] == pytest.approx(4.2718 / 9.8058)
    assert len(result["correspondencia"]) == 15
    with pytest.raises(ValueError, match="duplicada"):
        calcular(texto + "\nDemanda local\t0.9709\n")
    with pytest.raises(ValueError, match="quince"):
        calcular(texto.replace("Demanda local\t0.9709", "Otro factor\t0.9709"))


def test_replacement_does_not_inherit_old_capacity_price_or_admission():
    registro = json.loads(
        (REPO / "data/emplazamiento/identificacion-inmuebles.json").read_text(
            encoding="utf-8"
        )
    )
    nueva = next(f for f in registro["inmuebles"] if f.get("sustituye"))
    registro["inmuebles"] = [nueva]
    original = nueva["sustituye"]
    model = {
        "parques": [{"id": original, "nombre": "Inmueble artificial anterior"}],
        "datos": [{"alternativa": original, "valor": 99}],
        "costes": [{"alternativa": original, "inicial": 100, "anual": 12}],
        "admisibilidad": [
            {
                "alternativa": original,
                "estado": "cumple",
                "encaje_geometrico": "comprobado",
            }
        ],
        "capacidades": [
            {"alternativa": original, "magnitud": "superficie_parcela", "valor": 42000},
            {"alternativa": original, "magnitud": "potencia", "valor": 1000},
        ],
    }
    updated = actualizar_inmuebles(model, registro)
    assert updated["parques"][0]["id"] == "ESP-ARA-03"
    assert updated["capacidades"][0]["valor"] == 33773
    assert updated["capacidades"][1]["valor"] is None
    assert updated["datos"][0]["valor"] is None
    assert updated["costes"][0]["inicial"] is None
    assert updated["costes"][0]["anual"] is None
    assert updated["admisibilidad"][0]["estado"] == "inconcluso"
    assert updated["admisibilidad"][0]["encaje_geometrico"] is None
    assert model["capacidades"][0]["valor"] == 42000
