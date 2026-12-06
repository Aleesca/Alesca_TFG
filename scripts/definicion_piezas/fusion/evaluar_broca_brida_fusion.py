"""Comprueba una broca y un portabroca supuesto en diez ejes de brida.

Ejecutar en Fusion MCP como script: importa la preforma a documento temporal
y lo cierra sin guardar. Registrar el JSON con registrar_broca_brida.py.
El soporte es un cilindro supuesto, no un conjunto comercial seleccionado.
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
    """Mide intersecciones del conjunto de broca y soporte en los ejes de brida."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    refs = load(ROOT / SOURCE, pointer="/faces")
    assert len(refs) == body.faces.count == 176
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(body.faces, refs, strict=False):
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    axes = []
    for i in HOLES:
        face = body.faces.item(i)
        geometry = face.geometry
        assert geometry.objectType.endswith("Cylinder")
        assert (
            abs(geometry.radius * 10 - 5) < 1e-6
            and abs(abs(geometry.axis.x) - 1) < 1e-9
        )
        assert abs(face.boundingBox.minPoint.x * 10 + 656.7) < 1e-5
        assert abs(face.boundingBox.maxPoint.x * 10 + 640) < 1e-5
        axes.append((i, geometry.origin.y, geometry.origin.z))
    mgr = adsk.fusion.TemporaryBRepManager.get()
    finished = mgr.copy(body)
    was_modified = doc.isModified
    point_length = 5 / math.tan(math.radians(135 / 2))
    x_tip = -640 + 1 + point_length
    x_full_diameter = x_tip - point_length
    x_holder_front = x_tip - 43
    initial_tip = -659.7
    holder_length = 30
    temp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = root.bRepBodies.item(0)
        assert root.bRepBodies.count == 1 and preform.faces.count == 133
        assert abs(preform.boundingBox.minPoint.x * 10 - initial_tip) < 1e-6
        intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType

        def volume(tool, stock):
            item = mgr.copy(tool)
            assert mgr.booleanOperation(item, stock, intersection)
            return item.volume * 1000 if item.lumps.count else 0

        rows = []
        for i, y, z in axes:

            def p(x, y=y, z=z):
                return adsk.core.Point3D.create(x / 10, y, z)

            cone = mgr.createCylinderOrCone(p(x_full_diameter), 0.5, p(x_tip), 0)
            drill = mgr.createCylinderOrCone(
                p(x_holder_front), 0.5, p(x_full_diameter), 0.5
            )
            assert mgr.booleanOperation(
                drill, cone, adsk.fusion.BooleanTypes.UnionBooleanType
            )
            holder = mgr.createCylinderOrCone(
                p(x_holder_front - holder_length), 1, p(x_holder_front), 1
            )
            swept_holder = mgr.createCylinderOrCone(
                p(initial_tip - 43 - holder_length), 1, p(x_holder_front), 1
            )
            rows.append(
                {
                    "face": f"F{i:03d}",
                    "center_yz_mm": [y * 10, z * 10],
                    "drill_preform_intersection_mm3": volume(drill, preform),
                    "drill_finished_intersection_mm3": volume(drill, finished),
                    "holder_preform_intersection_mm3": volume(holder, preform),
                    "holder_swept_preform_intersection_mm3": volume(
                        swept_holder, preform
                    ),
                }
            )
        result = {
            "scope": "ideal coaxial tool and 30 mm holder; excludes machine and fixtures",
            "drill": "AQRVDS nominal cutting geometry",
            "diameter_mm": 10,
            "tip_angle_deg": 135,
            "tip_length_mm": point_length,
            "cutting_length_tip_to_holder_mm": 43,
            "holder_diameter_mm": 20,
            "holder_length_mm": holder_length,
            "initial_tip_x_mm": initial_tip,
            "final_tip_x_mm": x_tip,
            "full_diameter_x_mm": x_full_diameter,
            "finished_exit_x_mm": -640,
            "full_diameter_overtravel_mm": 1,
            "axial_feed_mm": x_tip - initial_tip,
            "holder_front_x_mm": x_holder_front,
            "front_axial_clearance_to_preform_mm": initial_tip - x_holder_front,
            "rows": rows,
            "document_id": doc.dataFile.id,
            "version": doc.dataFile.versionNumber,
            "body": body.name,
            "fusion_version": app.version,
            "face_count": len(refs),
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "step_sha256": {
                path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                for path in (ORIGINAL, PREFORMA)
            },
            "preform_face_count": preform.faces.count,
            "preform_volume_mm3": preform.volume * 1000,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        temp.close(False)
    assert doc.isModified == was_modified
