"""Criba de envolvente de corona anular contra H0; ejecutar mediante MCP Fusion."""

import json
from pathlib import Path

import adsk.core
import adsk.fusion


def run(_context: str):
    path = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\estados-ciguenal-propuesta-A\reserva-local\H0-entrada-CIG-02M.step")
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    document = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
    design = adsk.fusion.Design.cast(app.activeProduct)
    bodies = [b for c in design.allComponents for b in c.bRepBodies if b.isSolid]
    ring = manager.createCylinderOrCone(point(-67.37, 0, 0), 7.2, point(-65.87, 0, 0), 7.2)
    core = manager.createCylinderOrCone(point(-67.38, 0, 0), 3.6, point(-65.86, 0, 0), 3.6)
    assert manager.booleanOperation(ring, core, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    intersections = []
    for body in bodies:
        copy = manager.copy(ring)
        assert manager.booleanOperation(copy, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        intersections.append(copy.volume * 1000)
    print(json.dumps({"intersecciones_mm3": intersections, "limite": "Solo anillo liso y H0 nominal; sin dientes, tornillos, plato, mordazas, montaje ni tolerancias."}))
    document.close(False)
