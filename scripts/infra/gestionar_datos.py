"""Administra el almacén canónico sin volcar sus documentos al contexto."""

import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

import almacen_datos as datos
import fuentes_externas

CAUSES = ("datos", "codigo", "ruta_ausente")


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


def _dependency_entries(document):
    """Extrae dependencias declaradas en huellas_sha256, fuentes_sha256 y bloques de entrada."""
    if not isinstance(document, dict):
        return []
    entries = []
    seen = set()
    sources = [
        document.get("huellas_sha256"),
        document.get("fuentes_sha256"),
        document.get("fuentes_internas_sha256"),
    ]
    entradas = document.get("entradas_repositorio")
    if isinstance(entradas, dict):
        sources.append(entradas.get("sha256_fuentes"))
    for raw in sources:
        if isinstance(raw, dict):
            pairs = raw.items()
        elif isinstance(raw, list):
            pairs = [
                (item["archivo"], item["sha256"])
                for item in raw
                if isinstance(item, dict)
                and isinstance(item.get("archivo"), str)
                and "sha256" in item
            ]
        else:
            continue
        for dep, expected in pairs:
            if not isinstance(dep, str):
                continue
            norm = dep.replace("\\", "/")
            key = (norm, expected if isinstance(expected, str) else repr(expected))
            if key not in seen:
                seen.add(key)
                entries.append((norm, expected))
    return entries


def _empty_causes():
    """Inicializa el resumen de causas de discrepancia."""
    return {cause: 0 for cause in CAUSES}


def _count_causes(differences):
    """Cuenta discrepancias agrupadas por causa."""
    counts = _empty_causes()
    for item in differences:
        counts[item["causa"]] += 1
    return counts


def _check_dependency(dep, expected, *, detail=False, store_hashes=None):
    """Contrasta una dependencia y clasifica la discrepancia si existe."""
    root = datos.ROOT.resolve()
    candidate = datos.ROOT / dep
    if not candidate.resolve().is_relative_to(root):
        item = {
            "archivo": dep,
            "estado": "ruta_no_permitida",
            "causa": "ruta_ausente",
        }
        if detail:
            item.update(sha256_registrado=expected, sha256_actual=None)
        return item, False
    current = None
    state = "coincide"
    cause = None
    is_json = candidate.suffix.lower() == ".json"
    logical = datos.logical_name(candidate)
    try:
        if store_hashes is not None and logical is not None:
            if logical not in store_hashes:
                raise FileNotFoundError(dep)
            byte_hash, current = store_hashes[logical]
        else:
            current = datos.digest(candidate)
    except FileNotFoundError:
        if candidate.suffix.lower() == ".pdf":
            try:
                external = fuentes_externas.ruta_fuente(dep)
                current = datos.digest(external)
            except (OSError, ValueError):
                state, cause = "inaccesible", "ruta_ausente"
        else:
            state, cause = "inaccesible", "ruta_ausente"
    except (OSError, ValueError):
        state, cause = "inaccesible", "ruta_ausente"
    if state == "coincide":
        if not isinstance(expected, str) or not re.fullmatch(
            r"[0-9a-f]{64}", expected
        ):
            state = "huella_invalida"
        elif logical is not None:
            matches = (
                expected in (byte_hash, current)
                if store_hashes is not None
                else datos.huella_vigente(candidate, expected)
            )
            if not matches:
                state = "cambiado"
        elif current != expected:
            state = "cambiado"
        if is_json and (store_hashes is None or logical is None):
            try:
                datos.load(candidate)
            except (OSError, ValueError):
                state = "json_inaccesible"
        if state != "coincide":
            cause = "codigo" if Path(dep).suffix.lower() == ".py" else "datos"
    readable_json = is_json and state not in {
        "inaccesible",
        "json_inaccesible",
        "ruta_no_permitida",
    }
    if state == "coincide":
        return None, readable_json
    item = {"archivo": dep, "estado": state, "causa": cause}
    if detail:
        item.update(sha256_registrado=expected, sha256_actual=current)
    return item, readable_json


def _freshness_document(
    name, visiting=None, *, solo_datos=False, detail=False, memo=None
):
    """Contrasta un documento y sigue sus derivados JSON con huellas declaradas."""
    norm = name.replace("\\", "/")
    visiting = set() if visiting is None else visiting
    if norm in visiting:
        return {"archivo": norm, "estado": "ciclo"}
    memo = {} if memo is None else memo
    if norm in memo:
        return memo[norm]
    candidate = datos.ROOT / norm
    if not candidate.resolve().is_relative_to(datos.ROOT.resolve()):
        raise ValueError("Ruta fuera del repositorio")
    document = datos.load(candidate)
    deps = _dependency_entries(document)
    if not deps:
        result = {
            "archivo": norm,
            "estado": "sin_huellas",
            "dependencias_declaradas": 0,
            "diferencias": [],
            "derivados": [],
            "resumen_causas": _empty_causes(),
        }
        memo[norm] = result
        return result
    differences, derived = [], []
    for dep, expected in deps:
        diff, readable_json = _check_dependency(dep, expected, detail=detail)
        if diff is not None and (not solo_datos or diff["causa"] == "datos"):
            differences.append(diff)
        if readable_json:
            child_doc = datos.load(datos.ROOT / dep)
            if _dependency_entries(child_doc):
                derived.append(
                    _freshness_document(
                        dep,
                        visiting | {norm},
                        solo_datos=solo_datos,
                        detail=detail,
                        memo=memo,
                    )
                )
    causes = _count_causes(differences)
    for child in derived:
        for cause, count in child.get("resumen_causas", {}).items():
            causes[cause] += count
    has_issue = bool(differences) or any(
        row["estado"] != "coinciden" for row in derived
    )
    result = {
        "archivo": norm,
        "estado": "requiere_revision" if has_issue else "coinciden",
        "dependencias_declaradas": len(deps),
        "diferencias": differences,
        "derivados": derived,
        "resumen_causas": causes,
    }
    memo[norm] = result
    return result


def freshness(archivo=None, *, solo_datos=False, detail=False):
    """Comprueba la vigencia de huellas en un documento o en todo el almacén."""
    if archivo is not None:
        return _freshness_document(archivo, solo_datos=solo_datos, detail=detail)
    store_hashes = {}
    store_docs = {}
    pointers = (
        "/huellas_sha256",
        "/fuentes_sha256",
        "/fuentes_internas_sha256",
        "/entradas_repositorio/sha256_fuentes",
    )
    with datos.connection() as db:
        documents = list(db.execute(
            "SELECT name, sha256, sha256_valores FROM documents ORDER BY name"
        ))
        markers = {}
        for name, pointer, kind in db.execute(
            "SELECT document, pointer, kind FROM nodes WHERE pointer IN (?,?,?,?,?)",
            ("", *pointers),
        ):
            markers.setdefault(name, {})[pointer] = kind
        for name, byte_hash, value_hash in documents:
            datos.check_conflict(db, name)
            store_hashes[name] = (byte_hash, value_hash)
            present = markers.get(name, {})
            if present.get("") != "dict":
                store_docs[name] = None
                continue
            doc = {}
            for pointer in pointers:
                if pointer in present:
                    value = datos._get(db, name, pointer)
                    if pointer.startswith("/entradas_repositorio/"):
                        doc["entradas_repositorio"] = {"sha256_fuentes": value}
                    else:
                        doc[pointer[1:]] = value
            store_docs[name] = doc
    non_dict = 0
    with_hashes = 0
    flagged = []
    total_causes = _empty_causes()
    for name, doc in store_docs.items():
        if not isinstance(doc, dict):
            non_dict += 1
            continue
        deps = _dependency_entries(doc)
        if not deps:
            continue
        with_hashes += 1
        diffs = []
        for dep, expected in deps:
            diff, _ = _check_dependency(
                dep, expected, detail=detail, store_hashes=store_hashes
            )
            if diff is not None and (not solo_datos or diff["causa"] == "datos"):
                diffs.append(diff)
        if diffs:
            doc_causes = _count_causes(diffs)
            for cause, count in doc_causes.items():
                total_causes[cause] += count
            flagged.append(
                {
                    "archivo": name,
                    "dependencias_declaradas": len(deps),
                    "resumen_causas": doc_causes,
                    "diferencias": diffs,
                }
            )
    return {
        "estado": "requiere_revision" if flagged else "coinciden",
        "documentos_totales": len(store_docs),
        "documentos_con_huellas": with_hashes,
        "documentos_no_objeto": non_dict,
        "documentos_con_discrepancias": len(flagged),
        "resumen_causas": total_causes,
        "documentos": flagged,
    }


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
            "vigencia",
        ),
    )
    parser.add_argument(
        "archivo",
        nargs="?",
        help="Documento concreto a comprobar con vigencia (opcional)",
    )
    parser.add_argument(
        "--solo-datos",
        action="store_true",
        help="Muestra solo discrepancias clasificadas como datos en vigencia",
    )
    parser.add_argument(
        "--detalle",
        action="store_true",
        help="Incluye las huellas registrada y actual en vigencia",
    )
    args = parser.parse_args()
    if args.accion != "vigencia" and (args.archivo or args.solo_datos or args.detalle):
        parser.error("archivo, --solo-datos y --detalle solo aplican a vigencia")
    if args.accion == "vigencia":
        try:
            result = freshness(
                args.archivo, solo_datos=args.solo_datos, detail=args.detalle
            )
        except (ValueError, TypeError, OSError) as error:
            print(json.dumps({"error": str(error)}, ensure_ascii=False, indent=2))
            return 2
        print(json.dumps({"alcance": "procedencia", **result}, ensure_ascii=False, indent=2))
        return 0 if result["estado"] == "coinciden" else 1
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
