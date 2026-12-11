"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import gzip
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
    assert G.verify()["huellas"] == "ok"
    database.unlink()
    assert A.load(path) == value
    assert A.read_bytes(path) == expected
    A.unlink(path)
    assert not A.exists(path)


def test_igualdad_canonica_y_cambio_de_huella(store):
    repo, _ = store
    A.import_repository()
    path = repo / "data/a.json"
    value = {"valor": 1, "huellas_sha256": {"a": "antigua"}}
    A.save(path, value)
    previous = A.SNAPSHOT.read_bytes()
    A.save(path, {"huellas_sha256": {"a": "antigua"}, "valor": 1}, indent=2)
    assert A.SNAPSHOT.read_bytes() == previous
    changed = {**value, "huellas_sha256": {"a": "nueva"}}
    A.save(path, changed)
    assert A.SNAPSHOT.read_bytes() != previous
    assert A.load(path) == changed
    assert A.digest(path) == hashlib.sha256(A.read_bytes(path)).hexdigest()


def test_migracion_version_dos(store):
    repo, database = store
    A.import_repository()
    path = repo / "data/a.json"
    provenance = repo / "results/definicion-piezas/vistas/procedencia.json"
    value = {"valor": [1, 2.5, "á"], "huellas_sha256": {"a": "b"},
             "fuentes_sha256": [], "fuentes_internas_sha256": {},
             "entradas_repositorio": {"sha256_fuentes": "sello", "otra": 3}}
    A.save(path, value, ensure_ascii=False, indent=2)
    A.save(provenance, value, ensure_ascii=False)
    original = A.read_bytes(provenance)
    db = sqlite3.connect(database)
    with db:
        db.execute("ALTER TABLE documents ADD COLUMN sha256_valores TEXT NOT NULL DEFAULT ''")
        db.execute("PRAGMA user_version=2")
    db.close()
    A.SNAPSHOT.write_bytes(gzip.compress(database.read_bytes(), mtime=0))
    database.with_suffix(".sha256").unlink()
    with A.connection() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
        assert "sha256_valores" not in [row[1] for row in db.execute("PRAGMA table_info(documents)")]
    assert A.load(path) == {"valor": [1, 2.5, "á"], "entradas_repositorio": {"otra": 3}}
    assert A.load(provenance) == value
    assert A.read_bytes(provenance) == original
    assert A.digest(path) == hashlib.sha256(A.read_bytes(path)).hexdigest()
    assert G.verify()["integridad"] == "ok"
    with sqlite3.connect(":memory:") as db:
        db.deserialize(gzip.decompress(A.SNAPSHOT.read_bytes()))
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3


def test_retirar_compara_bytes(store):
    repo, _ = store
    path = repo / "data/a.json"
    path.write_bytes(b'{"a":1}\n')
    A.import_repository()
    path.write_bytes(b'{ "a": 1 }\n')
    with pytest.raises(ValueError, match="distinto"):
        G.retire()
    assert path.exists()
    path.write_bytes(b'{"a":1}\n')
    assert G.retire() == {"json_retirados": 1}
    assert not path.exists()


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


def test_inventario_detecta_scripts_en_subcarpetas(store):
    repo, _ = store
    for rel, code in (
        ("scripts/sub/ejemplo.py", "datos.load('x')\n"),
        ("tests/sub/test_ejemplo.py", "datos.save('y', {})\n"),
    ):
        target = repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(code, encoding="utf-8")
    assert G.inventory() == [
        {"archivo": "scripts/sub/ejemplo.py", "accesos": {"load": 1}},
        {"archivo": "tests/sub/test_ejemplo.py", "accesos": {"save": 1}},
    ]


