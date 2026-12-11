"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import json

import pytest

import almacen_datos as A
import gestionar_datos as G


def test_exportador_conflicto_e_importacion(store):
    repo, _ = store
    A.import_repository()
    folder = repo / "data/definicion-piezas/resultados/mallas/export-calculix"
    folder.mkdir(parents=True)
    path = folder / "malla4-caras-estaciones.json"
    A.save(path, {"revision": "anterior"})
    path.write_text('{"revision":"nueva"}', encoding="utf-8")
    for read in (A.load, A.digest, A.exists, A.read_bytes):
        with pytest.raises(ValueError, match="JSON físico distinto"):
            read(path)
    with pytest.raises(ValueError, match="Exportación incompleta"):
        G.import_export()
    (folder / "malla6-caras-estaciones.json").write_text("{}")
    (folder / "_raw_ironpython_report.json").write_text('{"ok":false}')
    (folder / "informe-exportacion.json").write_text('{"ok":true}')
    with pytest.raises(ValueError, match="no completada"):
        G.import_export()
    (folder / "_raw_ironpython_report.json").write_text('{"ok":true}')
    assert G.import_export() == {"salidas_importadas": 4}
    assert not path.exists()
    assert A.load(path) == {"revision": "nueva"}


def test_escritura_directa_y_restauracion(store):
    repo, database = store
    A.import_repository()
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
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"a": 1})

    def failed_publish(db, **kwargs):
        raise OSError("Disco lleno")

    monkeypatch.setattr(A, "_publish", failed_publish)
    with pytest.raises(OSError, match="Disco lleno"):
        A.save(path, {"a": 2})
    assert A.load(path) == {"a": 1}


