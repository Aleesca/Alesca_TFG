"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import json

import pytest

import almacen_datos as A
import gestionar_datos as G


def test_json_fisico_distinto_del_almacen(store):
    repo, _ = store
    path = repo / "data/fabricacion/borrador.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    A.save(path, {"revision": "anterior"})
    path.write_text('{"revision":"nueva"}', encoding="utf-8")
    for read in (A.load, A.digest, A.exists, A.read_bytes):
        with pytest.raises(ValueError, match="JSON físico distinto"):
            read(path)


def test_escritura_directa_y_restauracion(store):
    repo, database = store
    path = repo / "data/resultados/nuevo.json"
    value = {"longer": [3, 1], "x": "á", "b": False}
    A.save(path, value, ensure_ascii=False, indent=2, newline="\n")
    assert not path.exists()
    assert A.load(path) == value
    expected = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    assert A.read_bytes(path) == expected
    assert A.digest(path) == hashlib.sha256(expected).hexdigest()
    assert G.verify()["huellas"] == "ok"
    database.unlink()
    assert A.load(path) == value
    assert A.read_bytes(path) == expected
    A.unlink(path)
    assert not A.exists(path)


def test_fallo_de_publicacion_recupera_copia_anterior(store, monkeypatch):
    repo, _ = store
    path = repo / "data/a.json"
    A.save(path, {"a": 1})

    def failed_publish(db, **kwargs):
        raise OSError("Disco lleno")

    monkeypatch.setattr(A, "_publish", failed_publish)
    with pytest.raises(OSError, match="Disco lleno"):
        A.save(path, {"a": 2})
    assert A.load(path) == {"a": 1}


def test_publica_aunque_otro_programa_tenga_abierta_la_copia(store, monkeypatch):
    repo, _ = store
    path = repo / "data/a.json"
    replace, rechazos = A.os.replace, iter((True, True))

    def ocupada(origen, destino):
        if destino == A.SNAPSHOT and next(rechazos, False):
            raise PermissionError("Acceso denegado")
        replace(origen, destino)

    monkeypatch.setattr(A.os, "replace", ocupada)
    A.save(path, {"a": 1})
    assert A.load(path) == {"a": 1}
