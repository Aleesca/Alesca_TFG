"""El desconocimiento no debe generar notas bajas ni pesos redistribuidos."""

import importlib.util
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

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


def test_no_admite_cumplimientos_sin_evidencia_ni_requisitos_omitidos():
    criteria, matrix = sample_inputs()
    requirements = matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]
    requirements["A-03"]["evidencia"] = []
    with pytest.raises(ValueError, match="evidencia"):
        M.evaluate(criteria, matrix)
    requirements.pop("A-03")
    with pytest.raises(ValueError, match="siete"):
        M.evaluate(criteria, matrix)


def test_modo_academico_calcula_sin_convertir_pendientes_en_cumplimientos():
    criteria, matrix = sample_inputs()
    matrix["modo"] = M.ACADEMIC_MODE
    condition = matrix["parcelas"][0]["aptitud_fisica_y_legal"]["requisitos"]["A-02"]
    condition.update(estado="inconcluso", pendiente="Encaje hipotético")
    result = M.evaluate(criteria, matrix)
    row = result["parcelas"][0]
    assert result["modo"] == M.ACADEMIC_MODE
    assert row["aptitud"] == "inconcluso"
    assert row["condiciones_pendientes"]["A-02"]["pendiente"] == "Encaje hipotético"
    assert row["intervalo_balance_0_100"] == pytest.approx([5, 98 + 1 / 3])
    assert result["emplazamiento_elegido"] is None
    condition["estado"] = "incumple"
    with pytest.raises(ValueError, match="incompatible"):
        M.evaluate(criteria, matrix)


def test_modo_desconocido_no_relaja_cribado():
    criteria, matrix = sample_inputs()
    matrix["modo"] = "permitir_todo"
    with pytest.raises(ValueError, match="Modo"):
        M.evaluate(criteria, matrix)


def test_notas_actuales_separan_base_logistica_precio_y_aptitud():
    matrix = _datos_sqlite.load(ROOT / M.MATRIX)
    criteria = _datos_sqlite.load(ROOT / M.CRITERIA)
    live_result = M.evaluate(criteria, matrix)
    finalists = _datos_sqlite.load(ROOT / "data/emplazamiento/preseleccion.json")[
        "finalistas"
    ]
    assert [row["espacio_id"] for row in live_result["parcelas"]] == finalists
    assert {
        row["espacio_id"] for row in live_result["pendientes_de_admisibilidad"]
    } == set(finalists)
    assert all(len(row["detalle"]) == 15 for row in live_result["parcelas"])

    sample_matrix = {
        "modo": M.ACADEMIC_MODE,
        "parcelas": [
            {
                "espacio_id": eid,
                "evaluaciones": [
                    {
                        "criterio": "Integración Logística",
                        "peso": next(
                            c["peso"]
                            for c in criteria["criterios"]
                            if c["nombre"] == "Integración Logística"
                        ),
                        "nota_o_intervalo": 62.5,
                        "estado": "sintetico",
                    },
                    {
                        "criterio": "Precio Suelo",
                        "peso": next(
                            c["peso"]
                            for c in criteria["criterios"]
                            if c["nombre"] == "Precio Suelo"
                        ),
                        "nota_o_intervalo": price_grade,
                        "estado": "sintetico",
                    },
                ],
                "evidencia_criterios": [
                    {
                        "criterio": "Integración Logística",
                        "medida": {
                            "escenarios": [
                                {"escenario": "BASE", "nota_referencia": 62.5}
                            ]
                        },
                    }
                ],
                "aptitud_fisica_y_legal": {
                    "requisitos": {
                        f"A-{i:02}": {"estado": "inconcluso"} for i in range(1, 8)
                    }
                },
            }
            for eid, price_grade in (("SINT-01", 100), ("SINT-02", 50))
        ],
    }
    result = M.evaluate(criteria, sample_matrix)
    assert len(result["parcelas"]) == 2
    assert len(result["pendientes_de_admisibilidad"]) == 2
    assert all(r["aptitud"] == "inconcluso" for r in result["parcelas"])
    for parcel, row in zip(sample_matrix["parcelas"], result["parcelas"], strict=True):
        notes = {e["criterio"]: e["nota_o_intervalo"] for e in row["detalle"]}
        evidence = {e["criterio"]: e for e in parcel["evidencia_criterios"]}
        reference = next(
            s["nota_referencia"]
            for s in evidence["Integración Logística"]["medida"]["escenarios"]
            if s["escenario"] == "BASE"
        )
        assert notes["Integración Logística"] == [reference, reference]
        assert notes["Restricciones medioambientales"] == [0, 100]
        expected = 100 if parcel["espacio_id"] == "SINT-01" else 50
        assert notes["Precio Suelo"] == [expected, expected]


def test_media_de_parque_no_produce_oferta_de_adquisicion():
    prices = {
        "inmuebles": [
            {
                "espacio_id": "SINT-SIN-OFERTA",
                "precio_por_m2_publicado_eur": None,
                "precio_base_publicado_eur": None,
            },
            {
                "espacio_id": "OTRA",
                "precio_medio_derivado_eur_m2": 17.719,
                "precio_base_publicado_eur": 311596.72,
            },
        ]
    }
    rows = M.acquisition_contrast(prices)["parcelas"]
    assert rows[0]["desembolso_base_sin_iva_eur"] is None
    assert rows[0]["precio_unitario_base_eur_m2"] is None
    assert rows[1]["precio_unitario_base_eur_m2"] == 17.719
    assert rows[1]["desembolso_base_sin_iva_eur"] == 311596.72


def test_juicio_explicito_no_exige_una_identidad_ni_inventa_cumplimiento():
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
    decision["espacio_id"] = "AJENA"
    with pytest.raises(ValueError, match="notas y encaje"):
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
    assert result["decision_actual"] == decision
    decision["espacio_id"] = "OTRA"
    with pytest.raises(ValueError, match="reabierta"):
        M.incorporar_decision(result, decision, {})


def test_ponderacion_directa_exige_resolver_las_notas_antes_de_elegir():
    criteria = _datos_sqlite.load(ROOT / M.CRITERIA)
    weights = M.direct_weights(criteria)
    assert sum(weights.values()) == pytest.approx(1.0)
    assert weights["Carga impositiva"] == pytest.approx(weights["Demanda local"])
    assert weights["Carga impositiva"] > 0.09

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


def test_inventario_programa_economia_y_cribado_comparten_candidaturas():
    def read(name):
        """Lee un registro del caso para contrastar sus identidades."""
        return _datos_sqlite.load(ROOT / f"data/emplazamiento/{name}.json")

    inventory = read("identificacion-inmuebles")
    active_ids = {row["id"] for row in inventory["inmuebles"]}
    other_ids = {row["id"] for row in inventory["candidatos_en_contraste"]}
    assert len(active_ids) == 4
    assert active_ids.isdisjoint(other_ids)
    finalists = set(read("preseleccion")["finalistas"])
    assert finalists == active_ids
    assert finalists == {
        r["espacio_id"] for r in read("comparacion-criterios")["parcelas"]
    }
    cases = [r for r in read("preseleccion")["casos"] if r["espacio_id"] in finalists]
    assert sum(r["tipo"] == "parcela_individual" for r in cases) == 2
    assert other_ids == {
        r["espacio_id"]
        for r in read("envolvente-planta-preliminar")["techos_parcelas_para_contraste"]
    }
    prices = read("precios-suelo")
    assert (active_ids | other_ids) == {r["espacio_id"] for r in prices["inmuebles"]}
