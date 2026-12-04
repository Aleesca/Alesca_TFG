"""Apoyo ideal F139 antes y después de un desbaste geométrico en Fusion MCP.

El STEP se importa temporalmente y se cierra sin guardar. El JSON emitido se
registra con registrar_apoyo_central.py. No representa luneta ni herramienta
real, trayectoria de desbaste, fuerzas o elementos de amarre.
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

SOURCE = "data/definicion-piezas/resultados/ciguenal-fusion.json"
STOCK_DATA = "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
PREFORMA = "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"


def run(_context):
    """Contrasta la preparación del apoyo central en la sesión de Fusion."""
    app = adsk.core.Application.get()
    old = app.activeDocument
    original = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(
        0
    )
    assert old.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert old.dataFile.versionNumber == 1 and original.name == "Cuerpo1"
    refs = load(ROOT / SOURCE, pointer="/faces")
    assert len(refs) == original.faces.count == 176
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(original.faces, refs, strict=False):
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    target = original.faces.item(139)
    assert target.geometry.objectType.endswith("Cylinder")
    assert abs(target.geometry.radius * 10 - 32) < 1e-6
    assert (
        target.boundingBox.minPoint.x * 10 < -365
        and target.boundingBox.maxPoint.x * 10 > -345
    )
    reference = load(ROOT / STOCK_DATA, pointer="/export")
    step_hash = hashlib.sha256((ROOT / PREFORMA).read_bytes()).hexdigest()
    assert reference["path"] == PREFORMA and reference["sha256"] == step_hash
    mgr = adsk.fusion.TemporaryBRepManager.get()
    objective = mgr.copy(original)
    was_modified = old.isModified
    tmp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = root.bRepBodies.item(0)
        assert (
            root.bRepBodies.count == 1
            and preform.faces.count == reference["reimport_face_count"]
        )
        assert abs(preform.volume * 1000 - reference["reimport_volume_mm3"]) < 0.001
        intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
        difference = adsk.fusion.BooleanTypes.DifferenceBooleanType

        def annulus(x1, x2, inner, outer):
            a, b = (
                adsk.core.Point3D.create(x1 / 10, 0, 0),
                adsk.core.Point3D.create(x2 / 10, 0, 0),
            )
            tool = mgr.createCylinderOrCone(a, outer / 10, b, outer / 10)
            hole = mgr.createCylinderOrCone(a, inner / 10, b, inner / 10)
            assert mgr.booleanOperation(tool, hole, difference)
            return tool

        def intersection_volume(first, second):
            body = mgr.copy(first)
            assert mgr.booleanOperation(body, second, intersection)
            return {
                "volume_mm3": body.volume * 1000 if body.lumps.count else 0,
                "lumps": body.lumps.count,
            }

        def support(tool, stock):
            volume = intersection_volume(tool, stock)
            contacts, errors = [], []
            for i, face in enumerate(stock.faces):
                sheet = mgr.copy(face)
                if not mgr.booleanOperation(sheet, tool, intersection):
                    errors.append(i)
                elif sheet.faces.count and sheet.area * 100 > 0.0001:
                    geometry = face.geometry
                    contacts.append(
                        {
                            "temporary_face_index": i,
                            "type": geometry.objectType.split("::")[-1],
                            "radius_mm": geometry.radius * 10
                            if hasattr(geometry, "radius")
                            else None,
                            "area_mm2": sheet.area * 100,
                        }
                    )
            return {"intersection": volume, "contacts": contacts, "errors": errors}

        before = support(annulus(-365, -345, 34.5, 45), preform)
        cutting_volume = annulus(-365, -345, 32.3, 34.5)
        cutting_vs_objective = intersection_volume(cutting_volume, objective)
        intermediate = mgr.copy(preform)
        assert mgr.booleanOperation(intermediate, cutting_volume, difference)
        objective_remainder = mgr.copy(objective)
        assert mgr.booleanOperation(objective_remainder, intermediate, difference)
        after = support(annulus(-364, -346, 32.3, 45), intermediate)
        result = {
            "scope": "ideal axisymmetric surfaces; no real holder, clamping or machining trajectory",
            "phase": "invariant under rotation about X because both annuli are axisymmetric",
            "reference_face": "F139",
            "initial_support": {
                "x_mm": [-365, -345],
                "radii_mm": [34.5, 45],
                "test": before,
            },
            "ideal_roughing": {
                "x_mm": [-365, -345],
                "radii_mm": [32.3, 34.5],
                "removed_mm3": (preform.volume - intermediate.volume) * 1000,
                "cut_intersection_objective": cutting_vs_objective,
                "objective_minus_intermediate_mm3": objective_remainder.volume * 1000
                if objective_remainder.lumps.count
                else 0,
                "objective_minus_intermediate_lumps": objective_remainder.lumps.count,
            },
            "intermediate_support": {
                "x_mm": [-364, -346],
                "radii_mm": [32.3, 45],
                "axial_clearance_each_side_mm": 1,
                "test": after,
            },
            "expected_contact_areas_mm2": [
                2 * math.pi * 34.5 * 20,
                2 * math.pi * 32.3 * 18,
            ],
            "preform_volume_mm3": preform.volume * 1000,
            "intermediate_volume_mm3": intermediate.volume * 1000,
            "document_id": old.dataFile.id,
            "version": old.dataFile.versionNumber,
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "face_count": len(refs),
            "preform_face_count": preform.faces.count,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "stock_data": STOCK_DATA,
            "stock_data_sha256": digest(ROOT / STOCK_DATA),
            "step": PREFORMA,
            "step_sha256": step_hash,
            "fusion_version": app.version,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        tmp.close(False)
    assert old.isModified == was_modified
