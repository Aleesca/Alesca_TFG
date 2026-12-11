"""Los productores de figuras pueden ejecutarse en una copia limpia."""

import importlib.util
from pathlib import Path

import almacen_datos


def test_seccion_radial_crea_directorio_de_salida(tmp_path, monkeypatch):
    source = (
        Path(__file__).resolve().parents[2] / "scripts/definicion_piezas/representar_radios_culata.py"
    )
    spec = importlib.util.spec_from_file_location("radios", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(
        almacen_datos,
        "load",
        lambda *args: {"interfaces": [{"llano_continuo_mm": 0.4} for _ in range(8)]},
    )
    module.main()
    assert (
        tmp_path / "data/definicion-piezas/resultados/vistas/radios-culata-seccion.svg"
    ).is_file()
