"""Índice local reconstruible para descubrir registros del piloto de fabricación."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AREAS = ("data/fabricacion", "results/definicion-piezas")
VERSION = 1


def index_path(root):
    """Usa una caché local distinta por copia, fuera de la carpeta sincronizada."""
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".cache")
    identity = hashlib.sha256(str(root.resolve()).encode("utf-8")).hexdigest()[:16]
    return base / "alesca-tfg" / "contexto" / identity / "indice.sqlite"


def pointer_child(pointer, key):
    return pointer + "/" + str(key).replace("~", "~0").replace("/", "~1")


def fragments(value, pointer=""):
    """Indexa escalares hermanos juntos; las colecciones conservan su ubicación."""
    if isinstance(value, dict):
        scalars = {k: v for k, v in value.items() if not isinstance(v, (dict, list))}
        if scalars:
            yield (
                pointer,
                json.dumps(scalars, ensure_ascii=False, separators=(",", ":")),
            )
        for key, child in value.items():
            if isinstance(child, (dict, list)):
                yield from fragments(child, pointer_child(pointer, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            if isinstance(child, (dict, list)):
                yield from fragments(child, pointer_child(pointer, index))
            elif isinstance(child, str):
                yield pointer_child(pointer, index), child


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clave JSON duplicada: {key}")
        result[key] = value
    return result


def connect(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0, VERSION):
        db.close()
        raise ValueError("Versión de índice desconocida; elimine solo esta caché")
    db.execute("CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, hash TEXT)")
    db.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS fragments USING fts5("
        "path UNINDEXED, pointer UNINDEXED, terms, content, tokenize='unicode61')"
    )
    db.execute(f"PRAGMA user_version = {VERSION}")
    db.commit()
    return db


def refresh(db, root):
    """Actualiza por huella en una transacción; no escribe en los originales."""
    root = root.resolve()
    files = {}
    for area in AREAS:
        base = root / area
        if not base.is_dir():
            raise ValueError(f"Área no disponible: {area}")
        for path in sorted(base.rglob("*.json")):
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError(f"Ruta no admitida: {path}")
            files[path.relative_to(root).as_posix()] = path
    updated = removed = 0
    with db:
        # Serializa el cálculo de diferencias con cualquier otro actualizador.
        db.execute("BEGIN IMMEDIATE")
        old = dict(db.execute("SELECT path, hash FROM files"))
        for name in sorted(old.keys() - files.keys()):
            db.execute("DELETE FROM fragments WHERE path = ?", (name,))
            db.execute("DELETE FROM files WHERE path = ?", (name,))
            removed += 1
        for name, path in files.items():
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if old.get(name) == digest:
                continue
            try:
                value = json.loads(raw, object_pairs_hook=unique_object)
            except (ValueError, UnicodeError) as exc:
                raise ValueError(f"No se puede indexar {name}: {exc}") from exc
            db.execute("DELETE FROM fragments WHERE path = ?", (name,))
            db.execute("INSERT OR REPLACE INTO files VALUES (?, ?)", (name, digest))
            db.executemany(
                "INSERT INTO fragments VALUES (?, ?, ?, ?)",
                (
                    (name, ptr, name + " " + ptr, content)
                    for ptr, content in fragments(value)
                ),
            )
            updated += 1
    return {"archivos": len(files), "actualizados": updated, "retirados": removed}


def search(db, query, limit=10):
    words = re.findall(r"[^\s\"]+", query, re.UNICODE)
    if not words:
        raise ValueError("La consulta debe contener letras o números")
    if not 1 <= limit <= 30:
        raise ValueError("El límite debe estar entre 1 y 30")
    expression = " AND ".join('"' + word + '"' for word in words)
    rows = db.execute(
        "SELECT fragments.path, pointer, content, files.hash FROM fragments "
        "JOIN files ON files.path = fragments.path "
        "WHERE fragments MATCH ? ORDER BY rank LIMIT ?",
        (expression, limit),
    )
    return [
        {
            "archivo": path,
            "pointer": pointer,
            "sha256": digest,
            "extracto": content[:600],
            "extracto_recortado": len(content) > 600,
        }
        for path, pointer, content, digest in rows
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consulta", nargs="?", help="Palabras de búsqueda")
    parser.add_argument(
        "--actualizar", action="store_true", help="Solo actualizar índice"
    )
    parser.add_argument("--limite", type=int, default=10)
    args = parser.parse_args()
    if args.actualizar == bool(args.consulta):
        parser.error("Indique una consulta o --actualizar")
    try:
        with closing(connect(index_path(ROOT))) as db:
            status = refresh(db, ROOT)
            found = None if args.actualizar else search(db, args.consulta, args.limite)
        print(
            json.dumps(
                {
                    "indice": status,
                    **({} if args.actualizar else {"resultados": found}),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
