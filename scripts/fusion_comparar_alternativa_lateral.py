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



"""Reserva de los planos objetivo, separada del inventario de cajas laterales."""
import importlib.util
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def inspect(stock,final,initial,record):
    app=adsk.core.Application.get();previous=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    inter=adsk.fusion.BooleanTypes.IntersectionBooleanType
    diff=adsk.fusion.BooleanTypes.DifferenceBooleanType
    import types
    b=types.SimpleNamespace(box=box)
    doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design=adsk.fusion.Design.cast(app.activeProduct)
    design.designType=adsk.fusion.DesignTypes.DirectDesignType
    body=design.rootComponent.bRepBodies.add(tm.copy(final))
    original_volume=body.volume*1000
    cg=body.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy).centerOfMass
    stock_body=design.rootComponent.bRepBodies.add(tm.copy(stock))
    stock_cg=stock_body.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy).centerOfMass
    faces=[f for f in body.faces if adsk.core.Plane.cast(f.geometry)
        and abs(abs(f.geometry.origin.y*10)-90)<.00001 and abs(f.geometry.normal.y)>.999]
    assert len(faces)==2
    results=[];targets=[];air_regions=[]
    for face in faces:
        side=1 if face.geometry.origin.y>0 else -1
        row={'lado':side,'area_objetivo_mm2':face.area*100,'dominios':[],'adyacentes':[]}
        for loop in face.loops:
            if loop.isOuter:continue
            bounds=[edge.boundingBox for edge in loop.edges]
            x0=min(bb.minPoint.x*10 for bb in bounds);x1=max(bb.maxPoint.x*10 for bb in bounds)
            z0=min(bb.minPoint.z*10 for bb in bounds);z1=max(bb.maxPoint.z*10 for bb in bounds)
            radius=3.1
            hx=(x1-x0)/2-radius;hz=(z1-z0)/2-radius
            if hx<=0 or hz<=0:continue
            for fraction in (.9,.7,.5,.3):
                rect=[[(x0+x1)/2-fraction*hx,(z0+z1)/2-fraction*hz],
                      [(x0+x1)/2+fraction*hx,(z0+z1)/2+fraction*hz]]
                lo=[rect[0][0]-radius,90.0005 if side==1 else -105,rect[0][1]-radius]
                hi=[rect[1][0]+radius,105 if side==1 else -90.0005,rect[1][1]+radius]
                probe=b.box(lo,hi);assert tm.booleanOperation(probe,initial,inter)
                if probe.faces.count==0:
                    air_regions.append({'lado':side,'centros_xz_mm':rect,'caja_verificada_mm':[lo,hi],
                        'radio_envolvente_mm':radius,'interseccion_preforma_mm3':0})
                    break
        for edge in face.edges:
            for adjacent in edge.faces:
                if adjacent==face:continue
                g=adjacent.geometry;bb=adjacent.boundingBox
                row['adyacentes'].append({'tipo':g.objectType,'radio_mm':g.radius*10 if hasattr(g,'radius') else None,
                    'area_mm2':adjacent.area*100,'caja_mm':[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]]})
        for depth in (2,130):
            if depth==2:
                planar_feature=design.rootComponent.features.extrudeFeatures.addSimple(face,adsk.core.ValueInput.createByReal(.2),adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                planar_prism=tm.copy(design.rootComponent.bRepBodies.item(design.rootComponent.bRepBodies.count-1))
                assert tm.booleanOperation(planar_prism,stock,inter)
                assert tm.booleanOperation(planar_prism,final,diff)
                row['reserva_planos_sin_bocas_mm3']=planar_prism.volume*1000 if planar_prism.faces.count else 0
                sketch=design.rootComponent.sketches.add(face)
                for curve in sketch.sketchCurves:curve.isConstruction=True
                for loop in face.loops:
                    if loop.isOuter:
                        for edge in loop.edges:
                            for curve in sketch.project(edge):curve.isConstruction=False
                profile=max(list(sketch.profiles),key=lambda p:p.areaProperties().area)
                row['area_proyeccion_exterior_mm2']=profile.areaProperties().area*100
                row['area_bocas_proyectada_mm2']=row['area_proyeccion_exterior_mm2']-row['area_objetivo_mm2']
            feat=design.rootComponent.features.extrudeFeatures.addSimple(profile,adsk.core.ValueInput.createByReal(depth/10),adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
            prism=tm.copy(design.rootComponent.bRepBodies.item(design.rootComponent.bRepBodies.count-1))
            assert abs(prism.volume*1000-profile.areaProperties().area*100*depth)<.1
            assert abs(body.volume*1000-original_volume)<.01
            blocked=b.box([-566.418878305483,-250,70.5591461723785],[-546.418878305483,250,80.55914617237852])
            local=tm.copy(prism);assert tm.booleanOperation(local,blocked,inter)
            main=tm.copy(prism);assert tm.booleanOperation(main,blocked,diff)
            for name,shape in [('principal_normal',main),('superior_izquierdo',local)]:
                probe=tm.copy(shape);assert tm.booleanOperation(probe,final,inter)
                collision=probe.volume*1000 if probe.faces.count else 0
                entry={'dominio':name,'profundidad_prisma_mm':depth,'volumen_prisma_mm3':shape.volume*1000,'invasion_final_mm3':collision}
                if depth==2:
                    targets.append({'lado':side,'dominio':name,'shape':tm.copy(shape)})
                    for key,state in [('reserva_inicial_mm3',initial),('reserva_actual_mm3',stock)]:
                        p=tm.copy(shape);assert tm.booleanOperation(p,state,inter);assert tm.booleanOperation(p,final,diff)
                        entry[key]=p.volume*1000 if p.faces.count else 0
                    # Secciones medias de reserva por estratos normales al plano.
                    # No son el area electrica activa ni la envolvente del electrodo.
                    levels=(0.,.001,.01,.1,.7,1.,1.5,2.)
                    layers=[]
                    for lower,upper in zip(levels,levels[1:]):
                        y0,y1=sorted((side*(90+lower),side*(90+upper)))
                        slab=b.box([-1000,y0,-100],[100,y1,200])
                        part=tm.copy(shape)
                        assert tm.booleanOperation(part,slab,inter)
                        assert tm.booleanOperation(part,stock,inter)
                        assert tm.booleanOperation(part,final,diff)
                        volume=part.volume*1000 if part.faces.count else 0.
                        layers.append({'distancia_plano_mm':[lower,upper],
                            'reserva_mm3':volume,'seccion_media_reserva_mm2':volume/(upper-lower)})
                    layer_balance=sum(layer['reserva_mm3'] for layer in layers)-entry['reserva_actual_mm3']
                    # La particion fina introduce no aditividad del nucleo BRep.
                    # Conservar la discrepancia, sin corregir ni repartir volumen.
                    assert abs(layer_balance)<1., f'Estratos: lado={side}, dominio={name}, diferencia={layer_balance}'
                    entry['diferencia_particion_estratos_mm3']=layer_balance
                    entry['tolerancia_balance_estratos_mm3']=1.
                    entry['estratos_reserva_normal']=layers
                row['dominios'].append(entry)
        difference=sum(x['reserva_actual_mm3'] for x in row['dominios'] if x['profundidad_prisma_mm']==2)-row['reserva_planos_sin_bocas_mm3']
        row['diferencia_integracion_bocas_mm3']=difference
        row['reserva_tapas_bocas_mm3']=difference if abs(difference)>.01 else 0
        assert row['reserva_tapas_bocas_mm3']>=-.001
        results.append(row)
    previous.activate();assert app.activeDocument==previous
    edm=json.loads((ROOT/'data/fabricacion/electrodos-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    adjacent=json.loads((ROOT/'data/fabricacion/cobertura-adyacentes-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    assert not adjacent['excepciones']
    after=tm.copy(stock);edm_states=[]
    for target in targets:
        side=target['lado'];name=target['dominio']
        key='principal' if name=='principal_normal' else 'superior_oblicuo'
        source=next(r for r in edm['resultados'] if r['lado']==side)[key]
        path=ROOT/source['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
        tool_doc=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        tool_design=adsk.fusion.Design.cast(tool_doc.products.itemByProductType('DesignProductType'))
        tools=[b for c in tool_design.allComponents for b in c.bRepBodies];assert len(tools)==1
        tool=tm.copy(tools[0]);previous.activate()
        before=after.volume*1000
        assert tm.booleanOperation(after,target['shape'],diff)
        plane_removed=before-after.volume*1000
        r6_removed=0.;r6_shapes=[]
        if name=='principal_normal':
            for notch in adjacent['rebajes_R6']:
                if notch['lado']!=side:continue
                shape=b.box(*notch['caja_objetivo_mm'])
                assert tm.booleanOperation(shape,stock,inter)
                assert tm.booleanOperation(shape,final,diff)
                r6_shapes.append(tm.copy(shape))
                prior=after.volume*1000
                assert tm.booleanOperation(after,shape,diff)
                r6_removed+=prior-after.volume*1000
            print('R6', side, r6_removed)
        target_removed=plane_removed+r6_removed
        before_extra=after.volume*1000
        # Toda la geometría conductora puede erosionar reserva durante entrada;
        # no basta verificar la penetración del frente ideal en el último estado.
        assert tm.booleanOperation(after,tool,diff), f'Diferencia del conductor fallida: lado={side}, dominio={name}'
        extra=before_extra-after.volume*1000
        remaining=tm.copy(target['shape']);assert tm.booleanOperation(remaining,after,inter)
        assert tm.booleanOperation(remaining,final,diff)
        residual=remaining.volume*1000 if remaining.faces.count else 0
        assert residual<.01
        r6_residual=0.
        for shape in r6_shapes:
            assert tm.booleanOperation(shape,after,inter)
            r6_residual+=shape.volume*1000 if shape.faces.count else 0.
        assert r6_residual<.001
        edm_states.append({'lado':side,'dominio':name,'retirada_objetivo_mm3':target_removed,
            'retirada_objetivo_plano_mm3':plane_removed,'retirada_rebajes_R6_mm3':r6_removed,
            'retirada_adicional_acceso_mm3':extra,'reserva_objetivo_nominal_restante_mm3':residual,
            'reserva_R6_nominal_restante_mm3':r6_residual,
            'volumen_estado_mm3':after.volume*1000})
    assert abs(stock.volume*1000-after.volume*1000-sum(s['retirada_objetivo_mm3']+s['retirada_adicional_acceso_mm3'] for s in edm_states))<.001
    fixture=json.loads((ROOT/'data/fabricacion/amarre-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    contacts=[]
    for contact in fixture['resultados'][0]['aprietes_elegidos']:
        x,y,z=contact['centro_mm']
        for label,z0,z1 in [('base',0,.1),('apriete',z-.1,z)]:
            probe=tm.createCylinderOrCone(adsk.core.Point3D.create(x/10,y/10,z0/10),.6,
                adsk.core.Point3D.create(x/10,y/10,z1/10),.6)
            assert tm.booleanOperation(probe,after,inter)
            area=probe.volume*1000/.1 if probe.faces.count else 0
            assert abs(area-3.141592653589793*36)<.001
            contacts.append({'tipo':label,'centro_xy_mm':[x,y],'area_mm2':area})
    assert tm.exportToFile([after], str(Path(__import__('tempfile').gettempdir()) / ('culata_edm_' + etiqueta + '.sat')))
    out={'script':'scripts/fusion_reserva_objetivo_laterales.py',
        'estado_reconstruido':'data/fabricacion/recorrido-alb225-estandar-fusion.json',
        'fuentes_cad':'data/fabricacion/reserva-laterales-fusion.json#/fuentes',
        'centro_masa_final_mm':[v*10 for v in cg.asArray()],
        'centro_masa_estado_CNC_mm':[v*10 for v in stock_cg.asArray()],
        'regiones_aire_acreditadas':air_regions,
        'metodo_vacios':'Subrectangulos interiores de bocas identificadas por lazos CAD; caja activa ampliada hastaR3.1 y |Y|90.0005..105 vacia frente a preforma. Radio incluye0.6mm transversal de sensibilidad para ALB larga. No se supone abierta una boca por ser hueco del final: cada caja se contrasta con preforma, superset de estados por sustraccion. Solo se acelera dentro de rectangulos acreditados; no se extrapola a todo el hueco.',
        'estados_edm_ideales':edm_states,'contactos_conservados_tras_edm':contacts,
        'cobertura_adyacentes':'data/fabricacion/cobertura-adyacentes-laterales-fusion.json',
        'volumen_antes_EDM_mm3':stock.volume*1000,'volumen_despues_EDM_ideal_mm3':after.volume*1000,
        'metodo':'Caras planas reales identificadas por y±90/normalY. Se mide plano con todos sus huecos y ademas se extruye su contorno EXTERIOR relleno: las tapas de preforma sobre bocas finales no se descuentan antes de abrirlas. Prisma2mm intersectado con preforma y estado mecanizado menos final. Prisma130mm prueba acceso normal desde fuera. Particion disjunta del rincon superior izquierdo sombreado; no confundir proyeccion de interfaz con toda banda.',
        'metodo_estratos':'Particion disjunta del objetivo de2mm a distancias0,.001,.01,.1,.7,1,1.5,2mm del plano final. En cada estrato se intersecta la reserva CNC con prisma y caja, menos final; volumen/espesor es seccion media geometrica. Se conserva no aditividad BRep menor1mm3 por dominio, misma tolerancia de particion del barrido; no se reparte ni sustituye el volumen objetivo original. No es area instantanea maxima, area electrica activa ni simulacion de descarga. En rincon a45grados la particion sigue normalY, no profundidad del ram. Retirada adicional de entrada se conserva aparte en estados EDM. Umbrales de inventario, no seleccion de fases de generador.',
        'resultados':results,
        'alcance':'Inventario y estados BRep nominales. Estado EDM usa envolvente ideal de descarga sobre proyeccion objetivo y rebajesR6 asignados, mas reserva intersectada por cuerpo conductor en entrada; R6 se resta antes del conductor para no contarlo tambien como acceso. No simula descargas ni acredita gap real. Reserva1um de acabado no representada por este cierre ideal exacto. Destino de adyacentes en cobertura-adyacentes-laterales-fusion.json, sin atribuir mecanizado a paredes conservadas de conductos.'}
    (Path(__import__('tempfile').gettempdir())/('culata_edm_' + etiqueta + '.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'centro_masa_mm':out['centro_masa_final_mm'],'dominios':[r['dominios'] for r in results]}))



def run(_context: str):
    global etiqueta
    import tempfile
    normal = json.loads((ROOT/'data/fabricacion/recorrido-alb225-estandar-fusion.json').read_text(encoding='utf-8-sig'))['parametros_barrido']['fases']
    reduced = [phase for phase in normal if phase['nombre'] != 'acabado_estandar']
    for etiqueta, phases in [('original',normal),('sin_acabado',reduced)]:
        execute(1.8, str(Path(tempfile.gettempdir())/('culata_cnc_'+etiqueta+'.json')), (91.5,91.0,90.7,90.4,90.2,90.1,90.001), True, phases=phases, postprocess=inspect)
    tm=adsk.fusion.TemporaryBRepManager.get()
    original=tm.createFromFile(str(Path(tempfile.gettempdir())/'culata_edm_original.sat')).item(0)
    nuevo=tm.createFromFile(str(Path(tempfile.gettempdir())/'culata_edm_sin_acabado.sat')).item(0)
    diff=adsk.fusion.BooleanTypes.DifferenceBooleanType
    a=tm.copy(original); b=tm.copy(nuevo)
    assert tm.booleanOperation(a,nuevo,diff)
    assert tm.booleanOperation(b,original,diff)
    result={'original_menos_nuevo_mm3':a.volume*1000 if a.faces.count else 0,'nuevo_menos_original_mm3':b.volume*1000 if b.faces.count else 0,'caras': [original.faces.count,nuevo.faces.count]}
    (Path(tempfile.gettempdir())/'culata_comparacion_fusion.json').write_text(json.dumps(result),encoding='utf-8')
    print(json.dumps(result))
