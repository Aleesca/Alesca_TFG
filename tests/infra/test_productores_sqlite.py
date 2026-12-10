"""Productores reales equivalentes sin reconstruir archivos JSON."""

import runpy
import shutil

import pytest

import almacen_datos as datos


def referencias_historicas(value):
    if isinstance(value, str):
        return datos.logical_identifier(value)
    if isinstance(value, list):
        return [referencias_historicas(item) for item in value]
    if isinstance(value, dict):
        return {
            referencias_historicas(k): referencias_historicas(v)
            for k, v in value.items()
        }
    return value


@pytest.mark.slow
def test_productores_escriben_y_consumidores_leen_sin_json(tmp_path, monkeypatch):
    snapshot = tmp_path / "portable/datos.sqlite.gz"
    snapshot.parent.mkdir()
    shutil.copyfile(datos.SNAPSHOT, snapshot)
    monkeypatch.setattr(datos, "SNAPSHOT", snapshot)
    monkeypatch.setattr(datos, "database_path", lambda: tmp_path / "local/datos.sqlite")
    datos._validated.clear()
    flows = (
        (
            "fabricacion/calcular_ocupacion_lavado.py",
            "ocupacion-lavado-preliminar.json",
        ),
        ("fabricacion/calcular_ruta_completa.py", "tiempos-ruta-estudio.json"),
    )
    for script, name in flows:
        output = datos.ROOT / "data/fabricacion" / name
        previous = datos.load(output)
        runpy.run_path(str(datos.ROOT / "scripts" / script), run_name="__main__")
        assert referencias_historicas(datos.load(output)) == referencias_historicas(
            previous
        )
        assert not output.exists()
    # La copia cerrada contiene las escrituras, también tras perder la base local.
    datos.database_path().unlink()
    assert referencias_historicas(datos.load(output)) == referencias_historicas(
        previous
    )


def test_no_quedan_json_en_areas_canonicas():
    remaining = [
        str(p) for area in ("data",) for p in (datos.ROOT / area).rglob("*.json")
    ]
    assert remaining == []
