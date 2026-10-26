"""Inspección de cuerpos finales mediante el MCP de Fusion; no modifica el CAD.

Ejecutar el contenido con fusion_mcp_execute, featureType=script, readOnly=true.
Los índices de cara solo identifican esta revisión; se conserva también su token.
"""
import adsk.core
import adsk.fusion
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def xyz(point, scale=10):
    return [v * scale for v in point.asArray()]


def run(_context: str):
    app = adsk.core.Application.get()
    output = ROOT / 'results/definicion-piezas'
    output.mkdir(parents=True, exist_ok=True)
    for doc in app.documents:
        if doc.name not in ('Culata v2', 'Ciguenal v1'):
            continue
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        component_name = 'Culata' if doc.name == 'Culata v2' else 'Ciguenal v1'
        component = next(c for c in design.allComponents if c.name == component_name)
        assert component.bRepBodies.count == 1
        body = component.bRepBodies.item(0)
        faces = []
        for i, face in enumerate(body.faces):
            g = face.geometry
            row = {'id': 'F%03d' % i, 'token': face.entityToken,
                   'type': g.objectType.split('::')[-1], 'area_mm2': face.area * 100,
                   'point_mm': xyz(face.pointOnFace),
                   'bbox_mm': [xyz(face.boundingBox.minPoint), xyz(face.boundingBox.maxPoint)]}
            if g.objectType == adsk.core.Plane.classType():
                row.update(origin_mm=xyz(g.origin), normal=xyz(g.normal, 1))
            elif g.objectType == adsk.core.Cylinder.classType():
                row.update(origin_mm=xyz(g.origin), axis=xyz(g.axis, 1), diameter_mm=20*g.radius)
            elif g.objectType == adsk.core.Cone.classType():
                row.update(origin_mm=xyz(g.origin), axis=xyz(g.axis, 1), radius_mm=10*g.radius,
                           half_angle_rad=g.halfAngle)
            faces.append(row)
        volumes = []
        for name, accuracy in [('High', adsk.fusion.CalculationAccuracy.HighCalculationAccuracy),
                               ('VeryHigh', adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)]:
            p = body.getPhysicalProperties(accuracy)
            volumes.append({'requested': name, 'returned': str(p.accuracy), 'volume_mm3': p.volume*1000})
        step = ROOT / ('data/cad/Culata.step' if component_name == 'Culata' else 'data/cad/Ciguenal.step')
        bb = body.boundingBox
        data = {'date': '2026-10-26', 'fusion_version': app.version,
                'document': doc.name, 'datafile_id': doc.dataFile.id,
                'version': doc.dataFile.versionNumber, 'latest_version': doc.dataFile.latestVersionNumber,
                'document_modified': doc.isModified, 'component': component.name, 'body': body.name,
                'is_solid': body.isSolid, 'faces_count': body.faces.count,
                'material_attribute_not_adopted': body.material.name,
                'coordinate_system': 'Definición del componente, no ensamblaje; longitudes mm, áreas mm2 y volúmenes mm3.',
                'bbox_mm': [xyz(bb.minPoint), xyz(bb.maxPoint)],
                'envelope_mm': [(b-a)*10 for a,b in zip(bb.minPoint.asArray(),bb.maxPoint.asArray())],
                'volumes': volumes,
                'step_reference': {'path': str(step.relative_to(ROOT)).replace('\\','/'),
                                   'sha256': hashlib.sha256(step.read_bytes()).hexdigest(),
                                   'relation': 'Referencia local del mismo caso; no se afirma identidad BRep por la huella del STEP.'},
                'script_sha256': hashlib.sha256((ROOT/'scripts/fusion_definicion_piezas.py').read_bytes()).hexdigest(),
                'surface_counts': dict(collections.Counter(f['type'] for f in faces)), 'faces': faces}
        name = 'culata' if component_name == 'Culata' else 'ciguenal'
        (output/(name+'-fusion.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
        summary = {k:v for k,v in data.items() if k!='faces'}
        summary['largest_planes'] = sorted([f for f in faces if f['type']=='Plane'],key=lambda x:x['area_mm2'],reverse=True)[:8]
        for f in summary['largest_planes']:
            f.pop('token')
        print(json.dumps(summary, ensure_ascii=False))
