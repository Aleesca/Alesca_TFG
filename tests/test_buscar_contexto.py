import importlib.util
import json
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
        db.execute("INSERT INTO files VALUES (?, ?)", ("a", "hash"))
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
