"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import json
import sqlite3

import pytest

import almacen_datos as A
import gestionar_datos as G


def test_rutas_por_ambito_y_referencias_historicas(store):
    repo, _ = store
    A.import_repository()
    current = repo / "data/emplazamiento/resultados/ejemplo.json"
    old = repo / "results/emplazamiento/ejemplo.json"
    A.save(current, {"valor": 1})
    assert A.load(current) == A.load(old) == {"valor": 1}
    assert A.digest(current) == A.digest(old)
    folder = repo / "data/emplazamiento/geometria"
    folder.mkdir(parents=True)
    (folder / "parcela.gml").write_text("test")
    assert A.read_text(repo / "data/emplazamiento/geometria/parcela.gml") == "test"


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


def test_directorios_de_resultados_historicos(store):
    repo, _ = store
    expected = repo / "data/emplazamiento/resultados"
    assert A.physical_path(repo / "results/emplazamiento") == expected
    assert A.physical_path(repo / "resultados/emplazamiento") == expected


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
    assert A.glob_paths(repo / "Data", "*.json") == [path]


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

    def failed_publish(db, **kwargs):
        raise OSError("Disco lleno")

    monkeypatch.setattr(A, "_publish", failed_publish)
    with pytest.raises(OSError, match="Disco lleno"):
        A.save(path, {"a": 2})
    assert A.load(path) == {"a": 1}


def test_otra_sesion_sin_sello_obliga_a_recuperar_y_limpia_auxiliares(store):
    repo, database = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"a": 1})
    assert A.load(path) == {"a": 1}  # Mantiene la caché local activa.
    database.with_suffix(".sha256").unlink()
    db = sqlite3.connect(database)
    with db:
        db.execute("UPDATE nodes SET value='2' WHERE pointer='/a'")
    db.close()
    for suffix in ("-journal", "-wal", "-shm"):
        database.with_name(database.name + suffix).write_bytes(b"auxiliar huerfano")
    assert A.load(path) == {"a": 1}
    assert all(
        not database.with_name(database.name + suffix).exists()
        for suffix in ("-journal", "-wal", "-shm")
    )


@pytest.mark.parametrize("newline", [None, ""])
def test_saltos_de_linea_deterministas(store, newline):
    repo, _ = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"valor": "á"}, indent=2, ensure_ascii=False, newline=newline)
    assert A.read_bytes(path) == b'{\n  "valor": "\xc3\xa1"\n}\n'
