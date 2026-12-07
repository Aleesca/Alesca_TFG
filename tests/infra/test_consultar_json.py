"""Comprueba fidelidad, fallos explícitos y límites del lector de emplazamiento."""

import importlib.util
import json
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "consulta_json", ROOT / "scripts/infra/consultar_json.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.fixture(scope="module")
def pilot():
    return M.Pilot()


def _build_synthetic_store(base_dir: Path) -> Path:
    (base_dir / M.BASE).mkdir(parents=True, exist_ok=True)
    (base_dir / "scripts/infra").mkdir(parents=True, exist_ok=True)
    (base_dir / "scripts/infra/consultar_json.py").write_bytes(
        (ROOT / "scripts/infra/consultar_json.py").read_bytes()
    )
    rules = _datos_sqlite.load(ROOT / M.RULES)
    criteria_names = [c["nombre"] for c in rules["criterios"]]
    finalists = ["SINT-01", "SINT-02"]
    _datos_sqlite.save(base_dir / M.RULES, rules, ensure_ascii=False, suffix="\n")
    _datos_sqlite.save(
        base_dir / M.PRE,
        {"finalistas": finalists},
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.SELECTION,
        {
            "estado": "en_revision",
            "espacio_id": None,
            "condiciones": "Condición sintética de prueba",
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.IDENTITY,
        {"inmuebles": [{"id": eid} for eid in finalists]},
        ensure_ascii=False,
        suffix="\n",
    )
    prices_doc = {
        "inmuebles": [
            {"espacio_id": eid, "precio_por_m2_publicado_eur": 40} for eid in finalists
        ]
    }
    _datos_sqlite.save(
        base_dir / M.BASE / "precios-suelo.json",
        prices_doc,
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "carga-impositiva-municipios.json",
        {
            "iae_ponderacion_estatal": {"regla": "tramos"},
            "regla_iae_exenciones": {"regla": "dos años"},
            "recargo_provincial_iae": {"tipo": None},
            "municipios": [{"inmueble_id": eid, "ibi": 0.4} for eid in finalists],
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "empleo-formacion-ayudas.json",
        {
            "formacion_pertinente": [
                {"nodo_ruta": "FOR-SINT", "municipio": "Sintético"}
            ],
            "empleo_industrial": {
                "espacios": [{"espacio_id": eid} for eid in finalists]
            },
        },
        ensure_ascii=False,
        suffix="\n",
    )
    _datos_sqlite.save(
        base_dir / M.BASE / "ecosistema-industrial.json",
        {"entidades": [{"nombre": "Taller sintético"}]},
        ensure_ascii=False,
        suffix="\n",
    )

    def make_parcel(eid, peso_map):
        evaluaciones = [
            {
                "criterio": name,
                "peso": peso_map[name],
                "nota_o_intervalo": [0, 100]
                if name == "Restricciones medioambientales"
                else 75,
                "estado": "sintetico",
            }
            for name in criteria_names
        ]
        evidencias = [
            {
                "criterio": "Precio Suelo",
                "medida": {"eur_m2": 40},
                "pendiente": "Oferta sintética",
                "evidencia": [
                    {
                        "archivo": M.BASE + "precios-suelo.json",
                        "selector": f"inmuebles[espacio_id={eid}]",
                    }
                ],
            },
            {
                "criterio": "Acceso a distribuidores",
                "pendiente": "Sin selector sintético",
                "evidencia": [
                    {
                        "archivo": M.BASE + "ecosistema-industrial.json",
                    }
                ],
            },
            {
                "criterio": "Carga impositiva",
                "pendiente": "Compuesta sintética",
                "evidencia": [
                    {
                        "archivo": M.BASE + "carga-impositiva-municipios.json",
                        "selector": "iae_ponderacion_estatal / regla_iae_exenciones / recargo_provincial_iae",
                    },
                    {
                        "archivo": M.BASE + "carga-impositiva-municipios.json",
                        "selector": f"municipios[inmueble_id={eid}]",
                    },
                ],
            },
            {
                "criterio": "Acceso a mano de obra cualificada",
                "pendiente": "Compuesta empleo/formación",
                "evidencia": [
                    {
                        "archivo": M.BASE + "empleo-formacion-ayudas.json",
                        "selector": f"formacion_pertinente[nodo_ruta=FOR-SINT] y empleo_industrial.espacios[espacio_id={eid}]",
                    }
                ],
            },
        ]
        return {
            "espacio_id": eid,
            "criterios_pendientes": ["Restricciones medioambientales"],
            "evaluaciones": evaluaciones,
            "evidencia_criterios": evidencias,
            "aptitud_fisica_y_legal": {
                "estado": "inconcluso",
                "requisitos": {
                    f"A-{i:02}": {"estado": "inconcluso"} for i in range(1, 8)
                },
            },
        }

    peso_map = {c["nombre"]: c["peso"] for c in rules["criterios"]}
    _datos_sqlite.save(
        base_dir / M.MATRIX,
        {
            "pendientes_comunes": [],
            "parcelas": [make_parcel(eid, peso_map) for eid in finalists],
        },
        ensure_ascii=False,
        suffix="\n",
    )
    return base_dir


@pytest.fixture
def synthetic_pilot(tmp_path):
    return M.Pilot(_build_synthetic_store(tmp_path))


@pytest.mark.parametrize(
    ("fixture_name", "expected_count"), [("pilot", 60), ("synthetic_pilot", 30)]
)
def test_criterion_values_are_exact_and_traceable(
    request, fixture_name, expected_count
):
    store = request.getfixturevalue(fixture_name)
    chosen = store.selection(detail=True)
    assert [row["dato"] for row in chosen["aptitud"]] == [
        store.matches(M.MATRIX, "parcelas", "espacio_id", identity)["dato"][
            "aptitud_fisica_y_legal"
        ]
        for identity in store.finalists
    ]
    count = 0
    for name in store.discover()["criterios"]:
        result = store.criterion(name, detail=True)
        assert "contexto_comparacion" not in result
        for row, identity in zip(result["parcelas"], store.finalists, strict=True):
            original = store.matches(M.MATRIX, "parcelas", "espacio_id", identity)
            expected = next(
                v for v in original["dato"]["evaluaciones"] if v["criterio"] == name
            )
            assert row["valoracion"]["dato"] == expected
            assert "aptitud" not in row
            for _, value in M.walk(row):
                if (
                    isinstance(value, dict)
                    and {"archivo", "pointer", "dato"} <= value.keys()
                ):
                    assert "contexto" not in value
                    assert (
                        M.at(store.docs[value["archivo"]], value["pointer"])
                        == value["dato"]
                    )
            count += 1
    assert count == expected_count


def test_inventory_accounts_for_every_reference(synthetic_pilot):
    inventory = synthetic_pilot.inventory(detail=True)
    assert sum(inventory["resumen"].values()) == len(synthetic_pilot.relations)
    for relation in inventory["referencias"]:
        origin = M.at(synthetic_pilot.docs[M.MATRIX], relation["origen"])
        assert origin[relation["campo"]] == relation["archivo"]
        if relation["estado"] == "sin_selector":
            assert relation["selector"] is None
            assert relation["partes"] == []
        else:
            assert relation["estado"] == "resuelta"
            assert all(len(p["fragmentos"]) == 1 for p in relation["partes"])


def test_exact_fields_missing_multiple_and_null():
    document = {"rows": [{"id": "A", "v": None}, {"espacio_id": "A"}]}
    resolved = M.resolve(document, "rows[id=A].v")
    assert resolved == {"estado": "resuelta", "ubicaciones": ["/rows/0/v"]}
    assert M.at(document, "/rows/0/v") is None
    assert M.resolve(document, "rows[inmueble_id=A]")["estado"] == "ausente"
    document["rows"].append({"id": "A"})
    assert M.resolve(document, "rows[id=A].v")["estado"] == "multiple"
    assert M.resolve(document, "rows[foo()]")["estado"] == "no_soportado"


def test_compositions_are_explicit(synthetic_pilot):
    for relation in synthetic_pilot.relations:
        selector = relation["selector"] or ""
        if " y " in selector or " / " in selector:
            response = synthetic_pilot.evidence(relation)
            assert len(response["partes"]) in (2, 3)
            assert response["estado"] == "resuelta"
    assert M.resolve({}, "a y b")["estado"] == "no_soportado"


def test_partial_composition_does_not_hide_missing_part(synthetic_pilot):
    relation = {
        "archivo": M.BASE + "empleo-formacion-ayudas.json",
        "selector": "formacion_pertinente[nodo_ruta=NO-EXISTE] y "
        "empleo_industrial.espacios[espacio_id=SINT-01]",
    }
    result = synthetic_pilot.evidence(relation)
    assert result["estado"] == "no_resuelta"
    assert [p["estado"] for p in result["partes"]] == ["ausente", "resuelta"]
    assert result["partes"][0]["fragmentos"] == []


def test_absent_foundation_is_not_invented(synthetic_pilot):
    result = synthetic_pilot.criterion("Restricciones medioambientales", detail=True)
    for row in result["parcelas"]:
        assert row["fundamento"] == {"estado": "ausente"}
        assert row["evidencias"] == []
        assert row["valoracion"]["dato"]["nota_o_intervalo"] == [0, 100]
        assert "Restricciones medioambientales" in row["criterios_pendientes"]["dato"]


def test_pointer_escaping_and_invalid_indices():
    document = {"a/b": {"~1": [3]}}
    pointer = M.child(M.child("", "a/b"), "~1") + "/0"
    assert M.at(document, pointer) == 3
    for invalid in ("a", "/~2", "/a~1b/~01/-1", "/a~1b/~01/00"):
        with pytest.raises((ValueError, KeyError)):
            M.at(document, invalid)
    with pytest.raises(ValueError, match="duplicada"):
        json.loads('{"a":1,"a":2}', object_pairs_hook=M.unique_object)


def test_missing_file_unknown_identity_and_criterion(pilot):
    assert (
        pilot.evidence({"archivo": "missing.json", "selector": "x"})["estado"]
        == "archivo_inaccesible"
    )
    for name, identity in (("precio suelo", None), ("Precio Suelo", "ESP-CYL-03")):
        with pytest.raises(ValueError):
            pilot.criterion(name, identity)
    with pytest.raises(ValueError, match="fuera"):
        pilot.safe_path("../outside.json")


def test_brief_views_preserve_values_limits_and_recoverable_references(synthetic_pilot):
    for name in synthetic_pilot.discover()["criterios"]:
        result = synthetic_pilot.criterion(name)
        full = synthetic_pilot.criterion(name, detail=True)
        assert len(M.encode(result).encode("utf-8")) <= M.BRIEF_LIMIT
        assert result["seleccion"]["campos"]["espacio_id"] is None
        assert (
            result["seleccion"]["campos"]["condiciones"]
            == (full["seleccion"]["dato"]["condiciones"])
        )
        for brief_row, full_row in zip(
            result["parcelas"], full["parcelas"], strict=True
        ):
            assert brief_row["valoracion"] == full_row["valoracion"]
            assert brief_row["criterios_pendientes"] == full_row["criterios_pendientes"]
            for _, value in M.walk(brief_row):
                if isinstance(value, dict) and {"archivo", "pointer"} <= value.keys():
                    original = M.at(
                        synthetic_pilot.docs[value["archivo"]], value["pointer"]
                    )
                    if "campos" in value:
                        assert all(original[k] == v for k, v in value["campos"].items())
                    elif "dato" in value:
                        assert original == value["dato"]
            if full_row["fundamento"] == {"estado": "ausente"}:
                assert brief_row["fundamento"] == {"estado": "ausente"}
            else:
                assert (
                    brief_row["fundamento"]["campos"]["pendiente"]
                    == (full_row["fundamento"]["dato"]["pendiente"])
                )
    chosen = synthetic_pilot.selection()
    assert [row["estado"] for row in chosen["aptitud"]] == [
        row["dato"]["estado"]
        for row in synthetic_pilot.selection(detail=True)["aptitud"]
    ]


def test_brief_overflow_fails_instead_of_truncating_conditions(pilot):
    fragment = pilot.fragment(M.SELECTION)
    fragment["dato"] = {"estado": "abierto", "condiciones": "x" * M.BRIEF_LIMIT}
    with pytest.raises(ValueError, match="No se ha truncado"):
        M.bounded({"seleccion": M.project(fragment)})


def test_brief_does_not_open_external_evidence_or_claim_it_is_verified(tmp_path):
    store_dir = _build_synthetic_store(tmp_path)
    _datos_sqlite.unlink(store_dir / M.BASE / "precios-suelo.json")
    brief_reader = M.Pilot(store_dir)
    brief = brief_reader.criterion("Precio Suelo", "SINT-01")
    assert set(brief_reader.files) == {M.PRE, M.MATRIX, M.RULES, M.SELECTION}
    references = brief["parcelas"][0]["evidencias"]
    assert references and all(r["estado"] == "no_verificada" for r in references)
    assert all(r["partes"] == [] for r in references)
    # El detalle sí comprueba las fuentes: informa la ausencia, no la oculta.
    full = M.Pilot(store_dir).criterion("Precio Suelo", "SINT-02", detail=True)
    assert any(
        r["estado"] == "archivo_inaccesible" for r in full["parcelas"][0]["evidencias"]
    )


def test_project_does_not_turn_a_null_leaf_into_an_empty_object():
    fragment = {"archivo": "f.json", "pointer": "/medida", "dato": None}
    assert M.project(fragment)["dato"] is None


def test_brief_inventory_keeps_every_unresolved_reference(synthetic_pilot):
    brief, full = synthetic_pilot.inventory(), synthetic_pilot.inventory(detail=True)
    assert brief["resumen"] == full["resumen"]
    assert brief["referencias_no_resueltas"] == [
        {k: v for k, v in r.items() if k != "partes"}
        for r in full["referencias"]
        if r["estado"] != "resuelta"
    ]
    assert len(M.encode(brief).encode("utf-8")) <= M.BRIEF_LIMIT


@pytest.mark.parametrize(
    "arguments",
    [
        ["seleccion"],
        ["inventario"],
        ["criterio", "Precio Suelo"],
    ],
)
def test_cli_selects_brief_or_full_explicitly(monkeypatch, capsys, arguments):
    monkeypatch.setattr("sys.argv", ["q", *arguments])
    assert M.main() == 0
    brief = json.loads(capsys.readouterr().out)
    assert brief["vista"] == "breve"
    monkeypatch.setattr("sys.argv", ["q", *arguments, "--detalle"])
    assert M.main() == 0
    full = json.loads(capsys.readouterr().out)
    assert "vista" not in full
