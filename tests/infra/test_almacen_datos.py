"""Contrato de persistencia, equivalencia y recuperación del almacén."""

import hashlib
import gzip
import json
import sqlite3

import pytest

import almacen_datos as A
import fuentes_externas as F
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
    expected = json.dumps(json.loads(raw), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    assert A.digest(path) == hashlib.sha256(expected).hexdigest()
    assert A.huella_vigente(path, hashlib.sha256(raw).hexdigest())
    assert A.huella_vigente(path, A.digest(path))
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
    canonical = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    assert A.digest(path) == hashlib.sha256(canonical).hexdigest()
    assert G.verify()["huellas"] == "ok"
    database.unlink()
    assert A.load(path) == value
    assert A.read_bytes(path) == expected
    A.unlink(path)
    assert not A.exists(path)


@pytest.mark.parametrize("rel", ["data/entrada.json", "results/fabricacion/fases-atencion.json"])
def test_mismos_valores_conservan_procedencia_y_copia(store, rel):
    repo, _ = store
    A.import_repository()
    path = repo / rel
    value = {"valor": 1, "huellas_sha256": {"a": "antigua"},
             "fuentes_sha256": ["anterior"], "fuentes_internas_sha256": {},
             "entradas_repositorio": {"sha256_fuentes": "anterior", "otra": 3}}
    A.save(path, value)
    previous, digest = A.SNAPSHOT.read_bytes(), A.digest(path)
    changed = {**value, "huellas_sha256": {"a": "nueva"},
               "fuentes_sha256": ["nueva"], "fuentes_internas_sha256": {"b": "c"},
               "entradas_repositorio": {"sha256_fuentes": "nueva", "otra": 3}}
    A.save(path, changed, indent=2, actualizar_procedencia=True)
    assert A.SNAPSHOT.read_bytes() == previous
    assert A.digest(path) == digest
    assert A.load(path) == value
    A.save(path, {**changed, "valor": 2})
    assert A.SNAPSHOT.read_bytes() != previous
    assert A.digest(path) != digest
    assert A.load(path)["valor"] == 2
    assert not A.huella_vigente(path, digest)


def test_procedencia_incluye_huellas(store):
    repo, _ = store
    A.import_repository()
    path = repo / "results/definicion-piezas/vistas/procedencia.json"
    A.save(path, {"huellas_sha256": {"a": "1"}})
    previous, digest = A.SNAPSHOT.read_bytes(), A.digest(path)
    A.save(path, {"huellas_sha256": {"a": "2"}})
    assert A.SNAPSHOT.read_bytes() != previous
    assert A.digest(path) != digest
    assert A.load(path)["huellas_sha256"]["a"] == "2"


def test_migracion_version_uno_conserva_nodos(store):
    repo, database = store
    A.import_repository()
    path = repo / "data/a.json"
    A.save(path, {"valor": [1, "á"], "huellas_sha256": {"a": "b"}})
    db = sqlite3.connect(database)
    before = db.execute("SELECT * FROM nodes ORDER BY document,pointer").fetchall()
    original = db.execute("SELECT name,sha256,original,style,encoding,newline,suffix FROM documents").fetchall()
    db.execute("ALTER TABLE documents DROP COLUMN sha256_valores")
    db.execute("PRAGMA user_version=1")
    db.commit()
    db.close()
    A.SNAPSHOT.write_bytes(gzip.compress(database.read_bytes(), mtime=0))
    database.with_suffix(".sha256").unlink()
    with A.connection() as migrated:
        assert migrated.execute("PRAGMA user_version").fetchone()[0] == 2
        assert migrated.execute("SELECT * FROM nodes ORDER BY document,pointer").fetchall() == before
        assert migrated.execute("SELECT name,sha256,original,style,encoding,newline,suffix FROM documents").fetchall() == original
        assert migrated.execute("SELECT sha256_valores FROM documents").fetchone()[0] == A._digest_valores(A.logical_name(path), A._get(migrated, A.logical_name(path)))
    with sqlite3.connect(":memory:") as check:
        check.deserialize(gzip.decompress(A.SNAPSHOT.read_bytes()))
        assert check.execute("PRAGMA user_version").fetchone()[0] == 2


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


def test_vigencia_almacen_clasifica_causas_pdfs_y_listas(
    store, tmp_path, monkeypatch
):
    repo, _ = store
    A.import_repository()
    monkeypatch.setattr(F, "ROOT", repo)
    ext_root = tmp_path / "00_TFG_Fuentes"
    pdf_file = ext_root / "entrada/tema/norma.pdf"
    pdf_file.parent.mkdir(parents=True)
    pdf_file.write_bytes(b"%PDF-1.4\n")
    pdf_hash = hashlib.sha256(b"%PDF-1.4\n").hexdigest()
    (repo / ".local").mkdir()
    (repo / ".local/fuentes.json").write_text(
        json.dumps({"almacen": str(ext_root)}), encoding="utf-8"
    )

    script_path = repo / "scripts/sub/calculo.py"
    script_path.parent.mkdir(parents=True)
    script_path.write_bytes(b"x = 1\n")
    script_hash = hashlib.sha256(b"x = 1\n").hexdigest()

    entrada = repo / "data/entrada.json"
    A.save(entrada, {"v": 1})
    entrada_hash = A.digest(entrada)

    falta = repo / "data/falta.json"
    A.save(falta, {"falta": True}, ensure_ascii=False, suffix="\n")
    falta_hash = A.digest(falta)

    A.save(repo / "data/fuentes.json", [{"id": "lista"}])
    A.save(
        repo / "data/resultado_huellas.json",
        {
            "huellas_sha256": {
                "data/entrada.json": entrada_hash,
                "scripts/sub/calculo.py": script_hash,
                "data/fuentes/norma.pdf": pdf_hash,
                "data/falta.json": falta_hash,
            }
        },
    )
    A.save(
        repo / "data/resultado_fuentes.json",
        {
            "fuentes_sha256": [
                {"archivo": "data/fuentes/norma.pdf", "sha256": pdf_hash},
                {"archivo": "data/entrada.json", "sha256": entrada_hash},
            ]
        },
    )

    assert G.freshness()["estado"] == "coinciden"
    assert G.freshness("data/fuentes.json")["estado"] == "sin_huellas"

    A.unlink(falta)
    A.save(entrada, {"v": 2})
    script_path.write_bytes(b"x = 2\n")

    report = G.freshness()
    assert report["estado"] == "requiere_revision"
    assert report["documentos_no_objeto"] == 1
    assert report["resumen_causas"] == {"datos": 2, "codigo": 1, "ruta_ausente": 1}

    only_data = G.freshness(solo_datos=True)
    assert only_data["resumen_causas"] == {"datos": 2, "codigo": 0, "ruta_ausente": 0}
    assert all(
        diff["causa"] == "datos"
        for doc in only_data["documentos"]
        for diff in doc["diferencias"]
    )


def test_vigencia_documento_transitivo_ciclos_y_cli(store, monkeypatch, capsys):
    repo, _ = store
    A.import_repository()

    def save_doc(rel, value):
        path = repo / rel
        A.save(path, value)
        return A.digest(path)

    leaf_hash = save_doc("data/leaf.json", {"dato": None})
    child_hash = save_doc("data/child.json", {"huellas_sha256": {"data/leaf.json": leaf_hash}})
    save_doc("data/parent.json", {"huellas_sha256": {"data/child.json": child_hash}})
    assert G.freshness("data/parent.json")["estado"] == "coinciden"

    save_doc("data/leaf.json", {"dato": 3})
    changed = G.freshness("data/parent.json", detail=True)
    assert changed["estado"] == "requiere_revision"
    assert changed["resumen_causas"]["datos"] == 1
    assert changed["derivados"][0]["diferencias"][0]["estado"] == "cambiado"

    save_doc("data/outside_ref.json", {"huellas_sha256": {"../outside.json": "0" * 64}})
    outside = G.freshness("data/outside_ref.json")
    assert outside["diferencias"][0]["estado"] == "ruta_no_permitida"
    assert outside["diferencias"][0]["causa"] == "ruta_ausente"

    save_doc("data/cycle.json", {"huellas_sha256": {"data/cycle.json": "0" * 64}})
    cycle = G.freshness("data/cycle.json")
    assert cycle["estado"] == "requiere_revision"
    assert cycle["derivados"] == [{"archivo": "data/cycle.json", "estado": "ciclo"}]

    bad_json = repo / "broken.json"
    bad_json.write_text("not JSON", encoding="utf-8")
    bad_hash = hashlib.sha256(b"not JSON").hexdigest()
    save_doc("data/uses_broken.json", {"huellas_sha256": {"broken.json": bad_hash}})
    assert G.freshness("data/uses_broken.json")["diferencias"][0]["estado"] == "json_inaccesible"

    save_doc("data/sin_huellas.json", {})
    monkeypatch.setattr(G.sys, "argv", ["gestionar_datos.py", "vigencia", "data/sin_huellas.json"])
    assert G.main() == 1
    assert json.loads(capsys.readouterr().out)["estado"] == "sin_huellas"

    leaf_cur = A.digest(repo / "data/leaf.json")
    save_doc(
        "data/coste_interno.json",
        {"fuentes_internas_sha256": {"data/leaf.json": leaf_cur}},
    )
    save_doc(
        "data/muelles_ref.json",
        {"entradas_repositorio": {"sha256_fuentes": {"data/leaf.json": leaf_cur}}},
    )
    assert G.freshness("data/coste_interno.json")["estado"] == "coinciden"
    assert G.freshness("data/muelles_ref.json")["estado"] == "coinciden"
    save_doc("data/leaf.json", {"dato": 4})
    assert G.freshness("data/coste_interno.json")["estado"] == "requiere_revision"
    assert G.freshness("data/muelles_ref.json")["estado"] == "requiere_revision"
