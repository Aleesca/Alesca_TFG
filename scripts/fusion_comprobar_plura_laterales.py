"""Sondeos del modelo básico GTC de la Plura comercial; ejecutar mediante MCP Fusion.

No incluye pinza ni husillo; posiciones discretas, sin trayectoria CAM.
"""
import adsk.core, adsk.fusion, json, tempfile, zipfile
from pathlib import Path
ROOT=Path("G:/Mi unidad/00_Mecanica/00_TFG")
def run(_context: str):
    app=adsk.core.Application.get()
    package=ROOT/"data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/plura-r216-42-05030-ak10a-h10f-gtc.zip"
    with tempfile.TemporaryDirectory(prefix="tfg-plura-") as directory:
        p=Path(directory)/"plura.stp"
        with zipfile.ZipFile(package) as z:
            p.write_bytes(z.read("product_3d_models_basic/77139358.stp"))
        doc=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        out=[]
        for c in design.allComponents:
            for b in c.bRepBodies:
                bb=b.boundingBox
                out.append({"nombre":b.name,"caras":b.faces.count,"volumen_mm3":b.volume*1000,"caja_mm":[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]],"esferas":[{"radio_mm":f.geometry.radius*10,"centro_mm":[v*10 for v in f.geometry.origin.asArray()]} for f in b.faces if adsk.core.Sphere.cast(f.geometry)]})

        tm=adsk.fusion.TemporaryBRepManager.get()
        tool_bodies=[tm.copy(b) for c in design.allComponents for b in c.bRepBodies]
        assert sorted(b.faces.count for b in tool_bodies)==[3,6]
        doc.close(False)
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/"data/cad/estudio/culata-radios-estudio.f3d")))
        piece_design=adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        piece=[b for c in piece_design.allComponents for b in c.bRepBodies][0]
        assert piece.faces.count==817 and abs(piece.volume*1000-5335771.687254947)<0.1
        probes=[]
        for side in (-1,1):
            for label,x,z in (("fila_inferior",-300,7.5),("fila_retraida",-300,8.1)):
                for i,b in enumerate(tool_bodies):
                    transform=adsk.core.Matrix3D.create()
                    assert transform.setWithArray([1,0,0,x/10,0,0,side,side*170.001/10,0,-side,0,z/10,0,0,0,1])
                    probe=tm.copy(b)
                    assert tm.transform(probe,transform)
                    assert tm.booleanOperation(probe,piece,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    probes.append({"lado":side,"caso":label,"cuerpo":i,"centro_esfera_mm":[x,side*92.501,z],"interseccion_mm3":probe.volume*1000 if probe.faces.count else 0,"caras":probe.faces.count})
        print(json.dumps({"modelo":out,"sondeos":probes}))

        doc.close(False)
