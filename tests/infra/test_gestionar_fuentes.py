"""Comprueba recepción, revisiones, envíos ambiguos y el índice real de Git."""

import copy
import importlib.util
import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import fuentes_externas as F

SPEC = importlib.util.spec_from_file_location(
    "gestionar_fuentes", ROOT / "scripts/infra/gestionar_fuentes.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


@pytest.fixture
def library(tmp_path):
    repo = tmp_path / "repo"
    catalog = M.read_json(ROOT / M.CATALOG)
    catalog["fuentes"] = []
    M.write_json(repo / M.CATALOG, catalog)
    result = M.Library(repo)
    result.initialize(tmp_path / "almacen")
    return result


def pdf(tmp_path, name="manual.pdf", content=b"primera revision"):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"%PDF-1.4\n" + content + b"\n%%EOF\n")
    return path


def add(library, path, **kwargs):
    return library.add(path, "C7", "Manual de mecanizado", "Fabricante", **kwargs)


class FakeNlm:
    def __init__(self):
        self.remote = []
        self.uploads = 0
        self.fail = None
        self.query_ids = None

    def check(self):
        pass

    def sources(self, _notebook):
        return copy.deepcopy(self.remote)

    def upload(self, _notebook, path):
        self.uploads += 1
        source = {"id": str(uuid.uuid4()), "title": path.name, "status": 2}
        if self.fail != "before":
            self.remote.append(source)
        if self.fail:
            raise TimeoutError("Respuesta perdida")
        return {"source_id": source["id"]}

    def query(self, _notebook, _question, ids):
        self.query_ids = ids
        return {"answer": "respuesta"}


def test_copy_outside_repo_and_deduplicate_changed_name(library, tmp_path):
    original = pdf(tmp_path)
    result = add(library, original)
    copied = library.archived(library.find(result["id"]))
    assert _datos_sqlite.read_bytes(copied) == _datos_sqlite.read_bytes(original)
    assert not copied.is_relative_to(library.root)
    other = tmp_path / "otro-nombre.pdf"
    other.write_bytes(_datos_sqlite.read_bytes(original))
    assert add(library, other)["resultado"] == "duplicada"
    assert len(library.catalog["fuentes"]) == 1
    assert _datos_sqlite.exists(original)
    assert str(tmp_path) not in _datos_sqlite.read_text(
        library.catalog_path, encoding="utf-8"
    )


def test_same_hash_cannot_silently_change_notebook(library, tmp_path):
    original = pdf(tmp_path)
    add(library, original)
    with pytest.raises(ValueError, match="otra asignación"):
        library.add(original, "C8", "Otra temática", "Fabricante")


def test_invalid_pdf_and_internal_storage_are_rejected(library, tmp_path):
    original = tmp_path / "falso.pdf"
    _datos_sqlite.write_text(original, "No es PDF")
    with pytest.raises(ValueError, match="cabecera"):
        add(library, original)
    with pytest.raises(ValueError, match="fuera"):
        library.initialize(library.root / "pdfs")
    with pytest.raises(ValueError, match="fuera"):
        library.initialize(library.root.parent)


def test_file_changed_during_copy_is_not_registered(library, tmp_path, monkeypatch):
    original = pdf(tmp_path)
    real_copy = M.shutil.copyfileobj

    def changed(source, target):
        real_copy(source, target)
        target.write(b"cambio concurrente")

    monkeypatch.setattr(M.shutil, "copyfileobj", changed)
    with pytest.raises(ValueError, match="cambió"):
        add(library, original)
    assert not library.catalog["fuentes"]
    assert not list((library.storage() / "pdfs").iterdir())


def test_altered_archive_blocks_duplicate_and_upload(library, tmp_path):
    original = pdf(tmp_path)
    result = add(library, original)
    source = library.find(result["id"])
    library.archived(source).write_bytes(b"alterado")
    with pytest.raises(ValueError, match="modificado"):
        add(library, original)
    client = FakeNlm()
    with pytest.raises(ValueError, match="modificado"):
        library.sync(client)
    assert client.uploads == 0


def test_revision_requires_explicit_predecessor(library, tmp_path):
    original = pdf(tmp_path)
    first = add(library, original)
    original = pdf(tmp_path, content=b"segunda revision")
    with pytest.raises(ValueError, match="Posible revisión"):
        add(library, original)
    second = add(library, original, revision="B", replaces=first["id"])
    assert library.find(second["id"])["sustituye"] == first["id"]
    assert _datos_sqlite.is_file(library.archived(library.find(first["id"])))
    original = pdf(tmp_path, content=b"tercera revision")
    with pytest.raises(ValueError, match="sucesora"):
        add(library, original, replaces=first["id"])


def test_sync_is_idempotent_and_simulation_never_uploads(library, tmp_path):
    result = add(library, pdf(tmp_path))
    client = FakeNlm()
    assert library.sync(None, simulate=True)[0]["estado"] == "pendiente"
    assert library.sync(client)[0]["estado"] == "sincronizada"
    assert library.sync(client) == []
    assert client.uploads == 1
    assert M.Library(library.root).find(result["id"])["notebooklm"]["id"]


@pytest.mark.parametrize("fail", ["before", "after"])
def test_timeout_reconciles_without_resending(library, tmp_path, fail):
    result = add(library, pdf(tmp_path))
    client = FakeNlm()
    client.fail = fail
    with pytest.raises(TimeoutError):
        library.sync(client)
    assert (
        M.Library(library.root).find(result["id"])["notebooklm"]["estado"] == "ambiguo"
    )
    client.fail = None
    if fail == "after":
        assert library.sync(client)[0]["estado"] == "sincronizada"
        with pytest.raises(ValueError, match="ya existe"):
            library.retry(result["id"], client)
    else:
        with pytest.raises(ValueError, match="sin resolver"):
            library.sync(client)
        library.retry(result["id"], client)
        assert library.sync(client)[0]["estado"] == "sincronizada"
    assert client.uploads == (1 if fail == "after" else 2)


def test_crash_state_and_multiple_remote_matches_do_not_upload(library, tmp_path):
    result = add(library, pdf(tmp_path))
    source = library.find(result["id"])
    source["notebooklm"]["estado"] = "enviando"
    library.save()
    client = FakeNlm()
    with pytest.raises(ValueError, match="sin resolver"):
        library.sync(client)
    client.remote = [
        {"id": str(uuid.uuid4()), "title": Path(source["archivo"]).name, "status": 2}
        for _ in range(2)
    ]
    with pytest.raises(ValueError, match="Varias fuentes"):
        library.sync(client)
    assert client.uploads == 0


def test_processing_is_not_reported_as_ready(library, tmp_path):
    result = add(library, pdf(tmp_path))
    source = library.find(result["id"])
    client = FakeNlm()
    client.remote = [
        {"id": str(uuid.uuid4()), "title": Path(source["archivo"]).name, "status": 1}
    ]
    assert library.sync(client)[0]["estado"] == "procesando"
    assert client.uploads == 0
    with pytest.raises(ValueError, match="pendientes"):
        library.query("C7", "Pregunta", client)
    client.remote[0]["status"] = 2
    assert library.sync(client)[0]["estado"] == "sincronizada"


@pytest.mark.parametrize("old_uploaded", [True, False])
def test_query_excludes_old_revision_but_keeps_legacy_sources(
    library, tmp_path, old_uploaded
):
    original = pdf(tmp_path)
    first = add(library, original)
    client = FakeNlm()
    if old_uploaded:
        library.sync(client)
    old_id = library.find(first["id"])["notebooklm"]["id"]
    original = pdf(tmp_path, content=b"revision B")
    second = add(library, original, replaces=first["id"])
    with pytest.raises(ValueError, match="pendientes"):
        library.query("C7", "Pregunta", client)
    library.sync(client)
    legacy_id = str(uuid.uuid4())
    client.remote.append({"id": legacy_id, "title": "fuente anterior.pdf", "status": 2})
    library.query("C7", "Pregunta", client)
    new_id = library.find(second["id"])["notebooklm"]["id"]
    assert set(client.query_ids) == {new_id, legacy_id}
    assert old_id not in client.query_ids
    assert len(client.remote) == (3 if old_uploaded else 2)


def test_deleted_remote_source_blocks_query_and_is_not_reuploaded(library, tmp_path):
    add(library, pdf(tmp_path))
    client = FakeNlm()
    library.sync(client)
    client.remote.clear()
    with pytest.raises(ValueError, match="Falta una fuente"):
        library.query("C7", "Pregunta", client)
    with pytest.raises(ValueError, match="sin resolver"):
        library.sync(client, identity=library.catalog["fuentes"][0]["id"])
    assert client.uploads == 1


@pytest.mark.parametrize("descriptive", [False, True])
def test_inbox_imports_metadata_and_skips_archived_files(library, descriptive):
    folder = library.entry_folder("C7") if descriptive else "C7"
    incoming = library.storage() / "entrada" / folder
    original = pdf(incoming)
    pdf(incoming, "sin-procedencia.pdf", b"otro documento")
    pdf(incoming.parent, "sin-tematica.pdf", b"sin tematica")
    M.write_json(
        original.with_suffix(".json"),
        {
            "titulo": "Manual",
            "origen": "Fabricante",
            "revision": "2026",
        },
    )
    results = library.inbox()
    assert sum(r["resultado"] == "incorporada" for r in results) == 1
    assert sum(r["resultado"] == "error" for r in results) == 1
    assert [r for r in results if r["resultado"] == "archivados"] == [
        {"carpeta": folder, "resultado": "archivados", "cantidad": 1}
    ]
    assert _datos_sqlite.exists(original)
    assert any(r["resultado"] == "duplicada" for r in library.inbox())


def test_validate_rejects_cycles_and_unsafe_paths(library, tmp_path):
    first = add(library, pdf(tmp_path))
    second = add(library, pdf(tmp_path, content=b"revision B"), replaces=first["id"])
    library.find(first["id"])["sustituye"] = second["id"]
    with pytest.raises(ValueError, match="Ciclo"):
        M.validate(library.catalog)
    library.find(first["id"])["sustituye"] = None
    library.find(first["id"])["archivo"] = "../fuera.pdf"
    with pytest.raises(ValueError, match="Ruta"):
        M.validate(library.catalog)


def test_lock_is_released_and_concurrent_access_is_rejected(library):
    with (
        M.catalog_lock(library.root),
        pytest.raises(ValueError, match="otro proceso"),
        M.catalog_lock(library.root),
    ):
        pass
    with M.catalog_lock(library.root):
        pass


def test_hook_checks_staged_catalog_not_worktree_and_blocks_new_pdf(library, tmp_path):
    repo = library.root
    M.git(repo, "init", "-q")
    M.git(repo, "add", M.CATALOG.as_posix())
    invalid = M.read_json(library.catalog_path)
    invalid["version"] = 42
    M.write_json(library.catalog_path, invalid)
    assert M.validate_staged(repo)["resultado"] == "indice_valido"
    M.git(repo, "add", M.CATALOG.as_posix())
    with pytest.raises(ValueError, match="Versión"):
        M.validate_staged(repo)
    M.write_json(library.catalog_path, library.catalog)
    M.git(repo, "add", M.CATALOG.as_posix())
    original = pdf(repo / "Data", "nuevo con espacios.PDF")
    M.git(repo, "add", str(original))
    with pytest.raises(ValueError, match="PDF nuevos"):
        M.validate_staged(repo)


def test_hook_lee_catalogo_de_snapshot_staged_y_rechaza_json(library, tmp_path):
    import gzip
    import sqlite3

    repo = library.root
    snapshot = repo / "data/almacen/datos.sqlite.gz"
    snapshot.parent.mkdir()
    temporary = tmp_path / "snapshot.sqlite"
    db = sqlite3.connect(temporary)
    try:
        _datos_sqlite._schema(db)
        raw = json.dumps(library.catalog).encode()
        with db:
            _datos_sqlite._put(
                db,
                _datos_sqlite.logical_identifier(M.CATALOG.as_posix()),
                library.catalog,
                raw,
                original=True,
            )
    finally:
        db.close()
    snapshot.write_bytes(gzip.compress(temporary.read_bytes()))
    M.git(repo, "init", "-q")
    M.git(repo, "add", "data/almacen/datos.sqlite.gz")
    # La copia de trabajo rota no debe sustituir a la copia staged validada.
    snapshot.write_bytes(b"copia de trabajo invalida")
    assert M.validate_staged(repo)["resultado"] == "indice_valido"
    M.git(repo, "add", M.CATALOG.as_posix())
    with pytest.raises(ValueError, match="JSON recreados"):
        M.validate_staged(repo)


def test_hook_installation_preserves_existing_hook(library):
    M.git(library.root, "init", "-q")
    old = library.root / ".git/hooks/pre-commit"
    _datos_sqlite.write_text(old, "#!/bin/sh\nexit 0\n")
    with pytest.raises(ValueError, match="Ya existe"):
        M.install_hook(library.root)
    assert _datos_sqlite.read_text(old) == "#!/bin/sh\nexit 0\n"


def test_hook_installation_is_idempotent_and_preserves_other_path(library):
    M.git(library.root, "init", "-q")
    hook = library.root / ".githooks/pre-commit"
    hook.parent.mkdir()
    _datos_sqlite.write_text(hook, "#!/bin/sh\nexit 0\n")
    assert M.install_hook(library.root) == {"hooksPath": ".githooks"}
    assert M.install_hook(library.root) == {"hooksPath": ".githooks"}
    M.git(library.root, "config", "--local", "core.hooksPath", "otra-ruta")
    with pytest.raises(ValueError, match="otra ruta"):
        M.install_hook(library.root)
    assert (
        M.git(library.root, "config", "--get", "core.hooksPath").strip() == b"otra-ruta"
    )


def test_nlm_adapter_uses_real_cli_json_contract(library, tmp_path, monkeypatch):
    calls = []

    def run(args, **kwargs):
        calls.append((args, kwargs))
        return subprocess.CompletedProcess(
            args, 0, json.dumps({"source_id": str(uuid.uuid4())}), ""
        )

    monkeypatch.setattr(M.shutil, "which", lambda _: "nlm.exe")
    monkeypatch.setattr(M.subprocess, "run", run)
    client = M.Nlm("trabajo")
    path = pdf(tmp_path, "nombre con espacios.pdf")
    result = client.upload("notebook", path)
    assert M.valid_uuid(result["source_id"])
    args, kwargs = calls[0]
    assert args[args.index("--file") + 1] == str(path)
    assert args[-2:] == ["--profile", "trabajo"]
    assert "shell" not in kwargs


def test_sin_configuracion_usa_la_carpeta_del_sistema(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    M.write_json(repo / M.CATALOG, M.read_json(ROOT / M.CATALOG))
    windows_store = tmp_path / "00_TFG_Fuentes"
    linux_store = tmp_path / "almacen-linux"
    windows_store.mkdir()
    linux_store.mkdir()
    library = M.Library(repo)
    monkeypatch.setattr(F.sys, "platform", "win32")
    assert library.storage() == windows_store.resolve()
    monkeypatch.setattr(F.sys, "platform", "linux")
    monkeypatch.setitem(F.ALMACENES, "linux", linux_store)
    assert library.storage() == linux_store.resolve()
    monkeypatch.setattr(F.sys, "platform", "darwin")
    with pytest.raises(FileNotFoundError, match="almacén externo"):
        library.storage()


def test_configuracion_local_prevalece_sobre_la_carpeta_del_sistema(
    library, tmp_path, monkeypatch
):
    otra = tmp_path / "sistema"
    otra.mkdir()
    monkeypatch.setattr(F.sys, "platform", "linux")
    monkeypatch.setitem(F.ALMACENES, "linux", otra)
    assert library.storage() == (tmp_path / "almacen").resolve()


def test_ruta_fuente_busca_en_la_carpeta_del_sistema(tmp_path, monkeypatch):
    store = tmp_path / "almacen"
    folder = store / "entrada" / "C7 - procesos"
    folder.mkdir(parents=True)
    original = folder / "manual.pdf"
    original.write_bytes(b"%PDF-1.4\n")
    monkeypatch.setattr(F, "ROOT", tmp_path / "repo")
    monkeypatch.setattr(F.sys, "platform", "linux")
    monkeypatch.setitem(F.ALMACENES, "linux", store)
    found = F.ruta_fuente("data/fabricacion/fuentes/produccion/manual.pdf")
    assert found == original
