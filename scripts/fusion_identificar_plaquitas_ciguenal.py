"""Comparar geometrías CUT del portaherramientas y DCMT 08 independiente.

Ejecutar en Fusion por MCP como script. Importa y cierra documentos temporales.
Los radios de las caras cónicas identifican la geometría CAD, no el montaje.
"""

import json
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
FOLDER = ROOT / "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"


def run(_context):
    app = adsk.core.Application.get()
    cases = [
        ("SDJCR-2020K07-fabricante.stp", "CUT"),
        ("DCMT-070208-PM-4335-fabricante.stp", "IsoTurningInsert"),
    ]
    result = []
    for filename, component in cases:
        doc = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(FOLDER / filename))
        )
        try:
            design = adsk.fusion.Design.cast(app.activeProduct)
            bodies = [
                body
                for item in design.allComponents
                if item.name == component
                for body in item.bRepBodies
            ]
            assert len(bodies) == 1
            radii = sorted(
                {
                    round(face.geometry.radius * 10, 6)
                    for face in bodies[0].faces
                    if face.geometry.objectType == adsk.core.Cone.classType()
                }
            )
            result.append(
                {
                    "archivo": filename,
                    "componente": component,
                    "radios_conicos_mm": radii,
                    "volumen_mm3": bodies[0].volume * 1000,
                }
            )
        finally:
            doc.close(False)
    print(json.dumps(result, ensure_ascii=False))
