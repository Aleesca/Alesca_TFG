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


def test_modo_academico_conserva_la_aptitud_inconclusa_sin_elegir():
    criteria, matrix = sample_inputs()
    matrix["modo"] = M.ACADEMIC_MODE
    requirements = matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]
    requirements["A-02"]["estado"] = "inconcluso"
    result = M.evaluate(criteria, matrix)
    assert result["parcelas"][0]["aptitud"] == "inconcluso"
    assert result["emplazamiento_elegido"] is None


def test_no_admite_cumplimiento_sin_evidencia():
    criteria, matrix = sample_inputs()
    requirements = matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]
    requirements["A-03"]["evidencia"] = []
    with pytest.raises(ValueError, match="evidencia"):
        M.evaluate(criteria, matrix)


def test_juicio_academico_elige_sin_convertir_lo_inconcluso_en_cumplimiento():
    criteria, matrix = sample_inputs()
    matrix["modo"] = M.ACADEMIC_MODE
    matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]["A-02"]["estado"] = (
        "inconcluso"
    )
    result = M.evaluate(criteria, matrix)
    decision = {
        "espacio_id": "ARTIFICIAL",
        "tipo_decision": "juicio_tecnico_academico",
        "requiere_ampliacion_conceptual": True,
        "fundamentos": ["caso de prueba"],
        "contrapartidas": ["incertidumbre"],
        "condiciones": "A-02 inconcluso",
    }
    concepts = {
        "casos": [
            {
                "espacio_id": "ARTIFICIAL",
                "ampliacion_ilustrada_m2": 10,
                "comprobaciones_geometricas": {"contencion": True},
            }
        ]
    }
    M.incorporar_decision(result, decision, concepts)
    assert result["emplazamiento_elegido"] == "ARTIFICIAL"
    assert result["parcelas"][0]["aptitud"] == "inconcluso"
    concepts["casos"][0]["ampliacion_ilustrada_m2"] = None
    with pytest.raises(ValueError, match="ampliación"):
        M.incorporar_decision(result, decision, concepts)


def test_reabrir_decision_retira_la_eleccion_anterior():
    result = {
        "emplazamiento_elegido": "ANTERIOR",
        "decision_adoptada": {"anterior": True},
    }
    decision = {"estado": "en_revision", "espacio_id": None}
    M.incorporar_decision(result, decision, {})
    assert result["emplazamiento_elegido"] is None
    assert "decision_adoptada" not in result
    decision["espacio_id"] = "OTRA"
    with pytest.raises(ValueError, match="reabierta"):
        M.incorporar_decision(result, decision, {})


def test_la_eleccion_exige_amplitud_maxima_de_tres_puntos():
    resolution = M.score_resolution(
        [
            {"espacio_id": "A", "intervalo_balance_0_100": [49, 52]},
            {"espacio_id": "B", "intervalo_balance_0_100": [49, 53]},
        ]
    )
    assert resolution["candidaturas_pendientes"] == ["B"]
    result = {"modo": M.ACADEMIC_MODE, "resolucion_de_notas": resolution}
    with pytest.raises(ValueError, match="amplitud máxima de 3 puntos"):
        M.incorporar_decision(result, {"espacio_id": "A"}, {})
