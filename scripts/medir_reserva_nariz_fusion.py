"""Muestrea reservas normales de cono y hombro en Fusion MCP.

Ejecutar el contenido con fusion_mcp_execute en modo script; importa la
preforma a un documento temporal y lo cierra sin guardar. Capturar el JSON
emitido y registrarlo con registrar_reserva_nariz.py. Las distancias de la
API de Fusion, en centímetros, se expresan en milímetros en el resultado.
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
PREFORMA = "data/cad/estudio/preforma-ciguenal-estudio.step"
ORIGINAL = "data/cad/Ciguenal.step"


def run(_context):
    """Muestrea en Fusion la distancia de salida a lo largo de normales de la nariz."""
    app = adsk.core.Application.get()
    original_doc = app.activeDocument
    design = adsk.fusion.Design.cast(app.activeProduct)
    original = design.rootComponent.bRepBodies.item(0)
    assert (
        original_doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    )
    assert original_doc.dataFile.versionNumber == 1 and original.name == "Cuerpo1"
    reference = load(ROOT / SOURCE, pointer="/faces")
    assert len(reference) == original.faces.count == 176
    max_area, max_box = 0.0, 0.0
    for i, ref in enumerate(reference):
        face = original.faces.item(i)
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    samples = []
    for x in [-77.99, -77.75, -77.5, -77.0, -76.5, -76.25, -76.01]:
        radius = -x - 46.0
        for k in range(8):
            angle = k * math.pi / 4
            p = adsk.core.Point3D.create(
                x / 10, radius * math.cos(angle) / 10, radius * math.sin(angle) / 10
            )
            n = adsk.core.Vector3D.create(
                1 / math.sqrt(2),
                math.cos(angle) / math.sqrt(2),
                math.sin(angle) / math.sqrt(2),
            )
            samples.append(("F067", x, radius, k, p, n))
    for radius in [16.01, 16.1, 17.0, 17.99, 18.01, 20.0, 25.0, 29.99]:
        for k in range(8):
            angle = k * math.pi / 4
            p = adsk.core.Point3D.create(
                -7.6, radius * math.cos(angle) / 10, radius * math.sin(angle) / 10
            )
            samples.append(
                ("F068", -76.0, radius, k, p, adsk.core.Vector3D.create(1, 0, 0))
            )
    for face_id, _x, _r, _k, point, normal in samples:
        face = original.faces.item(int(face_id[1:]))
        assert face.isPointOnFace(point, 1e-6)
        ok, actual = face.evaluator.getNormalAtPoint(point)
        assert ok and actual.dotProduct(normal) > 0.999999
    hashes = {
        path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for path in (ORIGINAL, PREFORMA)
    }
    was_modified = original_doc.isModified
    temp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        component = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        body = component.bRepBodies.item(0)
        assert component.bRepBodies.count == 1 and body.faces.count == 133
        measurements = []
        for face_id, x, radius, k, point, normal in samples:
            hit_points = adsk.core.ObjectCollection.create()
            hits = component.findBRepUsingRay(
                point,
                normal,
                adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
                1e-6,
                False,
                hit_points,
            )
            assert hits.count == hit_points.count and hits.count
            distance = min(point.distanceTo(p) * 10 for p in hit_points)
            assert distance > 0.001

            # 0,0001 mm antes/después de la primera salida; no se muestrean aristas.
            def shifted(distance_mm, point=point, normal=normal):
                return adsk.core.Point3D.create(
                    point.x + normal.x * distance_mm / 10,
                    point.y + normal.y * distance_mm / 10,
                    point.z + normal.z * distance_mm / 10,
                )

            inside = adsk.fusion.PointContainment.PointInsidePointContainment
            outside = adsk.fusion.PointContainment.PointOutsidePointContainment
            assert body.pointContainment(shifted(0.0001)) == inside
            assert body.pointContainment(shifted(distance - 0.0001)) == inside
            assert body.pointContainment(shifted(distance + 0.0001)) == outside
            measurements.append(
                {
                    "face": face_id,
                    "x_mm": x,
                    "radius_mm": radius,
                    "angle_deg": k * 45,
                    "normal_distance_mm": distance,
                }
            )
        result = {
            "method": "first outward normal ray exit from nominal preform",
            "scope": "point samples, not a global minimum or supply allowance",
            "document_id": original_doc.dataFile.id,
            "version": original_doc.dataFile.versionNumber,
            "fusion_version": app.version,
            "body": original.name,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "file_sha256": hashes,
            "reference_face_count": len(reference),
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "identity_area_threshold_mm2": 0.001,
            "identity_bbox_threshold_mm": 0.001,
            "point_tolerance_mm": 1e-5,
            "ray_tolerance_mm": 1e-5,
            "preform_face_count": body.faces.count,
            "preform_volume_mm3": body.volume * 1000,
            "samples": measurements,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        temp.close(False)
    assert original_doc.isModified == was_modified
