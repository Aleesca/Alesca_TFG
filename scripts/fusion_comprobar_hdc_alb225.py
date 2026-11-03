"""Acceso continuo del montaje directo ALB225 / HSK-A63-HDC6J-90.

Solo importaciones sin guardar y BRep temporales; no representa el husillo.
"""
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    initial = app.activeDocument
    tm = adsk.fusion.TemporaryBRepManager.get()
    source = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    rows = []
    for item in source['fuentes']:
        path = ROOT/item['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256']
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies) == 1
        body = bodies[0]
        assert body.faces.count == item['caras']
        assert abs(body.volume*1000-item['volumen_mm3']) < 0.1
        for side in (-1, 1):
            # Contiene todos los centros de corte, enlaces y retirada normal a200.
            # Cuerpo hasta plano gauge: nariz70 + L90 =160. Brida HSK-A63
            # contenida en Ø63. No extrapolar esa cota al frente del husillo.
            for name, radius, start, end in [('cuello',2.5,3.5,50),
                    ('transicion_mango',3,50,70),('portaherramientas_hasta_gauge',31.5,70,160)]:
                near, far = 90.001+start, 200+end
                lo = [-560-radius, near if side == 1 else -far, 7.5-radius]
                hi = [-50+radius, far if side == 1 else -near, 62.5+radius]
                probe = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                    adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
                    adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
                    *[(b-a)/10 for a,b in zip(lo,hi)]))
                assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                volume = probe.volume*1000 if probe.faces.count else 0
                assert volume < 0.001
                rows.append({'estado':item['cuerpo'],'lado':side,'parte':name,
                             'caja_mm':[lo,hi],'interseccion_mm3':volume})
        doc.close(False)
    assert app.activeDocument == initial
    path = ROOT/'data/fabricacion/recorrido-alb225-fusion.json'
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    data['acceso_montaje_directo_hdc'] = {
        'script':'scripts/fusion_comprobar_hdc_alb225.py','resultados':rows,
        'alcance':'Continuo: corte, enlaces X/Z, aproximacion/retirada y retorno a punta200. Preforma/final y estados por sustraccion. Reutiliza capsulas de corte comprobadas; cambia solo montaje exterior. Excluye husillo detras de gauge, amarre y giro de transferencia.'}
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'cajas':len(rows),'max_interseccion_mm3':max(r['interseccion_mm3'] for r in rows)}))
