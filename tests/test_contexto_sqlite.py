"""El contrato acota la salida completa de búsquedas y lecturas."""

import json

import pytest

import almacen_datos as A
import buscar_contexto as M


@pytest.mark.parametrize("mode", ["leer", "buscar"])
def test_cli_limita_salida_real(store, monkeypatch, capsys, mode):
    A.import_repository()
    result = {"dato": [0] * 4000}
    assert len(json.dumps(result).encode()) < M.BRIEF_LIMIT
    monkeypatch.setattr(M, "read_fragment", lambda *a: result)
    monkeypatch.setattr(M, "search", lambda *a: [result])
    action = ["--leer", "data/a.json"] if mode == "leer" else ["consulta"]
    monkeypatch.setattr(M.sys, "argv", ["buscar_contexto.py", *action])
    assert M.main() == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "24576" in captured.err


def test_render_mide_utf8_y_salto_final():
    response = {"dato": "á" * 100}
    output = M.render_response(response)
    assert output.endswith("\n")
    assert len(output.encode("utf-8")) <= M.BRIEF_LIMIT
    assert json.loads(output) == response
