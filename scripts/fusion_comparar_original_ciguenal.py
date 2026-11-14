"""Contrasta el cigüeñal original, su preforma y la revisión de estudio en Fusion.

Las operaciones booleanas actúan sobre cuerpos temporales; los STEP de entrada
se importan en documentos temporales y no se modifican.
"""
import hashlib
import json
from pathlib import Path

import adsk.core
import adsk.fusion

CAD = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad")
PATHS = {
    "original": CAD / "Ciguenal.step",
    "estudio": CAD / "estudio/ciguenal-estudio.step",
    "preforma": CAD / "estudio/preforma-ciguenal-estudio.step",
}


def run(_context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    bodies = {}
    metadata = {}
    for name, path in PATHS.items():
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        try:
            root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
            if root.bRepBodies.count != 1:
                raise RuntimeError(f"{name}: se esperaba un cuerpo")
            body = root.bRepBodies.item(0)
            bodies[name] = manager.copy(body)
            torus = []
            for face in body.faces:
                surface = adsk.core.Torus.cast(face.geometry)
                if surface and abs(surface.majorRadius * 10 - 31.5) < 0.05:
                    torus.append([round(surface.origin.x * 10, 3), round(surface.origin.z * 10, 3),
                                  round(surface.minorRadius * 10, 3)])
            metadata[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                              "caras": body.faces.count, "volumen_mm3": body.volume * 1000,
                              "acuerdos": sorted(torus)}
        finally:
            doc.close(False)

    differences = {}
    for first, second in (("original", "estudio"), ("estudio", "original"), ("original", "preforma")):
        result = manager.copy(bodies[first])
        if not manager.booleanOperation(result, bodies[second], adsk.fusion.BooleanTypes.DifferenceBooleanType):
            raise RuntimeError(f"Falló {first} menos {second}")
        regions = []
        for lump in result.lumps:
            box = lump.boundingBox
            regions.append([round(v * 10, 3) for v in (box.minPoint.x, box.minPoint.y, box.minPoint.z,
                                                      box.maxPoint.x, box.maxPoint.y, box.maxPoint.z)])
        differences[f"{first}_menos_{second}"] = {"volumen_mm3": result.volume * 1000,
                                                    "cajas_mm": regions}
    print(json.dumps({"archivos": metadata, "diferencias": differences}, ensure_ascii=False))
