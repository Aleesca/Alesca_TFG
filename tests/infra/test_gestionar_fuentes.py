"""Comprueba la integridad y sincronización de la biblioteca de fuentes."""

import copy
import uuid

import pytest

import gestionar_fuentes as M


@pytest.fixture
def library(tmp_path):
    repo = tmp_path / "repo"
    catalog = M.read_json(M.ROOT / M.CATALOG)
    catalog["fuentes"] = []
    M.write_json(repo / M.CATALOG, catalog)
    result = M.Library(repo)
    result.initialize(tmp_path / "almacen")
    return result


@pytest.fixture
def original(tmp_path):
    path = tmp_path / "manual.pdf"
    path.write_bytes(b"%PDF-1.4\nprimera revision\n%%EOF\n")
    return path


def add(library, path):
    return library.add(path, "C7", "Manual de mecanizado", "Fabricante")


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


def test_copy_outside_repo_and_deduplicate_changed_name(library, original):
    result = add(library, original)
    copied = library.archived(library.find(result["id"]))
    assert copied.read_bytes() == original.read_bytes()
    assert not copied.is_relative_to(library.root)
    other = original.with_name("otro-nombre.pdf")
    other.write_bytes(original.read_bytes())
    assert add(library, other)["resultado"] == "duplicada"
    assert len(library.catalog["fuentes"]) == 1
    assert original.exists()
    assert str(original.parent) not in library.catalog_path.read_text(encoding="utf-8")


def test_file_changed_during_copy_is_not_registered(library, original, monkeypatch):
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
def test_timeout_reconciles_without_resending(library, original, fail):
    result = add(library, original)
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
