"""Comprobación BRep de acceso EDM tras planeado ideal, mediante MCP Fusion.

Une posiciones extremas y muestrea tres posiciones intermedias; no prueba
continuidad completa. Importa originales sin guardarlos ni cerrar documentos.
Unidades externas mm, API cm.
"""
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def box(lo, hi):
    return adsk.fusion.TemporaryBRepManager.get().createBox(
        adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))


def comprobar(stock, final, initial, record):
    import math, tempfile
    app=adsk.core.Application.get(); previous=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    difference=adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection=adsk.fusion.BooleanTypes.IntersectionBooleanType
    union=adsk.fusion.BooleanTypes.UnionBooleanType
    reference=json.loads((ROOT/'data/fabricacion/planeado-27-z60-edm-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    for source in reference['fuentes'] + reference['entradas_sha256']:
        assert hashlib.sha256((ROOT/source['archivo']).read_bytes()).hexdigest()==source['sha256']
    assert abs(stock.volume*1000-reference['volumen_tras_planeado_mm3'])<.001
    sat=Path(tempfile.gettempdir())/'culata_edm_planeado_27_z60.sat'
    assert sat.is_file(), 'Falta el SAT observado; una nueva exportacion requiere cotejo geometrico independiente'
    assert hashlib.sha256(sat.read_bytes()).hexdigest()=='dbc8c448e06965ee2d82185266da47c6b6627bd8aceaa4b3c0b72f97fc001eb6', 'SAT distinto del observado: requiere cotejo geometrico independiente'
    solids=tm.createFromFile(str(sat))
    assert solids and solids.count==1, 'El SAT observado no contiene un unico solido'
    ideal=solids.item(0)
    assert abs(ideal.volume*1000-reference['volumen_final_edm_mm3'])<.001
    target=tm.copy(stock)
    assert tm.booleanOperation(target,ideal,difference)
    target_volume=target.volume*1000
    print('target_volume_diff',target_volume,reference['volumen_retirada_edm_mm3'],target_volume-reference['volumen_retirada_edm_mm3'])
    assert abs(target_volume-reference['volumen_retirada_edm_mm3'])<.001
    remaining=tm.copy(target)
    def overlap(a,b):
        probe=tm.copy(a)
        assert tm.booleanOperation(probe,b,intersection)
        return probe.volume*1000 if probe.faces.count else 0
    def cylinder(start,end,r):
        return tm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in start]),r/10,adsk.core.Point3D.create(*[v/10 for v in end]),r/10)
    extra=tm.copy(stock)
    assert tm.booleanOperation(extra,initial,difference)
    inclusion=extra.volume*1000 if extra.faces.count else 0
    assert inclusion<.001
    fixture=json.loads((ROOT/'data/fabricacion/amarre-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    u=fixture['util_funcional']
    fixed=[box(*u['placa_caja_mm']),box(*u['puente_caja_mm']),*[box(*p) for p in u['columnas_cajas_mm']]]
    for c in fixture['resultados'][0]['aprietes_elegidos']:
        x,y,z=c['centro_mm']
        fixed.extend([cylinder([x,y,-20],[x,y,0],6),cylinder([x,y,z],[x,y,120],6)])
    stand_boxes=[([-780,-150,-65],[-750,150,155]),([100,-150,-65],[130,150,155]),
                 ([-750,-100,-65],[100,-70,-45]),([-750,70,-65],[100,100,-45])]
    stand=[box(*p) for p in stand_boxes]
    bounds_lo=[-780,-150,-65];bounds_hi=[130,150,155]
    for part in [initial]+fixed+stand:
        bb=part.boundingBox
        assert all(lo-1e-6<=p*10<=hi+1e-6 for p,lo,hi in zip(bb.minPoint.asArray(),bounds_lo,bounds_hi))
        assert all(lo-1e-6<=p*10<=hi+1e-6 for p,lo,hi in zip(bb.maxPoint.asArray(),bounds_lo,bounds_hi))
    stand_intersection=max(overlap(item,stock) for item in stand)
    assert stand_intersection<.001
    electrodes=json.loads((ROOT/'data/fabricacion/electrodos-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    mount=json.loads((ROOT/'data/fabricacion/montaje-edm-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    poses=[]
    swept_tools=[]
    for row in electrodes['resultados']:
      side=row['lado']
      for name in ('principal','superior_oblicuo'):
        source=row[name];p=ROOT/source['archivo']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies)==1
        electrode=tm.copy(bodies[0])
        cg=bodies[0].getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy).centerOfMass
        previous.activate()
        angle=0 if name=='principal' else 45
        t=math.radians(angle);co=math.cos(t);si=math.sin(t)
        direction=[0,side*co,-si]
        end=tm.copy(electrode);tr=adsk.core.Matrix3D.create();tr.translation=adsk.core.Vector3D.create(0,side*2*co,-2*si)
        assert tm.transform(end,tr)
        swept=tm.copy(electrode);assert tm.booleanOperation(swept,end,union)
        swept_tools.append({'lado':side,'dominio':name,'cuerpo':tm.copy(swept),'direccion':direction})
        if name=='superior_oblicuo': assert abs(swept.volume/electrode.volume-(1+20/(110/co)))<1e-6
        sample_differences=[]
        for offset in (5,10,15):
            sample=tm.copy(electrode)
            move=adsk.core.Matrix3D.create();move.translation=adsk.core.Vector3D.create(0,side*(offset/10)*co,-(offset/10)*si)
            assert tm.transform(sample,move)
            assert tm.booleanOperation(sample,swept,difference)
            sample_differences.append(sample.volume*1000 if sample.faces.count else 0)
        before=remaining.volume*1000 if remaining.faces.count else 0
        assert tm.booleanOperation(remaining,swept,difference)
        covered=before-(remaining.volume*1000 if remaining.faces.count else 0)
        start_hit=overlap(end,stock)
        final_hit=overlap(electrode,stock)
        sweep_material=overlap(swept,stock)
        final_gouge=overlap(swept,final)
        fixture_hit=max(overlap(swept,item) for item in fixed+stand)
        assert start_hit<.001 and final_gouge<.001 and fixture_hit<.001
        rear_y=side*200.011;rear_z=cg.z*10-(55*math.tan(t));rear_x=cg.x*10
        pose=next(p for p in mount['poses'] if p['lado']==side and p['dominio']==name)
        gap_y=side*rear_y-max(max(side*part.boundingBox.minPoint.y*10,side*part.boundingBox.maxPoint.y*10) for part in [initial]+fixed+stand)
        gap_head=pose['holgura_axial_cabezal_montaje_mm']
        assert gap_y>0 and gap_head>0
        plate=box([rear_x-300,min(rear_y,rear_y+side*8),rear_z-50],[rear_x+300,max(rear_y,rear_y+side*8),rear_z+50])
        shank_start=[rear_x,rear_y+side*8,rear_z]
        gauge=[a+120*v for a,v in zip(shank_start,direction)]
        shank=cylinder(shank_start,gauge,25)
        head=cylinder([a-100*v for a,v in zip(gauge,direction)],[a+200*v for a,v in zip(gauge,direction)],150)
        noncut=[]
        for label,part in [('placa_electrodo',plate),('mango',shank),('cabezal_requisito',head)]:
            against_preform=overlap(part,initial)
            against_stock=overlap(part,stock)
            against_fixture=max(overlap(part,item) for item in fixed+stand)
            assert max(against_preform,against_stock,against_fixture)<.001
            noncut.append({'parte':label,'preforma_mm3':against_preform,'estado_alternativo_mm3':against_stock,'util_y_bastidor_max_mm3':against_fixture})
        poses.append({'lado':side,'dominio':name,'conductor_estacion_20mm_con_reserva_mm3':start_hit,
          'conductor_posicion_final_con_reserva_mm3':final_hit,
          'conductor_barrido_con_reserva_mm3':sweep_material,
          'conductor_barrido_invasion_entrega_mm3':final_gouge,
          'conductor_barrido_util_bastidor_max_mm3':fixture_hit,
          'volumen_objetivo_cubierto_secuencial_mm3':covered,
          'muestras_5_10_15_fuera_union_extremos_mm3':sample_differences,
          'separacion_Y_placa_preforma_util_bastidor_mm':gap_y,
          'separacion_Z_cabezal_montaje_mm':gap_head,
          'partes_no_cortantes_posicion_final':noncut})
    adjacent=json.loads((ROOT/'data/fabricacion/cobertura-adyacentes-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    r6=[]
    for notch in adjacent['rebajes_R6']:
        probe=box(*notch['caja_objetivo_mm'])
        assert tm.booleanOperation(probe,remaining,intersection)
        r6.append({'lado':notch['lado'],'caja_objetivo_mm':notch['caja_objetivo_mm'],'residuo_interseccion_mm3':probe.volume*1000 if probe.faces.count else 0})
    missing=remaining.volume*1000 if remaining.faces.count else 0
    axial_shifts=[]
    for shift_mm in (.01,.1):
        remaining_shift=tm.copy(remaining)
        captures=[]
        for item in swept_tools:
            shifted=tm.copy(item['cuerpo'])
            tr=adsk.core.Matrix3D.create()
            tr.translation=adsk.core.Vector3D.create(*[-v*shift_mm/10 for v in item['direccion']])
            assert tm.transform(shifted,tr)
            before=remaining_shift.volume*1000 if remaining_shift.faces.count else 0
            assert tm.booleanOperation(remaining_shift,shifted,difference)
            after=remaining_shift.volume*1000 if remaining_shift.faces.count else 0
            captures.append({'lado':item['lado'],'dominio':item['dominio'],'captura_secuencial_mm3':before-after})
        residual=remaining_shift.volume*1000 if remaining_shift.faces.count else 0
        axial_shifts.append({'desplazamiento_hacia_pieza_mm':shift_mm,'captura_mm3':missing-residual,
            'residuo_no_intersectado_mm3':residual,'capturas_secuenciales':captures})
    partitions=[]
    for side,y0,y1 in [(-1,-500,0),(1,0,500)]:
        for name,z0,z1 in [('inferior',-100,7.5),('centro',7.5,62.5),('superior',62.5,200)]:
            region=box([-1000,y0,z0],[100,y1,z1])
            partitions.append({'lado':side,'franja_z':name,'z_mm':[z0,z1],'volumen_mm3':overlap(region,remaining)})
    bb=remaining.boundingBox
    missing_bbox=[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]]
    assert abs(target_volume-missing-sum(p['volumen_objetivo_cubierto_secuencial_mm3'] for p in poses))<.001
    output={'version_fusion':app.version,'stock_fuera_de_preforma_mm3':inclusion,
      'volumen_objetivo_diferencia_BRep_mm3':target_volume,'volumen_objetivo_balance_volumetrico_mm3':reference['volumen_retirada_edm_mm3'],
      'diferencia_BRep_menos_balance_mm3':target_volume-reference['volumen_retirada_edm_mm3'],
      'volumen_no_cubierto_por_union_conductores_mm3':missing,
      'intersecciones_residuo_cajas_R6':r6,
      'sensibilidad_traslacion_axial':axial_shifts,
      'envolvente_residuo_mm':missing_bbox,'particion_residuo_por_lado_z':partitions,
      'bastidor_con_estado_alternativo_max_mm3':stand_intersection,'poses':poses,
      'limites':'El contacto entre conductor y reserva es intencional. Se usa la union de extremos en 20 mm y se comprueban tres posiciones intermedias, lo que no demuestra continuidad completa. Las traslaciones son solo prueba geometrica axial: la parte capturada dista no mas que esa traslacion de algun punto del conductor, pero no acredita gap ni tecnologia. La parte no capturada podria estar cerca en otra direccion. Placa y mango se comprueban en posicion final y se alejan hacia fuera; cabezal queda sobre montaje y asciende con las envolventes de estudio. Se conserva el cotejo de diferencia booleana y balance volumetrico. No es simulacion de descarga, gap, deformacion, vibracion ni certificacion de maquina.'}
    (Path(tempfile.gettempdir())/'culata_planeado_27_z60_acceso_fusion.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output))


def run(_context: str):
    app=adsk.core.Application.get();current=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    union=adsk.fusion.BooleanTypes.UnionBooleanType
    difference=adsk.fusion.BooleanTypes.DifferenceBooleanType
    reference=json.loads((ROOT/'data/fabricacion/planeado-27-z60-edm-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    bodies=[]
    for item in reference['fuentes']:
        p=ROOT/item['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        found=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1 and found[0].faces.count==item['caras']
        assert abs(found[0].volume*1000-item['volumen_mm3'])<.1
        bodies.append(tm.copy(found[0]));current.activate()
    stock,final=bodies
    assert tm.booleanOperation(stock,box([-1000,-500,-100],[100,500,0]),difference)
    initial=tm.copy(stock)
    for side in (-1,1):
        for z,x0,x1 in [(20,-540,-80),(40,-540,-80),(60,-540,-347),(60,-293,-84)]:
            y0,y1=sorted((side*90.001,side*92))
            shape=box([x0,y0,z-13.5],[x1,y1,z+13.5])
            for x in (x0,x1):
                a=adsk.core.Point3D.create(x/10,y0/10,z/10)
                b=adsk.core.Point3D.create(x/10,y1/10,z/10)
                assert tm.booleanOperation(shape,tm.createCylinderOrCone(a,1.35,b,1.35),union)
            assert tm.booleanOperation(stock,shape,difference)
    comprobar(stock,final,initial,{})
