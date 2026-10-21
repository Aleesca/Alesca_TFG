"""Comprueba fidelidad, fallos explícitos y regeneración del piloto JSON."""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "consulta_json", ROOT / "scripts/consultar_json.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.fixture(scope="module")
def pilot():
    return M.Pilot()


def test_all_sixty_values_are_exact_and_traceable(pilot):
    chosen = pilot.selection()
    assert chosen["seleccion"]["dato"]["espacio_id"] is None
    assert [row["dato"] for row in chosen["aptitud"]] == [
        pilot.matches(M.MATRIX, "parcelas", "espacio_id", identity)["dato"][
            "aptitud_fisica_y_legal"
        ]
        for identity in pilot.finalists
    ]
    count = 0
    for name in pilot.discover()["criterios"]:
        result = pilot.criterion(name)
        assert "contexto_comparacion" not in result
        for row, identity in zip(result["parcelas"], pilot.finalists, strict=True):
            original = pilot.matches(M.MATRIX, "parcelas", "espacio_id", identity)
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
                        M.at(pilot.docs[value["archivo"]], value["pointer"])
                        == value["dato"]
                    )
            if identity == "ESP-CYL-01":
                assert row["configuraciones"]["pointer"] == "/configuraciones"
                assert (
                    row["configuraciones"]["dato"]
                    == pilot.docs[M.CONFIG]["configuraciones"]
                )
            count += 1
    assert count == 60


def test_inventory_accounts_for_every_reference(pilot):
    inventory = pilot.inventory()
    assert sum(inventory["resumen"].values()) == len(pilot.relations)
    for relation in inventory["referencias"]:
        origin = M.at(pilot.docs[M.MATRIX], relation["origen"])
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


def test_compositions_are_explicit(pilot):
    for relation in pilot.relations:
        selector = relation["selector"] or ""
        if " y " in selector or " / " in selector:
            response = pilot.evidence(relation)
            assert len(response["partes"]) in (2, 3)
            assert response["estado"] == "resuelta"
    assert M.resolve({}, "a y b")["estado"] == "no_soportado"


def test_partial_composition_does_not_hide_missing_part(pilot):
    relation = {
        "archivo": M.BASE + "empleo-formacion-ayudas.json",
        "selector": "formacion_pertinente[nodo_ruta=NO-EXISTE] y "
        "empleo_industrial.espacios[espacio_id=ESP-CYL-01]",
    }
    result = pilot.evidence(relation)
    assert result["estado"] == "no_resuelta"
    assert [p["estado"] for p in result["partes"]] == ["ausente", "resuelta"]
    assert result["partes"][0]["fragmentos"] == []


def test_absent_foundation_is_not_invented(pilot):
    result = pilot.criterion("Restricciones medioambientales")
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


def test_cache_regenerates_and_original_bytes_unchanged(pilot, tmp_path):
    for name in pilot.source_names():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    names = pilot.source_names()
    before = {name: (tmp_path / name).read_bytes() for name in names}
    cache = ".cache/consulta-json/catalogo.json"
    first = M.Pilot(tmp_path, cache)
    assert first.cache_state == "regenerado"
    assert M.Pilot(tmp_path, cache).cache_state == "vigente"
    assert before == {name: (tmp_path / name).read_bytes() for name in names}
    path = tmp_path / M.SELECTION
    changed = json.loads(path.read_bytes())
    changed["motivo"] = "CASO ARTIFICIAL DE PRUEBA"
    path.write_text(json.dumps(changed), encoding="utf-8")
    updated = M.Pilot(tmp_path, cache)
    assert updated.cache_state == "regenerado"
    assert updated.selection()["seleccion"]["dato"]["motivo"] == changed["motivo"]
    assert updated.files[M.SELECTION]["sha256"] != first.files[M.SELECTION]["sha256"]
    evidence_file = next(
        r["archivo"] for r in updated.relations if r["selector"] is not None
    )
    (tmp_path / evidence_file).unlink()
    broken = M.Pilot(tmp_path, cache)
    assert broken.cache_state == "regenerado"
    assert any(
        broken.evidence(r)["estado"] == "archivo_inaccesible"
        for r in broken.relations
        if r["archivo"] == evidence_file
    )


def test_evaluation_reads_less_than_the_full_closure(pilot):
    result = pilot.evaluate()
    assert "no tokens" in result["unidad"]
    assert len(result["tareas"]) == 4
    assert any(task["archivos_sin_selector"] for task in result["tareas"])
    for task in result["tareas"]:
        assert task["bytes_leidos"] < result["cierre_bytes"]
        assert task["bytes_respuesta"] < task["bytes_leidos"]
        assert task["bytes_leidos"] == sum(
            (ROOT / name).stat().st_size for name in task["archivos_leidos"]
        )
