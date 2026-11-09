"""Barrido BRep continuo de desbaste parcial, mediante MCP Fusion.

Envolventes superiores del HDC hasta gauge, sin CAM de producción.
Los originales se importan y cierran sin guardar. Unidades externas mm, API cm.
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


def execute(step_mm=2.5, output_relative='data/fabricacion/recorrido-alb225-fusion.json',
            tips=(91.5,91.0,90.5,90.001), prepare_base=False, phases=None, postprocess=None):
    app = adsk.core.Application.get()
    initial = app.activeDocument
    tm = adsk.fusion.TemporaryBRepManager.get()
    union = adsk.fusion.BooleanTypes.UnionBooleanType
    difference = adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    data = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8'))
    bodies = []
    for source in data['fuentes']:
        p = ROOT/source['archivo']
        assert hashlib.sha256(p.read_bytes()).hexdigest() == source['sha256']
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        found = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1 and found[0].faces.count==source['caras']
        assert abs(found[0].volume*1000-source['volumen_mm3'])<0.1
        bodies.append(tm.copy(found[0]))
        initial.activate()
    if prepare_base:
        basal=box([-1000,-500,-100],[100,500,0])
        intrusion=tm.copy(basal)
        assert tm.booleanOperation(intrusion,bodies[1],intersection)
        assert not intrusion.faces.count or intrusion.volume*1000<.001
        assert tm.booleanOperation(bodies[0],basal,difference)
    rows_z=[7.5+step_mm*i for i in range(int(55/step_mm)+1)]
    if rows_z[-1]<62.5-1e-9:rows_z.append(62.5)
    results = []
    running_stock=tm.copy(bodies[0])
    initial_volume=running_stock.volume*1000
    for side in (-1,1):
        clearance = []
        # Cubre TODOS los centros del rectángulo y retirada normal hasta punta |y|=200.
        # Cuello/transición sobredimensionados y HDC contenido en Ø63 hasta gauge.
        for name,r,a,b in [('cuello',2.5,3.5,50),('transicion_mango',3,50,70),
                           ('HDC_hasta_gauge',31.5,70,160)]:
            near, far = 90.001+a, 200+b
            lo = [-560-r, near if side==1 else -far, 7.5-r]
            hi = [-50+r, far if side==1 else -near, 62.5+r]
            for state,body in zip(('preforma','final'),bodies):
                probe = box(lo,hi)
                assert tm.booleanOperation(probe,body,intersection)
                clearance.append({'parte':name,'estado':state,'caja_mm':[lo,hi],
                                  'interseccion_mm3':probe.volume*1000 if probe.faces.count else 0})
        # Cápsula = barrido EXACTO de esfera sobre segmento; filas parametrizadas.
        stock = tm.copy(running_stock if prepare_base else bodies[0])
        initial_band=box([-612,90 if side==1 else -92,-3],[-44,92 if side==1 else -90,84])
        assert tm.booleanOperation(initial_band,stock,intersection)
        assert tm.booleanOperation(initial_band,bodies[1],difference)
        initial_reserve=initial_band.volume*1000
        states = []
        for phase in (phases or [{'nombre':'barrido','paso_mm':step_mm,'puntas_mm':tips}]):
          if side not in phase.get('lados',[-1,1]):continue
          z0,z1=phase.get('limites_z_mm',[7.5,62.5])
          phase_rows=[z0+phase['paso_mm']*i for i in range(int((z1-z0)/phase['paso_mm'])+1)]
          if phase_rows[-1]<z1-1e-9:phase_rows.append(z1)
          phase_x=phase.get('limites_x_mm',[-560,-50])
          for tip in phase['puntas_mm']:
            sweep = None
            nodes = []
            for i,z in enumerate(phase_rows):
                ends=phase_x if i%2==0 else phase_x[::-1]
                nodes.extend([[x,side*(tip+2.5),z] for x in ends])
            for start,end in zip(nodes,nodes[1:]):
                p,q=[adsk.core.Point3D.create(*[v/10 for v in xyz]) for xyz in (start,end)]
                cap=tm.createCylinderOrCone(p,.25,q,.25)
                for point in (p,q):
                    assert tm.booleanOperation(cap,tm.createSphere(point,.25),union)
                if sweep is None: sweep=cap
                else: assert tm.booleanOperation(sweep,cap,union)
            collision=tm.copy(sweep)
            assert tm.booleanOperation(collision,bodies[1],intersection)
            gouge=collision.volume*1000 if collision.faces.count else 0
            assert gouge<0.001
            before=stock.volume*1000
            assert tm.booleanOperation(stock,sweep,difference)
            states.append({'fase':phase['nombre'],'paso_mm':phase['paso_mm'],'filas_z_mm':phase_rows,'centros_x_mm':list(phase_x),'punta_abs_y_mm':tip,'retirada_incremental_mm3':before-stock.volume*1000,
                           'volumen_estado_mm3':stock.volume*1000,'invasion_final_mm3':gouge})
        band = box([-612,90 if side==1 else -92,-3],[-44,92 if side==1 else -90,84])
        assert tm.booleanOperation(band,stock,intersection)
        assert tm.booleanOperation(band,bodies[1],difference)
        residual_domains=[]
        for name,x0,x1,z0,z1 in [('recto',-560,-50,7.5,62.5),
                ('inclinado_previo',-560,-522,76,80)]:
            probe=box([x0,90 if side==1 else -92,z0],[x1,92 if side==1 else -90,z1])
            assert tm.booleanOperation(probe,band,intersection)
            residual_domains.append({'dominio':name,'reserva_mm3':probe.volume*1000 if probe.faces.count else 0})
        remainder=band.volume*1000-sum(r['reserva_mm3'] for r in residual_domains)
        assert remainder>0
        residual_domains.append({'dominio':'resto_banda','reserva_mm3':remainder})
        phase_residual=[]
        domains=sorted({(*p.get('limites_x_mm',[-560,-50]),*p['limites_z_mm']) for p in (phases or [])
                        if 'limites_z_mm' in p and side in p.get('lados',[-1,1])})
        for x0,x1,z0,z1 in domains:
            lo=[x0,90 if side==1 else -92,z0]
            hi=[x1,92 if side==1 else -90,z1]
            probe=box(lo,hi)
            assert tm.booleanOperation(probe,band,intersection)
            phase_residual.append({'caja_mm':[lo,hi],'reserva_nominal_mm3':probe.volume*1000 if probe.faces.count else 0,
                'alcance':'Subdominio de recto, no sumar de nuevo a reserva_por_dominio.'})
        border_partition=[]
        if phases:
            # Partición disjunta de todo lo que queda fuera del rectángulo recto.
            for name,x0,x1,z0,z1 in [
                ('inferior',-612,-44,-3,7.5),
                ('superior',-612,-44,62.5,84),
                ('extremo_x_negativo',-612,-560,7.5,62.5),
                ('extremo_x_positivo',-50,-44,7.5,62.5)]:
                lo=[x0,90 if side==1 else -92,z0]
                hi=[x1,92 if side==1 else -90,z1]
                probe=box(lo,hi)
                assert tm.booleanOperation(probe,band,intersection)
                border_partition.append({'dominio':name,'caja_mm':[lo,hi],
                    'reserva_mm3':probe.volume*1000 if probe.faces.count else 0})
            balance=sum(p['reserva_mm3'] for p in border_partition)+residual_domains[0]['reserva_mm3']-band.volume*1000
            assert abs(balance)<1, f'Non-additivite BRep excessive: {balance} mm3'
        results.append({'lado':side,'acceso_continuo':clearance,'estados':states,
                        'reserva_banda_inicial_mm3':initial_reserve,
                        'reserva_por_dominio':residual_domains,'particion_bordes':border_partition,
                        'reservas_dominios_fases':phase_residual,
                        'diferencia_particion_bordes_mm3':balance if phases else None,
                        'reserva_banda_restante_mm3':band.volume*1000})
        if prepare_base:running_stock=tm.copy(stock)
    assert app.activeDocument == initial
    result={'script':'scripts/fusion_recorrido_alb225_laterales.py','resultados':results,
        'fuentes_cad':'data/fabricacion/reserva-laterales-fusion.json#/fuentes',
        'estado_global':{'capas_encadenadas_ambos_lados':prepare_base,
            'volumen_inicial_mm3':initial_volume,
            'volumen_final_mm3':running_stock.volume*1000 if prepare_base else None},
        'parametros_barrido':{'paso_max_mm':step_mm,'filas_z_mm':rows_z,
            'punta_abs_y_mm':list(tips),'centros_x_mm':[-560,-50],
            'base_planeada_z0':prepare_base,'fases':phases,
            'reproduccion':f'execute({step_mm!r}, {output_relative!r}, {tips!r}, {prepare_base!r}, phases={phases!r}) mediante MCP Fusion'}}
    if postprocess:
        postprocess(running_stock,bodies[1],bodies[0],result)
    path=ROOT/output_relative
    if path.exists():
        previous = json.loads(path.read_text(encoding='utf-8-sig'))
        for key, value in previous.items():
            if key not in result:
                result[key] = value
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'paso_mm':step_mm,'filas':len(rows_z),'reserva_restante_mm3':[
        r['reserva_banda_restante_mm3'] for r in results]}))




def comprobar(stock, final, initial, record):
    import math, tempfile
    app=adsk.core.Application.get(); previous=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    difference=adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection=adsk.fusion.BooleanTypes.IntersectionBooleanType
    union=adsk.fusion.BooleanTypes.UnionBooleanType
    reference=json.loads((ROOT/'data/fabricacion/alternativa-sin-acabado-lateral-fusion.json').read_text(encoding='utf-8-sig'))
    for source in reference['fuentes']:
        assert hashlib.sha256((ROOT/source['archivo']).read_bytes()).hexdigest()==source['sha256']
    assert abs(stock.volume*1000-reference['sin_acabado']['volumen_cnc_mm3'])<.001
    sat=Path(tempfile.gettempdir())/'culata_edm_sin_acabado.sat'
    solids=tm.createFromFile(str(sat))
    assert solids and solids.count==1, 'Ejecutar primero fusion_comparar_alternativa_lateral.py para recrear el SAT temporal'
    ideal=solids.item(0)
    assert abs(ideal.volume*1000-reference['sin_acabado']['volumen_final_edm_ideal_mm3'])<.001
    target=tm.copy(stock)
    assert tm.booleanOperation(target,ideal,difference)
    target_volume=target.volume*1000
    print('target_volume_diff',target_volume,reference['sin_acabado']['retirada_edm_ideal_mm3'],target_volume-reference['sin_acabado']['retirada_edm_ideal_mm3'])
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
      'volumen_objetivo_diferencia_BRep_mm3':target_volume,'volumen_objetivo_balance_volumetrico_mm3':reference['sin_acabado']['retirada_edm_ideal_mm3'],
      'diferencia_BRep_menos_balance_mm3':target_volume-reference['sin_acabado']['retirada_edm_ideal_mm3'],
      'volumen_no_cubierto_por_union_conductores_mm3':missing,
      'intersecciones_residuo_cajas_R6':r6,
      'sensibilidad_traslacion_axial':axial_shifts,
      'envolvente_residuo_mm':missing_bbox,'particion_residuo_por_lado_z':partitions,
      'bastidor_con_estado_alternativo_max_mm3':stand_intersection,'poses':poses,
      'limites':'El contacto entre conductor y reserva es intencional. Se usa la union de extremos en 20 mm y se comprueban tres posiciones intermedias, lo que no demuestra continuidad completa. Las traslaciones son solo prueba geometrica axial: la parte capturada dista no mas que esa traslacion de algun punto del conductor, pero no acredita gap ni tecnologia. La parte no capturada podria estar cerca en otra direccion. Placa y mango se comprueban en posicion final y se alejan hacia fuera; cabezal queda sobre montaje y asciende con las envolventes de estudio. La diferencia booleana y el balance volumetrico no coinciden y se conservan sin atribuir causa. No es simulacion de descarga, gap, deformacion, vibracion ni certificacion de maquina.'}
    (Path(tempfile.gettempdir())/'culata_sin_acabado_acceso_fusion.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(output))

def run(_context: str):
    import tempfile
    normal=json.loads((ROOT/'data/fabricacion/recorrido-alb225-estandar-fusion.json').read_text(encoding='utf-8-sig'))['parametros_barrido']['fases']
    reduced=[phase for phase in normal if phase['nombre']!='acabado_estandar']
    execute(1.8,str(Path(tempfile.gettempdir())/'culata_sin_acabado_acceso_cnc.json'),
      (91.5,91.0,90.7,90.4,90.2,90.1),True,phases=reduced,postprocess=comprobar)
