"""Recepción de PDF externos y sincronización explícita con NotebookLM."""

import argparse
import gzip
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
_scripts = Path(__file__).resolve().parent
if str(_scripts) not in sys.path:
    sys.path.insert(0, str(_scripts))
CATALOG = Path("data/fuentes/catalogo.json")
CONFIG = Path(".local/fuentes.json")
STATES = {"pendiente", "enviando", "ambiguo", "procesando", "sincronizada"}


def read_json(path):
    """Lee metadatos sin aceptar claves duplicadas."""
    return _datos_sqlite.load(path, object_pairs_hook=unique_keys)


def unique_keys(pairs):
    """Rechaza campos repetidos en el catálogo o en un archivo de entrada."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clave JSON duplicada: {key}")
        result[key] = value
    return result


def write_json(path, value):
    """Reemplaza el archivo completo, sin dejar un JSON parcial al interrumpir."""
    if _datos_sqlite.logical_name(path):
        return _datos_sqlite.save(
            path, value, ensure_ascii=False, indent=2, newline="\n"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        _datos_sqlite.unlink(Path(name), missing_ok=True)


def digest(path):
    """Calcula la identidad por contenido sin cargar el PDF completo en memoria."""
    return _datos_sqlite.digest(path)


def slug(text):
    """Forma un nombre de archivo portable a partir del título declarado."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:70] or "fuente"


def valid_uuid(value):
    """Comprueba el formato canónico de un identificador remoto."""
    try:
        return str(uuid.UUID(value)) == value
    except ValueError, TypeError, AttributeError:
        return False


def validate(catalog):
    """Valida el catálogo portable sin necesitar el almacén ni la red."""
    if not isinstance(catalog, dict):
        raise TypeError("El catálogo debe ser un objeto JSON.")
    if catalog.get("version") != 1:
        raise ValueError("Versión de catálogo no admitida.")
    notebooks = catalog["cuadernos"]
    if not isinstance(notebooks, dict) or any(
        not isinstance(value, dict) or not isinstance(value.get("titulo"), str)
        for value in notebooks.values()
    ):
        raise TypeError("Los cuadernos deben ser objetos con título.")
    if not notebooks or any(
        not re.fullmatch(r"C[1-9][0-9]*", key)
        or not valid_uuid(value["id"])
        or not value["titulo"].strip()
        for key, value in notebooks.items()
    ):
        raise ValueError("Cuaderno inválido.")
    if len({n["id"] for n in notebooks.values()}) != len(notebooks):
        raise ValueError("ID de cuaderno duplicado.")
    sources = catalog["fuentes"]
    if not isinstance(sources, list):
        raise TypeError("Las fuentes deben ser una lista.")
    indexed = {}
    remote_ids = set()
    for source in sources:
        fields = (
            "id",
            "titulo",
            "origen",
            "cuaderno",
            "revision",
            "incorporada",
            "nombre_original",
            "archivo",
        )
        if not isinstance(source, dict) or any(
            not isinstance(source.get(field), str) for field in fields
        ):
            raise TypeError("Los metadatos de una fuente deben ser texto.")
        identity = source["id"]
        if not re.fullmatch(r"[a-f0-9]{64}", identity) or identity in indexed:
            raise ValueError("Huella inválida o duplicada.")
        indexed[identity] = source
        if source["cuaderno"] not in notebooks:
            raise ValueError("Cuaderno desconocido.")
        if not source["titulo"].strip() or not source["origen"].strip():
            raise ValueError("Cada fuente necesita título y origen.")
        datetime.fromisoformat(source["incorporada"])
        filename = source["nombre_original"]
        if not filename or "/" in filename or "\\" in filename:
            raise ValueError("Nombre original inválido.")
        path = PurePosixPath(source["archivo"])
        expected = f"{identity}--{slug(source['titulo'])}.pdf"
        if path.as_posix() != f"pdfs/{expected}":
            raise ValueError("Ruta de archivo inválida.")
        remote = source["notebooklm"]
        if remote["estado"] not in STATES:
            raise ValueError("Estado de sincronización inválido.")
        remote_id = remote["id"]
        if remote_id is not None:
            if not valid_uuid(remote_id) or remote_id in remote_ids:
                raise ValueError("ID remoto inválido o duplicado.")
            remote_ids.add(remote_id)
        if remote["estado"] in {"sincronizada", "procesando"} and not remote_id:
            raise ValueError("Falta el ID de la fuente remota.")
        if remote["estado"] == "pendiente" and remote_id is not None:
            raise ValueError("Una fuente pendiente no puede tener ID remoto.")
    replacements = set()
    for source in sources:
        parent = source["sustituye"]
        if parent is None:
            continue
        if parent not in indexed or parent == source["id"] or parent in replacements:
            raise ValueError("Sustitución inválida o con varias sucesoras.")
        if indexed[parent]["cuaderno"] != source["cuaderno"]:
            raise ValueError("Una revisión debe permanecer en el mismo cuaderno.")
        replacements.add(parent)
        seen = {source["id"]}
        while parent is not None:
            if parent in seen:
                raise ValueError("Ciclo de revisiones.")
            seen.add(parent)
            parent = indexed[parent]["sustituye"]
    return catalog


def retired_ids(catalog):
    """Obtiene las revisiones sustituidas conservando su registro y original."""
    return {s["sustituye"] for s in catalog["fuentes"] if s["sustituye"]}


@contextmanager
def catalog_lock(root):
    """Exclusión entre procesos; el sistema libera el bloqueo tras un cierre."""
    path = root / ".local/fuentes.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        if path.stat().st_size == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt

            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise ValueError(
                    "Ya hay otro proceso gestionando las fuentes."
                ) from exc
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise ValueError(
                    "Ya hay otro proceso gestionando las fuentes."
                ) from exc
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def git(root, *args):
    """Ejecuta Git con argumentos literales y devuelve su salida binaria."""
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=True
    ).stdout


class Nlm:
    """Adaptador del CLI instalado; no ejecuta comandos a través de un shell."""

    def __init__(self, profile=None):
        """Selecciona el ejecutable y, opcionalmente, un perfil autenticado."""
        self.executable = shutil.which("nlm")
        if not self.executable:
            raise ValueError("No se encuentra nlm. Instale notebooklm-mcp-cli.")
        self.profile = ["--profile", profile] if profile else []
        self.checked = False

    def run(self, *args, json_output=True):
        """Ejecuta una llamada acotada, sin reintentos automáticos de escritura."""
        result = subprocess.run(
            [self.executable, *args, *self.profile],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=150,
            check=False,
        )
        if result.returncode:
            raise ValueError("nlm falló; compruebe la sesión con nlm login --check.")
        return json.loads(result.stdout) if json_output else result.stdout

    def check(self):
        """Comprueba las credenciales sin abrir un inicio de sesión interactivo."""
        if not self.checked:
            self.run("login", "--check", json_output=False)
            self.checked = True

    def sources(self, notebook):
        """Lista fuentes y rechaza cambios no reconocidos del contrato del CLI."""
        result = self.run("source", "list", notebook, "--json")
        if not isinstance(result, list) or any(
            not isinstance(s, dict)
            or not valid_uuid(s.get("id"))
            or not isinstance(s.get("title"), str)
            or not isinstance(s.get("status"), int)
            for s in result
        ):
            raise ValueError("Respuesta de nlm source list no reconocida.")
        return result

    def upload(self, notebook, path):
        """Sube el archivo con su nombre estable para reconciliar un corte."""
        return self.run(
            "source",
            "add",
            notebook,
            "--file",
            str(path),
            "--wait",
            "--wait-timeout",
            "90",
            "--json",
        )

    def query(self, notebook, question, ids):
        """Pregunta usando solo la selección explícita de fuentes listas."""
        return self.run(
            "notebook",
            "query",
            notebook,
            question,
            "--source-ids",
            ",".join(ids),
            "--new-conversation",
            "--json",
        )


class Library:
    """Mantiene metadatos portables en Git y originales en un almacén externo."""

    def __init__(self, root=ROOT):
        """Abre el catálogo existente y verifica sus relaciones."""
        self.root = root.resolve()
        self.catalog_path = self.root / CATALOG
        self.catalog = validate(read_json(self.catalog_path))

    def save(self):
        """Valida y persiste el estado actual de forma atómica."""
        validate(self.catalog)
        write_json(self.catalog_path, self.catalog)

    def storage(self):
        """Resuelve la configuración local o la carpeta conocida del sistema."""
        from fuentes_externas import ruta_almacen

        path = ruta_almacen(self.root)
        if path.is_relative_to(self.root) or self.root.is_relative_to(path):
            raise ValueError("El almacén debe estar fuera del repositorio.")
        return path

    def entry_folder(self, notebook):
        """Nombra la carpeta de entrada con el código y la temática del cuaderno."""
        return f"{notebook} - {self.catalog['cuadernos'][notebook]['titulo']}"

    def initialize(self, storage):
        """Crea carpetas externas sin trasladar fuentes existentes."""
        storage = storage.expanduser().resolve()
        if storage.is_relative_to(self.root) or self.root.is_relative_to(storage):
            raise ValueError("El almacén debe estar fuera del repositorio.")
        config = self.root / CONFIG
        if _datos_sqlite.exists(config) and self.storage() != storage:
            raise ValueError(
                "Ya hay otro almacén configurado; no se migra automáticamente."
            )
        folders = [f"entrada/{self.entry_folder(c)}" for c in self.catalog["cuadernos"]]
        for folder in ["pdfs", *folders]:
            if not (storage / folder).resolve().is_relative_to(storage):
                raise ValueError("Una carpeta del almacén apunta fuera de él.")
            (storage / folder).mkdir(parents=True, exist_ok=True)
        write_json(config, {"almacen": str(storage)})
        return {"almacen": str(storage), "entrada": str(storage / "entrada")}

    def archived(self, source):
        """Localiza el original y comprueba que conserva su contenido."""
        storage = self.storage()
        path = (storage / source["archivo"]).resolve()
        if not path.is_relative_to(storage) or not _datos_sqlite.is_file(path):
            raise ValueError(f"Original externo no disponible: {source['id']}")
        if digest(path) != source["id"]:
            raise ValueError(f"Original externo modificado: {source['id']}")
        return path

    def find(self, identity):
        """Busca una fuente por su huella completa, sin coincidencias parciales."""
        matches = [s for s in self.catalog["fuentes"] if s["id"] == identity]
        if len(matches) != 1:
            raise ValueError("Fuente desconocida; use su ID completo del catálogo.")
        return matches[0]

    def add(self, path, notebook, title, origin, revision="", replaces=None):
        """Archiva un PDF y exige declarar expresamente sus sustituciones."""
        path = path.expanduser().resolve()
        if any(not isinstance(v, str) for v in (notebook, title, origin, revision)):
            raise TypeError("Cuaderno, título, origen y revisión deben ser texto.")
        if notebook not in self.catalog["cuadernos"]:
            raise ValueError("Cuaderno desconocido.")
        if not title.strip() or not origin.strip():
            raise ValueError("Indique título y origen.")
        if path.suffix.lower() != ".pdf":
            raise ValueError("Solo se admiten archivos PDF.")
        with path.open("rb") as stream:
            if b"%PDF-" not in stream.read(1024):
                raise ValueError("No se encuentra la cabecera PDF.")
        identity = digest(path)
        for source in self.catalog["fuentes"]:
            if source["id"] == identity:
                if source["cuaderno"] != notebook or replaces != source["sustituye"]:
                    raise ValueError("Contenido ya registrado con otra asignación.")
                self.archived(source)
                return {"resultado": "duplicada", "id": identity}
        if replaces:
            previous = self.find(replaces)
            if replaces in retired_ids(self.catalog):
                raise ValueError("La fuente ya tiene una revisión sucesora.")
            if previous["cuaderno"] != notebook:
                raise ValueError("La revisión pertenece a otro cuaderno.")
        elif any(
            s["cuaderno"] == notebook
            and s["id"] not in retired_ids(self.catalog)
            and (
                s["nombre_original"].casefold() == path.name.casefold()
                or s["titulo"].casefold() == title.strip().casefold()
            )
            for s in self.catalog["fuentes"]
        ):
            raise ValueError(
                "Posible revisión: indique --sustituye ID o cambie el título."
            )
        relative = f"pdfs/{identity}--{slug(title)}.pdf"
        target = self.storage() / relative
        if not target.resolve().is_relative_to(self.storage()):
            raise ValueError("Ruta del archivo externo inválida.")
        target.parent.mkdir(parents=True, exist_ok=True)
        if _datos_sqlite.exists(target):
            if digest(target) != identity:
                raise ValueError("El archivo de destino está alterado.")
        else:
            handle, temporary = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
            try:
                with os.fdopen(handle, "wb") as output, path.open("rb") as original:
                    shutil.copyfileobj(original, output)
                if digest(Path(temporary)) != identity:
                    raise ValueError(
                        "El PDF cambió mientras se copiaba; vuelva a intentarlo."
                    )
                os.replace(temporary, target)
            finally:
                _datos_sqlite.unlink(Path(temporary), missing_ok=True)
        self.catalog["fuentes"].append(
            {
                "id": identity,
                "titulo": title.strip(),
                "origen": origin.strip(),
                "cuaderno": notebook,
                "revision": revision,
                "nombre_original": path.name,
                "archivo": relative,
                "incorporada": datetime.now(UTC).isoformat(timespec="seconds"),
                "sustituye": replaces,
                "notebooklm": {"estado": "pendiente", "id": None},
            }
        )
        self.save()
        return {"resultado": "incorporada", "id": identity}

    def inbox(self):
        """Importa una tanda explícita; cada PDF nuevo necesita metadatos."""
        results = []
        archived = {}
        incoming = self.storage() / "entrada"
        for path in sorted(incoming.rglob("*")):
            if path.suffix.lower() != ".pdf" or not _datos_sqlite.is_file(path):
                continue
            try:
                if not path.resolve().is_relative_to(incoming.resolve()):
                    raise ValueError(
                        "La entrada apunta fuera de la carpeta de recepción."
                    )
                relative = path.relative_to(incoming)
                if len(relative.parts) < 2:
                    raise ValueError(
                        "Coloque el PDF en una carpeta temática de entrada/."
                    )
                folder = relative.parts[0]
                notebook = folder.split(" - ", 1)[0]
                if notebook not in self.catalog["cuadernos"] or folder not in {
                    notebook,
                    self.entry_folder(notebook),
                }:
                    raise ValueError("Carpeta de cuaderno desconocida.")
                sidecar = path.with_suffix(".json")
                if not _datos_sqlite.exists(sidecar):
                    archived[folder] = archived.get(folder, 0) + 1
                    continue
                metadata = read_json(sidecar)
                result = self.add(
                    path,
                    notebook,
                    metadata["titulo"],
                    metadata["origen"],
                    metadata.get("revision", ""),
                    metadata.get("sustituye"),
                )
                results.append({"archivo": str(relative), **result})
            except (OSError, ValueError, KeyError, TypeError) as exc:
                results.append(
                    {
                        "archivo": str(path.relative_to(incoming)),
                        "resultado": "error",
                        "detalle": str(exc),
                    }
                )
        for folder, count in sorted(archived.items()):
            results.append(
                {
                    "carpeta": folder,
                    "resultado": "archivados",
                    "cantidad": count,
                }
            )
        return results

    def sync(self, client, identity=None, simulate=False):
        """Envía pendientes y reconcilia intentos previos sin repetirlos a ciegas."""
        retired = retired_ids(self.catalog)
        candidates = [self.find(identity)] if identity else self.catalog["fuentes"]
        candidates = [
            s
            for s in candidates
            if s["id"] not in retired
            and (identity or s["notebooklm"]["estado"] != "sincronizada")
        ]
        if simulate:
            return [
                {
                    "id": s["id"],
                    "estado": s["notebooklm"]["estado"],
                    "cuaderno": s["cuaderno"],
                }
                for s in candidates
            ]
        if not candidates:
            return []
        client.check()
        results = []
        for source in candidates:
            remote = source["notebooklm"]
            notebook = self.catalog["cuadernos"][source["cuaderno"]]["id"]
            path = self.archived(source)
            # Una caída antes de recibir el ID no autoriza repetir el envío.
            existing = client.sources(notebook)
            matches = [
                s
                for s in existing
                if (
                    s["id"] == remote["id"] if remote["id"] else s["title"] == path.name
                )
            ]
            if len(matches) > 1:
                raise ValueError(
                    "Varias fuentes remotas coinciden; revisión manual necesaria."
                )
            if matches:
                remote.update(
                    id=matches[0]["id"],
                    estado=(
                        "sincronizada" if matches[0]["status"] == 2 else "procesando"
                    ),
                )
                self.save()
            elif remote["estado"] != "pendiente":
                raise ValueError(
                    f"Envío sin resolver: {source['id']}. No se vuelve a subir. "
                    "Revise NotebookLM; después use reintentar --confirmar-ausencia."
                )
            else:
                remote["estado"] = "enviando"
                self.save()
                try:
                    result = client.upload(notebook, path)
                    remote_id = result.get("source_id")
                    if not valid_uuid(remote_id):
                        raise ValueError("La subida no devolvió un ID reconocible.")
                    remote.update(id=remote_id, estado="procesando")
                    self.save()
                    listed = client.sources(notebook)
                    if any(s["id"] == remote_id and s["status"] == 2 for s in listed):
                        remote["estado"] = "sincronizada"
                        self.save()
                except Exception:
                    remote["estado"] = "ambiguo"
                    self.save()
                    raise
            results.append({"id": source["id"], **remote})
        return results

    def retry(self, identity, client):
        """Restablece una fuente tras confirmar su ausencia también en el servicio."""
        source = self.find(identity)
        remote = source["notebooklm"]
        if remote["estado"] not in {
            "enviando",
            "ambiguo",
            "procesando",
            "sincronizada",
        }:
            raise ValueError("La fuente ya está pendiente.")
        client.check()
        notebook = self.catalog["cuadernos"][source["cuaderno"]]["id"]
        name = PurePosixPath(source["archivo"]).name
        if any(
            s["id"] == remote["id"] or s["title"] == name
            for s in client.sources(notebook)
        ):
            raise ValueError("La fuente ya existe: use sincronizar para reconciliarla.")
        remote.update(id=None, estado="pendiente")
        self.save()
        return {"id": identity, **remote}

    def query(self, notebook, question, client):
        """Excluye revisiones sustituidas y comprueba las fuentes vigentes."""
        if notebook not in self.catalog["cuadernos"]:
            raise ValueError("Cuaderno desconocido.")
        relevant = [s for s in self.catalog["fuentes"] if s["cuaderno"] == notebook]
        retired = retired_ids(self.catalog)
        if any(
            s["notebooklm"]["estado"] != "sincronizada"
            for s in relevant
            if s["id"] not in retired
        ):
            raise ValueError(
                "Resuelva las fuentes pendientes antes de consultar este cuaderno."
            )
        excluded = {s["notebooklm"]["id"] for s in relevant if s["id"] in retired}
        old_names = {
            PurePosixPath(s["archivo"]).name for s in relevant if s["id"] in retired
        }
        client.check()
        nb_id = self.catalog["cuadernos"][notebook]["id"]
        sources = client.sources(nb_id)
        excluded.update(s["id"] for s in sources if s["title"] in old_names)
        available = {s["id"] for s in sources if s["status"] == 2}
        if any(
            s["notebooklm"]["id"] not in available
            for s in relevant
            if s["id"] not in retired
        ):
            raise ValueError(
                "Falta una fuente vigente en NotebookLM; revise la sincronización."
            )
        ids = sorted(available - excluded)
        if not ids:
            raise ValueError("No hay fuentes listas para consultar.")
        return client.query(nb_id, question, ids)


def validate_staged(root):
    """Comprueba el índice que se va a confirmar, sin usar el catálogo de trabajo."""
    paths = git(root, "diff", "--cached", "--name-only", "--diff-filter=A", "-z")
    added = [p.decode("utf-8") for p in paths.split(b"\0") if p]
    changed_paths = git(
        root, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"
    )
    changed = [p.decode("utf-8") for p in changed_paths.split(b"\0") if p]
    snapshot = "data/almacen/datos.sqlite.gz"
    has_snapshot = bool(git(root, "ls-files", "--", snapshot).strip())
    recreated = [
        p
        for p in changed
        if p.lower().startswith(("data/", "results/", "resultados/"))
        and p.lower().endswith(".json")
    ]
    if has_snapshot and recreated:
        raise ValueError(
            "JSON recreados; use el almacén SQLite: " + ", ".join(recreated)
        )
    blocked = [
        p
        for p in added
        if p.lower().startswith("data/")
        and "/resultados/" not in p.lower()
        and p.lower().endswith(".pdf")
    ]
    if blocked:
        raise ValueError(
            "PDF nuevos en Git; use gestionar_fuentes.py anadir: " + ", ".join(blocked)
        )
    tracked = git(root, "ls-files", "--", CATALOG.as_posix()).strip()
    if not tracked and not has_snapshot:
        raise ValueError("Falta el catálogo y la copia portable en el índice de Git")
    if tracked:
        validate(
            json.loads(
                git(root, "show", f":{CATALOG.as_posix()}"),
                object_pairs_hook=unique_keys,
            )
        )
    else:
        if has_snapshot:
            # Validar la copia del índice de Git, nunca la base local de trabajo.
            with tempfile.TemporaryDirectory() as folder:
                staged = Path(folder) / "datos.sqlite"
                staged.write_bytes(gzip.decompress(git(root, "show", f":{snapshot}")))
                db = sqlite3.connect(staged.resolve().as_uri() + "?mode=ro", uri=True)
                try:
                    if (
                        db.execute("PRAGMA user_version").fetchone()[0]
                        != _datos_sqlite.VERSION
                    ):
                        raise ValueError("Versión de almacén del índice desconocida")
                    if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                        raise ValueError("Copia portable del índice corrupta")
                    validate(
                        _datos_sqlite._get(
                            db, _datos_sqlite.logical_identifier(CATALOG.as_posix())
                        )
                    )
                finally:
                    db.close()
    return {"resultado": "indice_valido"}


def install_hook(root):
    """Activa los hooks versionados preservando cualquier instalación anterior."""
    current = subprocess.run(
        ["git", "-C", str(root), "config", "--get", "core.hooksPath"],
        capture_output=True,
        check=False,
        encoding="utf-8",
    )
    if current.returncode not in {0, 1}:
        raise ValueError("No se puede leer la configuración de hooks.")
    if current.stdout.strip() not in {"", ".githooks"}:
        raise ValueError(
            "Ya hay otra ruta de hooks; integre la validación manualmente."
        )
    old = Path(
        git(root, "rev-parse", "--git-path", "hooks/pre-commit").decode().strip()
    )
    if not old.is_absolute():
        old = root / old
    if (
        not current.stdout.strip()
        and _datos_sqlite.exists(old.parent)
        and any(
            _datos_sqlite.is_file(path) and not path.name.endswith(".sample")
            for path in old.parent.iterdir()
        )
    ):
        raise ValueError("Ya existe un hook local; no se sustituye su instalación.")
    hook = root / ".githooks/pre-commit"
    if not _datos_sqlite.is_file(hook):
        raise ValueError("No se encuentra .githooks/pre-commit.")
    if os.name != "nt":
        hook.chmod(hook.stat().st_mode | 0o111)
    git(root, "config", "--local", "core.hooksPath", ".githooks")
    return {"hooksPath": ".githooks"}


def parser():
    """Define comandos separados para recepción, envío, consulta y comprobación."""
    command = argparse.ArgumentParser(description=__doc__)
    sub = command.add_subparsers(dest="command", required=True)
    init = sub.add_parser("iniciar", help="Configurar el almacén externo.")
    init.add_argument("--almacen", required=True, type=Path)
    add = sub.add_parser(
        "anadir", help="Copiar y registrar un PDF; no lo sube todavía."
    )
    add.add_argument("archivo", type=Path)
    add.add_argument("--cuaderno", required=True)
    add.add_argument("--titulo", required=True)
    add.add_argument("--origen", required=True, help="URL o procedencia identificable.")
    add.add_argument("--revision", default="")
    add.add_argument("--sustituye")
    receive = sub.add_parser("recibir", help="Registrar PDF de las carpetas temáticas.")
    for item in (add, receive):
        item.add_argument("--sincronizar", action="store_true")
        item.add_argument("--perfil")
    sub.add_parser("estado", help="Mostrar catálogo y configuración local.")
    sync = sub.add_parser("sincronizar", help="Subir pendientes o reconciliar envíos.")
    sync.add_argument("--id")
    sync.add_argument("--simular", action="store_true")
    retry = sub.add_parser("reintentar", help="Habilitar reenvío tras revisión manual.")
    retry.add_argument("id")
    retry.add_argument("--confirmar-ausencia", action="store_true", required=True)
    query = sub.add_parser(
        "consultar", help="Preguntar excluyendo revisiones sustituidas."
    )
    query.add_argument("cuaderno")
    query.add_argument("pregunta")
    for item in (sync, retry, query):
        item.add_argument("--perfil")
    check = sub.add_parser(
        "validar", help="Validar catálogo, archivos o índice de Git."
    )
    check.add_argument("--archivos", action="store_true")
    check.add_argument("--staged", action="store_true")
    sub.add_parser(
        "instalar-hook", help="Activar el pre-commit local sin sustituir otro."
    )
    return command


def main(argv=None):
    """Ejecuta el comando y devuelve un código de salida comprobable por el hook."""
    args = parser().parse_args(argv)
    try:
        if args.command == "validar" and args.staged:
            result = validate_staged(ROOT)
        elif args.command == "instalar-hook":
            result = install_hook(ROOT)
        else:
            with catalog_lock(ROOT):
                library = Library()
                match args.command:
                    case "iniciar":
                        result = library.initialize(args.almacen)
                    case "anadir":
                        result = library.add(
                            args.archivo,
                            args.cuaderno,
                            args.titulo,
                            args.origen,
                            args.revision,
                            args.sustituye,
                        )
                        if args.sincronizar:
                            result["sincronizacion"] = library.sync(
                                Nlm(args.perfil), result["id"]
                            )
                    case "recibir":
                        result = library.inbox()
                        if args.sincronizar:
                            client = Nlm(args.perfil)
                            for entry in result:
                                if entry["resultado"] not in {
                                    "incorporada",
                                    "duplicada",
                                }:
                                    continue
                                entry["sincronizacion"] = library.sync(
                                    client, entry["id"]
                                )
                    case "estado":
                        result = {"almacen": str(library.storage()), **library.catalog}
                    case "validar":
                        if args.archivos:
                            for source in library.catalog["fuentes"]:
                                library.archived(source)
                        result = {
                            "resultado": "catalogo_valido",
                            "fuentes": len(library.catalog["fuentes"]),
                        }
                    case "sincronizar":
                        client = None if args.simular else Nlm(args.perfil)
                        result = library.sync(client, args.id, args.simular)
                    case "reintentar":
                        result = library.retry(args.id, Nlm(args.perfil))
                    case "consultar":
                        result = library.query(
                            args.cuaderno, args.pregunta, Nlm(args.perfil)
                        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if args.command == "recibir" and any(r["resultado"] == "error" for r in result):
            return 1
        return 0
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
        sqlite3.Error,
        EOFError,
    ) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
