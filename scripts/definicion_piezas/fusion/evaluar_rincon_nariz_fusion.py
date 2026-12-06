"""Intersección de una herramienta ideal estática en el rincón de la nariz.

Ejecutar en Fusion MCP como script (importa la preforma a un documento
temporal y lo cierra sin guardar). Capturar el JSON y registrarlo con
registrar_rincon_nariz.py. El inserto representa volumen cortante; el
soporte es no cortante. El estado intermedio sustrae un anillo ideal; no se
simulan giro, entrada, salida ni las trayectorias necesarias para obtenerlo.
"""

import hashlib
import json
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
BOXES = {
    "inserto_cortante": [[-76, -1, 16], [-73, 1, 19]],
    "soporte_no_cortante": [[-76, -1, 19], [-73, 1, 29]],
}


def run(_context):
    """Contrasta el acceso de herramienta a la transición de nariz del modelo."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(app.activeProduct)
    body = design.rootComponent.bRepBodies.item(0)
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
    mgr = adsk.fusion.TemporaryBRepManager.get()
    original = mgr.copy(body)
    was_modified = doc.isModified

    def make_box(bounds):
        lo, hi = bounds
        center = adsk.core.Point3D.create(*[(lo[i] + hi[i]) / 20 for i in range(3)])
        oriented = adsk.core.OrientedBoundingBox3D.create(
            center,
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            (hi[0] - lo[0]) / 10,
            (hi[1] - lo[1]) / 10,
            (hi[2] - lo[2]) / 10,
        )
        return mgr.createBox(oriented)

    def volume_intersection(tool, stock):
        item = mgr.copy(tool)
        assert mgr.booleanOperation(
            item, stock, adsk.fusion.BooleanTypes.IntersectionBooleanType
        )
        return item.volume * 1000 if item.lumps.count else 0

    def axis_point(x_mm):
        return adsk.core.Point3D.create(x_mm / 10, 0, 0)

    ring = mgr.createCylinderOrCone(axis_point(-76), 3, axis_point(-75), 3)
    inner = mgr.createCylinderOrCone(axis_point(-76), 1.8, axis_point(-75), 1.8)
    assert mgr.booleanOperation(
        ring, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )

    pre_doc = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = root.bRepBodies.item(0)
        assert root.bRepBodies.count == 1 and preform.faces.count == 133
        intermediate = mgr.copy(preform)
        assert mgr.booleanOperation(
            intermediate, ring, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        rows = []
        for name, bounds in BOXES.items():
            tool = make_box(bounds)
            rows.append(
                {
                    "element": name,
                    "bbox_mm": bounds,
                    "preform_intersection_mm3": volume_intersection(tool, preform),
                    "intermediate_intersection_mm3": volume_intersection(
                        tool, intermediate
                    ),
                    "finished_intersection_mm3": volume_intersection(tool, original),
                }
            )
        result = {
            "scope": "single static tool position; no rotation or cutting trajectory simulated",
            "corner_point_mm": [-76, 0, 16],
            "elements": rows,
            "preparation": {
                "type": "ideal annular subtraction",
                "x_min_mm": -76,
                "x_max_mm": -75,
                "inner_radius_mm": 18,
                "outer_radius_mm": 30,
                "removed_from_preform_mm3": (preform.volume - intermediate.volume)
                * 1000,
                "finished_intersection_mm3": volume_intersection(ring, original),
            },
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
                p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                for p in (ORIGINAL, PREFORMA)
            },
            "preform_face_count": preform.faces.count,
            "preform_volume_mm3": preform.volume * 1000,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        pre_doc.close(False)
    assert doc.isModified == was_modified
