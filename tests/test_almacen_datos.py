"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import json

import pytest

import almacen_datos as A


@pytest.fixture
def store(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "data").mkdir(parents=True)
    (repo / "results").mkdir()
    database = tmp_path / "external/datos.sqlite"
    monkeypatch.setattr(A, "ROOT", repo)
    monkeypatch.setattr(A, "SNAPSHOT", repo / "data/almacen/datos.sqlite.gz")
    monkeypatch.setattr(A, "database_path", lambda: database)
    A._validated.clear()
    return repo, database


def test_importacion_equivalente_y_retirada(store):
    repo, database = store
    path = repo / "data/a.json"
    raw = b'\xef\xbb\xbf{"long-key":[],"x":{"a/b~c":[true,null,12345678901234567890123,1.5]},"empty":{}}\r\n'
    path.write_bytes(raw)
    assert A.import_repository() == 1
    path.unlink()
    assert A.load(path) == json.loads(raw)
    assert list(A.load(path)) == ["long-key", "x", "empty"]
    assert A.load(path, pointer="/x/a~1b~0c/2") == 12345678901234567890123
    assert A.read_bytes(path) == raw
    assert A.digest(path) == hashlib.sha256(raw).hexdigest()
    assert database.is_file() and A.SNAPSHOT.is_file()
    assert A.exists(path)
    assert A.glob_paths(repo / "data", "*.json") == [path]


def test_escritura_directa_y_restauracion(store):
    repo, database = store
    A.import_repository()
    path = repo / "results/nuevo.json"
    value = {"longer": [3, 1], "x": "á", "b": False}
    A.save(path, value, ensure_ascii=False, indent=2, newline="\n")
    assert not path.exists()
    assert A.load(path) == value
    expected = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    assert A.read_bytes(path) == expected
    assert A.digest(path) == hashlib.sha256(expected).hexdigest()
    database.unlink()
    assert A.load(path) == value
    assert A.read_bytes(path) == expected
    A.unlink(path)
    assert not A.exists(path)


def test_error_no_publica_cambios(store):
    repo, _ = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"a": 1})
    previous = A.SNAPSHOT.read_bytes()
    with pytest.raises(TypeError):
        A.save(path, {"a": object()})
    assert A.load(path) == {"a": 1}
    assert A.SNAPSHOT.read_bytes() == previous


def test_cambio_de_snapshot_restaura_version(store):
    repo, _ = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"a": 1})
    previous = A.SNAPSHOT.read_bytes()
    A.save(path, {"a": 2})
    A.SNAPSHOT.write_bytes(previous)
    assert A.load(path) == {"a": 1}


def test_fallo_de_publicacion_recupera_copia_anterior(store, monkeypatch):
    repo, _ = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"a": 1})

    def failed_publish(db):
        raise OSError("Disco lleno")

    monkeypatch.setattr(A, "_publish", failed_publish)
    with pytest.raises(OSError, match="Disco lleno"):
        A.save(path, {"a": 2})
    assert A.load(path) == {"a": 1}
