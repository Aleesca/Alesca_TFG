"""Residuo local ideal tras un cilindro Ø5 tangente a dos paredes.

Ejecutar con MCP Fusion; no modifica originales ni genera CAM.
"""
import json
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def box(low, high):
    bounds = adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(*[(a + b) / 20 for a, b in zip(low, high)]),
        adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        *[(high[i] - low[i]) / 10 for i in range(3)],
    )
    return adsk.fusion.TemporaryBRepManager.get().createBox(bounds)



def run(_context: str):
    app=adsk.core.Application.get()
    tm=adsk.fusion.TemporaryBRepManager.get()
    bodies=[]
    for filename in ("preforma-culata-estudio.f3d","culata-radios-estudio.f3d"):
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/"data/cad/estudio"/filename)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        found=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1
        body=found[0]
        expected_faces,expected_volume=(791,5882129.18477822) if not bodies else (817,5335771.687254947)
        assert body.faces.count==expected_faces and abs(body.volume*1000-expected_volume)<0.1
        bodies.append(tm.copy(body))
        doc.close(False)
    out=[]
    for side in (-1,1):
        x=-566.418878305483
        z=5
        low=[x,90 if side==1 else -92,z]
        high=[x+2.5,92 if side==1 else -90,z+2.5]
        reserve=box(low,high)
        assert tm.booleanOperation(reserve,bodies[0],adsk.fusion.BooleanTypes.IntersectionBooleanType)
        assert tm.booleanOperation(reserve,bodies[1],adsk.fusion.BooleanTypes.DifferenceBooleanType)
        initial=reserve.volume*1000
        p=adsk.core.Point3D.create((x+2.5)/10,side*90/10,(z+2.5)/10)
        q=adsk.core.Point3D.create((x+2.5)/10,side*92/10,(z+2.5)/10)
        cylinder=tm.createCylinderOrCone(p,0.25,q,0.25)
        assert tm.booleanOperation(reserve,cylinder,adsk.fusion.BooleanTypes.DifferenceBooleanType)
        out.append({"lado":side,"caja_mm":[low,high],"reserva_local_mm3":initial,"residuo_tras_cilindro_tangente_mm3":reserve.volume*1000})
    print(json.dumps(out))
