"""Los productores de figuras pueden ejecutarse en una copia limpia."""

import ast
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


def test_exportador_embebido_comparte_las_rutas_del_lanzador():
    root = Path(__file__).resolve().parents[2]
    source = (
        root / "data/definicion-piezas/resultados/mallas/export-calculix/_run_export.py"
    )
    tree = ast.parse(source.read_text(encoding="utf-8"))
    names = {"SCRIPT_PATH", "STEP_PATH", "OUT_DIR", "ironpython_script"}
    assignments = [
        node
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in names
    ]
    launcher = {"Path": Path, "__file__": str(source)}
    exec(  # noqa: S102 - solo se ejecutan las asignaciones de rutas del script local
        compile(ast.Module(body=assignments, type_ignores=[]), str(source), "exec"),
        launcher,
    )
    embedded = ast.parse(
        "\n".join(
            line
            for line in launcher["ironpython_script"].splitlines()
            if line.startswith(("out_dir = ", "step_path = "))
        )
    )
    paths = {
        node.targets[0].id: node.value.value
        for node in embedded.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    }
    assert paths["out_dir"] == launcher["OUT_DIR"] == str(source.parent)
    assert Path(launcher["STEP_PATH"]) == root / "data/cad/entrega/culata-entrega.step"
    assert paths["step_path"] == launcher["STEP_PATH"]
