"""Separación axial y caras de referencia reales; no inventa perfil de husillo."""
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    initial = app.activeDocument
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
        bb = body.boundingBox
        lo, hi = [[10*v for v in p.asArray()] for p in (bb.minPoint, bb.maxPoint)]
        planes = []
        for face in body.faces:
            plane = adsk.core.Plane.cast(face.geometry)
            if plane and face.area*100 > 100 and abs(plane.normal.z) > 0.999999 and abs(plane.origin.z*10-lo[2]) < 0.00001:
                planes.append({'area_mm2':face.area*100,
                    'origen_mm':[10*v for v in plane.origin.asArray()],
                    'normal_geometrica':list(plane.normal.asArray()),
                    'caja_mm':[[10*v for v in p.asArray()] for p in (face.boundingBox.minPoint,face.boundingBox.maxPoint)]})
        rows.append({'estado':item['cuerpo'],'caja_mm':[lo,hi],
                     'separacion_min_gauge_mm':{'menos_y':250.001+lo[1],'mas_y':250.001-hi[1]},
                     'separacion_min_gauge_estandar_mm':{'menos_y':220.001+lo[1],'mas_y':220.001-hi[1]},
                     'caras_base_mayores_100mm2':planes})
        doc.close(False)
    assert app.activeDocument == initial
    path = ROOT/'data/fabricacion/recorrido-alb225-fusion.json'
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    data['separacion_axial_hsk'] = {
        'script':'scripts/fusion_comprobar_separacion_hsk.py','resultados':rows,
        'metodo':'Gauge mas cercano = punta90.001 +160 =250.001 mm. Diferencia con extremo global Y del cuerpo. Valido para todo barrido y retirada, y estados por sustraccion. No depende del radio del husillo si todo el frente queda detras del gauge.',
        'limite':'Es condicion suficiente de no colision pieza/husillo si el proveedor confirma que ninguna parte del cabezal sobresale hacia pieza mas que la separacion calculada. No demuestra que el husillo Eumach cumpla esa condicion. No incluye amarre ni transferencia.',
        'referencias':'Caras inventariadas por geometria, sin indices trasladables. Area y caja no prueban disco de contacto contenido ni accesibilidad de brida. No se asignan como apoyos.'}
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    standard_path=ROOT/'data/fabricacion/recorrido-alb225-estandar-fusion.json'
    standard=json.loads(standard_path.read_text(encoding='utf-8-sig'))
    standard['separacion_axial_hsk']={
        'script':'scripts/fusion_comprobar_separacion_hsk.py',
        'resultados':[{'estado':r['estado'],'caja_mm':r['caja_mm'],
            'separacion_min_gauge_mm':r['separacion_min_gauge_estandar_mm']} for r in rows],
        'metodo':'ALB225 estandar salida40mm + HDC90mm =130mm gauge-punta. Punta mas proxima90.001: gauge220.001mm. Minimo frente a extremos globales de preforma/final en todo barrido y retirada normal; estados por sustraccion contenidos.',
        'limite':'Condicion axial suficiente para pieza: proyeccion hacia pieza del cabezal no modelado debe ser estrictamente menor que la separacion por lado. No adoptar las separaciones125.001/105.001mm de ALB larga para el conjunto estandar. No demuestra cabezal comercial, transferencia o conexion ni sustituye acceso hasta gauge/amarre.'}
    standard_path.write_text(json.dumps(standard,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([{'estado':r['estado'],'caja_mm':r['caja_mm'],'separacion':r['separacion_min_gauge_mm'],'caras':r['caras_base_mayores_100mm2']} for r in rows]))
