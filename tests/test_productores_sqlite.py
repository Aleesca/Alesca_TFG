"""Productores reales equivalentes sin reconstruir archivos JSON."""

import runpy
import shutil

import almacen_datos as datos


def test_productores_escriben_y_consumidores_leen_sin_json(tmp_path, monkeypatch):
    snapshot = tmp_path / "portable/datos.sqlite.gz"
    snapshot.parent.mkdir()
    shutil.copyfile(datos.SNAPSHOT, snapshot)
    monkeypatch.setattr(datos, "SNAPSHOT", snapshot)
    monkeypatch.setattr(datos, "database_path", lambda: tmp_path / "local/datos.sqlite")
    datos._validated.clear()
    flows = (
        ("calcular_ocupacion_lavado.py", "ocupacion-lavado-preliminar.json"),
        ("calcular_tiempos_munones_previos.py", "tiempos-munones-previos-ideales.json"),
        ("calcular_cargas_taladrado.py", "cargas-taladrado-candidatas.json"),
    )
    for script, name in flows:
        output = datos.ROOT / "data/fabricacion" / name
        previous = datos.load(output)
        runpy.run_path(str(datos.ROOT / "scripts" / script), run_name="__main__")
        assert datos.load(output) == previous
        assert not output.exists()
    # La copia cerrada contiene las escrituras, también tras perder la base local.
    datos.database_path().unlink()
    assert datos.load(output) == previous


def test_no_quedan_json_en_areas_canonicas():
    remaining = [
        str(p)
        for area in ("data", "results")
        for p in (datos.ROOT / area).rglob("*.json")
    ]
    assert remaining == []
