"""Localiza interferencias del HDC corto y criba subdominios X continuos."""
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app=adsk.core.Application.get();initial=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    def box(lo,hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))
    spec=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    result=[]
    for source in spec['fuentes']:
        p=ROOT/source['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies)==1 and bodies[0].faces.count==source['caras']
        assert abs(bodies[0].volume*1000-source['volumen_mm3'])<.1
        body=tm.copy(bodies[0]);doc.close(False)
        for side in (-1,1):
          for x0,x1 in [(-560,-50),(-560,-450),(-450,-350),(-350,-250),(-250,-150),(-150,-50)]:
           for z0,z1 in [(7.5,22.5),(22.5,62.5),(65,75),(76,80)]:
            for name,r,near,far in [('mango',3,100.001,240),('HDC',31.5,130.001,330)]:
                lo=[x0-r,near if side==1 else -far,z0-r]
                hi=[x1+r,far if side==1 else -near,z1+r]
                probe=box(lo,hi)
                assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                volume=probe.volume*1000 if probe.faces.count else 0
                bb=probe.boundingBox if probe.faces.count else None
                result.append({'estado':source['cuerpo'],'lado':side,'x_centros_mm':[x0,x1],
                    'z_centros_mm':[z0,z1],'parte':name,'caja_mm':[lo,hi],
                    'interseccion_envolvente_mm3':volume,
                    'caja_interseccion_mm':[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]] if bb else None})
    assert app.activeDocument==initial
    out={'script':'scripts/fusion_delimitar_acceso_estandar.py','fuentes':spec['fuentes'],
         'montaje':'ALB225estandar salida40 HDC hasta gauge130; referencia alternativa-alb225-estandar.json',
         'metodo':'Cajas continuas por subdominios X/Z y retirada hasta punta200. No incluye activa ni amarre. Vacio acredita acceso no cortante; interseccion de caja delimita obstaculo pero no demuestra colision exacta.',
         'resultados':result}
    (ROOT/'data/fabricacion/dominios-acceso-estandar-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'casos':len(result),'interferencias_globales':[
        r for r in result if r['x_centros_mm']==[-560,-50] and r['z_centros_mm']==[22.5,62.5] and r['interseccion_envolvente_mm3']>0]}))
