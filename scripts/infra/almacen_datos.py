"""Persistencia canónica tipada; las rutas .json son identificadores lógicos.

La base activa vive fuera del repositorio. Una copia SQLite cerrada y comprimida
permite restaurar otra copia sin depender de la caché de este equipo.
"""

import fnmatch
import gzip
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "data/almacen/datos.sqlite.gz"
VERSION = 1
_validated = {}
_HUELLAS_RESULTADO = ("huellas_sha256", "fuentes_sha256", "fuentes_internas_sha256")


def logical_identifier(name):
    """Mantiene las claves históricas sin alterar fuentes ni huellas."""
    if name.startswith(("data/", "Data/")):
        prefix = "data/" if name.startswith("data/") else "Data/"
        tail = name[len(prefix) :]
        if tail.startswith("resultados/"):
            return "results/" + tail[len("resultados/") :]
        parts = tail.split("/", 2)
        if len(parts) == 3 and parts[1] == "resultados":
            return "results/" + parts[0] + "/" + parts[2]
        return "data/" + tail
    if name.startswith("resultados/"):
        return "results/" + name[len("resultados/") :]
    return name


def physical_path(path):
    """Resuelve archivos físicos citados con su ruta histórica."""
    path = Path(path)
    absolute = path.resolve()
    try:
        name = absolute.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return path
    name = logical_identifier(name)
    if name.startswith("results/"):
        tail = name[len("results/") :]
        domain, separator, rest = tail.partition("/")
        if separator or domain in {
            "emplazamiento",
            "fabricacion",
            "definicion-piezas",
            "distribucion-planta",
            "consulta-json",
        }:
            return ROOT / "data" / domain / "resultados" / rest
        return ROOT / "data/resultados" / domain
    if name.startswith(("data/", "Data/")):
        prefix = "data/" if name.startswith("data/") else "Data/"
        return ROOT / ("data/" + name[len(prefix) :])
    if name.startswith("scripts/") and not (ROOT / name).exists():
        tail = name[len("scripts/") :]
        for sub in (
            "infra",
            "emplazamiento",
            "definicion_piezas",
            "definicion_piezas/fusion",
            "fabricacion",
            "fabricacion/amarres",
            "distribucion_planta",
            "plantilla",
            "simulacion",
        ):
            candidate = ROOT / "scripts" / sub / tail
            if candidate.exists():
                return candidate
    return path


def database_path():
    """Calcula la ruta de la base local a partir del usuario y la raíz del proyecto."""
    identity = hashlib.sha256(str(ROOT.resolve()).encode()).hexdigest()[:16]
    return Path.home() / "TFG" / "datos" / identity / "datos.sqlite"


def logical_name(path):
    """Resuelve el identificador SQLite de un JSON interno o devuelve None."""
    path = Path(path).resolve()
    try:
        name = path.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return None
    name = logical_identifier(name)
    return (
        name
        if name.startswith(("data/", "results/")) and name.endswith(".json")
        else None
    )


def _connect(path):
    """Abre SQLite con claves foráneas y exige la versión de esquema admitida."""
    db = sqlite3.connect(path, timeout=60)
    db.execute("PRAGMA foreign_keys = ON")
    if db.execute("PRAGMA user_version").fetchone()[0] != VERSION:
        db.close()
        raise ValueError("Versión de almacén desconocida")
    return db


def _schema(db):
    """Crea las tablas de documentos y nodos con su índice de hijos."""
    db.executescript("""
        CREATE TABLE documents (
          name TEXT PRIMARY KEY, sha256 TEXT NOT NULL,
          original BLOB, style TEXT NOT NULL, encoding TEXT NOT NULL,
          newline TEXT NOT NULL, suffix TEXT NOT NULL);
        CREATE TABLE nodes (
          document TEXT NOT NULL REFERENCES documents(name) ON DELETE CASCADE,
          pointer TEXT NOT NULL, parent TEXT, key TEXT, ordinal INTEGER NOT NULL,
          kind TEXT NOT NULL CHECK(kind IN ('dict','list','str','int','float','bool','null')),
          value TEXT, PRIMARY KEY(document, pointer));
        CREATE INDEX children ON nodes(document, parent, ordinal);
        PRAGMA user_version = 1;
    """)


@contextmanager
def _writer_lock():
    """Serializa el acceso local a la base y a su copia portable."""
    path = database_path().with_suffix(".lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        if path.stat().st_size == 0:
            stream.write(b"0")
            stream.flush()
        deadline = time.monotonic() + 120
        while True:
            try:
                stream.seek(0)
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("Almacén ocupado") from None
                time.sleep(0.05)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _snapshot_signature():
    """Obtiene el tamaño y la fecha de modificación de la copia portable."""
    stat = SNAPSHOT.stat()
    return stat.st_size, stat.st_mtime_ns


def _ensure_locked():
    """Restaura también tras cambiar de rama o recibir otra copia de Drive."""
    target = database_path()
    signature = _snapshot_signature()
    stamp = target.with_suffix(".sha256")
    cached = _validated.get(str(target))
    if (
        target.is_file()
        and stamp.is_file()
        and cached is not None
        and cached[0] == signature
        and stamp.read_text() == cached[1]
    ):
        return
    digest = hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest()
    if not target.is_file() or not stamp.is_file() or stamp.read_text() != digest:
        target.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=target.parent, suffix=".sqlite")
        try:
            with os.fdopen(handle, "wb") as out, gzip.open(SNAPSHOT, "rb") as source:
                while block := source.read(1024 * 1024):
                    out.write(block)
            restored = _connect(temporary)
            try:
                if restored.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Copia portable corrupta")
            finally:
                restored.close()
            for suffix in ("-journal", "-wal", "-shm"):
                Path(str(target) + suffix).unlink(missing_ok=True)
            os.replace(temporary, target)
            stamp.write_text(digest)
        finally:
            Path(temporary).unlink(missing_ok=True)
    _validated[str(target)] = (signature, digest)


@contextmanager
def connection():
    """Restaura la base si procede y abre una conexión bajo bloqueo."""
    # El bloqueo cubre también lectores: no se sustituye una base abierta.
    with _writer_lock():
        _ensure_locked()
        db = _connect(database_path())
        try:
            yield db
        finally:
            db.close()


@contextmanager
def _mutation(db):
    signature = _snapshot_signature()
    database_path().with_suffix(".sha256").unlink(missing_ok=True)
    _validated.pop(str(database_path()), None)
    try:
        with db:
            yield db
        if _snapshot_signature() != signature:
            raise RuntimeError("La copia portable cambió durante la escritura")
        _publish(db, expected_signature=signature)
    except BaseException:
        _validated.pop(str(database_path()), None)
        raise


@contextmanager
def mutation():
    """Un fallo o cierre antes de publicar obliga a restaurar la copia cerrada."""
    with connection() as db, _mutation(db):
        yield db


def _publish(db, expected_signature=None):
    """Publica solo una copia completa; nunca sincroniza una base abierta."""
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    backup_handle, backup_name = tempfile.mkstemp(
        dir=database_path().parent, suffix=".backup.sqlite"
    )
    os.close(backup_handle)
    backup_path = Path(backup_name)
    temporary = None
    try:
        backup = sqlite3.connect(backup_path)
        try:
            db.backup(backup)
        finally:
            backup.close()
        handle, temporary = tempfile.mkstemp(dir=SNAPSHOT.parent, suffix=".tmp")
        with os.fdopen(handle, "wb") as output:
            with (
                gzip.GzipFile(
                    fileobj=output, mode="wb", filename="", mtime=0
                ) as packed,
                backup_path.open("rb") as source,
            ):
                while block := source.read(1024 * 1024):
                    packed.write(block)
            output.flush()
            os.fsync(output.fileno())
        if (
            expected_signature is not None
            and _snapshot_signature() != expected_signature
        ):
            raise RuntimeError("La copia portable cambió durante la publicación")
        os.replace(temporary, SNAPSHOT)
        digest = hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest()
        database_path().with_suffix(".sha256").write_text(digest)
        _validated[str(database_path())] = (_snapshot_signature(), digest)
    finally:
        if temporary is not None:
            Path(temporary).unlink(missing_ok=True)
        backup_path.unlink(missing_ok=True)


def _unique(pairs):
    """Convierte los pares JSON en un diccionario y rechaza claves duplicadas."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clave duplicada: {key}")
        result[key] = value
    return result


def _rows(name, value, pointer="", parent=None, key=None, ordinal=0):
    """Descompone un valor en filas tipadas con punteros y orden de hijos."""
    kind = (
        "null"
        if value is None
        else "bool"
        if isinstance(value, bool)
        else type(value).__name__
    )
    if kind not in {"null", "bool", "dict", "list", "str", "int", "float"}:
        raise TypeError(f"Tipo no persistible: {kind}")
    scalar = (
        None
        if kind in {"null", "dict", "list"}
        else (value if kind == "str" else repr(value))
    )
    yield name, pointer, parent, key, ordinal, kind, scalar
    children = (
        value.items() if kind == "dict" else enumerate(value) if kind == "list" else ()
    )
    for position, (child_key, child) in enumerate(children):
        token = str(child_key).replace("~", "~0").replace("/", "~1")
        yield from _rows(
            name, child, pointer + "/" + token, pointer, str(child_key), position
        )


def _put(
    db,
    name,
    value,
    raw,
    style="{}",
    encoding="utf-8",
    newline="\n",
    suffix="\n",
    original=False,
):
    """Reemplaza un documento, su huella y sus nodos en la conexión dada."""
    db.execute("DELETE FROM documents WHERE name = ?", (name,))
    db.execute(
        "INSERT INTO documents VALUES (?,?,?,?,?,?,?)",
        (
            name,
            hashlib.sha256(raw).hexdigest(),
            raw if original else None,
            style,
            encoding,
            newline,
            suffix,
        ),
    )
    db.executemany("INSERT INTO nodes VALUES (?,?,?,?,?,?,?)", _rows(name, value))


def _get(db, name, pointer=""):
    """Reconstruye el subárbol de un documento a partir de sus filas ordenadas."""
    name = logical_identifier(name)
    rows = list(
        db.execute(
            "SELECT pointer,parent,key,kind,value FROM nodes WHERE document=? "
            "AND (pointer=? OR substr(pointer,1,?)=?) ORDER BY parent,ordinal",
            (name, pointer, len(pointer) + 1, pointer + "/"),
        )
    )
    values = {}
    for ptr, _parent, _key, kind, scalar in rows:
        value = (
            {}
            if kind == "dict"
            else []
            if kind == "list"
            else (
                scalar
                if kind == "str"
                else int(scalar)
                if kind == "int"
                else float(scalar)
                if kind == "float"
                else scalar == "True"
                if kind == "bool"
                else None
            )
        )
        values[ptr] = value
    for ptr, parent, key, _kind, _scalar in rows:
        if ptr != pointer:
            container = values[parent]
            if isinstance(container, list):
                container.append(values[ptr])
            else:
                container[key] = values[ptr]
    if pointer not in values:
        raise FileNotFoundError(f"Dato no disponible: {name}#{pointer}")
    return values[pointer]


def check_conflict(db, name):
    """No oculta una salida física nueva tras una fila antigua de SQLite."""
    source = physical_path(ROOT / name)
    if not source.is_file():
        return
    row = db.execute("SELECT sha256 FROM documents WHERE name=?", (name,)).fetchone()
    if row is None or hashlib.sha256(source.read_bytes()).hexdigest() != row[0]:
        raise ValueError(
            f"Existe un JSON físico distinto del almacén: {source}. "
            "Importe la salida del exportador antes de continuar."
        )


def load(path, *, pointer="", **options):
    """Lee valores tipados; solo los archivos externos usan el parser JSON."""
    name = logical_name(path)
    if name is None:
        return json.loads(
            physical_path(path).read_text(encoding="utf-8-sig"), **options
        )
    with connection() as db:
        check_conflict(db, name)
        return _get(db, name, pointer)


def _huella_comparable(ruta, huella):
    nombre = logical_identifier(ruta.replace("\\", "/")) if isinstance(ruta, str) else ""
    if (
        nombre.startswith(("data/", "results/"))
        and nombre.endswith(".json")
        and ".." not in nombre.split("/")
        and isinstance(huella, str)
        and len(huella) == 64
        and all(c in "0123456789abcdef" for c in huella)
    ):
        return (True,)
    return (False, huella)


def _procedencia_comparable(huellas):
    if isinstance(huellas, dict):
        return {ruta: _huella_comparable(ruta, h) for ruta, h in huellas.items()}
    if isinstance(huellas, list):
        return [
            {**item, "sha256": _huella_comparable(item.get("archivo"), item["sha256"])}
            if isinstance(item, dict) and "sha256" in item
            else item
            for item in huellas
        ]
    return huellas


def _contenido_resultado(documento, solo_huellas_internas):
    if not isinstance(documento, dict):
        return documento
    contenido = documento.copy()
    campos = [(contenido, campo) for campo in _HUELLAS_RESULTADO]
    entradas = contenido.get("entradas_repositorio")
    if isinstance(entradas, dict) and "sha256_fuentes" in entradas:
        contenido["entradas_repositorio"] = entradas.copy()
        campos.append((contenido["entradas_repositorio"], "sha256_fuentes"))
    for bloque, campo in campos:
        if campo in bloque:
            if solo_huellas_internas:
                bloque[campo] = _procedencia_comparable(bloque[campo])
            else:
                del bloque[campo]
    return contenido


def mismo_resultado(anterior, actual, *, solo_huellas_internas=False):
    """Compara resultados sin confundir valores, tipos y orden con sus huellas."""
    return json.dumps(_contenido_resultado(anterior, solo_huellas_internas)) == json.dumps(
        _contenido_resultado(actual, solo_huellas_internas)
    )


def clave_calculo(entradas, codigo, *, bibliotecas=None):
    """Identifica los argumentos preparados y el código que los procesa."""
    return json.dumps(
        {
            "entradas": entradas,
            "codigo": {
                path.resolve().relative_to(ROOT.resolve()).as_posix(): hashlib.sha256(
                    path.read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                for path in codigo
            },
            "python": sys.version,
            "plataforma": sys.platform,
            "bibliotecas": bibliotecas,
        },
        separators=(",", ":"),
    )


def _calculo_registrado(db, name):
    if db.execute(
        "SELECT 1 FROM sqlite_schema WHERE type='table' AND name='calculos'"
    ).fetchone() is None:
        return None
    return db.execute("SELECT clave FROM calculos WHERE documento=?", (name,)).fetchone()


def cargar_calculo(path, clave):
    """Devuelve la publicación de ese cálculo, si su clave sigue coincidiendo."""
    name = logical_name(path)
    if name is None or not name.startswith("results/"):
        raise ValueError(f"El cálculo debe publicar un resultado en SQLite: {path}")
    with connection() as db:
        check_conflict(db, name)
        if _calculo_registrado(db, name) == (clave,):
            return _get(db, name)
    return None


def revision_almacen():
    """Identifica la copia portable desde la que se prepararon las entradas."""
    return _snapshot_signature()


class _CambioDeRevision(RuntimeError):
    """La copia portable cambió antes de entrar en la transacción."""


def guardar_calculo(path, resultado, clave, *, revision, revisar):
    """Vuelve a cotejar las entradas si hubo escrituras durante un cálculo."""
    while True:
        actual = revision_almacen()
        if actual != revision:
            resultado = revisar()
            if revision_almacen() != actual:
                continue
            if resultado is None:
                raise RuntimeError("Las entradas cambiaron durante el cálculo")
        try:
            save(
                path, resultado, calculo=clave, revision=actual,
                ensure_ascii=False, indent=2,
            )
        except _CambioDeRevision:
            continue
        return resultado


def save(
    path,
    value,
    *,
    encoding="utf-8",
    newline=None,
    suffix="\n",
    actualizar_procedencia=False,
    calculo=None,
    revision=None,
    **options,
):
    """Publica valores en SQLite y conserva resultados que solo cambian de huella interna."""
    name = logical_name(path)
    text = json.dumps(value, **options) + suffix
    if calculo is not None and (name is None or not name.startswith("results/")):
        raise ValueError(f"El cálculo debe publicar un resultado en SQLite: {path}")
    if name is None:
        return physical_path(path).write_text(text, encoding=encoding, newline=newline)
    # Normaliza extensiones como fechas/default antes de validar los tipos.
    value = json.loads(text, object_pairs_hook=_unique)
    style = {key: val for key, val in options.items() if key != "default"}
    # Tras normalizar default ya no hace falta para reconstruir los bytes.
    line_ending = "\n" if newline in (None, "") else newline
    raw = text.replace("\n", line_ending).encode(encoding)
    serializacion = (json.dumps(style), encoding, line_ending, suffix)
    with connection() as db:
        if revision is not None and revision_almacen() != revision:
            raise _CambioDeRevision("La copia portable cambió antes de publicar")
        check_conflict(db, name)
        if physical_path(ROOT / name).is_file():
            raise ValueError("Retire el JSON físico verificado antes de escribir")
        conservar = False
        if name.startswith("results/") and not actualizar_procedencia:
            anterior = db.execute(
                "SELECT original IS NULL,style,encoding,newline,suffix "
                "FROM documents WHERE name=?",
                (name,),
            ).fetchone()
            conservar = (
                anterior is not None
                and (calculo is not None or anterior == (1, *serializacion))
                and mismo_resultado(
                    _get(db, name), value, solo_huellas_internas=calculo is None
                )
            )
            if conservar and (
                calculo is None or _calculo_registrado(db, name) == (calculo,)
            ):
                return len(text)
        with _mutation(db):
            if not conservar:
                _put(db, name, value, raw, *serializacion)
            if calculo is not None:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS calculos (
                        documento TEXT PRIMARY KEY REFERENCES documents(name) ON DELETE CASCADE,
                        clave TEXT NOT NULL
                    )
                """)
                db.execute(
                    "INSERT INTO calculos VALUES (?, ?) "
                    "ON CONFLICT(documento) DO UPDATE SET clave=excluded.clave",
                    (name, calculo),
                )
    return len(text)


def read_bytes(path):
    """Recupera los bytes originales o reconstruye la representación registrada."""
    name = logical_name(path)
    if name is None:
        return physical_path(path).read_bytes()
    with connection() as db:
        check_conflict(db, name)
        row = db.execute(
            "SELECT original,style,encoding,newline,suffix FROM documents WHERE name=?",
            (name,),
        ).fetchone()
        if row is None:
            raise FileNotFoundError(name)
        original, style, encoding, newline, suffix = row
        if original is not None:
            return original
        text = json.dumps(_get(db, name), **json.loads(style)) + suffix
        return text.replace("\n", newline).encode(encoding)


def read_text(path, encoding="utf-8", errors=None):
    """Lee la representación como texto y normaliza los saltos de línea."""
    if logical_name(path) is None:
        return physical_path(path).read_text(encoding=encoding, errors=errors)
    return (
        read_bytes(path)
        .decode(encoding, errors or "strict")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
    )


def write_text(path, text, encoding="utf-8", errors=None, newline=None):
    """Escribe texto físico o incorpora sus valores JSON al almacén."""
    if logical_name(path) is None:
        return physical_path(path).write_text(
            text, encoding=encoding, errors=errors, newline=newline
        )
    return save(
        path,
        json.loads(text, object_pairs_hook=_unique),
        actualizar_procedencia=True,
        encoding=encoding,
        newline=newline,
        ensure_ascii=False,
        indent=2,
    )


def is_file(path):
    """Comprueba si la ruta identifica un documento o un archivo regular."""
    return exists(path) if logical_name(path) else physical_path(path).is_file()


def exists(path):
    """Comprueba la presencia de la ruta en SQLite o en el sistema de archivos."""
    name = logical_name(path)
    if name is None:
        return physical_path(path).exists()
    with connection() as db:
        check_conflict(db, name)
        return (
            db.execute("SELECT 1 FROM documents WHERE name=?", (name,)).fetchone()
            is not None
        )


def size(path):
    """Devuelve el tamaño en bytes de la representación o del archivo físico."""
    return (
        len(read_bytes(path))
        if logical_name(path)
        else physical_path(path).stat().st_size
    )


def digest(path):
    """Devuelve el SHA-256 registrado en SQLite o calculado sobre el archivo."""
    if logical_name(path) is None:
        with physical_path(path).open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    with connection() as db:
        check_conflict(db, logical_name(path))
        row = db.execute(
            "SELECT sha256 FROM documents WHERE name=?", (logical_name(path),)
        ).fetchone()
        if row is None:
            raise FileNotFoundError(str(path))
        return row[0]


def glob_paths(folder, pattern):
    """Combina coincidencias físicas y registros del directorio lógico."""
    folder = physical_path(folder)
    paths = set(folder.glob(pattern))
    try:
        prefix = logical_identifier(
            folder.resolve().relative_to(ROOT.resolve()).as_posix() + "/"
        )
    except ValueError:
        return sorted(paths)
    with connection() as db:
        for (name,) in db.execute(
            "SELECT name FROM documents WHERE substr(name,1,?)=?", (len(prefix), prefix)
        ):
            tail = name[len(prefix) :]
            if "/" not in tail and fnmatch.fnmatchcase(tail, pattern):
                paths.add(physical_path(ROOT / name))
    return sorted(paths)


def unlink(path, missing_ok=False):
    """Retira un documento o archivo y aplica la política indicada si falta."""
    name = logical_name(path)
    if name is None:
        return physical_path(path).unlink(missing_ok=missing_ok)
    with mutation() as db:
        result = db.execute("DELETE FROM documents WHERE name=?", (name,))
        if result.rowcount == 0 and not missing_ok:
            raise FileNotFoundError(name)


def import_repository():
    """Importación única; comprueba cada documento antes de publicar."""
    with _writer_lock():
        if SNAPSHOT.exists():
            raise FileExistsError("El almacén ya está inicializado")
        target = database_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError(target)
        db = sqlite3.connect(target)
        try:
            db.execute("PRAGMA foreign_keys=ON")
            _schema(db)
            count = 0
            with db:
                for area in ("data",):
                    for path in sorted((ROOT / area).rglob("*.json")):
                        name = logical_name(path)
                        if name is None or path.is_symlink():
                            raise ValueError(f"Ruta no importable: {path}")
                        raw = path.read_bytes()
                        value = json.loads(raw, object_pairs_hook=_unique)
                        _put(db, name, value, raw, original=True)
                        if _get(db, name) != value:
                            raise ValueError(f"Importación no equivalente: {name}")
                        count += 1
            _publish(db)
            return count
        finally:
            db.close()
