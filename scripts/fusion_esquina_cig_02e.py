"""Criba de la esquina cara-cuello CIG-02E; ejecutar mediante MCP Fusion.

El disco ideal en la sección axial no sustituye el barrido del filo real.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
FILES = {
    "objetivo": ROOT / "ciguenal-estudio.step",
    "h4": ROOT / "estados-ciguenal-propuesta-A/reserva-local/H4-tras-M3.step",
}


def run(_context: str):
    app = adsk.core.Application.get()
    point = adsk.core.Point3D.create
    sample_x, sample_r = -75.9, 16.1
    radius = 0.79375
    corner_x, corner_r = -76.0, 16.0
    result = {}
    for name, path in FILES.items():
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        design = adsk.fusion.Design.cast(app.activeProduct)
        bodies = [b for component in design.allComponents for b in component.bRepBodies]
        assert len(bodies) == 1
        result[name] = {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "punto_en_solido": bodies[0].pointContainment(point(sample_x / 10, 0, sample_r / 10)),
        }
        if name == "objetivo":
            nearby = []
            for face in bodies[0].faces:
                box = face.boundingBox
                if (box.minPoint.x * 10 <= -75.99 and box.maxPoint.x * 10 >= -76.01
                        and box.maxPoint.y * 10 < 35 and box.maxPoint.z * 10 < 35):
                    nearby.append({"tipo": face.geometry.objectType,
                                   "x_min_mm": box.minPoint.x * 10,
                                   "x_max_mm": box.maxPoint.x * 10,
                                   "radio_max_aprox_mm": box.maxPoint.z * 10})
            result[name]["caras_cercanas"] = nearby
        doc.close(False)
    assert result["objetivo"]["punto_en_solido"] == adsk.fusion.PointContainment.PointOutsidePointContainment
    assert result["h4"]["punto_en_solido"] == adsk.fusion.PointContainment.PointInsidePointContainment
    nearest_center = (corner_x + radius, corner_r + radius)
    distance = math.hypot(sample_x - nearest_center[0], sample_r - nearest_center[1])
    assert distance > radius
    print(json.dumps({"archivos": result, "punto_x_r_mm": [sample_x, sample_r],
                      "radio_nariz_mm": radius, "centro_tangente_x_r_mm": nearest_center,
                      "distancia_punto_centro_mm": distance,
                      "limite": "Criba de disco completo en sección axial y una posición protegida; no representa el filo activo, otras orientaciones ni demuestra inviabilidad del proceso."}, ensure_ascii=False))
