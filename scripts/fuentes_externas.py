"""Localiza los PDF de origen retirados de Git en el almacén externo.

Los registros conservan su ruta de repositorio para mantener la trazabilidad.
La huella se calcula sobre el original, que vive en la carpeta de su cuaderno
temático. Si el archivo sigue en el repositorio, se usa esa copia.
"""

import sys
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path(".local/fuentes.json")
# Ubicación conservada para las instalaciones de Linux.
ALMACENES = {
    "linux": Path.home() / "Documents" / "00_TFG_Fuentes",
}


def ruta_almacen(root=None):
    """Elige el almacén de esta copia o la carpeta conocida del sistema."""
    root = ROOT if root is None else Path(root)
    config = root / CONFIG
    if _datos_sqlite.is_file(config):
        data = _datos_sqlite.load(config)
        raw = data.get("almacen")
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("La configuración local no indica el almacén.")
        return Path(raw).expanduser().resolve()
    known = (
        root.parent / "00_TFG_Fuentes"
        if sys.platform == "win32"
        else ALMACENES.get(sys.platform)
    )
    if known is not None and known.is_dir():
        return known.resolve()
    raise FileNotFoundError(
        "No hay almacén externo para este sistema. Configúrelo con "
        "scripts/fuentes.ps1 iniciar --almacen RUTA o "
        "bash scripts/fuentes.sh iniciar --almacen RUTA."
    )


def ruta_fuente(relative):
    """Devuelve el original de una fuente: en el repositorio o en su cuaderno."""
    path = Path(relative)
    local = path if path.is_absolute() else ROOT / path
    if _datos_sqlite.is_file(local):
        return _datos_sqlite.physical_path(local)
    try:
        storage = ruta_almacen(ROOT)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"No se localiza {relative}. {exc}") from exc
    matches = [
        p for p in (storage / "entrada").rglob(path.name) if _datos_sqlite.is_file(p)
    ]
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Original no localizado o ambiguo en el almacén externo: {relative}"
        )
    return matches[0]
