"""Contactos y espacio de bridas en estado con base planeada, sin guardar CAD."""
import hashlib
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    initial = app.activeDocument
    tm = adsk.fusion.TemporaryBRepManager.get()
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    difference = adsk.fusion.BooleanTypes.DifferenceBooleanType

    def box(lo, hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))

    def cylinder(x,y,z0,z1,r=6):
        return tm.createCylinderOrCone(adsk.core.Point3D.create(x/10,y/10,z0/10),r/10,
            adsk.core.Point3D.create(x/10,y/10,z1/10),r/10)

    def overlap(probe, body):
        assert tm.booleanOperation(probe,body,intersection)
        return probe.volume*1000 if probe.faces.count else 0

    source = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    rows=[]
    for item in source['fuentes']:
        path=ROOT/item['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies)==1 and bodies[0].faces.count==item['caras']
        assert abs(bodies[0].volume*1000-item['volumen_mm3'])<0.1
        body=tm.copy(bodies[0])
        # Estado previo explícito: solo planeado de la base hasta z=0.
        assert tm.booleanOperation(body,box([-1000,-500,-100],[100,500,0]),difference)
        basal=[]
        for x,y in [(-550,-80),(-80,-80),(-350,80)]:
            volume=overlap(cylinder(x,y,0,0.1),body)
            external=overlap(cylinder(x,y,-20,0),body)
            basal.append({'centro_mm':[x,y,0],'area_contacto_mm2':volume/0.1,
                'huella_completa':abs(volume/0.1-math.pi*36)<0.001,'interseccion_apoyo_mm3':external})
        levels=sorted({round(f.geometry.origin.z*10,8) for f in bodies[0].faces
            if adsk.core.Plane.cast(f.geometry) and abs(f.geometry.normal.z)>0.999999 and f.geometry.origin.z*10>60},reverse=True)
        candidates=[]
        for x in (-550,-350,-80):
            for y in (-80,-65,65,80):
                for z in levels:
                    inside=overlap(cylinder(x,y,z-0.1,z),body)
                    outside=overlap(cylinder(x,y,z,z+20),body)
                    if abs(inside/0.1-math.pi*36)<0.001 and outside<0.001:
                        candidates.append({'centro_mm':[x,y,z],'area_mm2':inside/0.1,
                            'interseccion_piston_exterior_mm3':outside})
                        break
        assert all(a['huella_completa'] and a['interseccion_apoyo_mm3']<0.001 for a in basal)
        selected=[]
        for x,y in [(-550,-80),(-80,-80),(-350,80)]:
            selected.append(next(c for c in candidates if c['centro_mm'][:2]==[x,y]))
        fixture=[('placa',box([-670,-110,-45],[20,110,-20])),
            ('puente',box([-650,-88,120],[10,88,140])),
            ('columna_izquierda',box([-650,-88,-20],[-630,88,120])),
            ('columna_derecha',box([-10,-88,-20],[10,88,120]))]
        for i,c in enumerate(selected):
            x,y,z=c['centro_mm']
            fixture.extend([(f'apoyo_{i}',cylinder(x,y,-20,0)),
                (f'apriete_{i}',cylinder(x,y,z,120))])
        fixture_clear=[]
        for name,solid in fixture:
            v=overlap(tm.copy(solid),body)
            assert v<0.001,(name,v)
            fixture_clear.append({'pieza_util':name,'interseccion_pieza_mm3':v})
        tool_clear=[]
        for side in (-1,1):
            # Parte activa completa, cuello, mango y HDC hasta gauge.
            for name,r,a,b in [('activa',2.5,0,3.5),('cuello',2.5,3.5,50),
                    ('mango',3,50,70),('HDC',31.5,70,160)]:
                near,far=90.001+a,200+b
                lo=[-560-r,near-r if side==1 else -far-r,7.5-r]
                hi=[-50+r,far+r if side==1 else -near+r,62.5+r]
                for part,solid in fixture:
                    v=overlap(box(lo,hi),solid)
                    assert v<0.001,(side,name,part,v)
                    tool_clear.append({'lado':side,'parte_herramienta':name,'pieza_util':part,'interseccion_mm3':v})
        rows.append({'estado_fuente':item['cuerpo'],'apoyos':basal,'aprietes_candidatos':candidates,
            'aprietes_elegidos':selected,'util_sin_invasion':fixture_clear,'acceso_herramienta_util':tool_clear})
        doc.close(False)
    assert app.activeDocument==initial
    result={'script':'scripts/fusion_comprobar_bridas_laterales.py','fuentes':source['fuentes'],
        'estado':'Preforma con material z<0 retirado por planeado basal previo; final como contraste.',
        'metodo':'Sonda cilindrica Ø12 de espesor0.1 interior: volumen/espesor igual area de disco. Cilindro exterior20 sin interseccion. Unidades mm y API cm.',
        'resultados':rows,
        'util_funcional':{'placa_caja_mm':[[-670,-110,-45],[20,110,-20]],
            'puente_caja_mm':[[-650,-88,120],[10,88,140]],
            'columnas_cajas_mm':[[[-650,-88,-20],[-630,88,120]],[[-10,-88,-20],[10,88,120]]],
            'apoyos_y_aprietes':'Tres pares coaxiales Ø12. Apoyo z=-20..0 y piston desde cota superior real hasta z120; ajuste individual. Precargas vigentes y sensibilidad en equilibrio del mismo JSON, calculadas por scripts/calcular_amarre_laterales.py; esta geometria no fija una precarga distinta.',
            'alcance':'Geometria funcional propia, no referencia comercial ni dimensionamiento resistente del puente. No incluye husillo detras del gauge, anclaje a mesa ni cinemática de máquina.'}}
    (ROOT/'data/fabricacion/amarre-laterales-fusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([{'estado':r['estado_fuente'],'contactos':len(r['apoyos'])+len(r['aprietes_elegidos']),
        'pruebas_util_pieza':len(r['util_sin_invasion']),'pruebas_util_barrido':len(r['acceso_herramienta_util'])} for r in rows]))
