"""El desconocimiento no debe generar notas bajas ni pesos redistribuidos."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "balance", ROOT / "scripts/evaluar_comparacion_emplazamientos.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def sample_inputs():
    criteria = {"criterios": [{"nombre": str(i), "peso": 1 / 15} for i in range(15)]}
    matrix = {
        "parcelas": [
            {
                "espacio_id": "ARTIFICIAL",
                "evaluaciones": [
                    {
                        "criterio": "0",
                        "peso": 1 / 15,
                        "nota_o_intervalo": 75,
                        "estado": "artificial",
                    }
                ],
                "aptitud_fisica_y_legal": {"estado": "sin_comprobar"},
            }
        ]
    }
    return criteria, matrix


def test_unknown_preserves_original_weights_and_no_selection():
    criteria, matrix = sample_inputs()
    result = M.evaluate(criteria, matrix)
    row = result["parcelas"][0]
    assert row["intervalo_balance_0_100"] == pytest.approx([5, 98 + 1 / 3])
    assert row["peso_con_nota_puntual"] == pytest.approx(1 / 15)
    assert row["detalle"][1]["nota_o_intervalo"] == [0, 100]
    assert row["aptitud"] == "sin_comprobar"
    assert result["emplazamiento_elegido"] is None


def test_invalid_or_duplicate_evidence_cannot_change_weighting():
    criteria, matrix = sample_inputs()
    matrix["parcelas"][0]["evaluaciones"][0]["peso"] = 0.5
    with pytest.raises(ValueError, match="Peso"):
        M.evaluate(criteria, matrix)
    criteria, matrix = sample_inputs()
    matrix["parcelas"][0]["evaluaciones"] *= 2
    with pytest.raises(ValueError, match="duplicadas"):
        M.evaluate(criteria, matrix)
    for value in ([90, 10], -1, True, float("nan")):
        with pytest.raises(ValueError):
            M.bounds(value)
