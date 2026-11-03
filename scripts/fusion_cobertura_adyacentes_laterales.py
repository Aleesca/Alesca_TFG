"""Cobertura BRep de adyacentes y ampliación conformada R6 del principal EDM.\n\nOrden MCP: fusion_electrodos_laterales, este script, fusion_montaje_edm_laterales.\nEl segundo importa STEP propios con SHA y añade frente R6 (unión idempotente)."""
import hashlib
import importlib.util
import json
from pathlib import Path
import adsk.core
import adsk.fusion
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def inspect(stock,final,initial,record):
    app=adsk.core.Application.get();previous=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get();BT=adsk.fusion.BooleanTypes
    def op(a,b,kind):
        c=tm.copy(a);assert tm.booleanOperation(c,b,kind);return c
    def vol(b):return b.volume*1000 if b.faces.count else 0.
    def bounds(f):return [[v*10 for v in p.asArray()] for p in (f.boundingBox.minPoint,f.boundingBox.maxPoint)]
    def box(lo,hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),*[(b-a)/10 for a,b in zip(lo,hi)]))
    def support(a,b):
        if a.objectType!=b.objectType:return False
        if adsk.core.Plane.cast(a):
            return abs(abs(a.normal.dotProduct(b.normal))-1)<1e-8 and abs(a.origin.vectorTo(b.origin).dotProduct(a.normal))<1e-6
        if adsk.core.Cylinder.cast(a):
            return abs(a.radius-b.radius)<1e-6 and abs(abs(a.axis.dotProduct(b.axis))-1)<1e-8 and a.origin.vectorTo(b.origin).crossProduct(a.axis).length<1e-6
        return False
    doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design=adsk.fusion.Design.cast(app.activeProduct);design.designType=adsk.fusion.DesignTypes.DirectDesignType
    body=design.rootComponent.bRepBodies.add(tm.copy(final));pre=design.rootComponent.bRepBodies.add(tm.copy(initial))
    planes=[f for f in body.faces if adsk.core.Plane.cast(f.geometry) and abs(abs(f.geometry.origin.y*10)-90)<1e-5 and abs(f.geometry.normal.y)>.999]
    inventories=[];notches=[]
    for plane in planes:
        side=1 if plane.geometry.origin.y>0 else -1
        unique=[]
        for edge in plane.edges:
            for f in edge.faces:
                if f!=plane and f not in unique:unique.append(f)
        assert len(unique)==51
        for f in unique:
            remainder=tm.copy(f)
            for pf in pre.faces:
                if support(f.geometry,pf.geometry) and remainder.faces.count:
                    assert tm.booleanOperation(remainder,tm.copy(pf),BT.DifferenceBooleanType)
            area=remainder.area*100 if remainder.faces.count else 0.
            bb=bounds(f);g=f.geometry
            is_r6=adsk.core.Cylinder.cast(g) and abs(g.radius*10-6)<.001 and abs(g.axis.x)>.999
            endwall=adsk.core.Plane.cast(g) and abs(g.normal.x)>.999 and bb[1][2]>70.559 and any(abs(g.origin.x*10-x)<1e-5 for x in (-332.418878305483,-307.418878305483,-69.5188783054833,-44.5188783054833))
            top=adsk.core.Plane.cast(g) and abs(g.normal.z)>.999 and abs(g.origin.z*10-80.5591461723785)<1e-5
            assignment='conservar_preforma' if area<.001 else 'CUL-01.2' if top else 'EDM_principal_conformado_R6' if is_r6 or endwall else 'EDM_lateral_existente_borde_Z5' if adsk.core.Plane.cast(g) and abs(g.normal.z)>.999 and abs(g.origin.z*10-5)<1e-5 else 'EDM_lateral_existente_extremo_X' if adsk.core.Plane.cast(g) and abs(g.normal.x)>.999 and abs(g.origin.x*10+566.418878305483)<1e-5 else 'excepcion_sin_asignar'
            inventories.append({'lado':side,'tipo':g.objectType,'caja_mm':bb,'area_mm2':f.area*100,'area_no_coincidente_preforma_mm2':area,'asignacion':assignment})
            if is_r6:notches.append((side,bb,g.radius*10,g.origin.z*10))
    assert len(notches)==4
    for entry in inventories:
        label=entry['asignacion']
        entry['operacion']=None if label=='conservar_preforma' else 'CUL-01.2' if label=='CUL-01.2' else 'CUL-01.3'
        entry['montaje']=None if label=='conservar_preforma' else 'CUL-A' if label=='CUL-01.2' else 'CUL-LAT-EDM'
        entry['dominios_EDM']=['principal_normal','superior_izquierdo'] if label=='EDM_lateral_existente_extremo_X' else ['principal_normal'] if label.startswith('EDM') else []
        entry['estado_entrada']='Preforma: conservar superficie coincidente' if label=='conservar_preforma' else 'Despues de CNC y EDM laterales; cierres brutos' if label=='CUL-01.2' else 'Estado CNC encadenado de recorrido-alb225-estandar-fusion.json'
    edm_path=ROOT/'data/fabricacion/electrodos-laterales-fusion.json'
    edm=json.loads(edm_path.read_text(encoding='utf-8-sig'))
    after=tm.copy(stock);results=[]
    for row in edm['resultados']:
        side=row['lado'];source=row['principal'];path=ROOT/source['archivo']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
        td=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        de=adsk.fusion.Design.cast(td.products.itemByProductType('DesignProductType'))
        main=tm.copy([b for c in de.allComponents for b in c.bRepBodies][0]);td.close(False)
        for s,bb,r,zc in notches:
            if s!=side:continue
            x0,x1=bb[0][0],bb[1][0];y0,y1=sorted((side*90,side*98))
            region=box([x0,y0,bb[0][2]],[x1,y1,bb[1][2]])
            target=op(op(region,stock,BT.IntersectionBooleanType),final,BT.DifferenceBooleanType)
            initial_target=op(op(region,initial,BT.IntersectionBooleanType),final,BT.DifferenceBooleanType)
            # Section YZ: arc R-gap, puis intervalle continu jusqu'au dos Y200.011.
            # X inset protects both sharp endwalls; no invented endwall radius.
            gap=.011;rr=r-gap
            cylinder=tm.createCylinderOrCone(adsk.core.Point3D.create((x0+gap)/10,side*9.6,zc/10),rr/10,adsk.core.Point3D.create((x1-gap)/10,side*9.6,zc/10),rr/10)
            yl,yh=sorted((side*90.011,side*200.011))
            clip=box([x0+gap,yl,zc],[x1-gap,yh,zc+rr])
            tip=op(cylinder,clip,BT.IntersectionBooleanType)
            a,b=sorted((side*96,side*200.011))
            tip=op(tip,box([x0+gap,a,zc],[x1-gap,b,zc+rr]),BT.UnionBooleanType)
            tip=op(tip,box([x0+gap,yl,zc-.02],[x1-gap,yh,zc+.001]),BT.UnionBooleanType)
            main=op(main,tip,BT.UnionBooleanType)
            # Ideal nominal discharge adds the exact local cavity; compensated copper is separate.
            before=vol(after);after=op(after,target,BT.DifferenceBooleanType)
            residual=vol(op(op(region,after,BT.IntersectionBooleanType),final,BT.DifferenceBooleanType))
            assert residual<.001
            results.append({'lado':side,'caja_objetivo_mm':[[x0,y0,bb[0][2]],[x1,y1,bb[1][2]]],'reserva_preforma_mm3':vol(initial_target),'reserva_CNC_mm3':vol(target),'retirada_ideal_incremental_mm3':before-vol(after),'residuo_ideal_mm3':residual,'radio_final_mm':r,'radio_cobre_mm':rr,'gap_mas_reserva_mm':gap})
        assert vol(op(main,final,BT.IntersectionBooleanType))<.001
        end=tm.copy(main);tr=adsk.core.Matrix3D.create();tr.translation=adsk.core.Vector3D.create(0,side*2,0);assert tm.transform(end,tr)
        swept=op(main,end,BT.UnionBooleanType)
        assert vol(op(swept,final,BT.IntersectionBooleanType))<.001
        assert vol(op(end,initial,BT.IntersectionBooleanType))<.001
        assert main.isValid and main.isSolid and main.lumps.count==1
        tool_doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        tool_design=adsk.fusion.Design.cast(app.activeProduct);tool_design.designType=adsk.fusion.DesignTypes.DirectDesignType
        tool_design.rootComponent.bRepBodies.add(main)
        assert tool_design.exportManager.execute(tool_design.exportManager.createSTEPExportOptions(str(path),tool_design.rootComponent))
        tool_doc.close(False)
        source.update({'volumen_mm3':vol(main),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'ampliacion_R6':'data/fabricacion/cobertura-adyacentes-laterales-fusion.json'})
    doc.close(False);assert app.activeDocument==previous
    edm_path.write_text(json.dumps(edm,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    out={'script':'scripts/fusion_cobertura_adyacentes_laterales.py','fuentes':'data/fabricacion/reserva-laterales-fusion.json#/fuentes','adyacentes_unicos_por_lado':51,'inventario':inventories,'rebajes_R6':results,'volumen_CNC_mm3':vol(stock),'volumen_tras_R6_ideal_mm3':vol(after),'poses_adicionales':0,'continuidad':'Cada sección XZ del principal ampliado es un intervalo Y desde frente hasta200.011; unión posiciones0/20 cubre exactamente traslación continua normal0..20. Retirada inversa. Compensación radial y endwalls0.011mm; plano inferior conecta al principal. BRep final no invadido; montaje completo debe revalidarse con fusion_montaje_edm_laterales.py.','limites':'Descarga nominal local ideal, no receta EDM ni Ra. El cobre deja gap+reserva0.011mm radial y en endwalls. Volumen R6 se suma al cálculo temporal; no equivale a volumen retirado por cobre. Conductos conservados por coincidencia de hojas y no invasión de final.','excepciones':[r for r in inventories if r['asignacion']=='excepcion_sin_asignar']}
    (ROOT/'data/fabricacion/cobertura-adyacentes-laterales-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'rebajes':results,'excepciones':out['excepciones']}))


def run(_context: str):
    spec=importlib.util.spec_from_file_location('sequence',ROOT/'scripts/fusion_recorrido_alb225_laterales.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    current=json.loads((ROOT/'data/fabricacion/recorrido-alb225-estandar-fusion.json').read_text(encoding='utf-8-sig'))['parametros_barrido']
    m.execute(current['paso_max_mm'],'data/fabricacion/recorrido-alb225-estandar-fusion.json',tuple(current['punta_abs_y_mm']),True,current['fases'],postprocess=inspect)


