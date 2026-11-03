"""Criba continua por bandas de alcance funcional, sin seleccionar herramienta.

Envolventes por tramos axiales de 1 mm. Solo BRep temporal; originales intactos.
"""
import hashlib
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app=adsk.core.Application.get();initial=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    spec=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    bodies=[]
    for source in spec['fuentes']:
        p=ROOT/source['archivo']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        found=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1 and found[0].faces.count==source['caras']
        assert abs(found[0].volume*1000-source['volumen_mm3'])<.1
        bodies.append(tm.copy(found[0]));doc.close(False)
    result=[]
    for side in (-1,1):
      for z0,z1 in [(7.5,22.5),(22.5,42.5),(42.5,62.5),(76,80)]:
       for angle in (-60,-35,0,35,60):
        t=math.radians(angle);cy=math.cos(t);sz=math.sin(t)
        for reach in (20,30,40,50,60,70):
         collisions=[]
         # Esfera no evaluada aquí: centro fijo a |Y|92.501; corte previo independiente.
         # CuelloØ5, mangoØ6 tras longitudfuncional15, HDCØ63 hasta gauge.
         for name,r,a,b in [('cuello',2.5,0,min(15,reach)-2.5),
                            ('mango',3,12.5,reach-2.5),
                            ('HDC_hasta_gauge',31.5,reach-2.5,reach+90-2.5)]:
          hit=False
          for j in range(math.ceil(b-a)):
           u=a+j;v=min(u+1,b)
           yy=[92.501+u*cy,92.501+v*cy]
           zz=[z0+u*sz,z0+v*sz,z1+u*sz,z1+v*sz]
           ymin=min(yy)-r*abs(sz);ymax=max(yy)+r*abs(sz)
           lo=[-560-r,ymin if side==1 else -ymax,min(zz)-r*cy]
           hi=[(-522 if z0==76 else -50)+r,ymax if side==1 else -ymin,max(zz)+r*cy]
           for state,body in zip(('preforma','final'),bodies):
            probe=tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                adsk.core.Point3D.create(*[(x+y)/20 for x,y in zip(lo,hi)]),
                adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
                *[(y-x)/10 for x,y in zip(lo,hi)]))
            assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if probe.faces.count and probe.volume*1000>.001:
             collisions.append({'parte':name,'estado':state,'tramo_axial_mm':[u,v],
                                'interseccion_envolvente_mm3':probe.volume*1000})
             hit=True;break
           if hit:break
         result.append({'lado':side,'z_centros_mm':[z0,z1],'angulo_hacia_mas_z_grados':angle,
                        'salida_punta_mm':reach,'envolvente_libre':not collisions,'intersecciones':collisions})
    assert app.activeDocument==initial
    out={'script':'scripts/fusion_cribar_rigidez_laterales.py','fuentes':spec['fuentes'],
        'metodo':'Cajas que contienen secciones de cilindros en tramos axiales1mm; centro esfera |Y|92.501. Evalua ambos originales; preforma es superconjunto de estados por sustraccion. Caja vacia acredita ausencia; caja que interseca NO demuestra colision del cilindro exacto.',
        'alcance':'Requisito funcional para buscar conjunto mas corto: cuelloØ5 hasta15 desdepunta, mangoØ6, HDCØ63 desde salida hasta salida+90. No seleccion comercial, no montaje ALB225 acortado, no acredita corte, amarre ni cabezal. La ALB225 vigente mantiene cuello50 y salida70.',
        'resultados':result}
    (ROOT/'data/fabricacion/criba-rigidez-laterales-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'casos':len(result),'libres':[r for r in result if r['envolvente_libre']]}))
