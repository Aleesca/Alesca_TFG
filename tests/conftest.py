"""Almacén aislado para comprobar persistencia y consultas."""

import pytest

import almacen_datos as datos


@pytest.fixture
def store(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    (repo / "data").mkdir(parents=True)
    (repo / "data" / "resultados").mkdir()
    database = tmp_path / "external/datos.sqlite"
    monkeypatch.setattr(datos, "ROOT", repo)
    monkeypatch.setattr(datos, "SNAPSHOT", repo / "data/almacen/datos.sqlite.gz")
    monkeypatch.setattr(datos, "database_path", lambda: database)
    datos._validated.clear()
    return repo, database
