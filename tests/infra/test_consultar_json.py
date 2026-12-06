"""Comprueba fidelidad, fallos explícitos y regeneración del piloto JSON."""

import hashlib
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
    with pytest.raises(ValueError, match="catálogo"):
        M.Pilot(cache="data/emplazamiento/seleccion.json")


def test_cache_regenerates_and_original_bytes_unchanged(synthetic_pilot, tmp_path):
    names = synthetic_pilot.source_names()
    before = {name: _datos_sqlite.read_bytes(tmp_path / name) for name in names}
    cache = ".cache/consulta-json/catalogo.json"
    first = M.Pilot(tmp_path, cache)
    assert first.cache_state == "regenerado"
    assert M.Pilot(tmp_path, cache).cache_state == "vigente"
    assert before == {name: _datos_sqlite.read_bytes(tmp_path / name) for name in names}
    path = tmp_path / M.SELECTION
    changed = _datos_sqlite.load(path)
    changed["motivo"] = "CASO ARTIFICIAL DE PRUEBA"
    _datos_sqlite.save(path, changed, encoding="utf-8", suffix="")
    updated = M.Pilot(tmp_path, cache)
    assert updated.cache_state == "regenerado"
    assert (
        updated.selection(detail=True)["seleccion"]["dato"]["motivo"]
        == changed["motivo"]
    )
    assert updated.files[M.SELECTION]["sha256"] != first.files[M.SELECTION]["sha256"]
    evidence_file = next(
        r["archivo"] for r in updated.relations if r["selector"] is not None
    )
    _datos_sqlite.unlink(tmp_path / evidence_file)
    broken = M.Pilot(tmp_path, cache)
    assert broken.cache_state == "regenerado"
    assert any(
        broken.evidence(r)["estado"] == "archivo_inaccesible"
        for r in broken.relations
        if r["archivo"] == evidence_file
    )


def test_evaluation_reads_less_than_the_full_closure(pilot, synthetic_pilot):
    live_eval = pilot.evaluate()
    assert len(live_eval["tareas"]) == 5
    result = synthetic_pilot.evaluate()
    assert "no tokens" in result["unidad"]
    assert len(result["tareas"]) == 5
    queries = result["tareas"][:4]
    assert any(task["archivos_sin_selector"] for task in queries)
    for task in queries:
        assert task["bytes_leidos"] < result["cierre_bytes"]
        assert task["bytes_respuesta"] < task["bytes_leidos"]
        assert task["bytes_leidos"] == sum(
            _datos_sqlite.size(synthetic_pilot.root / name)
            for name in task["archivos_leidos"]
        )
        assert task["despues"]["bytes_respuestas"] < task["antes"]["bytes_respuestas"]
        assert task["valores_y_estado_conservados"]
    expanded = result["tareas"][-1]
    assert expanded["despues"]["consultas"] == 2
    assert (
        expanded["despues"]["bytes_respuestas"] > expanded["antes"]["bytes_respuestas"]
    )
    assert result["uso_agentes"]["tokens_totales"] is None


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


def test_freshness_detects_transitive_changes_without_rewriting(tmp_path):
    def write(name, document):
        path = tmp_path / name
        _datos_sqlite.save(path, document, encoding="utf-8", suffix="")
        return hashlib.sha256(_datos_sqlite.read_bytes(path)).hexdigest()

    source_hash = write("input.json", {"dato": None})
    child_hash = write("child.json", {"huellas_sha256": {"input.json": source_hash}})
    write("parent.json", {"huellas_sha256": {"child.json": child_hash}})
    before = _datos_sqlite.read_bytes(tmp_path / "child.json")
    assert M.Pilot(tmp_path).freshness("parent.json")["estado"] == "coinciden"
    write("input.json", {"dato": 3})
    changed = M.Pilot(tmp_path).freshness("parent.json")
    assert changed["estado"] == "requiere_revision"
    assert changed["diferencias"] == []
    assert changed["derivados"][0]["diferencias"][0]["estado"] == "cambiado"
    assert _datos_sqlite.read_bytes(tmp_path / "child.json") == before
    _datos_sqlite.unlink(tmp_path / "input.json")
    missing = M.Pilot(tmp_path).freshness("child.json")
    assert missing["diferencias"][0]["estado"] == "inaccesible"
    assert M.Pilot(tmp_path).freshness("parent.json")["estado"] == "requiere_revision"


def test_freshness_does_not_certify_unknowns_or_follow_outside_paths(tmp_path):
    path = tmp_path / "result.json"
    _datos_sqlite.write_text(
        path, '{"huellas_sha256":{"../outside.json":"bad"}}', encoding="utf-8"
    )
    result = M.Pilot(tmp_path).freshness("result.json")
    assert result["diferencias"][0]["estado"] == "ruta_no_permitida"
    _datos_sqlite.write_text(path, "{}", encoding="utf-8")
    assert M.Pilot(tmp_path).freshness("result.json")["estado"] == "sin_huellas"


def test_cli_requires_a_nonempty_pointer(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["consultar_json.py", "leer", M.SELECTION])
    with pytest.raises(SystemExit) as error:
        M.main()
    assert error.value.code == 2
    monkeypatch.setattr("sys.argv", ["q", "leer", M.SELECTION, "--pointer", ""])
    assert M.main() == 2
    assert "puntero no vacío" in capsys.readouterr().out


@pytest.mark.parametrize("value", [None, 3, [], {}])
def test_freshness_accepts_json_leaves_without_declared_dependencies(tmp_path, value):
    leaf = tmp_path / "leaf.json"
    _datos_sqlite.save(leaf, value, encoding="utf-8", suffix="")
    digest = hashlib.sha256(_datos_sqlite.read_bytes(leaf)).hexdigest()
    result = tmp_path / "result.json"
    _datos_sqlite.save(result, {"huellas_sha256": {"leaf.json": digest}}, suffix="")
    assert M.Pilot(tmp_path).freshness("result.json")["estado"] == "coinciden"


def test_freshness_reports_invalid_hashes_json_and_cycles(tmp_path):
    leaf, result = tmp_path / "leaf.json", tmp_path / "result.json"
    _datos_sqlite.write_text(leaf, "null")
    _datos_sqlite.write_text(result, '{"huellas_sha256":{"leaf.json":"bad"}}')
    report = M.Pilot(tmp_path).freshness("result.json", detail=True)
    assert report["diferencias"][0]["estado"] == "huella_invalida"
    assert report["diferencias"][0]["sha256_registrado"] == "bad"
    _datos_sqlite.write_text(leaf, "not JSON")
    digest = hashlib.sha256(_datos_sqlite.read_bytes(leaf)).hexdigest()
    _datos_sqlite.save(result, {"huellas_sha256": {"leaf.json": digest}}, suffix="")
    assert M.Pilot(tmp_path).freshness("result.json")["diferencias"][0]["estado"] == (
        "json_inaccesible"
    )
    _datos_sqlite.save(result, {"huellas_sha256": {"result.json": "0" * 64}}, suffix="")
    report = M.Pilot(tmp_path).freshness("result.json")
    assert report["estado"] == "requiere_revision"
    assert report["derivados"] == [{"archivo": "result.json", "estado": "ciclo"}]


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


def test_freshness_cli_exit_code_exposes_unverified_results(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "result.json"
    _datos_sqlite.write_text(path, "{}")
    pilot_type = M.Pilot
    monkeypatch.setattr(M, "Pilot", lambda **kwargs: pilot_type(tmp_path, **kwargs))
    monkeypatch.setattr("sys.argv", ["q", "vigencia", "result.json"])
    assert M.main() == 1
    assert json.loads(capsys.readouterr().out)["estado"] == "sin_huellas"


def test_evaluacion_guardada_en_almacen_sin_directorio_fisico(
    store, monkeypatch, capsys
):
    repo, _ = store
    _datos_sqlite.import_repository()

    class PilotEvaluacion:
        root = repo

        def safe_path(self, name):
            return repo / name

        def evaluate(self):
            return {"estado": "prueba"}

    monkeypatch.setattr(M, "Pilot", lambda **kwargs: PilotEvaluacion())
    monkeypatch.setattr("sys.argv", ["q", "evaluar", "--guardar"])
    assert M.main() == 0
    destination = repo / "data/consulta-json/resultados/evaluacion.json"
    assert _datos_sqlite.load(destination) == {"estado": "prueba"}
    assert not destination.parent.exists()
    assert json.loads(capsys.readouterr().out) == {"estado": "prueba"}
