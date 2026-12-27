"""Utilidades compartidas de rutas, huellas, serialización y lectura STEP."""

import hashlib
from pathlib import Path

import almacen_datos as datos

ROOT = datos.ROOT
ENTREGA_TAPA = ROOT / "data/cad/CAD - Piezas/Tapa Culata.step"
PREFORMA_TAPA = ROOT / "data/cad/estudio/preforma-tapa-culata-estudio.step"


def sha256_path(path):
    """Calcula el SHA-256 de un archivo físico."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_json(path, data, *, suffix=""):
    """Guarda un documento JSON en el almacén canónico con formato uniforme."""
    datos.save(
        path,
        data,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix=suffix,
    )


def cargar_solido_step(ruta):
    """Carga un archivo STEP en milímetros mediante OpenCascade y devuelve la forma raíz."""
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader

    lector = STEPControl_Reader()
    if lector.ReadFile(str(ruta)) != IFSelect_RetDone:
        raise RuntimeError(f"No se pudo leer {ruta}")
    lector.SetSystemLengthUnit(1.0)
    if not lector.TransferRoot(1):
        raise RuntimeError(f"No se pudo transferir {ruta}")
    return lector.Shape(1)


def area_cara_mm2(cara):
    """Calcula el área superficial de una cara BRep en mm²."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps

    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(cara, props, 1e-4)
    return float(props.Mass())


def p95(valores):
    """Percentil 95 por rango, sin interpolar; 0 si no hay valores."""
    valores = sorted(valores)
    return valores[int(0.95 * (len(valores) - 1))] if valores else 0.0


def media(valores):
    """Media aritmética; 0 si no hay valores."""
    return sum(valores) / len(valores) if valores else 0.0
