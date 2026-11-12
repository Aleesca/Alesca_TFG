"""Envolvente ideal de nariz para la cara CIG-02E; ejecutar por MCP Fusion.

La unión de toros representa discos completos de radio de nariz en giro, no
el filo activo de la plaquita ni un programa de torno. No modifica CAD.
"""
import hashlib
import json
from pathlib import Path

import adsk.core
import adsk.fusion

PATH = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\estados-ciguenal-propuesta-A\reserva-local\H4-tras-M3.step")


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    axis = adsk.core.Vector3D.create(1, 0, 0)
    doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(PATH)))
    design = adsk.fusion.Design.cast(app.activeProduct)
    bodies = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1
    ring = manager.createCylinderOrCone(point(-7.6, 0, 0), 5, point(-7.5, 0, 0), 5)
    core = manager.createCylinderOrCone(point(-7.6, 0, 0), 1.7, point(-7.5, 0, 0), 1.7)
    assert manager.booleanOperation(ring, core, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    rows = []
    for stop in [17.8, 17.0]:
        for step in [0.2, 0.1, 0.05]:
            residual = manager.copy(bodies[0])
            assert manager.booleanOperation(residual, ring, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            for n in range(round((34.4 - stop) / step) + 1):
                r = 34.4 - n * step
                torus = manager.createTorus(point((-76 + 0.79375) / 10, 0, 0), axis, r / 10, 0.79375 / 10)
                assert manager.booleanOperation(residual, torus, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            rows.append({"radio_centro_final_mm": stop, "paso_mm": step, "residuo_mm3": residual.volume * 1000})
    cuts = []
    for radius in [17.0, 17.4, 17.6, 17.79375, 17.8]:
        torus = manager.createTorus(point((-76 + 0.79375) / 10, 0, 0), axis, radius / 10, 0.79375 / 10)
        guard = manager.copy(core)
        assert manager.booleanOperation(guard, torus, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        guard_h4 = manager.copy(guard)
        assert manager.booleanOperation(guard_h4, bodies[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
        cuts.append({"radio_centro_mm": radius, "interseccion_R17_mm3": guard.volume * 1000,
                     "interseccion_R17_en_H4_mm3": guard_h4.volume * 1000})
    print(json.dumps({"sha256_H4": hashlib.sha256(PATH.read_bytes()).hexdigest(),
                      "unidades": design.unitsManager.defaultLengthUnits, "cuerpos": len(bodies),
                      "residuos": rows, "intersecciones": cuts,
                      "limite": "Discos ideales completos girados; no identifica filo activo ni comprueba mango, amarre o giro y avance sincronizados."}, ensure_ascii=False))
    doc.close(False)
