"""Medir la franja exterior del labio de H4 mediante MCP Fusion.

La intersección es geométrica y no representa una trayectoria ni viruta.
Ejecutar con featureType=script; no guarda el documento importado.
"""

import hashlib
import json
from pathlib import Path

import adsk.core
import adsk.fusion


def run(_context: str):
    path = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\estados-ciguenal-propuesta-A\reserva-local\H4-tras-M3.step")
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(path))
    )
    design = adsk.fusion.Design.cast(app.activeProduct)
    bodies = [b for component in design.allComponents for b in component.bRepBodies]
    assert len(bodies) == 1
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    # La API trabaja en cm: X=[-76,-75] mm y cilindro interior R=17 mm.
    outer = manager.createCylinderOrCone(point(-7.6, 0, 0), 5, point(-7.5, 0, 0), 5)
    inner = manager.createCylinderOrCone(point(-7.6, 0, 0), 1.7, point(-7.5, 0, 0), 1.7)
    assert manager.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    assert manager.booleanOperation(outer, bodies[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
    print(json.dumps({
        "archivo": str(path),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "unidades_documento": design.unitsManager.defaultLengthUnits,
        "cuerpos": len(bodies),
        "region": "H4 intersección X=[-76,-75] mm, 17<R<50 mm",
        "volumen_mm3": outer.volume * 1000,
        "solidos": outer.lumps.count,
        "limite": "Franja geométrica; no representa filo, barrido, colisión ni retirada efectiva.",
    }, ensure_ascii=False))
    doc.close(False)
