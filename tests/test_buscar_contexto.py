import hashlib
import importlib.util
import json
import sqlite3
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/buscar_contexto.py"
spec = importlib.util.spec_from_file_location("buscar_contexto", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_actualizacion_y_recuperacion(tmp_path):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "operaciones.json"
    source.write_text(
        json.dumps({"operaciones": [{"id": "CUL-01.1", "estado": "provisional"}]}),
        encoding="utf-8",
    )
    db_path = tmp_path / "cache" / "indice.sqlite"
    with module.connect(db_path) as db:
        assert module.refresh(db, tmp_path)["actualizados"] == 1
        result = module.search(db, "CUL-01.1")
        assert result[0]["pointer"] == "/operaciones/0"
        assert "provisional" in result[0]["extracto"]
        assert not module.search(db, "CUL-01.2")
        assert module.refresh(db, tmp_path)["actualizados"] == 0
        source.write_text('{"estado":"revisado"}', encoding="utf-8")
        assert module.refresh(db, tmp_path)["actualizados"] == 1
        assert not module.search(db, "provisional")
        assert module.search(db, "revisado")
        source.unlink()
        assert module.refresh(db, tmp_path)["retirados"] == 1
        assert not module.search(db, "revisado")


def test_json_invalido_aborta_actualizacion(tmp_path):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "entrada.json"
    source.write_text('{"estado":"vigente"}', encoding="utf-8")
    with module.connect(tmp_path / "cache/indice.sqlite") as db:
        module.refresh(db, tmp_path)
        added = source.with_name("a-nuevo.json")
        added.write_text('{"estado":"nuevo"}', encoding="utf-8")
        source.write_text('{"estado":1,"estado":2}', encoding="utf-8")
        with pytest.raises(ValueError, match="duplicada"):
            module.refresh(db, tmp_path)
        assert module.search(db, "vigente")
        assert not module.search(db, "nuevo")


def test_pointer_y_limite(tmp_path):
    source = {"a/b~c": [{"texto": "á" * 700}]}
    entries = dict(module.fragments(source))
    assert "/a~1b~0c/0" in entries
    with module.connect(tmp_path / "cache/indice.sqlite") as db:
        db.execute("INSERT INTO files (path, hash) VALUES (?, ?)", ("a", "hash"))
        db.execute(
            "INSERT INTO fragments VALUES (?, ?, ?, ?)",
            ("a", "/x", "", entries["/a~1b~0c/0"]),
        )
        result = module.search(db, "á" * 700)[0]
        assert result["extracto_recortado"]
        with pytest.raises(ValueError):
            module.search(db, "nada", 31)


def test_actualizacion_independiente(tmp_path, monkeypatch, capsys):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "entrada.json"
    source.write_text('{"estado":"provisional"}', encoding="utf-8")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local"))
    monkeypatch.setattr(module.sys, "argv", ["buscar_contexto.py", "--actualizar"])
    assert module.main() == 0
    assert json.loads(capsys.readouterr().out)["indice"]["actualizados"] == 1
    source.write_text('{"estado":"revisado"}', encoding="utf-8")
    assert module.main() == 0
    assert json.loads(capsys.readouterr().out)["indice"]["actualizados"] == 1
    with module.connect(module.index_path(tmp_path)) as db:
        assert module.search(db, "revisado")
        assert not module.search(db, "provisional")


def test_unchanged_sources_are_not_read_and_strict_mode_checks_content(
    tmp_path, monkeypatch
):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "entrada.json"
    source.write_text('{"estado":"anterior"}', encoding="utf-8")
    with module.connect(tmp_path / "cache/indice.sqlite") as db:
        module.refresh(db, tmp_path)
        unchanged = module.refresh(db, tmp_path)
        assert unchanged["archivos_leidos"] == unchanged["bytes_leidos"] == 0
        # Simula una restauración que conserva todos los metadatos observados.
        original_signature = module.signature(source)
        source.write_text('{"estado":"revisado"}', encoding="utf-8")
        monkeypatch.setattr(module, "signature", lambda path: original_signature)
        assert module.refresh(db, tmp_path)["archivos_leidos"] == 0
        checked = module.refresh(db, tmp_path, verify=True)
        assert checked["comprobacion"] == "huellas_completas"
        assert checked["actualizados"] == checked["archivos_leidos"] == 1
        assert module.search(db, "revisado")
        assert not module.search(db, "anterior")


def test_version_one_cache_migrates_without_losing_fragments(tmp_path):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "entrada.json"
    source.write_text('{"estado":"vigente"}', encoding="utf-8")
    cache = tmp_path / "indice.sqlite"
    with sqlite3.connect(cache) as db:
        db.execute("CREATE TABLE files (path TEXT PRIMARY KEY, hash TEXT)")
        db.execute(
            "CREATE VIRTUAL TABLE fragments USING fts5("
            "path UNINDEXED, pointer UNINDEXED, terms, content, tokenize='unicode61')"
        )
        name = source.relative_to(tmp_path).as_posix()
        db.execute(
            "INSERT INTO files VALUES (?, ?)",
            (name, hashlib.sha256(source.read_bytes()).hexdigest()),
        )
        db.execute(
            "INSERT INTO fragments VALUES (?, ?, ?, ?)",
            (name, "", name, '{"estado":"vigente"}'),
        )
        db.execute("PRAGMA user_version = 1")
    with module.connect(cache) as db:
        migrated = module.refresh(db, tmp_path)
        assert migrated["actualizados"] == 0
        assert migrated["archivos_leidos"] == 1
        assert module.search(db, "vigente")
        assert module.refresh(db, tmp_path)["bytes_leidos"] == 0


def test_source_change_during_read_rolls_back(tmp_path, monkeypatch):
    for area in module.AREAS:
        (tmp_path / area).mkdir(parents=True)
    source = tmp_path / module.AREAS[0] / "entrada.json"
    source.write_text('{"estado":"vigente"}', encoding="utf-8")
    with module.connect(tmp_path / "indice.sqlite") as db:
        module.refresh(db, tmp_path)
        original_read = Path.read_bytes

        def changing_read(path):
            raw = original_read(path)
            if path == source:
                source.write_text(
                    '{"estado":"otra version durante lectura"}', encoding="utf-8"
                )
            return raw

        monkeypatch.setattr(Path, "read_bytes", changing_read)
        with pytest.raises(ValueError, match="durante la lectura"):
            module.refresh(db, tmp_path, verify=True)
        assert module.search(db, "vigente")
