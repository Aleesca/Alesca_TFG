"""Consultas acotadas sobre el almacén SQLite canónico de data/results."""

import argparse
import json
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import almacen_datos as datos

ROOT = datos.ROOT
BRIEF_LIMIT = 24_576


def search(db, query, limit=10):
    """Busca las palabras en cada escalar y sus metadatos y devuelve extractos."""
    words = re.findall(r"[^\s\"]+", query)
    if not words or not 1 <= limit <= 30:
        raise ValueError("Indique palabras y un límite entre 1 y 30")
    # LIKE parametrizado y escapado: %, _ y \ son texto literal de la consulta.
    clauses, parameters = [], []
    for word in words:
        escaped = word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        clauses.append(
            "(n.document || ' ' || n.pointer || ' ' || COALESCE(n.value,'')) LIKE ? ESCAPE '\\'"
        )
        parameters.append("%" + escaped + "%")
    parameters.append(limit)
    rows = db.execute(
        "SELECT n.document,n.pointer,n.value,d.sha256 FROM nodes n "
        "JOIN documents d ON d.name=n.document WHERE n.kind NOT IN ('dict','list') AND "
        + " AND ".join(clauses)
        + " ORDER BY n.document,n.pointer LIMIT ?",
        parameters,
    )
    rows = list(rows)
    for name, _pointer, _content, _digest in rows:
        datos.check_conflict(db, name)
    return [
        {
            "archivo": datos.physical_path(datos.ROOT / name)
            .relative_to(datos.ROOT)
            .as_posix(),
            "pointer": pointer,
            "sha256": digest,
            "extracto": (content or "")[:600],
            "extracto_recortado": len(content or "") > 600,
        }
        for name, pointer, content, digest in rows
    ]


def read_fragment(db, name, pointer):
    """Recupera un subárbol por su puntero junto con su identificador y huella."""
    name = datos.logical_identifier(name)
    datos.check_conflict(db, name)
    if pointer and (not pointer.startswith("/") or re.search(r"~(?![01])", pointer)):
        raise ValueError("JSON Pointer inválido")
    row = db.execute("SELECT sha256 FROM documents WHERE name=?", (name,)).fetchone()
    if row is None:
        raise ValueError("Documento no disponible")
    return {
        "archivo": datos.physical_path(datos.ROOT / name)
        .relative_to(datos.ROOT)
        .as_posix(),
        "pointer": pointer,
        "sha256": row[0],
        "dato": datos._get(db, name, pointer),
    }


def render_response(response):
    """Serializa la respuesta y rechaza las que exceden el límite UTF-8."""
    output = json.dumps(response, ensure_ascii=False, indent=2) + "\n"
    if len(output.encode("utf-8")) > BRIEF_LIMIT:
        raise ValueError(
            "Salida superior a 24576 bytes; concrete el puntero o reduzca --limite"
        )
    return output


def main():
    """Ejecuta una consulta acotada o una comprobación de integridad SQLite."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consulta", nargs="?")
    parser.add_argument("--leer", metavar="IDENTIFICADOR")
    parser.add_argument("--pointer", default="")
    parser.add_argument("--limite", type=int, default=10)
    parser.add_argument("--base", type=Path, help="Base independiente de solo lectura")
    parser.add_argument(
        "--solo-base", action="store_true", help="Compatibilidad: ya no se leen JSON"
    )
    parser.add_argument(
        "--actualizar", action="store_true", help="Comprobar el almacén canónico"
    )
    parser.add_argument(
        "--verificar", action="store_true", help="Comprobar integridad SQLite"
    )
    args = parser.parse_args()
    if sum((bool(args.consulta), bool(args.leer), args.actualizar)) != 1:
        parser.error("Indique consulta, --leer o --actualizar")
    try:
        context = (
            closing(
                sqlite3.connect(args.base.resolve().as_uri() + "?mode=ro", uri=True)
            )
            if args.base
            else datos.connection()
        )
        with context as db:
            if db.execute("PRAGMA user_version").fetchone()[0] != datos.VERSION:
                raise ValueError("Versión de almacén desconocida")
            if (args.verificar or args.actualizar) and db.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0] != "ok":
                raise ValueError("Integridad SQLite no válida")
            status = {
                "comprobacion": "almacen_canonico",
                "archivos_json_leidos": 0,
                "documentos": db.execute("SELECT count(*) FROM documents").fetchone()[
                    0
                ],
            }
            found = (
                read_fragment(db, args.leer, args.pointer)
                if args.leer
                else None
                if args.actualizar
                else search(db, args.consulta, args.limite)
            )
        response = {"almacen": status}
        if not args.actualizar:
            response["resultados"] = found
        print(render_response(response), end="")
    except (OSError, ValueError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
