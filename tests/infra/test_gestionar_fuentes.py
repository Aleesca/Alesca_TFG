"""Comprueba la integridad y sincronización de la biblioteca de fuentes."""

import copy
import importlib.util
import sys
import uuid
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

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
