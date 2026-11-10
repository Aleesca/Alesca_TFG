"""Consulta acotada de documentos de data/results mediante SQLite local."""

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
AREAS = ("data", "results")
VERSION = 3
BRIEF_LIMIT = 24_576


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
    if version not in (0, 1, 2, VERSION):
        db.close()
        raise ValueError("Versión de índice desconocida; elimine solo esta caché")
    db.execute("CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, hash TEXT)")
    if "signature" not in {row[1] for row in db.execute("PRAGMA table_info(files)")}:
        db.execute("ALTER TABLE files ADD COLUMN signature TEXT")
    if "raw" not in {row[1] for row in db.execute("PRAGMA table_info(files)")}:
        db.execute("ALTER TABLE files ADD COLUMN raw BLOB")
        db.execute("UPDATE files SET signature = NULL")
    db.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS fragments USING fts5("
        "path UNINDEXED, pointer UNINDEXED, terms, content, tokenize='unicode61')"
    )
    db.execute(f"PRAGMA user_version = {VERSION}")
    db.commit()
    return db


def signature(path):
    """Detecta cambios ordinarios; no sustituye una comprobación de contenido."""
    stat = path.stat()
    return f"{stat.st_dev}:{stat.st_ino}:{stat.st_size}:{stat.st_mtime_ns}:{stat.st_ctime_ns}"


def refresh(db, root, verify=False):
    """Relee cambios de metadatos; verify comprueba todas las huellas."""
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
    updated = removed = bytes_read = checked = 0
    with db:
        # Serializa el cálculo de diferencias con cualquier otro actualizador.
        db.execute("BEGIN IMMEDIATE")
        old = {
            name: (digest, sig)
            for name, digest, sig in db.execute(
                "SELECT path, hash, signature FROM files"
            )
        }
        for name in sorted(old.keys() - files.keys()):
            db.execute("DELETE FROM fragments WHERE path = ?", (name,))
            db.execute("DELETE FROM files WHERE path = ?", (name,))
            removed += 1
        for name, path in files.items():
            current = signature(path)
            previous_hash, previous_signature = old.get(name, (None, None))
            if not verify and current == previous_signature:
                continue
            raw = path.read_bytes()
            bytes_read += len(raw)
            checked += 1
            if signature(path) != current:
                raise ValueError(f"La fuente cambió durante la lectura: {name}")
            digest = hashlib.sha256(raw).hexdigest()
            if previous_hash == digest:
                db.execute(
                    "UPDATE files SET signature = ?, raw = ? WHERE path = ?",
                    (current, raw, name),
                )
                continue
            try:
                value = json.loads(raw, object_pairs_hook=unique_object)
            except (ValueError, UnicodeError) as exc:
                raise ValueError(f"No se puede indexar {name}: {exc}") from exc
            db.execute("DELETE FROM fragments WHERE path = ?", (name,))
            db.execute(
                "INSERT OR REPLACE INTO files (path, hash, signature, raw) "
                "VALUES (?, ?, ?, ?)",
                (name, digest, current, raw),
            )
            db.executemany(
                "INSERT INTO fragments VALUES (?, ?, ?, ?)",
                (
                    (name, ptr, name + " " + ptr, content)
                    for ptr, content in fragments(value)
                ),
            )
            updated += 1
    return {
        "archivos": len(files),
        "actualizados": updated,
        "retirados": removed,
        "archivos_leidos": checked,
        "bytes_leidos": bytes_read,
        "comprobacion": "huellas_completas" if verify else "metadatos",
    }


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


def read_fragment(db, name, pointer):
    """Resuelve RFC 6901 desde SQLite, sin abrir el archivo fuente."""
    row = db.execute("SELECT hash, raw FROM files WHERE path = ?", (name,)).fetchone()
    if row is None or row[1] is None:
        raise ValueError("Documento no disponible; ejecute --actualizar")
    digest, raw = row
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("La huella del documento almacenado no coincide")
    value = json.loads(raw, object_pairs_hook=unique_object)
    if pointer:
        if not pointer.startswith("/"):
            raise ValueError("El puntero debe comenzar por /")
        for token in pointer[1:].split("/"):
            if re.search(r"~(?![01])", token):
                raise ValueError("Escape de puntero inválido")
            key = token.replace("~1", "/").replace("~0", "~")
            try:
                if isinstance(value, list):
                    if not re.fullmatch(r"0|[1-9][0-9]*", key):
                        raise ValueError("Índice inválido")
                    value = value[int(key)]
                else:
                    value = value[key]
            except (KeyError, IndexError, TypeError) as exc:
                raise ValueError("Puntero no disponible") from exc
    result = {"archivo": name, "pointer": pointer, "sha256": digest, "dato": value}
    if len(json.dumps(result, ensure_ascii=False).encode("utf-8")) > BRIEF_LIMIT:
        raise ValueError("Respuesta superior a 24576 bytes; concrete el puntero")
    return result


def render_response(response):
    """Acota los bytes UTF-8 realmente impresos, incluido el salto final."""
    output = json.dumps(response, ensure_ascii=False, indent=2) + "\n"
    if len(output.encode("utf-8")) > BRIEF_LIMIT:
        raise ValueError(
            "Salida superior a 24576 bytes; concrete el puntero o reduzca --limite"
        )
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consulta", nargs="?", help="Palabras de búsqueda")
    parser.add_argument(
        "--actualizar", action="store_true", help="Solo actualizar índice"
    )
    parser.add_argument("--limite", type=int, default=10)
    parser.add_argument("--leer", metavar="RUTA", help="Leer documento desde SQLite")
    parser.add_argument("--pointer", default="", help="JSON Pointer del fragmento")
    parser.add_argument("--base", type=Path, help="Ruta alternativa de SQLite")
    parser.add_argument(
        "--solo-base",
        action="store_true",
        help="Consultar instantánea sin recorrer ni abrir fuentes",
    )
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="Relee todas las fuentes y verifica sus huellas",
    )
    args = parser.parse_args()
    if sum((args.actualizar, bool(args.consulta), bool(args.leer))) != 1:
        parser.error("Indique una consulta, --leer o --actualizar")
    if args.solo_base and (args.actualizar or args.verificar):
        parser.error("--solo-base no permite actualizar ni verificar fuentes")
    try:
        base = args.base or index_path(ROOT)
        if args.solo_base:
            db = sqlite3.connect(base.resolve().as_uri() + "?mode=ro", uri=True)
        else:
            db = connect(base)
        with closing(db):
            status = (
                {
                    "comprobacion": "instantanea_sin_verificar",
                    "bytes_leidos": 0,
                    "archivos_leidos": 0,
                }
                if args.solo_base
                else refresh(db, ROOT, verify=args.verificar)
            )
            found = (
                read_fragment(db, args.leer, args.pointer)
                if args.leer
                else None
                if args.actualizar
                else search(db, args.consulta, args.limite)
            )
        print(
            render_response(
                {
                    "indice": status,
                    **({} if args.actualizar else {"resultados": found}),
                },
            ),
            end="",
        )
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
