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
        doc.close(False)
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


def run(_context: str):
    execute()


