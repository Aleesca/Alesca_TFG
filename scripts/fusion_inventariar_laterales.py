"""Contornos de los planos laterales y sondeos de fresa plana mediante MCP Fusion.

Identifica caras por geometría, sin reutilizar índices de otra importación.
Los sondeos discretos no acreditan una trayectoria continua.
"""
import json
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def run(_context: str):
    app = adsk.core.Application.get()
    path=ROOT / "data/cad/estudio/culata-radios-estudio.f3d"
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
    design=adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    body=[b for c in design.allComponents for b in c.bRepBodies][0]
    assert body.faces.count==817 and abs(body.volume*1000-5335771.687254947)<0.1
    result=[]
    probes=[]
    tm=adsk.fusion.TemporaryBRepManager.get()
    for face in body.faces:
        plane=adsk.core.Plane.cast(face.geometry)
        if not plane or abs(abs(plane.origin.y*10)-90)>0.0001 or abs(plane.normal.y)<0.9999:
            continue
        loops=[]
        for loop in face.loops:
            edges=[]
            for edge in loop.edges:
                bb=edge.boundingBox
                adj=[]
                for f in edge.faces:
                    if f==face: continue
                    g=f.geometry
                    adj.append({"tipo":g.objectType,"radio_mm":g.radius*10 if hasattr(g,"radius") else None})
                edges.append({"longitud_mm":edge.length*10,"caja_mm":[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]],"tipo":edge.geometry.objectType,"adyacentes":adj})
            loops.append({"exterior":loop.isOuter,"aristas":edges})
        result.append({"y_mm":plane.origin.y*10,"area_mm2":face.area*100,"loops":loops})

    for side in (-1,1):
        for label,x,z in (("interior",-300,55),("inferior",-300,7.5),("izquierdo",-563.918878305483,30),("esquina",-566.418878305483+2.5/(2**0.5),5+2.5/(2**0.5))):
            p=adsk.core.Point3D.create(x/10,side*90.001/10,z/10)
            q=adsk.core.Point3D.create(x/10,side*125.001/10,z/10)
            probe=tm.createCylinderOrCone(p,0.25,q,0.25)
            assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            probes.append({"lado":side,"caso":label,"centro_mm":[x,side*90.001,z],"volumen_interseccion_mm3":probe.volume*1000 if probe.faces.count else 0,"caras":probe.faces.count})
    print(json.dumps({"planos":result,"pruebas_fresa_plana_normal":probes}))
    doc.close(False)
