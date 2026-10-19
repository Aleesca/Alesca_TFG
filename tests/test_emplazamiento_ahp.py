"""Casos artificiales separados de los parques investigados."""

import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from emplazamiento_ahp import (
    ADMISSION_IDS,
    COST_ITEMS,
    ahp,
    annual_flows,
    evaluate,
    main,
    pairwise,
    perturb,
    physical_spaces,
    range_check,
    score,
)


def evidence(**values):
    return {
        "fuente": "urn:comprobacion:artificial",
        "consulta": "2026-10-08",
        "condicion": "artificial",
        **values,
    }


@pytest.fixture
def model():
    families = [f"F{i}" for i in range(6)]
    parks = [
        {
            "id": f"PRUEBA-{i}",
            "nombre": f"Parque artificial {i}",
            "region": "R1" if i < 2 else "R2",
        }
        for i in range(4)
    ]
    criteria = [
        {
            "id": f"C{i}",
            "familia": f,
            "tipo": "numerico",
            "sentido": "max",
            "unidad": "fraccion",
        }
        for i, f in enumerate(families)
    ]
    return {
        "parametros": {
            "CR_max": 0.1,
            "tipo_datos": "artificial",
            "revision_entradas": "revisadas",
            "cobertura_territorial": "justificada",
            "unidad_economica": "EUR_2026_constantes",
        },
        "parques": parks,
        "criterios": criteria,
        "escenarios": [{"id": "BASE"}],
        "juicios": [
            {
                "grupo": "OBJ",
                "a": a,
                "b": b,
                "preferido": "igual",
                "intensidad": 1,
                "justificacion": "Comprobación de igualdad",
            }
            for i, a in enumerate(families)
            for b in families[i + 1 :]
        ],
        "escalas": [
            {"indicador": c["id"], "valor": x, "puntuacion": y}
            for c in criteria
            for x, y in [(0, 0), (1, 100)]
        ],
        "datos": [
            evidence(
                escenario="BASE",
                alternativa=p["id"],
                indicador=c["id"],
                valor=0.9 - i * 0.2,
                unidad="fraccion",
            )
            for i, p in enumerate(parks)
            for c in criteria
        ],
        "admisibilidad": [
            evidence(
                escenario="BASE", alternativa=p["id"], requisito=r, estado="cumple"
            )
            for p in parks
            for r in ADMISSION_IDS
        ],
        "costes": [],
    }


def test_known_consistent_weights_and_reciprocity():
    result = ahp([[1, 2, 4], [0.5, 1, 2], [0.25, 0.5, 1]])
    assert result["pesos"] == pytest.approx([4 / 7, 2 / 7, 1 / 7])
    assert result["lambda_max"] == pytest.approx(3)
    assert result["CR"] == pytest.approx(0, abs=1e-12)


def test_direct_weights_preserve_scores_and_do_not_fabricate_ahp(model):
    model["juicios"] = []
    weights = {f"C{i}": (i + 1) / 21 for i in range(6)}
    model["ponderacion_directa"] = {
        "pesos_indicadores": weights, "fuente": "urn:comprobacion:artificial"
    }
    result = evaluate(model)
    assert result["matrices"] == {}
    assert result["consistencia_aceptable"] is None
    assert result["metodo_ponderacion"] == "directa"
    assert result["base"]["resultados"][0]["total"] == pytest.approx(90)
    assert not any("Juicios" in s or "CR superior" in s
                   for s in result["base"]["impedimentos"])
    model["datos"][0]["valor"] = None
    result = evaluate(model)
    assert result["base"]["resultados"][0]["total"] is None
    assert result["base"]["seleccion"] is None


@pytest.mark.parametrize("invalid", [{"C0": 1}, {f"C{i}": 1 for i in range(6)}])
def test_direct_weights_require_full_normalized_coverage(model, invalid):
    model["juicios"] = []
    model["ponderacion_directa"] = {
        "pesos_indicadores": invalid, "fuente": "urn:comprobacion:artificial"
    }
    with pytest.raises(ValueError):
        evaluate(model)


def test_direct_weights_cannot_silently_replace_pairwise_judgments(model):
    model["ponderacion_directa"] = {
        "pesos_indicadores": {f"C{i}": 1 / 6 for i in range(6)},
        "fuente": "urn:comprobacion:artificial",
    }
    with pytest.raises(ValueError, match="No mezclar"):
        evaluate(model)


def test_cyclic_inconsistency_is_diagnosed():
    result = ahp([[1, 9, 1 / 9], [1 / 9, 1, 9], [9, 1 / 9, 1]])
    assert result["CR"] > 0.1


@pytest.mark.parametrize(
    "matrix", [[], [[1, 2]], [[1, 2], [1, 1]], [[1, 0], [1, 1]], [[1, np.nan], [1, 1]]]
)
def test_invalid_matrices_rejected(matrix):
    with pytest.raises(ValueError):
        ahp(matrix)


def test_pairwise_orientation_and_missing_are_preserved():
    row = {
        "a": "B",
        "b": "A",
        "preferido": "A",
        "intensidad": 3,
        "justificacion": "Caso",
    }
    original = deepcopy(row)
    result = pairwise(["A", "B"], [row])
    assert result["pesos"] == pytest.approx([0.75, 0.25])
    assert result["matriz"] == [[1, 3], [1 / 3, 1]]
    assert row == original
    assert pairwise(["A", "B"], [])["estado"] == "pendiente"
    with pytest.raises(ValueError, match="duplicada"):
        pairwise(["A", "B"], [row, {**row, "a": "A", "b": "B"}])


def test_interpolation_saturation_zero_and_unknown():
    anchors = [{"valor": x, "puntuacion": y} for x, y in [(10, 100), (20, 50), (40, 0)]]
    assert score(15, anchors, "numerico", "min") == 75
    assert score(30, anchors, "numerico", "min") == 25
    assert score(0, anchors, "numerico", "min") == 100
    assert score(80, anchors, "numerico", "min") == 0
    assert score(None, anchors, "numerico", "min") is None
    with pytest.raises(ValueError, match="contradicen"):
        score(15, anchors, "numerico", "max")


def test_qualitative_unknown_is_not_worst_level():
    anchors = [{"valor": "no", "puntuacion": 0}, {"valor": "si", "puntuacion": 100}]
    assert score("no", anchors, "cualitativo", "max") == 0
    assert score(None, anchors, "cualitativo", "max") is None
    with pytest.raises(ValueError):
        score("sin fuente", anchors, "cualitativo", "max")


@pytest.mark.parametrize("change", [-0.2, -0.1, 0.1, 0.2])
def test_weight_sensitivity_preserves_rest_proportions(change):
    result = perturb({"A": 0.4, "B": 0.35, "C": 0.25}, "A", change)
    assert sum(result.values()) == pytest.approx(1)
    assert result["A"] == pytest.approx(0.4 * (1 + change))
    assert result["B"] / result["C"] == pytest.approx(0.35 / 0.25)


def test_hierarchy_ranking_and_contributions_artificial(model):
    result = evaluate(model)
    rows = result["base"]["resultados"]
    assert [r["total"] for r in rows] == pytest.approx([90, 70, 50, 30])
    assert [r["posicion"] for r in rows] == [1, 2, 3, 4]
    assert all(
        sum(r["contribuciones"].values()) == pytest.approx(r["total"]) for r in rows
    )
    assert result["base"]["cabeza_clasificacion"] == ["PRUEBA-0"]
    assert (
        result["base"]["seleccion"] is None
    )  # Nunca resultado territorial artificial.
    assert len(result["sensibilidad"]) == 27  # 3 horizontes + 6×4 perturbaciones.


def test_hierarchical_local_weight_composition(model):
    model["criterios"].append(
        {
            "id": "C6",
            "familia": "F0",
            "tipo": "numerico",
            "sentido": "max",
            "unidad": "fraccion",
        }
    )
    model["escalas"] += [
        {"indicador": "C6", "valor": x, "puntuacion": y} for x, y in [(0, 0), (1, 100)]
    ]
    model["juicios"].append(
        {
            "grupo": "F0",
            "a": "C0",
            "b": "C6",
            "preferido": "C0",
            "intensidad": 3,
            "justificacion": "Relación 3:1 artificial",
        }
    )
    for p in model["parques"]:
        model["datos"].append(
            evidence(
                escenario="BASE",
                alternativa=p["id"],
                indicador="C6",
                valor=0,
                unidad="fraccion",
            )
        )
    first = evaluate(model)["base"]["resultados"][0]
    # Cinco familias aportan90/6; la sexta,90×0,75/6.
    assert first["total"] == pytest.approx(5 * 90 / 6 + 90 * 0.75 / 6)


def test_inconclusive_data_and_admission_block_selection(model):
    model["datos"][0]["valor"] = None
    model["admisibilidad"][7]["estado"] = "inconcluso"
    rows = evaluate(model)["base"]["resultados"]
    assert rows[0]["puntuaciones"]["C0"] is None
    assert rows[0]["total"] is None
    assert rows[1]["admisibilidad"] == "inconcluso"
    assert rows[1]["total"] is None


def test_inconsistent_weights_never_select_even_complete_data(model):
    for row in model["juicios"][:3]:
        row.update(preferido=row["a"], intensidad=9)
    result = evaluate(model)
    assert not result["consistencia_aceptable"]
    assert result["base"]["seleccion"] is None
    assert any("CR" in reason for reason in result["base"]["impedimentos"])


def test_ties_and_alternative_changes_do_not_change_scores(model):
    for row in model["datos"]:
        if row["alternativa"] == "PRUEBA-1":
            row["valor"] = 0.9
    before = evaluate(model)["base"]
    assert before["cabeza_clasificacion"] == ["PRUEBA-0", "PRUEBA-1"]
    assert before["resultados"][1]["posicion"] == 1
    for key in ("datos", "admisibilidad"):
        model[key] = [r for r in model[key] if r["alternativa"] != "PRUEBA-3"]
    model["parques"] = model["parques"][:3]
    after = evaluate(model)["base"]
    assert [r["total"] for r in after["resultados"]] == pytest.approx(
        [r["total"] for r in before["resultados"][:3]]
    )


def test_missing_judgments_duplicate_unit_and_artificial_separation(model):
    missing = deepcopy(model)
    missing["juicios"][0]["intensidad"] = None
    assert evaluate(missing)["base"]["resultados"][0]["total"] is None
    duplicate = deepcopy(model)
    duplicate["datos"].append(duplicate["datos"][0])
    with pytest.raises(ValueError, match="duplicado"):
        evaluate(duplicate)
    invalid = deepcopy(model)
    invalid["datos"][0]["unidad"] = "m2"
    with pytest.raises(ValueError, match="Unidad"):
        evaluate(invalid)
    model["parametros"]["tipo_datos"] = "observado"
    with pytest.raises(ValueError, match="artificiales"):
        evaluate(model)


def test_complete_costs_horizons_and_missing_component(model):
    criterion = model["criterios"][0]
    criterion.update(tipo="coste", sentido="min", unidad="M_EUR_2026")
    model["escalas"] = [r for r in model["escalas"] if r["indicador"] != "C0"]
    model["escalas"] += [
        {"indicador": "C0", "valor": x, "puntuacion": y} for x, y in [(0, 100), (20, 0)]
    ]
    model["costes"] = [
        evidence(
            escenario="BASE",
            alternativa=p["id"],
            concepto=item,
            inicial=1e6 if item == "suelo" else 0,
            anual=1e6 if item == "personal" else 0,
        )
        for p in model["parques"]
        for item in COST_ITEMS
    ]
    result = evaluate(model)
    assert [
        r["resultados"][0]["valores"]["C0"] for r in result["sensibilidad"][:3]
    ] == [6, 11, 16]
    model["costes"] = model["costes"][1:]
    assert evaluate(model)["base"]["resultados"][0]["valores"]["C0"] is None


def test_ungranted_aid_is_excluded_even_when_amount_unknown(model):
    model["criterios"][0].update(tipo="coste", sentido="min", unidad="M_EUR_2026")
    model["escalas"] = [r for r in model["escalas"] if r["indicador"] != "C0"]
    model["escalas"] += [
        {"indicador": "C0", "valor": x, "puntuacion": y} for x, y in [(0, 100), (20, 0)]
    ]
    model["costes"] = [
        evidence(
            escenario="BASE",
            alternativa=p["id"],
            concepto=item,
            inicial=1e6 if item == "suelo" else 0,
            anual=1e6 if item == "personal" else 0,
        )
        for p in model["parques"]
        for item in COST_ITEMS
    ]
    aid = {
        "escenario": "BASE",
        "alternativa": "PRUEBA-0",
        "concepto": "ayudas",
        "concedida": "no",
        "inicial": None,
        "anual": None,
    }
    model["costes"].append(aid)
    assert evaluate(model)["base"]["resultados"][0]["valores"]["C0"] == 11
    aid.update(evidence(inicial=2e6, anual=1e5))
    assert evaluate(model)["base"]["resultados"][0]["valores"]["C0"] == 11
    aid["concedida"] = "si"
    assert evaluate(model)["base"]["resultados"][0]["valores"]["C0"] == 8
    aid["fuente"] = None
    assert evaluate(model)["base"]["resultados"][0]["valores"]["C0"] is None


def test_physical_coverage_counts_purchase_and_rental_once():
    purchase = {
        "id": "COMPRA",
        "espacio_id": "ESP-1",
        "tipo_activo": "nave",
        "modalidad": "compra",
        "region": "Aragón",
        "referencia_fisica": "calle E, 10",
    }
    rental = {**purchase, "id": "ALQUILER", "modalidad": "alquiler"}
    assert len(physical_spaces([purchase, rental], revised=True)) == 1
    with pytest.raises(ValueError, match="duplicada"):
        physical_spaces([purchase, {**purchase, "id": "OTRO"}], revised=True)
    with pytest.raises(ValueError, match="Referencia física duplicada"):
        physical_spaces([purchase, {**purchase, "espacio_id": "ESP-2"}], revised=True)
    with pytest.raises(ValueError, match="incompatibles"):
        physical_spaces([purchase, {**rental, "region": "Galicia"}], revised=True)


@pytest.mark.parametrize("volume", [240000, 300000, 360000])
def test_annual_component_flows_do_not_infer_calendar(volume):
    flow = annual_flows(
        {"motores_anuales": volume, "unidad_volumen": "motores_equivalentes_anuales"}
    )
    assert flow["culatas_anuales"] == flow["ciguenales_anuales"] == volume
    assert flow["horas_anuales"] is None
    with pytest.raises(ValueError, match="Unidad"):
        annual_flows({"motores_anuales": volume, "unidad_volumen": "piezas_totales"})


@pytest.mark.parametrize(
    "value,state",
    [
        (99, "incumple"),
        (100, "inconcluso"),
        (149, "inconcluso"),
        (150, "cumple"),
        (None, "inconcluso"),
    ],
)
def test_ranges_use_upper_bound_and_missing_is_unknown(value, state):
    need = evidence(minimo=100, maximo=150, unidad="kW")
    capacity = evidence(valor=value, unidad="kW")
    assert range_check(need, capacity) == state
    assert range_check(need, None) == "inconcluso"
    with pytest.raises(ValueError, match="Unidad"):
        range_check(need, {**capacity, "unidad": "kVA"})


def test_new_admission_needs_ranges_and_geometry(model):
    model["parametros"]["formato"] = 2
    for i, row in enumerate(model["parques"]):
        row.update(
            espacio_id=row["id"],
            tipo_activo="nave",
            modalidad="compra",
            referencia_fisica=f"dirección artificial {i}",
            region="Aragón" if i < 2 else "Galicia",
        )
    model["escenarios"][0].update(
        motores_anuales=300000, unidad_volumen="motores_equivalentes_anuales"
    )
    model["necesidades"] = [
        evidence(
            escenario="BASE",
            requisito="A-02",
            magnitud="edificio",
            minimo=100,
            maximo=150,
            unidad="m2",
        )
    ]
    model["capacidades"] = [
        evidence(
            escenario="BASE",
            alternativa="PRUEBA-0",
            magnitud="edificio",
            valor=160,
            unidad="m2",
        )
    ]
    output = evaluate(model)
    assert output["base"]["resultados"][0]["admisibilidad"] == "inconcluso"
    assert output["base"]["resultados"][0]["total"] is None
    assert output["espacios_fisicos"] == 4
    assert any("excepcional" in s for s in output["base"]["impedimentos"])
    model["capacidades"][0]["valor"] = 80
    assert evaluate(model)["base"]["resultados"][0]["admisibilidad"] == "incumple"
    # La insuficiencia se reconoce incluso si los demás requisitos siguen abiertos.


def test_geometry_is_needed_after_all_numeric_checks_pass(model):
    model["parametros"]["formato"] = 2
    for i, row in enumerate(model["parques"]):
        row.update(
            espacio_id=row["id"],
            tipo_activo="nave",
            modalidad="compra",
            referencia_fisica=f"dirección artificial {i}",
            region="Aragón" if i < 2 else "Galicia",
        )
    model["escenarios"][0].update(
        motores_anuales=300000, unidad_volumen="motores_equivalentes_anuales"
    )
    model["necesidades"] = [
        evidence(
            escenario="BASE",
            requisito=rid,
            magnitud=rid,
            minimo=1,
            maximo=2,
            unidad="unidad_prueba",
        )
        for rid in ADMISSION_IDS[1:6]
    ]
    model["capacidades"] = [
        evidence(
            escenario="BASE",
            alternativa=p["id"],
            magnitud=rid,
            valor=2,
            unidad="unidad_prueba",
        )
        for p in model["parques"]
        for rid in ADMISSION_IDS[1:6]
    ]
    assert evaluate(model)["base"]["resultados"][0]["admisibilidad"] == "inconcluso"
    for row in model["admisibilidad"]:
        if row["requisito"] == "A-02":
            row.update(
                encaje_geometrico="comprobado", fuente_geometria="urn:prueba:plano"
            )
    assert evaluate(model)["base"]["resultados"][0]["admisibilidad"] == "cumple"
    model["capacidades"][0]["valor"] = None
    assert evaluate(model)["base"]["resultados"][0]["admisibilidad"] == "inconcluso"


def test_canonical_results_reproduce_exactly():
    root = Path(__file__).resolve().parents[1] / "results" / "emplazamiento"
    entradas = root / "entradas.json"
    resultados = root / "resultados.json"
    if entradas.exists() and resultados.exists():
        model = json.loads(entradas.read_text(encoding="utf-8"))
        expected = json.loads(resultados.read_text(encoding="utf-8"))
        expected.pop("trazabilidad", None)
        assert evaluate(model) == expected


@pytest.mark.parametrize("ubicacion", ["relativa", "absoluta", "externa"])
def test_cli_trace_does_not_publish_personal_directories(
    ubicacion, tmp_path, monkeypatch
):
    repo = Path(__file__).resolve().parents[1]
    relativa = Path("data/emplazamiento/entradas-ahp.xlsx")
    entrada = relativa if ubicacion == "relativa" else repo / relativa
    esperada = relativa.as_posix()
    if ubicacion == "externa":
        entrada = tmp_path / "cuenta-privada" / "entradas.xlsx"
        entrada.parent.mkdir()
        entrada.write_bytes((repo / relativa).read_bytes())
        esperada = entrada.name
    salida = tmp_path / "salida"
    monkeypatch.chdir(repo)
    monkeypatch.setattr(
        "sys.argv", ["emplazamiento_ahp", str(entrada), "--salida", str(salida)]
    )

    main()

    resultado = json.loads((salida / "resultados.json").read_text(encoding="utf-8"))
    traza = resultado.pop("trazabilidad")
    assert traza["entrada"] == esperada
    assert traza["sha256_entrada"] == sha256(entrada.read_bytes()).hexdigest()
    assert (
        traza["sha256_codigo"]
        == sha256((repo / "src/emplazamiento_ahp.py").read_bytes()).hexdigest()
    )
    assert str(repo) not in json.dumps(traza)
    assert "cuenta-privada" not in json.dumps(traza)
    modelo = json.loads((salida / "entradas.json").read_text(encoding="utf-8"))
    assert resultado == evaluate(modelo)
