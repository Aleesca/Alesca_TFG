"""Integridad y lectura selectiva sin acceso a los originales."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "contexto", Path(__file__).resolve().parents[1] / "scripts/buscar_contexto.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_blob_pointer_sin_fuentes_y_limite(tmp_path, monkeypatch):
    (tmp_path / "data").mkdir()
    (tmp_path / "results").mkdir()
    source = tmp_path / "data/entrada.json"
    raw = b'\xef\xbb\xbf{"a/b~c":[1,2],"grande":"' + b"x" * 25000 + b'"}'
    source.write_bytes(raw)
    with module.connect(tmp_path / "indice.sqlite") as db:
        module.refresh(db, tmp_path)
        assert db.execute("SELECT raw FROM files").fetchone()[0] == raw

        def forbidden(*args, **kwargs):
            raise AssertionError("No abrir originales")

        monkeypatch.setattr(Path, "read_bytes", forbidden)
        result = module.read_fragment(db, "data/entrada.json", "/a~1b~0c/1")
        assert result["dato"] == 2
        assert result["sha256"] == hashlib.sha256(raw).hexdigest()
        for pointer in ("/a~2b", "/a~1b~0c/-1", "/ausente"):
            with pytest.raises(ValueError):
                module.read_fragment(db, "data/entrada.json", pointer)
        with pytest.raises(ValueError, match="24576"):
            module.read_fragment(db, "data/entrada.json", "")
        db.execute("UPDATE files SET raw = ?", (b"{}",))
        with pytest.raises(ValueError, match="huella"):
            module.read_fragment(db, "data/entrada.json", "")


def test_cli_instantanea_no_recorre_fuentes(tmp_path, monkeypatch, capsys):
    for area in module.AREAS:
        (tmp_path / area).mkdir()
    (tmp_path / "data/a.json").write_text('{"estado":"vigente"}')
    base = tmp_path / "indice.sqlite"
    with module.connect(base) as db:
        module.refresh(db, tmp_path)
    monkeypatch.setattr(module, "refresh", lambda *a, **kw: pytest.fail("refresh"))
    monkeypatch.setattr(
        module.sys,
        "argv",
        [
            "buscar_contexto.py",
            "--base",
            str(base),
            "--solo-base",
            "--leer",
            "data/a.json",
            "--pointer",
            "/estado",
        ],
    )
    assert module.main() == 0
    response = json.loads(capsys.readouterr().out)
    assert response["resultados"]["dato"] == "vigente"
    assert response["indice"]["archivos_leidos"] == 0


@pytest.mark.parametrize("mode", ["leer", "buscar"])
def test_cli_limita_salida_real(tmp_path, monkeypatch, capsys, mode):
    base = tmp_path / "indice.sqlite"
    with module.connect(base):
        pass
    # Cabe en la medida anterior del resultado, pero el sangrado y el sobre
    # de main exceden el límite. Las búsquedas también deben quedar acotadas.
    result = {"dato": [0] * 4000}
    assert len(json.dumps(result).encode("utf-8")) < module.BRIEF_LIMIT
    monkeypatch.setattr(module, "read_fragment", lambda *a: result)
    monkeypatch.setattr(module, "search", lambda *a: [result])
    action = ["--leer", "data/a.json"] if mode == "leer" else ["consulta"]
    monkeypatch.setattr(
        module.sys,
        "argv",
        [
            "buscar_contexto.py",
            "--base",
            str(base),
            "--solo-base",
            *action,
        ],
    )
    assert module.main() == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "24576" in captured.err


def test_render_mide_utf8_y_salto_final():
    response = {"dato": "á" * 100}
    output = module.render_response(response)
    assert output.endswith("\n")
    assert len(output.encode("utf-8")) <= module.BRIEF_LIMIT
    assert json.loads(output) == response


def test_verificacion_repetida_no_actualiza(tmp_path):
    for area in module.AREAS:
        (tmp_path / area).mkdir()
    (tmp_path / "data/a.json").write_text('{"valores":[1,2,3]}')
    with module.connect(tmp_path / "indice.sqlite") as db:
        assert module.refresh(db, tmp_path, verify=True)["actualizados"] == 1
        second = module.refresh(db, tmp_path, verify=True)
        assert second["archivos_leidos"] == 1
        assert second["actualizados"] == 0
        assert module.read_fragment(db, "data/a.json", "/valores")["dato"] == [1, 2, 3]
