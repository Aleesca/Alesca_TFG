"""Utilidades compartidas de rutas, huellas, serialización y lectura STEP/Fusion."""

import hashlib
import json
from pathlib import Path

import almacen_datos as datos

ROOT = datos.ROOT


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


def unwrap_fusion_output(raw_text):
    """Extrae el JSON de la captura directa o de la respuesta del conector de Fusion."""
    obj = json.loads(raw_text)
    if "result" in obj and "content" in obj["result"]:
        inner = json.loads(obj["result"]["content"][0]["text"])
        if not inner.get("success", True):
            raise RuntimeError(f"Fusion devolvió error: {inner}")
        return json.loads(inner["message"])
    return obj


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
