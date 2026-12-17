"""Consulta de campos tipados, límites reales y acceso sin JSON físicos."""

import pytest

import almacen_datos as A
import buscar_contexto as M


def test_busqueda_y_punteros_sin_originales(store):
    repo, _ = store
    path = repo / "data/operaciones.json"
    A.save(
        path,
        {
            "operaciones": [{"id": "CUL-01.1", "estado": "provisional"}],
            "valores": [1, 2],
        },
    )
    assert not path.exists()
    with A.connection() as db:
        found = M.search(db, "CUL-01.1", 1)[0]
        assert found["archivo"] == "data/operaciones.json"
        assert found["pointer"] == "/operaciones/0/id"
        assert (
            M.read_fragment(db, found["archivo"], "/operaciones/0")["dato"]["estado"]
            == "provisional"
        )
        assert M.read_fragment(db, found["archivo"], "/valores")["dato"] == [1, 2]
        assert not M.search(db, "CUL-01.2")
        with pytest.raises(ValueError):
            M.search(db, "algo", 31)


def test_busqueda_escapa_comodines(store):
    repo, _ = store
    A.save(repo / "data/a.json", {"uno": "a_b", "dos": "axb", "tres": "100%"})
    with A.connection() as db:
        assert len(M.search(db, "a_b")) == 1
        assert len(M.search(db, "100%")) == 1


@pytest.mark.parametrize("accion", [("--leer", "data/a.json"), ("€", "--limite", "13")])
def test_cli_limita_la_salida_utf8_completa(store, monkeypatch, capsys, accion):
    repo, _ = store
    # Los valores caben por separado. La respuesta con metadatos supera el límite.
    A.save(repo / "data/a.json", ["€" * 600] * 13 + ["€" * 350])
    monkeypatch.setattr("sys.argv", ["buscar_contexto.py", *accion])
    assert M.main() == 1
    salida = capsys.readouterr()
    assert salida.out == ""
    assert "24576" in salida.err
