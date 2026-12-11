"""El desconocimiento no debe generar notas bajas ni pesos redistribuidos."""

import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "balance", ROOT / "scripts/emplazamiento/evaluar_comparacion_emplazamientos.py"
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
                "aptitud_fisica_y_legal": {
                    "requisitos": {
                        f"A-{i:02}": {
                            "estado": "cumple",
                            "evidencia": ["caso_artificial"],
                        }
                        for i in range(1, 8)
                    }
                },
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
    assert row["aptitud"] == "cumple"
    assert result["emplazamiento_elegido"] is None


def test_el_cribado_precede_a_notas_y_no_confunde_ausencia_con_fallo():
    criteria, matrix = sample_inputs()
    requirements = matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]
    requirements["A-02"]["estado"] = "inconcluso"
    result = M.evaluate(criteria, matrix)
    assert result["parcelas"] == []
    assert result["pendientes_de_admisibilidad"] == [
        {"espacio_id": "ARTIFICIAL", "requisitos_pendientes": ["A-02"]}
    ]
    assert result["prioridad_para_reducir_incertidumbre"] == []
    requirements["A-02"]["estado"] = "incumple"
    with pytest.raises(ValueError, match="incompatible"):
        M.evaluate(criteria, matrix)
