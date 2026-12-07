"""Consulta exacta del piloto de emplazamiento; contrato en SPEC-003."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
BASE = "data/emplazamiento/"
MATRIX = BASE + "comparacion-criterios.json"
RULES = BASE + "criterios-usuario.json"
PRE = BASE + "preseleccion.json"
SELECTION = BASE + "seleccion.json"
IDENTITY = BASE + "identificacion-inmuebles.json"
BRIEF_LIMIT = 24_576
TOKEN = re.compile(r"([^.[\]/=]+)(?:\[([^\[\]=]+)=([^\[\]]+)\])?")


def encode(value):
    """Serializa de forma compacta y determinista las respuestas."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def reference(fragment):
    """Conserva la ubicación exacta sin copiar el subárbol citado."""
    return {k: v for k, v in fragment.items() if k != "dato"}


def project(fragment):
    """Expone escalares e intervalos numéricos sin presentarlos como subárbol completo."""
    data = fragment["dato"]
    if not isinstance(data, dict):
        return fragment
    fields = scalar_context(data)
    fields.update(
        (k, v)
        for k, v in data.items()
        if isinstance(v, list)
        and all(item is None or isinstance(item, (int, float)) for item in v)
    )
    return {**reference(fragment), "campos": fields}


def bounded(response):
    """Rechaza una vista breve excesiva sin cortar texto ni ocultar condiciones."""
    if len(encode(response).encode("utf-8")) > BRIEF_LIMIT:
        raise ValueError(
            "La vista breve supera 24576 bytes; concrete la consulta o use --detalle. "
            "No se ha truncado la respuesta."
        )
    return response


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

    def __init__(self, root=ROOT):
        """Prepara la raíz del repositorio para consultar las fuentes de emplazamiento."""
        self.root = Path(root).resolve()
        self.docs = {}
        self.files = {}
        self._relations = None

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
            digest = _datos_sqlite.digest(self.safe_path(name))
            document = _datos_sqlite.load(
                self.safe_path(name), object_pairs_hook=unique_object
            )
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
        """Devuelve los identificadores registrados en la preselección."""
        self.require(PRE)
        return self.docs[PRE]["finalistas"]

    def fragment(self, name, pointer=""):
        """Devuelve el dato intacto con archivo, huella y puntero."""
        self.require(name)
        return {
            "archivo": name,
            "pointer": pointer,
            "sha256": self.files[name]["sha256"],
            "dato": at(self.docs[name], pointer),
        }

    def evidence(self, relation, verify=True):
        """Resuelve evidencias solo cuando se pide verificarlas."""
        name = relation["archivo"]
        result = dict(relation)
        if relation.get("selector") is None:
            result.update(estado="sin_selector", partes=[])
            return result
        if not verify:
            self.safe_path(name)
            result.update(estado="no_verificada", partes=[])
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

    def selection(self, detail=False):
        """Devuelve la decisión registrada y la aptitud de los finalistas."""
        result = {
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
        if detail:
            return result
        return bounded(
            {
                "vista": "breve",
                "seleccion": project(result["seleccion"]),
                "aptitud": [
                    {**reference(row), "estado": row["dato"]["estado"]}
                    for row in result["aptitud"]
                ],
                "limite": "La aptitud requiere revisar los requisitos completos citados; "
                "esta vista no acredita admisibilidad ni comprueba huellas de derivados.",
            }
        )

    def criterion(self, criterion, identity=None, detail=False):
        """Reúne la nota, su rúbrica y las evidencias que el criterio cita."""
        rule = self.matches(RULES, "criterios", "nombre", criterion)
        identities = self.finalists if identity is None else [identity]
        if any(i not in self.finalists for i in identities):
            raise ValueError("Identificador fuera de las candidaturas activas")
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
                    self.evidence(r, verify=detail)
                    for r in self.relations
                    if ground_pointer and r["origen"].startswith(ground_pointer + "/")
                ],
            }
            result["parcelas"].append(item)
        if detail:
            return result
        result["vista"] = "breve"
        result["rubrica"] = reference(result["rubrica"])
        result["seleccion"] = project(result["seleccion"])
        result["limite"] = (
            "La valoración no acredita aptitud. Fundamento y evidencias se amplían "
            "con --detalle; las evidencias externas y configuraciones no se han "
            "abierto ni verificado. Las huellas de derivados no se han "
            "comprobado en esta consulta."
        )
        for item in result["parcelas"]:
            foundation = item["fundamento"]
            if "dato" in foundation:
                item["fundamento"] = project(foundation)
                if "medida" in foundation["dato"]:
                    item["medida"] = project(
                        self.fragment(MATRIX, foundation["pointer"] + "/medida")
                    )
            if "configuraciones" in item:
                item["configuraciones"] = reference(item["configuraciones"])
            for evidence in item["evidencias"]:
                for part in evidence["partes"]:
                    part["fragmentos"] = [reference(f) for f in part["fragmentos"]]
        return bounded(result)

    def inventory(self, detail=False):
        """Inventaría relaciones y permite localizar sus fallos en el original."""
        relations = [self.evidence(r) for r in self.relations]
        result = {
            "archivos": {k: dict(item) for k, item in self.files.items()},
            "resumen": dict(Counter(r["estado"] for r in relations)),
            "referencias": relations,
        }
        if detail:
            return result
        return bounded(
            {
                "vista": "breve",
                "resumen": result["resumen"],
                "referencias_no_resueltas": [
                    {k: v for k, v in row.items() if k != "partes"}
                    for row in relations
                    if row["estado"] != "resuelta"
                ],
                "detalle": "inventario --detalle conserva las referencias y fragmentos",
            }
        )


def main():
    """Ofrece consultas reproducibles y errores de entrada con salida JSON."""
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("descubrir", "seleccion", "inventario"):
        command = commands.add_parser(name)
        if name != "descubrir":
            command.add_argument("--detalle", action="store_true")
    criterion = commands.add_parser("criterio")
    criterion.add_argument("nombre")
    criterion.add_argument("--inmueble")
    criterion.add_argument("--detalle", action="store_true")
    args = parser.parse_args()
    try:
        pilot = Pilot()
        if args.command == "criterio":
            response = pilot.criterion(args.nombre, args.inmueble, detail=args.detalle)
        elif args.command in {"seleccion", "inventario"}:
            method = "selection" if args.command == "seleccion" else "inventory"
            response = getattr(pilot, method)(detail=args.detalle)
        else:
            response = pilot.discover()
    except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
        print(encode({"error": str(error)}))
        return 2
    print(encode(response))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
