"""Criba nominal de tres franjas y tramos Z60 por lado con envolvente cilindrica Ø27.

Ejecutar con el MCP de Fusion en un documento de trabajo. Las importaciones
se dejan abiertas sin guardar; el resultado se escribe en el directorio temporal.
No representa dientes, portaherramientas real ni estrategia CAM.
"""
import hashlib
import json
import math
import tempfile
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    current = app.activeDocument
    tm = adsk.fusion.TemporaryBRepManager.get()
    union = adsk.fusion.BooleanTypes.UnionBooleanType
    inter = adsk.fusion.BooleanTypes.IntersectionBooleanType
    diff = adsk.fusion.BooleanTypes.DifferenceBooleanType

    def cylinder(x, ya, yb, z, radius):
        a = adsk.core.Point3D.create(x / 10, ya / 10, z / 10)
        b = adsk.core.Point3D.create(x / 10, yb / 10, z / 10)
        return tm.createCylinderOrCone(a, radius / 10, b, radius / 10)

    def box(lo, hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))

    def overlap(a, b):
        part = tm.copy(a)
        assert tm.booleanOperation(part, b, inter)
        return part.volume * 1000 if part.faces.count else 0

    def swept_strip(side, z, ya, yb, x0=-540, x1=-80):
        y0, y1 = sorted((side*ya, side*yb))
        tool = box([x0,y0,z-13.5],[x1,y1,z+13.5])
        for x in (x0,x1):
            assert tm.booleanOperation(tool,cylinder(x,y0,y1,z,13.5),union)
        return tool

    data = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    bodies = []
    for source in data['fuentes']:
        path = ROOT/source['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256']
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        found = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1 and found[0].faces.count==source['caras']
        assert abs(found[0].volume*1000-source['volumen_mm3'])<.1
        bodies.append(tm.copy(found[0]))
        current.activate()
    preform, final = bodies
    assert tm.booleanOperation(preform,box([-1000,-500,-100],[100,500,0]),diff)
    fixture=json.loads((ROOT/'data/fabricacion/amarre-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    u=fixture['util_funcional']
    fixed=[box(*u['placa_caja_mm']),box(*u['puente_caja_mm']),*[box(*p) for p in u['columnas_cajas_mm']]]
    for contact in fixture['resultados'][0]['aprietes_elegidos']:
        x,y,z=contact['centro_mm']
        for a,b in [(-20,0),(z,120)]:
            fixed.append(tm.createCylinderOrCone(adsk.core.Point3D.create(x/10,y/10,a/10),.6,
                adsk.core.Point3D.create(x/10,y/10,b/10),.6))
    rows=[]
    for side in (-1,1):
        for z in (20,40,60):
            envelope=swept_strip(side,z,90.001,190.001)
            cutting=swept_strip(side,z,90.001,92)
            final_hit=overlap(envelope,final)
            fixture_hit=max(overlap(envelope,item) for item in fixed)
            stock_hit=overlap(cutting,preform)
            unwanted=tm.copy(cutting)
            assert tm.booleanOperation(unwanted,preform,inter)
            assert tm.booleanOperation(unwanted,final,diff)
            removable=unwanted.volume*1000 if unwanted.faces.count else 0
            rows.append({'lado':side,'z_centro_mm':z,'centros_x_mm':[-540,-80],
                'diametro_envolvente_mm':27,'punta_absoluta_y_mm':90.001,
                'alcance_axial_envolvente_mm':100,'barrido_contra_nominal_mm3':final_hit,
                'barrido_contra_util_max_mm3':fixture_hit,
                'banda_2mm_interseccion_preforma_mm3':stock_hit,
                'banda_2mm_material_fuera_nominal_mm3':removable,
                'disco_golpea_nominal_o_util':max(final_hit,fixture_hit)>.001})
    coverage=[]
    for side in (-1,1):
        first=swept_strip(side,20,90.001,92)
        second=swept_strip(side,40,90.001,92)
        assert tm.booleanOperation(first,second,union)
        band=box([-612,90.001 if side==1 else -92,-3],[-44,92 if side==1 else -90.001,84])
        before=tm.copy(band)
        assert tm.booleanOperation(before,preform,inter)
        assert tm.booleanOperation(before,final,diff)
        available=before.volume*1000 if before.faces.count else 0
        removed=tm.copy(before)
        assert tm.booleanOperation(removed,first,inter)
        removed_volume=removed.volume*1000 if removed.faces.count else 0
        after=tm.copy(before)
        assert tm.booleanOperation(after,first,diff)
        remaining=after.volume*1000 if after.faces.count else 0
        coverage.append({'lado':side,'reserva_inicial_banda_mm3':available,
            'retirada_union_franjas_z20_z40_mm3':removed_volume,
            'reserva_restante_banda_mm3':remaining,
            'diferencia_balance_mm3':available-removed_volume-remaining})
    segments=[]
    for side in (-1,1):
        work=tm.copy(preform)
        for z in (20,40):
            assert tm.booleanOperation(work,swept_strip(side,z,90.001,92),diff)
        band=box([-612,90.001 if side==1 else -92,-3],[-44,92 if side==1 else -90.001,84])
        probe=tm.copy(band)
        assert tm.booleanOperation(probe,work,inter)
        assert tm.booleanOperation(probe,final,diff)
        before_band=probe.volume*1000 if probe.faces.count else 0
        steps=[]
        for x0,x1 in [(-540,-347),(-293,-84)]:
            envelope=swept_strip(side,60,90.001,190.001,x0,x1)
            candidate=swept_strip(side,60,90.001,92,x0,x1)
            hit_final=overlap(envelope,final)
            hit_fixture=max(overlap(envelope,item) for item in fixed)
            accepted=max(hit_final,hit_fixture)<.001
            before=work.volume*1000
            if accepted:
                assert tm.booleanOperation(work,candidate,diff)
            steps.append({'centros_x_mm':[x0,x1],'barrido_nominal_mm3':hit_final,
                          'barrido_util_max_mm3':hit_fixture,'admisible_modelo':accepted,
                          'retirada_adicional_si_admisible_mm3':before-work.volume*1000})
        probe=tm.copy(band)
        assert tm.booleanOperation(probe,work,inter)
        assert tm.booleanOperation(probe,final,diff)
        after_band=probe.volume*1000 if probe.faces.count else 0
        segments.append({'lado':side,'reserva_tras_z20_z40_mm3':before_band,
                         'tramos_z60':steps,'reserva_despues_z60_mm3':after_band,
                         'diferencia_balance_mm3':before_band-after_band-sum(x['retirada_adicional_si_admisible_mm3'] for x in steps)})
    out={'tramos_z60':segments,'version_fusion':app.version,'fuentes':data['fuentes'],'resultados':rows,'union_franjas_seguras':coverage,
        'tiempo_geometrico':{'longitud_recta_por_pieza_mm':1840,'expresion_min':'1840 / vf_mm_min',
          'alcance':'Cuatro tramos completos de 460 mm a vf constante, incluidos tramos en aire, en una sola capa. No incluye entradas, salidas, enlaces, reposiciones, otras capas ni el resto de superficies. vf no esta definido para una herramienta elegida; no se adopta cifra de ciclo.'},
        'alcance':'Cilindro hipotetico conservador Ø27, eje normal a planos laterales, sobre tramos rectos continuos; envolvente axial de 100 mm cubre cuerpo de 50 mm mas 50 mm de entrada, no incluye husillo. Interseccion con preforma es corte previsto, no choque. Las dos franjas seguras se combinan por union, no sumando solapes; banda 2 mm es aproximacion geometrica, no secuencia de produccion. No demuestra paredes internas, radios, bordes, cortes transitorios ni calidad real.'}
    (Path(tempfile.gettempdir())/'criba_planeado_lateral_27_tramos.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(out))
