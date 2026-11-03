"""Criba de espacio independiente de la inserción; no certifica el montaje.

Ejecutar por MCP Fusion. Solo sólidos temporales e importaciones sin guardar.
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
    data = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8'))
    results = []
    for source in data['fuentes']:
        path = ROOT/source['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256']
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies) == 1
        body = bodies[0]
        assert body.faces.count == source['caras']
        assert abs(body.volume*1000-source['volumen_mm3']) < 0.1
        for side in (-1, 1):
            # Cubre centros X/Z, todas las capas y enlaces, retirada hasta 200.
            # Incluye narices entre 50 y 100 mm: inserciones geométricas 0..50.
            # La caja mayor es requisito de espacio, NO cota del husillo real.
            for name, radius, start, end in [(f'extension_salida_{a}',8,a,260) for a in (50,55,60,65,70)] + [(f'requisito_maquina_salida_{a}',100,a,600) for a in (50,55,60,65,70)]:
                near, far = 90.001+start, 200+end
                lo = [-560-radius, near if side == 1 else -far, 7.5-radius]
                hi = [-50+radius, far if side == 1 else -near, 62.5+radius]
                box = tm.createBox(adsk.core.OrientedBoundingBox3D.create(
                    adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
                    adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
                    *[(b-a)/10 for a,b in zip(lo,hi)]))
                assert tm.booleanOperation(box,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                results.append({'estado':source['cuerpo'],'lado':side,'envolvente':name,
                                'caja_mm':[lo,hi],'interseccion_mm3':box.volume*1000 if box.faces.count else 0})
        doc.close(False)
    assert app.activeDocument == initial
    path = ROOT/'data/fabricacion/recorrido-alb225-fusion.json'
    result = json.loads(path.read_text(encoding='utf-8'))
    result['criba_insercion_variable'] = {'script':'scripts/fusion_comprobar_montaje_alb225.py',
        'resultados':results,'alcance':'Espacio frente a preforma y final; estados por sustracción incluidos. Nariz de extensión entre 50 y 100 mm desde punta, sin afirmar que esas inserciones sean admisibles. Se ensayan umbrales de salida 50,55,60,65,70 mm. Caja de máquina es requisito ensayado, no contención comercial demostrada. Excluye amarre, giro de transferencia y resto de máquina.'}
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result['criba_insercion_variable']))
