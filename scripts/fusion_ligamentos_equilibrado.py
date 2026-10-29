"""Medición de ligamentos sobre copias locales, ejecutar mediante MCP Fusion."""
import hashlib, importlib.util, json, math
from datetime import datetime, timezone
from pathlib import Path
import adsk.core, adsk.fusion
ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')
CAD='data/cad/estudio/ciguenal-estudio.f3d'
STEP='data/cad/estudio/ciguenal-equilibrado-propuesta.step'
PROP='data/fabricacion/equilibrado-propuesta-fusion.json'
CON='data/fabricacion/conductos-y-equilibrado-nominal.json'
OUT=ROOT/'data/fabricacion/ligamentos-equilibrado.json'
def sha(s): return hashlib.sha256((ROOT/s).read_bytes()).hexdigest()
def describe(f, i):
    g=f.geometry
    d={'indice':i,'tipo':g.objectType.split('::')[-1], 'area_mm2':f.area*100,
       'caja_mm':[[x*10 for x in p.asArray()] for p in (f.boundingBox.minPoint,f.boundingBox.maxPoint)]}
    for attr in ('origin','center','axis','normal','radius'):
        v=getattr(g,attr,None)
        if v is not None:
            d[attr]=([x*(10 if attr in ('origin','center') else 1) for x in v.asArray()] if hasattr(v,'asArray') else v*10)
    return d
def run(_context):
    spec=importlib.util.spec_from_file_location('geometria_estudio',ROOT/'scripts/fusion_estudio_fabricacion.py')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    prop=json.loads((ROOT/PROP).read_text(encoding='utf-8-sig'))
    con=json.loads((ROOT/CON).read_text(encoding='utf-8-sig'))
    for path, expected in prop['huellas_sha256'].items(): assert sha(path)==expected, path
    assert sha(STEP)==prop['sha256_modelo']
    app=adsk.core.Application.get(); tm=adsk.fusion.TemporaryBRepManager.get(); docs=[]
    try:
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/CAD))); docs.append(doc)
        step=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(ROOT/STEP))); docs.append(step)
        def bodies(doc):
            d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
            return d,[b for c in d.allComponents for b in c.bRepBodies]
        d,bb=bodies(doc); sd,sb=bodies(step)
        assert len(bb)==len(sb)==1 and bb[0].faces.count==176 and sb[0].faces.count==187
        source=bb[0]; corrected=sb[0]; assert corrected.isSolid and corrected.lumps.count==1
        comp=d.rootComponent; meas=app.measureManager
        def dist(a,b):
            z=meas.measureMinimumDistance(a,b)
            assert z is not None
            return {'distancia_mm':z.value*10,'punto_1_mm':[v*10 for v in z.positionOne.asArray()], 'punto_2_mm':[v*10 for v in z.positionTwo.asArray()]}
        env=[]
        for e in con['conductos']['bocas']:
            p,u=e['punto_mm'],e['direccion']; lo,hi=e['intervalo_axial_envolvente_mm']
            env.append(comp.bRepBodies.add(m.tool(m.add(p,u,lo),m.add(p,u,hi),e['radio_envolvente_mm'])))
        removed=[]; cutters=[]; remaining=tm.copy(source); records=[]
        for pocket in prop['bolsillos']:
            p,end=pocket['boca_mm'],pocket['fin_mm']; u=[(b-a)/4 for a,b in zip(p,end)]
            ct=m.tool(m.add(p,u,-2),end,4); cutters.append(comp.bRepBodies.add(ct))
            rem=m.intersect(source,ct); removed.append(comp.bRepBodies.add(rem))
            assert tm.booleanOperation(remaining,ct,adsk.fusion.BooleanTypes.DifferenceBooleanType)
            entries=[]
            for i,f in enumerate(source.faces):
                q=dist(m.point(p),f)
                if q['distancia_mm']<1e-5 and all(a*10-1e-5 <= x <= b*10+1e-5 for a,x,b in zip(f.boundingBox.minPoint.asArray(),p,f.boundingBox.maxPoint.asArray())): entries.append(i)
            assert len(entries)==1, ('entrada_ambigua',[describe(source.faces.item(i),i) for i in entries],p)
            entry=entries[0]; distances=[]
            for i,f in enumerate(source.faces):
                q=dist(removed[-1],f); q['cara']=describe(f,i); distances.append(q)
            other=sorted((q for q in distances if q['cara']['indice']!=entry),key=lambda q:q['distancia_mm'])
            # Fondo plano del sólido retirado: plano perpendicular al eje que pasa por fin.
            bottom=[]
            for i,f in enumerate(removed[-1].faces):
                g=f.geometry
                if g.objectType==adsk.core.Plane.classType():
                    n=g.normal.asArray(); o=[v*10 for v in g.origin.asArray()]
                    if abs(abs(sum(a*b for a,b in zip(n,u)))-1)<1e-6 and abs(sum((a-b)*c for a,b,c in zip(o,end,u)))<1e-5: bottom.append(f)
            assert len(bottom)==1, ('fondo',len(bottom))
            fondo=sorted((dict(dist(bottom[0],f),cara=describe(f,i)) for i,f in enumerate(source.faces) if i!=entry),key=lambda q:q['distancia_mm'])
            oil=[dict(dist(cutters[-1],e),red=con['conductos']['bocas'][i]['red'],boca=con['conductos']['bocas'][i]['boca']) for i,e in enumerate(env)]
            records.append({'bolsillo':pocket,'cara_entrada':describe(source.faces.item(entry),entry),
                'caras_alcanzadas':[q for q in distances if q['distancia_mm']<1e-5],
                'otras_caras_ordenadas':other,'fondo_a_otras_caras_ordenadas':fondo,'envolventes':oil})
        pair=[]
        for i in range(4):
            for j in range(i+1,4): pair.append(dict(dist(removed[i],removed[j]),bolsillos=[i+1,j+1]))
        for a,b in ((remaining,corrected),(corrected,remaining)):
            dif=tm.copy(a); assert tm.booleanOperation(dif,b,adsk.fusion.BooleanTypes.DifferenceBooleanType); assert dif.faces.count==0, 'STEP no coincide'
        # Alternativa sencilla: Ø7,4; adelantar el primer fresado del segundo plano a 244°.
        alt=tm.copy(source); alt_records=[]; alt_removed=[]; alt_cut=[]
        for i,pocket in enumerate(prop['bolsillos']):
            angle=244 if i==1 else pocket['angulo_grados']
            a=math.radians(angle); radial=[0,math.sin(a),math.cos(a)]
            entry=source.faces.item(records[i]['cara_entrada']['indice']); plane=entry.geometry
            n=plane.normal.asArray(); o=[x*10 for x in plane.origin.asArray()]
            radius=sum(n[k]*o[k] for k in (1,2))/sum(n[k]*radial[k] for k in (1,2))
            p=[pocket['plano_x_mm'],radius*radial[1],radius*radial[2]]
            u=[-v for v in radial]; end=m.add(p,u,4)
            ct=m.tool(m.add(p,u,-2),end,3.7); cut=comp.bRepBodies.add(ct); alt_cut.append(cut)
            rem=comp.bRepBodies.add(m.intersect(source,ct)); alt_removed.append(rem)
            assert tm.booleanOperation(alt,ct,adsk.fusion.BooleanTypes.DifferenceBooleanType)
            distances=sorted((dict(dist(rem,f),cara=describe(f,j)) for j,f in enumerate(source.faces) if j!=records[i]['cara_entrada']['indice']),key=lambda q:q['distancia_mm'])
            oil=[dict(dist(cut,e),red=con['conductos']['bocas'][j]['red'],boca=con['conductos']['bocas'][j]['boca']) for j,e in enumerate(env)]
            bottom=[]
            for f in rem.faces:
                g=f.geometry
                if g.objectType==adsk.core.Plane.classType():
                    n=g.normal.asArray(); o=[v*10 for v in g.origin.asArray()]
                    if abs(abs(sum(x*y for x,y in zip(n,u)))-1)<1e-6 and abs(sum((x-y)*z for x,y,z in zip(o,end,u)))<1e-5: bottom.append(f)
            assert len(bottom)==1
            floor=sorted((dict(dist(bottom[0],f),cara=describe(f,j)) for j,f in enumerate(source.faces) if j!=records[i]['cara_entrada']['indice']),key=lambda q:q['distancia_mm'])
            alt_records.append({'angulo_grados':angle,'diametro_mm':7.4,'profundidad_mm':4,'boca_mm':p,'fin_mm':end,'otras_caras':distances,'fondo_a_otras_caras':floor,'envolventes':oil})
        alt_pairs=[dict(dist(alt_removed[i],alt_removed[j]),bolsillos=[i+1,j+1]) for i in range(4) for j in range(i+1,4)]
        alt_body=comp.bRepBodies.add(alt)
        spec2=importlib.util.spec_from_file_location('equilibrado',ROOT/'scripts/fusion_corregir_equilibrado_nominal.py'); eq=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(eq)
        alt_balance=eq.physical(alt_body)
        alternative={'bolsillos':alt_records,'distancias_entre_bolsillos':alt_pairs,'un_solido':alt_body.isSolid and alt_body.lumps.count==1,'equilibrado':alt_balance,'limites_guardados_g_mm':[53.08,46.134]}

        data={'estado':'medicion_parcial_no_cierra_espesor_ni_clasificacion_funcional','alternativa':alternative,'fecha_utc':datetime.now(timezone.utc).isoformat(),'metodo':'Cortador radial finito desde 2 mm fuera de boca hasta fondo; sólido retirado intersección con pieza original. Distancia mínima Fusion entre entidades BRep finitas, cm convertidos a mm. Se excluye únicamente la cara que contiene el centro de boca. Fondo plano contra todas las demás caras originales. Envolventes: cilindros completos con intervalos y radios tolerados. Pares: sólidos retirados. Distancia al fondo es mínima euclídea, no espesor dirigido por rayos.','comparacion_step_diferencia_bidireccional_vacia':True,'solido_corregido':True,'caras_original':176,'caras_step':187,'bolsillos':records,'distancias_entre_bolsillos':pair,'huellas_sha256':{p:sha(p) for p in [CAD,STEP,PROP,CON,'scripts/fusion_estudio_fabricacion.py','scripts/fusion_corregir_equilibrado_nominal.py','scripts/fusion_ligamentos_equilibrado.py']},'limites':'Medición geométrica nominal; no demuestra fatiga ni comportamiento físico. El mínimo desde el fondo a otras caras puede estar en un lateral y no prueba espesor a través del fondo. Falta clasificar funcionalmente las caras y verificar continuidad bajo el fondo; no se declara cumplido el criterio completo. La identificación de entrada combina distancia al plano y caja de cara; no acredita pertenencia exacta en contornos complejos.'}
        OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('RESULT',[(r['otras_caras_ordenadas'][0]['distancia_mm'],r['fondo_a_otras_caras_ordenadas'][0]['distancia_mm'],min(x['distancia_mm'] for x in r['envolventes'])) for r in records],pair)
    finally:
        for doc in reversed(docs): doc.close(False)





