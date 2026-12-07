"""Detecta rutas obsoletas y omisiones en los índices del repositorio."""

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("carpeta", ["docs", "scripts", "tests"])
def test_indices_apuntan_a_rutas_existentes_y_cubren_el_contenido(carpeta):
    indice = ROOT / carpeta / "README.md"
    destinos = set()
    for enlace in re.findall(r"\]\(([^)]+)\)", indice.read_text(encoding="utf-8")):
        url = urlsplit(enlace)
        if not url.scheme and not url.netloc and url.path:
            destinos.add((indice.parent / unquote(url.path)).resolve())

    assert not {ruta for ruta in destinos if not ruta.exists()}

    if carpeta == "docs":
        esperados = set(indice.parent.glob("*.md")) - {indice}
        esperados.update(indice.parent.glob("*.html"))
    elif carpeta == "scripts":
        esperados = {
            ruta for ruta in indice.parent.rglob("*.py") if not ruta.name.startswith("_")
        }
    else:
        esperados = set(indice.parent.rglob("test_*.py"))

    assert not esperados - destinos
