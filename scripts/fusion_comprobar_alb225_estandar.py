"""Acceso continuo acotado de ALB225 estándar, salida40, lado-Y central."""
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
    source=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    results=[]
    for item in source['fuentes']:
        p=ROOT/item['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies)==1 and bodies[0].faces.count==item['caras']
        assert abs(bodies[0].volume*1000-item['volumen_mm3'])<.1
        body=tm.copy(bodies[0]);doc.close(False)
        for name,r,near,far in [('activa_retirada',2.5,90.001,205),
                               ('transicion_mango',3,100.001,240),
                               ('HDC_hasta_gauge',31.5,130.001,330)]:
            lo=[-560-r,-far,22.5-r];hi=[-50+r,-near,62.5+r]
            probe=box(lo,hi)
            assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
            volume=probe.volume*1000 if probe.faces.count else 0
            results.append({'estado':item['cuerpo'],'parte':name,'caja_mm':[lo,hi],
                            'interseccion_mm3':volume})
    assert app.activeDocument==initial
    out={'script':'scripts/fusion_comprobar_alb225_estandar.py','fuentes':source['fuentes'],
         'referencia':'data/fabricacion/alternativa-alb225-estandar.json#/candidato_comercial',
         'dominio':{'lado':-1,'x_mm':[-560,-50],'z_mm':[22.5,62.5],
                    'punta_abs_y_mm':90.001,'salida_mm':40,'insercion_mm':40,'gauge_punta_mm':130},
         'resultados':results,
         'metodo':'Cajas continuas sobre dominio completo y retirada hasta punta|Y|200. MangoØ6 desde punta10 contiene transicion comercial completa; activaØ5 incluye todo camino normal. Interseccion activa con preforma puede ser material de corte, no colision: final debe quedar vacio.',
         'limites':'Acceso pieza solamente hasta gauge; no acredita amarre ni cabezal, fuerza o Ra. Preforma intacta como superconjunto de estados por sustraccion. No autoriza bandas exteriores ni lado+Y.'}
    (ROOT/'data/fabricacion/acceso-alb225-estandar-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(results))
