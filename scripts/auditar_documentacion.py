"""Print Python docstrings under src and scripts and fail if any are empty.

Walk those trees with the standard-library parser and write a text tree to
standard output. The command does not import the modules, so a script that
needs OCP is still listed. Exit status is 1 when a module, function, class,
or method has no prose. Definitions nested inside another function are
omitted. Style and wording are not judged.
"""

import argparse
import ast
import sys
from pathlib import Path


def sangrar(texto, espacios):
    """Indent each non-empty line of a docstring.

    Blank lines stay empty so the printed tree keeps the paragraph breaks
    of the source. The function does not wrap or translate the prose.

    Args:
        texto: Docstring already dedented.
        espacios: Number of spaces added before each non-empty line.

    Returns:
        Lines of texto in order, without an extra trailing blank line.
    """
    prefijo = " " * espacios
    return [prefijo + linea if linea else "" for linea in texto.splitlines()]


def firma(nodo):
    """Rebuild a function or class header from its AST node.

    The line names the parameters, defaults, and return annotation present
    in the source, and it keeps the trailing colon. Decorators stay outside
    this header, and the original indentation is not kept. A class header
    lists its bases. The result is a display form, not a second copy of the
    file.

    Args:
        nodo: Function, async function, or class AST node.

    Returns:
        One header line ending in a colon.

    Raises:
        TypeError: nodo is not a function or class definition.
    """
    if isinstance(nodo, ast.ClassDef):
        partes = [ast.unparse(base) for base in nodo.bases]
        partes.extend(ast.unparse(clave) for clave in nodo.keywords)
        if partes:
            return f"class {nodo.name}({', '.join(partes)}):"
        return f"class {nodo.name}:"
    if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
        prefijo = "async def" if isinstance(nodo, ast.AsyncFunctionDef) else "def"
        retorno = f" -> {ast.unparse(nodo.returns)}" if nodo.returns else ""
        return f"{prefijo} {nodo.name}({ast.unparse(nodo.args)}){retorno}:"
    raise TypeError(type(nodo).__name__)


def bloques(nodo):
    """List the statement groups nested in one compound statement.

    Conditionals, loops, with, try, try-star, and match contribute their
    clauses. A function or class is not expanded here. Any other node
    contributes nothing, so an expression cannot hide a definition.

    Args:
        nodo: AST node that may contain nested statements.

    Returns:
        Statement lists. The list is empty when this audit does not walk
        inside nodo.
    """
    if isinstance(nodo, ast.If):
        return [nodo.body, nodo.orelse]
    if isinstance(nodo, (ast.For, ast.AsyncFor, ast.While)):
        return [nodo.body, nodo.orelse]
    if isinstance(nodo, (ast.With, ast.AsyncWith)):
        return [nodo.body]
    estrella = getattr(ast, "TryStar", ())
    if isinstance(nodo, (ast.Try, estrella)):
        grupos = [nodo.body, nodo.orelse, nodo.finalbody]
        grupos.extend(clausula.body for clausula in nodo.handlers)
        return grupos
    if isinstance(nodo, ast.Match):
        return [caso.body for caso in nodo.cases]
    return []


def recorrer(cuerpo, prefijo):
    """Yield definitions in a module or class body, in source order.

    Names are qualified with the enclosing classes. A definition placed
    under a conditional, loop, with, try, or match at that same scope is
    included. Function bodies are not walked, so a nested helper stays
    outside the audit.

    Args:
        cuerpo: Statements of a module or class.
        prefijo: Qualifier already applied. Empty at module scope and
            ending in a dot inside a class.

    Returns:
        Generator of pairs. Each pair holds the qualified name and the
        function or class node.
    """
    for nodo in cuerpo:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nombre = prefijo + nodo.name
            yield nombre, nodo
            if isinstance(nodo, ast.ClassDef):
                yield from recorrer(nodo.body, nombre + ".")
        else:
            for anidado in bloques(nodo):
                yield from recorrer(anidado, prefijo)


def prosa(nodo):
    """Return the docstring literal of a module, function, or class.

    Only a string constant placed as the first statement counts. A missing
    docstring and a whitespace-only docstring both become an empty string.
    The text is dedented. Comments and f-strings do not count as prose.

    Args:
        nodo: Module, function, async function, or class node.

    Returns:
        The docstring prose, or an empty string when it is absent or blank.
    """
    texto = ast.get_docstring(nodo, clean=True)
    if not texto or not texto.strip():
        return ""
    return texto


def inspeccionar_fuente(ruta, fuente):
    """Build the text tree and the missing labels of one module.

    The path is a display label and is not opened. The source is parsed
    and is not executed. Each module, function, class, and method appears
    with its reconstructed header and its full docstring. Blank prose is
    marked in the tree and named in the missing list.

    Args:
        ruta: Display path used as the label prefix.
        fuente: Python source of that module.

    Returns:
        Mapping with texto, the tree, and faltas, the labels of empty
        docstrings. A module label has no suffix. A definition label is
        the path, a colon, and the qualified name.

    Raises:
        SyntaxError: fuente is not valid Python.
        TypeError: A walked definition is not a function or class.
    """
    arbol = ast.parse(fuente)
    faltas = []
    lineas = [ruta]
    texto_modulo = prosa(arbol)
    if not texto_modulo:
        faltas.append(ruta)
    lineas.extend(sangrar(texto_modulo or "(sin prosa)", 4))
    for nombre, nodo in recorrer(arbol.body, ""):
        lineas.append("")
        hueco = 4 + 4 * nombre.count(".")
        for decorador in nodo.decorator_list:
            lineas.append(" " * hueco + "@" + ast.unparse(decorador))
        lineas.append(" " * hueco + firma(nodo))
        texto = prosa(nodo)
        if not texto:
            faltas.append(f"{ruta}:{nombre}")
            lineas.append(" " * (hueco + 4) + "(sin prosa)")
        else:
            lineas.extend(sangrar(texto, hueco + 4))
    return {"texto": "\n".join(lineas), "faltas": faltas}


def auditar(directorios, raiz):
    """Audit every Python file under the given directories.

    Files are read as UTF-8 and ordered by their path relative to the
    repository root. The modules are not imported. One block per file is
    joined with a blank line, and every missing docstring is collected in
    that same order.

    Args:
        directorios: Directories walked for .py files.
        raiz: Repository root used to render relative POSIX paths.

    Returns:
        Mapping with texto and faltas, using the same keys as
        inspeccionar_fuente.

    Raises:
        OSError: A directory or file cannot be read.
        UnicodeError: A file is not valid UTF-8.
        SyntaxError: A file is not valid Python.
        ValueError: A Python file is outside raiz.
    """
    raiz = Path(raiz).resolve()
    rutas = []
    for directorio in directorios:
        rutas.extend(
            ruta for ruta in Path(directorio).resolve().rglob("*.py") if ruta.is_file()
        )
    rutas.sort(key=lambda ruta: ruta.relative_to(raiz).as_posix())
    arboles = []
    faltas = []
    for ruta in rutas:
        etiqueta = ruta.relative_to(raiz).as_posix()
        informe = inspeccionar_fuente(etiqueta, ruta.read_text(encoding="utf-8"))
        arboles.append(informe["texto"])
        faltas.extend(informe["faltas"])
    return {"texto": "\n\n".join(arboles), "faltas": faltas}


def main():
    """Audit src and scripts and print the docstring tree.

    The command takes no positional arguments. Its help text is this
    module's docstring. Status 0 means every required docstring has prose.
    Status 1 means at least one gap, and each gap is named after the tree.
    The repository root is the parent of the directory that holds this file.

    Returns:
        Process status, 0 when nothing is missing and 1 otherwise.

    Raises:
        SystemExit: The command line contains unexpected arguments.
        OSError: A source file cannot be read.
        SyntaxError: A source file cannot be parsed.
    """
    analizador = argparse.ArgumentParser(description=__doc__)
    analizador.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    raiz = Path(__file__).resolve().parents[1]
    informe = auditar([raiz / "src", raiz / "scripts"], raiz)
    print(informe["texto"])
    for falta in informe["faltas"]:
        print(f"Falta: {falta}")
    return 1 if informe["faltas"] else 0


if __name__ == "__main__":
    sys.exit(main())
