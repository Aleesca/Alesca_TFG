"""Consulta exacta del piloto de emplazamiento; contrato en SPEC-003."""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "data/emplazamiento/"
MATRIX = BASE + "comparacion-criterios.json"
RULES = BASE + "criterios-usuario.json"
PRE = BASE + "preseleccion.json"
SELECTION = BASE + "seleccion.json"
CONFIG = BASE + "configuraciones-magaz.json"
IDENTITY = BASE + "identificacion-inmuebles.json"
VERSION = 1
TOKEN = re.compile(r"([^.[\]/=]+)(?:\[([^\[\]=]+)=([^\[\]]+)\])?")


def encode(value):
    """Serializa igual las respuestas y las muestras de evaluación."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def child(pointer, key):
    """Añade un token escapado conforme a RFC 6901."""
    return pointer + "/" + str(key).replace("~", "~0").replace("/", "~1")


def walk(value, pointer=""):
    """Recorre ubicaciones sin convertir identidades entre campos."""
    yield pointer, value
    if isinstance(value, dict):
        for key, item in value.items():
            yield from walk(item, child(pointer, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from walk(item, child(pointer, index))


def unique_object(pairs):
    """Rechaza documentos cuya ubicación por clave sería ambigua."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clave duplicada: {key}")
        result[key] = value
    return result


def at(document, pointer):
    """Lee un JSON Pointer, sin extensiones ni índices negativos."""
    if pointer == "":
        return document
    if not pointer.startswith("/"):
        raise ValueError("JSON Pointer debe empezar por /")
    value = document
    for token in pointer[1:].split("/"):
        if re.search(r"~(?![01])", token):
            raise ValueError("Escape JSON Pointer inválido")
        key = token.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", key):
                raise ValueError("Índice inválido")
            value = value[int(key)]
        elif isinstance(value, dict):
            value = value[key]
        else:
            raise TypeError("El puntero atraviesa un escalar")
    return value


def scalar_context(value):
    """Conserva los escalares del propio registro, sin sus colecciones."""
    if not isinstance(value, dict):
        return {}
    return {k: v for k, v in value.items() if not isinstance(v, (list, dict))}


def selector_parts(selector):
    """Descompone únicamente las dos convenciones compuestas del piloto."""
    if selector == (
        "iae_ponderacion_estatal / regla_iae_exenciones / recargo_provincial_iae"
    ):
        return selector.split(" / ")
    if re.fullmatch(
        r"formacion_pertinente\[nodo_ruta=[\w-]+\] y "
        r"empleo_industrial.espacios\[espacio_id=[\w-]+\]",
        selector,
    ):
        return selector.split(" y ")
    return [selector]


def resolve(document, selector):
    """Interpreta claves y filtros literales; nunca evalúa código."""
    nodes = [("", document)]
    # Los puntos dentro de filtros no separan pasos.
    segments = re.split(r"\.(?![^\[]*\])", selector)
    for segment in segments:
        match = TOKEN.fullmatch(segment)
        if match is None or " y " in segment:
            return {"estado": "no_soportado", "ubicaciones": []}
        key, field, expected = match.groups()
        next_nodes = []
        for pointer, node in nodes:
            if not isinstance(node, dict) or key not in node:
                continue
            value = node[key]
            location = child(pointer, key)
            if field is None:
                next_nodes.append((location, value))
            elif isinstance(value, list):
                next_nodes.extend(
                    (child(location, i), item)
                    for i, item in enumerate(value)
                    if isinstance(item, dict) and item.get(field) == expected
                )
        # Una coincidencia múltiple no se desambigua con pasos posteriores.
        if len(next_nodes) > 1:
            return {"estado": "multiple", "ubicaciones": [p for p, _ in next_nodes]}
        nodes = next_nodes
    return {
        "estado": "resuelta" if nodes else "ausente",
        "ubicaciones": [p for p, _ in nodes],
    }


class Pilot:
    """Lee cada consulta desde sus fuentes, sin anticipar el cierre completo."""

    def __init__(self, root=ROOT, cache=None):
        """Prepara la raíz. El catálogo persistido es optativo y se regenera."""
        self.root = Path(root).resolve()
        self.docs = {}
        self.files = {}
        self.bytes_read = 0
        self._relations = None
        self.cache_state = "sin_persistir"
        if cache is not None:
            self.persist_catalog(cache)

    def safe_path(self, name):
        """Impide salir del repositorio, incluidos enlaces simbólicos."""
        path = (self.root / name).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("Ruta fuera del repositorio")
        return path

    def load(self, name):
        """Carga una sola instantánea y registra errores sin inventar registros."""
        if name in self.files:
            return
        digest = None
        try:
            raw = self.safe_path(name).read_bytes()
            self.bytes_read += len(raw)
            digest = hashlib.sha256(raw).hexdigest()
            document = json.loads(raw, object_pairs_hook=unique_object)
        except (OSError, ValueError) as error:
            self.files[name] = {
                "estado": "inaccesible",
                "sha256": digest,
                "error": str(error),
            }
            return
        self.docs[name] = document
        self.files[name] = {"estado": "disponible", "sha256": digest}

    def require(self, name):
        """Exige una fuente base legible. Una evidencia ausente no pasa por aquí."""
        self.load(name)
        if name not in self.docs:
            raise ValueError(f"Fuente base inaccesible: {name}")

    def index_matrix(self):
        """Registra referencias sin abrir los archivos citados."""
        if self._relations is not None:
            return
        self.require(MATRIX)
        found = []
        for pointer, row in walk(self.docs[MATRIX]):
            if not isinstance(row, dict):
                continue
            for file_key, selector_key in (
                ("archivo", "selector"),
                ("archivo_entidad", "selector_entidad"),
                ("archivo_rutas", "selector_rutas"),
            ):
                if file_key in row:
                    found.append(
                        {
                            "origen": pointer,
                            "campo": file_key,
                            "archivo": row[file_key],
                            "selector": row.get(selector_key),
                        }
                    )
        self._relations = found

    @property
    def relations(self):
        """Referencias explícitas de la matriz, en orden de recorrido."""
        self.index_matrix()
        return self._relations

    @property
    def finalists(self):
        """Los cuatro identificadores vigentes de la preselección."""
        self.require(PRE)
        return self.docs[PRE]["finalistas"]

    def source_names(self):
        """Archivos base y citados. No implica haberlos leído."""
        names = [PRE, MATRIX, RULES, SELECTION, CONFIG, IDENTITY]
        for relation in self.relations:
            if relation["archivo"] not in names:
                names.append(relation["archivo"])
        return names

    def file_size(self, name):
        """Tamaño en disco, cero si el archivo citado ya no está."""
        path = self.safe_path(name)
        return path.stat().st_size if path.is_file() else 0

    def indexed_file(self, name):
        """Añade estructura e identidades solo al catálogo persistido."""
        self.load(name)
        info = dict(self.files[name])
        document = self.docs.get(name)
        if document is None:
            return info
        info["estructura"] = [
            {"pointer": pointer, "tipo": type(value).__name__}
            for pointer, value in walk(document)
            if isinstance(value, (list, dict))
        ]
        info["identidades"] = [
            {"pointer": pointer, "campo": key, "valor": value[key]}
            for pointer, value in walk(document)
            if isinstance(value, dict)
            for key in ("id", "espacio_id", "inmueble_id")
            if key in value
        ]
        return info

    def catalog_body(self):
        """Cierre completo, usado solo cuando se pide persistir el catálogo."""
        return {
            "version": VERSION,
            "archivos": {name: self.indexed_file(name) for name in self.source_names()},
            "finalistas": self.finalists,
            "relaciones": self.relations,
        }

    def persist_catalog(self, cache):
        """Compara el catálogo derivado y lo reescribe si la fuente cambió."""
        destination = self.safe_path(cache)
        if not destination.is_relative_to(self.root / ".cache/consulta-json"):
            raise ValueError("El catálogo debe estar en .cache/consulta-json/")
        body = self.catalog_body()
        previous = None
        if destination.exists():
            try:
                previous = json.loads(destination.read_text(encoding="utf-8"))
            except ValueError, OSError:
                pass
        self.cache_state = "vigente" if previous == body else "regenerado"
        if previous != body:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(encode(body) + "\n", encoding="utf-8")

    def fragment(self, name, pointer=""):
        """Devuelve el dato intacto con archivo, huella y puntero."""
        self.require(name)
        return {
            "archivo": name,
            "pointer": pointer,
            "sha256": self.files[name]["sha256"],
            "dato": at(self.docs[name], pointer),
        }

    def evidence(self, relation):
        """Expone las partes de una referencia. Sin selector no abre el archivo."""
        name = relation["archivo"]
        result = dict(relation)
        if relation.get("selector") is None:
            result.update(estado="sin_selector", partes=[])
            return result
        self.load(name)
        if name not in self.docs:
            result.update(estado="archivo_inaccesible", partes=[])
        else:
            parts = []
            for selector in selector_parts(relation["selector"]):
                part = {"selector": selector, **resolve(self.docs[name], selector)}
                part["fragmentos"] = [
                    self.fragment(name, p)
                    for p in part["ubicaciones"]
                    if part["estado"] == "resuelta"
                ]
                parts.append(part)
            result.update(
                estado="resuelta"
                if all(p["estado"] == "resuelta" for p in parts)
                else "no_resuelta",
                partes=parts,
            )
        return result

    def matches(self, name, collection, field, expected):
        """Exige una identidad exacta, sin alias ni elección aproximada."""
        self.require(name)
        rows = self.docs[name][collection]
        indices = [i for i, row in enumerate(rows) if row.get(field) == expected]
        if len(indices) != 1:
            raise ValueError(f"{name}:{collection}[{field}={expected}]: {len(indices)}")
        return self.fragment(name, child(child("", collection), indices[0]))

    def discover(self):
        """Expone los identificadores y nombres aceptados por la consulta."""
        self.require(RULES)
        return {
            "finalistas": self.finalists,
            "criterios": [c["nombre"] for c in self.docs[RULES]["criterios"]],
        }

    def selection(self):
        """Conserva elección abierta y requisitos completos de los finalistas."""
        return {
            "seleccion": self.fragment(SELECTION),
            "aptitud": [
                self.fragment(
                    MATRIX,
                    self.matches(MATRIX, "parcelas", "espacio_id", identity)["pointer"]
                    + "/aptitud_fisica_y_legal",
                )
                for identity in self.finalists
            ],
        }

    def criterion(self, criterion, identity=None):
        """Reúne la nota, su rúbrica y las evidencias que el criterio cita."""
        rule = self.matches(RULES, "criterios", "nombre", criterion)
        identities = self.finalists if identity is None else [identity]
        if any(i not in self.finalists for i in identities):
            raise ValueError("Identificador fuera de los cuatro finalistas")
        self.require(MATRIX)
        result = {
            "rubrica": rule,
            "seleccion": self.fragment(SELECTION),
            "pendientes_comunes": [
                self.fragment(MATRIX, f"/pendientes_comunes/{i}")
                for i, row in enumerate(self.docs[MATRIX]["pendientes_comunes"])
                if row["criterio"] == criterion
            ],
            "parcelas": [],
        }
        for finalist in identities:
            parcel = self.matches(MATRIX, "parcelas", "espacio_id", finalist)
            row, pointer = parcel["dato"], parcel["pointer"]
            valuations = [
                i
                for i, v in enumerate(row["evaluaciones"])
                if v["criterio"] == criterion
            ]
            grounds = [
                i
                for i, v in enumerate(row["evidencia_criterios"])
                if v["criterio"] == criterion
            ]
            if len(valuations) != 1 or len(grounds) > 1:
                raise ValueError("Valoración ausente o fundamento múltiple")
            ground_pointer = (
                pointer + f"/evidencia_criterios/{grounds[0]}" if grounds else None
            )
            item = {
                "identidad": scalar_context(row),
                "criterios_pendientes": self.fragment(
                    MATRIX, pointer + "/criterios_pendientes"
                ),
                "valoracion": self.fragment(
                    MATRIX, pointer + f"/evaluaciones/{valuations[0]}"
                ),
                "fundamento": self.fragment(MATRIX, ground_pointer)
                if ground_pointer
                else {"estado": "ausente"},
                "evidencias": [
                    self.evidence(r)
                    for r in self.relations
                    if ground_pointer and r["origen"].startswith(ground_pointer + "/")
                ],
            }
            if finalist == "ESP-CYL-01":
                item["configuraciones"] = self.fragment(CONFIG, "/configuraciones")
            result["parcelas"].append(item)
        return result

    def inventory(self):
        """Inventaría relaciones y permite localizar sus fallos en el original."""
        relations = [self.evidence(r) for r in self.relations]
        return {
            "catalogo": self.cache_state,
            "archivos": {
                k: {
                    f: v
                    for f, v in item.items()
                    if f not in {"estructura", "identidades"}
                }
                for k, item in self.files.items()
            },
            "resumen": dict(Counter(r["estado"] for r in relations)),
            "referencias": relations,
        }

    def evaluate(self):
        """Mide bytes leídos por tarea frente al cierre completo de fuentes."""
        survey = Pilot(self.root)
        names = survey.source_names()
        closure = sum(survey.file_size(name) for name in names)
        fingerprints = {}
        for name in names:
            path = survey.safe_path(name)
            raw = path.read_bytes() if path.is_file() else None
            fingerprints[name] = hashlib.sha256(raw).hexdigest() if raw else None
        tasks = (
            ("criterio_individual", "criterion", ("Precio Suelo", "ESP-CYL-01")),
            ("criterio_con_ampliacion", "criterion", ("Demanda local", "ESP-CYL-01")),
            ("comparar_criterio", "criterion", ("Carga impositiva", None)),
            ("estado_eleccion", "selection", ()),
        )
        results = []
        for label, method, task_args in tasks:
            probe = Pilot(self.root)
            response = getattr(probe, method)(*task_args)
            unread = sorted(
                {
                    item["archivo"]
                    for row in response.get("parcelas", [])
                    for item in row["evidencias"]
                    if item["estado"] == "sin_selector"
                }
            )
            results.append(
                {
                    "tarea": label,
                    "bytes_leidos": probe.bytes_read,
                    "bytes_respuesta": len(encode(response).encode("utf-8")),
                    "archivos_leidos": sorted(probe.files),
                    "archivos_sin_selector": unread,
                }
            )
        cheaper = all(task["bytes_leidos"] < closure for task in results)
        decision = (
            "Cada tarea lee menos bytes que el cierre completo y deja sin "
            "copiar las referencias sin selector. El piloto sigue limitado "
            "al emplazamiento."
            if cheaper
            else "Alguna tarea alcanza el cierre completo."
        )
        return {
            "unidad": "bytes de archivo leídos y bytes UTF-8 de la respuesta; no tokens",
            "metodo": "SPEC-003; cada tarea parte sin archivos cargados",
            "cierre_bytes": closure,
            "cierre_archivos": len(names),
            "fuentes_sha256": fingerprints,
            "tareas": results,
            "decision": decision,
        }


def main():
    """Ofrece consultas reproducibles y errores de entrada con salida JSON."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("descubrir", "seleccion", "inventario"):
        commands.add_parser(name)
    evaluation = commands.add_parser("evaluar")
    evaluation.add_argument(
        "--guardar",
        action="store_true",
        help="Guarda results/consulta-json/evaluacion.json",
    )
    criterion = commands.add_parser("criterio")
    criterion.add_argument("nombre")
    criterion.add_argument("--inmueble")
    read = commands.add_parser("leer")
    read.add_argument("archivo")
    read.add_argument("--pointer", default="")
    args = parser.parse_args()
    try:
        pilot = Pilot(cache=args.catalogo)
        if args.command == "criterio":
            response = pilot.criterion(args.nombre, args.inmueble)
        elif args.command == "leer":
            if args.archivo not in pilot.source_names():
                raise ValueError("Archivo no disponible en el catálogo del piloto")
            response = pilot.fragment(args.archivo, args.pointer)
        else:
            method = {
                "descubrir": "discover",
                "seleccion": "selection",
                "inventario": "inventory",
                "evaluar": "evaluate",
            }[args.command]
            response = getattr(pilot, method)()
        if args.command == "evaluar" and args.guardar:
            destination = pilot.safe_path("results/consulta-json/evaluacion.json")
            if not destination.is_relative_to(pilot.root / "results/consulta-json"):
                raise ValueError("La salida debe permanecer en results/consulta-json/")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(
                json.dumps(response, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
    except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
        print(encode({"error": str(error)}))
        return 2
    print(encode(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
