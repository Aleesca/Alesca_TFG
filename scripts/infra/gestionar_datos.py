"""Administra el almacén canónico sin volcar sus documentos al contexto."""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

import almacen_datos as datos


def inventory():
    """Enumera las llamadas de persistencia mediante el análisis estático de Python."""
    rows = []
    for area in ("scripts", "src", "tests"):
        for path in sorted((datos.ROOT / area).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8-sig"))
            calls = {}
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr
                    in {
                        "load",
                        "save",
                        "read_bytes",
                        "read_text",
                        "write_text",
                        "digest",
                        "exists",
                        "glob_paths",
                        "unlink",
                    }
                ):
                    calls[node.func.attr] = calls.get(node.func.attr, 0) + 1
            if calls:
                rows.append(
                    {
                        "archivo": path.relative_to(datos.ROOT).as_posix(),
                        "accesos": calls,
                    }
                )
    return rows


def verify():
    """Comprueba integridad, claves foráneas, huellas y valores reconstruidos."""
    with datos.connection() as db:
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Integridad SQLite no válida")
        if list(db.execute("PRAGMA foreign_key_check")):
            raise ValueError("Relaciones SQLite no válidas")
        documents = list(
            db.execute(
                "SELECT name,sha256,original,style,encoding,newline,suffix FROM documents ORDER BY name"
            )
        )
        for name, digest, original, style, encoding, newline, suffix in documents:
            value = datos._get(db, name)
            raw = (
                original
                if original is not None
                else (json.dumps(value, **json.loads(style)) + suffix)
                .replace("\n", newline)
                .encode(encoding)
            )
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Huella no equivalente: {name}")
            if json.dumps(
                json.loads(raw, object_pairs_hook=datos._unique), ensure_ascii=False
            ) != json.dumps(value, ensure_ascii=False):
                raise ValueError(f"Valores no equivalentes: {name}")
        return {"documentos": len(documents), "integridad": "ok", "huellas": "ok"}


def retire():
    """Retira solo después de cotejar TODOS los originales presentes."""
    verify()
    paths = []
    for area in ("data",):
        for path in sorted((datos.ROOT / area).rglob("*.json")):
            if path.is_symlink() or datos.logical_name(path) is None:
                raise ValueError(f"Ruta no permitida: {path}")
            if hashlib.sha256(path.read_bytes()).hexdigest() != datos.digest(path):
                raise ValueError(f"Original distinto del importado: {path}")
            paths.append(path)
    for path in paths:
        path.unlink()
    return {"json_retirados": len(paths)}


def import_export():
    """Importa las salidas concretas de IronPython tras finalizar el exportador."""
    folder = datos.ROOT / "data/definicion-piezas/resultados/mallas/export-calculix"
    names = (
        "malla4-caras-estaciones.json",
        "malla6-caras-estaciones.json",
        "_raw_ironpython_report.json",
        "informe-exportacion.json",
    )
    files = []
    for filename in names:
        path = folder / filename
        if not path.is_file():
            raise ValueError(f"Exportación incompleta; falta {filename}")
        if path.is_symlink() or not path.resolve().is_relative_to(datos.ROOT.resolve()):
            raise ValueError(f"Ruta de exportación no admitida: {path}")
        raw = path.read_bytes()
        files.append((path, raw, json.loads(raw, object_pairs_hook=datos._unique)))
    reports = {path.name: value for path, _raw, value in files}
    for name in ("_raw_ironpython_report.json", "informe-exportacion.json"):
        if not isinstance(reports[name], dict) or reports[name].get("ok") is not True:
            raise ValueError(f"Exportación no completada correctamente: {name}")
    with datos.mutation() as db:
        for path, raw, value in files:
            if path.read_bytes() != raw:
                raise ValueError(f"La salida cambió durante la importación: {path}")
            datos._put(db, datos.logical_name(path), value, raw, original=True)
            if datos._get(db, datos.logical_name(path)) != value:
                raise ValueError(f"Valores no equivalentes: {path}")
    for path, raw, _value in files:
        if path.read_bytes() != raw:
            raise ValueError(f"La salida cambió tras importarse; no se retira: {path}")
        path.unlink()
    return {"salidas_importadas": len(files)}


def main():
    """Despacha las operaciones de consulta, verificación y migración del almacén."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "accion",
        choices=(
            "estado",
            "verificar",
            "inventario",
            "retirar",
            "importar-exportacion",
        ),
    )
    args = parser.parse_args()
    if args.accion == "inventario":
        result = inventory()
    elif args.accion == "verificar":
        result = verify()
    elif args.accion == "retirar":
        result = retire()
    elif args.accion == "importar-exportacion":
        result = import_export()
    else:
        with datos.connection() as db:
            result = {
                "base": str(datos.database_path()),
                "copia_portable": str(datos.SNAPSHOT),
                "documentos": db.execute("SELECT count(*) FROM documents").fetchone()[
                    0
                ],
            }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
