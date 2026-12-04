"""Mide dos envolventes anulares ideales frente a la preforma en Fusion MCP.

Importa el STEP de estudio en un documento temporal y lo cierra sin guardar.
El JSON emitido se registra mediante registrar_apoyos_ciguenal.py. Las
envolventes no representan la apertura, patas o fuerzas de una luneta real.
"""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
sys.path.insert(0, str(ROOT))
from scripts.almacen_datos import digest, load

SOURCE = "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
PREFORMA = "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"


def run(_context):
    """Comprueba las reservas de los apoyos en la preforma y emite sus medidas."""
    reference = load(ROOT / SOURCE, pointer="/export")
    assert reference["path"] == PREFORMA
    sha = hashlib.sha256((ROOT / PREFORMA).read_bytes()).hexdigest()
    assert sha == reference["sha256"]
    app = adsk.core.Application.get()
    old = app.activeDocument
    was_modified = old.isModified
    tmp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        body = root.bRepBodies.item(0)
        assert root.bRepBodies.count == 1 and body.isSolid
        assert body.faces.count == reference["reimport_face_count"] == 145
        assert abs(body.volume * 1000 - reference["reimport_volume_mm3"]) < 0.001
        mgr = adsk.fusion.TemporaryBRepManager.get()
        rings = []
        for center in (-602, -110):
            lo, hi = center - 10, center + 10
            a, b = (
                adsk.core.Point3D.create(lo / 10, 0, 0),
                adsk.core.Point3D.create(hi / 10, 0, 0),
            )
            tool = mgr.createCylinderOrCone(a, 4.5, b, 4.5)
            inner = mgr.createCylinderOrCone(a, 3.45, b, 3.45)
            assert mgr.booleanOperation(
                tool, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            overlap = mgr.copy(tool)
            assert mgr.booleanOperation(
                overlap, body, adsk.fusion.BooleanTypes.IntersectionBooleanType
            )
            touched, errors = [], []
            for i, face in enumerate(body.faces):
                sheet = mgr.copy(face)
                if not mgr.booleanOperation(
                    sheet, tool, adsk.fusion.BooleanTypes.IntersectionBooleanType
                ):
                    errors.append(i)
                elif sheet.faces.count and sheet.area * 100 > 0.0001:
                    geom = face.geometry
                    touched.append(
                        {
                            "import_face_index": i,
                            "type": geom.objectType.split("::")[-1],
                            "area_mm2": sheet.area * 100,
                            "radius_mm": geom.radius * 10
                            if hasattr(geom, "radius")
                            else None,
                            "axis": [geom.axis.x, geom.axis.y, geom.axis.z]
                            if hasattr(geom, "axis")
                            else None,
                        }
                    )
            rings.append(
                {
                    "center_x_mm": center,
                    "x_interval_mm": [lo, hi],
                    "collision_volume_mm3": overlap.volume * 1000
                    if overlap.lumps.count
                    else 0,
                    "collision_lumps": overlap.lumps.count,
                    "surface_contacts": touched,
                    "failed_face_operations": errors,
                }
            )
        result = {
            "scope": "ideal full annuli; no actual lunette design, forces or clamping",
            "phase": "invariant under rotation about X because each annulus is axisymmetric",
            "inner_radius_mm": 34.5,
            "outer_radius_mm": 45,
            "axial_width_mm": 20,
            "ideal_contact_area_mm2": 2 * math.pi * 34.5 * 20,
            "rings": rings,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "step": PREFORMA,
            "step_sha256": sha,
            "preform_face_count": body.faces.count,
            "preform_volume_mm3": body.volume * 1000,
            "fusion_version": app.version,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        tmp.close(False)
    assert old.isModified == was_modified
