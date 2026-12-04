"""Compara diez cilindros ideales Ø10 con el acabado y la preforma en Fusion.

Ejecutar en Fusion MCP como script. Se importa la preforma a un documento
temporal que se cierra sin guardar. Capturar el JSON y registrarlo con
registrar_taladros_brida.py. La prueba no representa broca ni portabroca.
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
ORIGINAL = "data/cad/Ciguenal.step"
PREFORMA = "data/cad/estudio/preforma-ciguenal-estudio.step"
HOLES = [1, 4, 5, 6, 7, 8, 9, 10, 11, 12]


def run(_context):
    """Contrasta los taladros de brida y la envolvente de la herramienta en Fusion."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    reference = load(ROOT / SOURCE, pointer="/faces")
    assert len(reference) == body.faces.count == 176
    faces = [body.faces.item(i) for i in range(body.faces.count)]
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(faces, reference, strict=False):
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    mgr = adsk.fusion.TemporaryBRepManager.get()
    op = adsk.fusion.BooleanTypes.IntersectionBooleanType
    original = mgr.copy(body)
    was_modified = doc.isModified
    reference_holes = []
    for index in HOLES:
        face = faces[index]
        g = face.geometry
        assert g.objectType.endswith("Cylinder") and abs(abs(g.axis.x) - 1) < 1e-9
        assert abs(g.radius * 10 - 5) < 1e-6
        assert abs(face.boundingBox.minPoint.x * 10 + 656.7) < 1e-5
        assert abs(face.boundingBox.maxPoint.x * 10 + 640) < 1e-5
        reference_holes.append((index, g.origin.y, g.origin.z))
    temp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = root.bRepBodies.item(0)
        assert root.bRepBodies.count == 1 and preform.faces.count == 133
        rows = []
        for index, y, z in reference_holes:
            tool = mgr.createCylinderOrCone(
                adsk.core.Point3D.create(-66.17, y, z),
                0.5,
                adsk.core.Point3D.create(-63.5, y, z),
                0.5,
            )
            volumes = {}
            for name, stock in (("finished", original), ("preform", preform)):
                intersection = mgr.copy(tool)
                assert mgr.booleanOperation(intersection, stock, op)
                volumes[name] = (
                    intersection.volume * 1000 if intersection.lumps.count else 0
                )
            touched, errors = [], []
            for j, face in enumerate(faces):
                sheet = mgr.copy(face)
                if not mgr.booleanOperation(sheet, tool, op):
                    errors.append(f"F{j:03d}")
                elif sheet.faces.count and sheet.area * 100 > 0.0001:
                    touched.append({"face": f"F{j:03d}", "area_mm2": sheet.area * 100})
            preform_faces = []
            for j, face in enumerate(preform.faces):
                sheet = mgr.copy(face)
                assert mgr.booleanOperation(sheet, tool, op)
                if sheet.faces.count and sheet.area * 100 > 0.0001:
                    preform_faces.append(
                        {
                            "index": j,
                            "type": face.geometry.objectType.split("::")[-1],
                            "area_mm2": sheet.area * 100,
                        }
                    )
            rows.append(
                {
                    "face": f"F{index:03d}",
                    "center_yz_mm": [y * 10, z * 10],
                    "center_radius_mm": math.hypot(y, z) * 10,
                    "finished_intersection_mm3": volumes["finished"],
                    "preform_intersection_mm3": volumes["preform"],
                    "finished_face_intersections": touched,
                    "failed_face_booleans": errors,
                    "preform_face_intersections": preform_faces,
                }
            )
        angles = sorted(
            math.degrees(math.atan2(z, y)) % 360 for _, y, z in reference_holes
        )
        gaps = [(angles[(i + 1) % 10] - angles[i]) % 360 for i in range(10)]
        result = {
            "scope": "finite ideal cylinder; no drill point, motion, holder or tolerances",
            "direction": [1, 0, 0],
            "diameter_mm": 10,
            "x_start_mm": -661.7,
            "x_end_mm": -635,
            "finished_face_x_mm": [-656.7, -640],
            "angular_gaps_deg": gaps,
            "rows": rows,
            "document_id": doc.dataFile.id,
            "version": doc.dataFile.versionNumber,
            "body": body.name,
            "fusion_version": app.version,
            "face_count": len(reference),
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "step_sha256": {
                p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                for p in (ORIGINAL, PREFORMA)
            },
            "preform_face_count": preform.faces.count,
            "preform_volume_mm3": preform.volume * 1000,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        temp.close(False)
    assert doc.isModified == was_modified
