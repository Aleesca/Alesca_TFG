"""Localiza los PDF de origen retirados de Git en el almacén externo.

Los registros conservan su ruta de repositorio para mantener la trazabilidad.
La huella se calcula sobre el original, que vive en la carpeta de su cuaderno
temático. Si el archivo sigue en el repositorio, se usa esa copia.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path(".local/fuentes.json")


def ruta_fuente(relative):
    """Devuelve el original de una fuente: en el repositorio o en su cuaderno."""
    path = Path(relative)
    local = path if path.is_absolute() else ROOT / path
    if local.is_file():
        return local
    config = ROOT / CONFIG
    if not config.exists():
        raise FileNotFoundError(
            f"No se localiza {relative}. Configure el almacén externo con "
            "scripts/fuentes.ps1 iniciar --almacen RUTA."
        )
    storage = Path(json.loads(config.read_text(encoding="utf-8"))["almacen"])
    matches = [p for p in (storage / "entrada").rglob(path.name) if p.is_file()]
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Original no localizado o ambiguo en el almacén externo: {relative}"
        )
    return matches[0]
