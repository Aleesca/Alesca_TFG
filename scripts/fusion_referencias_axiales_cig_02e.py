"""Identifica caras axiales candidatas de CIG-02E; ejecutar por MCP Fusion.

Los índices solo identifican esta importación; no validan el contacto del tope.
"""
import hashlib
import json
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
FILES = {
    "h4": (ROOT / "estados-ciguenal-propuesta-A/reserva-local/H4-tras-M3.step", [-658.7, -640.0, 72.0]),
    "objetivo": (ROOT / "ciguenal-estudio.step", [-656.7, -640.0, 70.0]),
}


def run(_context: str):
    app = adsk.core.Application.get()
    result = {}
    for name, (path, stations) in FILES.items():
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        design = adsk.fusion.Design.cast(app.activeProduct)
        bodies = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies) == 1
        found = []
        for index in range(bodies[0].faces.count):
            face = bodies[0].faces.item(index)
            box = face.boundingBox
            if (face.geometry.objectType == "adsk::core::Plane"
                    and abs(box.maxPoint.x - box.minPoint.x) < 1e-6
                    and any(abs(box.minPoint.x * 10 - x) < 0.01 for x in stations)):
                found.append({"indice_importacion": index, "x_mm": box.minPoint.x * 10,
                              "area_mm2": face.area * 100,
                              "caja_yz_mm": [v * 10 for v in (box.minPoint.y, box.minPoint.z,
                                                               box.maxPoint.y, box.maxPoint.z)]})
        assert all(any(abs(row["x_mm"] - x) < 0.01 for row in found) for x in stations)
        result[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "caras": found}
        doc.close(False)
    print(json.dumps({"archivos": result, "distancia_nominal_B0_a_nariz_final_mm": 728.7,
                      "distancia_nominal_B_a_nariz_final_mm": 726.7,
                      "limite": "Caras y distancias nominales; no identifica tolerancia, contacto, rigidez, accesibilidad ni transmisión de par."}, ensure_ascii=False))
