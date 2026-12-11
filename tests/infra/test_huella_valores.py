"""Vigencia de dependencias por valores y compatibilidad con huellas históricas."""

import almacen_datos as datos
import gestionar_datos as gestion


def _preparar(store):
    repo, _ = store
    datos.import_repository()
    fuente = repo / "data/fuente.json"
    consumidor = repo / "data/consumidor.json"
    datos.save(fuente, {"valor": 1, "nota": "original", "fuentes_sha256": {"data/otra.json": "a" * 64}})
    huella = datos.digest(fuente)
    datos.save(consumidor, {"huellas_sha256": {"data/fuente.json": huella}})
    return fuente


def test_cambio_de_procedencia_no_invalida_consumidor(store):
    fuente = _preparar(store)
    contenido = datos.load(fuente)
    contenido["fuentes_sha256"]["data/otra.json"] = "b" * 64
    datos.save(fuente, contenido)
    assert gestion.freshness("data/consumidor.json")["diferencias"] == []
    report = gestion.freshness()
    assert all(doc["archivo"] != "data/consumidor.json" for doc in report["documentos"])


def test_cambio_de_nota_invalida_consumidor(store):
    fuente = _preparar(store)
    contenido = datos.load(fuente)
    contenido["nota"] = "actualizada"
    datos.save(fuente, contenido)
    assert gestion.freshness("data/consumidor.json")["resumen_causas"]["datos"] == 1


def test_cambio_numerico_invalida_consumidor(store):
    fuente = _preparar(store)
    contenido = datos.load(fuente)
    contenido["valor"] = 2
    datos.save(fuente, contenido)
    assert gestion.freshness("data/consumidor.json")["resumen_causas"]["datos"] == 1
    report = gestion.freshness()
    consumidor = next(doc for doc in report["documentos"] if doc["archivo"] == "data/consumidor.json")
    assert consumidor["resumen_causas"]["datos"] == 1


def test_huella_historica_de_bytes_sigue_vigente(store):
    fuente = _preparar(store)
    with datos.connection() as db:
        byte_hash = db.execute("SELECT sha256 FROM documents WHERE name=?", ("data/fuente.json",)).fetchone()[0]
    datos.save(store[0] / "data/consumidor.json", {"huellas_sha256": {"data/fuente.json": byte_hash}})
    assert datos.huella_vigente(fuente, byte_hash)
    assert gestion.freshness("data/consumidor.json")["diferencias"] == []
    assert all(doc["archivo"] != "data/consumidor.json" for doc in gestion.freshness()["documentos"])


def test_vigencia_global_no_reconstruye_documentos(store, monkeypatch):
    _preparar(store)
    original = datos._get

    def solo_subarboles(db, name, pointer=""):
        assert pointer
        return original(db, name, pointer)

    monkeypatch.setattr(datos, "_get", solo_subarboles)
    report = gestion.freshness()
    assert report["documentos_totales"] == 2
    assert report["documentos_con_huellas"] == 2
