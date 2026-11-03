"""Electrodos funcionales compensados y acceso normal/oblicuo; no tecnología EDM."""
import hashlib
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app=adsk.core.Application.get();initial=app.activeDocument;tm=adsk.fusion.TemporaryBRepManager.get()
    spec=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))['fuentes'][1]
    p=ROOT/spec['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==spec['sha256']
    doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    root=design.rootComponent;body=[b for c in design.allComponents for b in c.bRepBodies][0]
    assert body.faces.count==spec['caras']
    final=tm.copy(body)
    faces=[f for f in body.faces if adsk.core.Plane.cast(f.geometry)
        and abs(abs(f.geometry.origin.y*10)-90)<.00001 and abs(f.geometry.normal.y)>.999]
    results=[]
    def box(lo,hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))
    def export_shape(shape,filename):
        previous=app.activeDocument
        tool_doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        tool_design=adsk.fusion.Design.cast(app.activeProduct)
        tool_design.designType=adsk.fusion.DesignTypes.DirectDesignType
        tool_root=tool_design.rootComponent
        tool_root.bRepBodies.add(tm.copy(shape))
        folder=ROOT/'data/cad/herramientas/edm-laterales';folder.mkdir(parents=True,exist_ok=True)
        path=folder/filename
        assert tool_design.exportManager.execute(tool_design.exportManager.createSTEPExportOptions(str(path),tool_root))
        tool_doc.close(False);assert app.activeDocument==previous
        return {'archivo':str(path.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    for face in faces:
        side=1 if face.geometry.origin.y>0 else -1
        sketch=root.sketches.add(face)
        for curve in sketch.sketchCurves:curve.isConstruction=True
        direction=sketch.modelToSketchSpace(face.pointOnFace)
        projected=[];offset=[]
        for loop in face.loops:
            if not loop.isOuter:continue
            curves=adsk.core.ObjectCollection.create()
            for edge in loop.edges:
                for curve in sketch.project(edge):
                    curve.isConstruction=False;curves.add(curve);projected.append(curve)
            outer_area=max(p.areaProperties().area*100 for p in sketch.profiles)
            new=sketch.offset(curves,direction,.001)
            assert new and new.count
            offset.extend(list(new))
        for curve in projected:curve.isConstruction=True
        profile=max(list(sketch.profiles),key=lambda p:p.areaProperties().area)
        area=profile.areaProperties().area*100
        assert outer_area-500<area<outer_area
        assert outer_area>face.area*100+100
        feat=root.features.extrudeFeatures.addSimple(profile,adsk.core.ValueInput.createByReal(11),adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        electrode=tm.copy(root.bRepBodies.item(root.bRepBodies.count-1))
        assert abs(electrode.volume*1000-area*110)<.1
        move=adsk.core.Matrix3D.create();move.translation=adsk.core.Vector3D.create(0,side*.0011,0)
        assert tm.transform(electrode,move)
        probe=tm.copy(electrode)
        assert tm.booleanOperation(probe,final,adsk.fusion.BooleanTypes.IntersectionBooleanType)
        region=box([-566.5,-250,70.5591461723785],[-546.418878305483,250,81])
        main=tm.copy(electrode);assert tm.booleanOperation(main,region,adsk.fusion.BooleanTypes.DifferenceBooleanType)
        local=tm.copy(electrode);assert tm.booleanOperation(local,region,adsk.fusion.BooleanTypes.IntersectionBooleanType)
        main_collision=tm.copy(main);assert tm.booleanOperation(main_collision,final,adsk.fusion.BooleanTypes.IntersectionBooleanType)
        main_hit=main_collision.volume*1000 if main_collision.faces.count else 0
        assert main_hit<.001
        # Extrusión oblicua del frente local con orientación paralela conservada.
        local_doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        local_design=adsk.fusion.Design.cast(app.activeProduct);local_design.designType=adsk.fusion.DesignTypes.DirectDesignType
        local_root=local_design.rootComponent
        # Frente sobrepasa2mm el borde superior para cubrir la reserva2mm al
        # entrar oblicuamente. A45grados su cuerpo queda bajo el saliente.
        local=box([-566.408878305483,90.011 if side==1 else -90.031,70.54],
                  [-546.408878305483,90.031 if side==1 else -90.011,82.57])
        blank=local_root.bRepBodies.add(tm.copy(local))
        front=[f for f in blank.faces if adsk.core.Plane.cast(f.geometry)
            and abs(f.geometry.origin.y*10-side*90.011)<.00001 and abs(f.geometry.normal.y)>.999]
        assert len(front)==1
        path_sketch=local_root.sketches.add(local_root.xYConstructionPlane)
        start=front[0].pointOnFace;end=adsk.core.Point3D.create(start.x,start.y+side*11,start.z-11)
        line=path_sketch.sketchCurves.sketchLines.addByTwoPoints(path_sketch.modelToSketchSpace(start),path_sketch.modelToSketchSpace(end))
        path=local_root.features.createPath(line)
        sweep_input=local_root.features.sweepFeatures.createInput(front[0],path,adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        sweep_input.orientation=adsk.fusion.SweepOrientationTypes.ParallelOrientationType
        swept=local_root.features.sweepFeatures.add(sweep_input)
        angled=tm.copy(local_root.bRepBodies.item(local_root.bRepBodies.count-1))
        assert abs(angled.volume*1000-front[0].area*100*110)<.1
        angled_collision=tm.copy(angled);assert tm.booleanOperation(angled_collision,final,adsk.fusion.BooleanTypes.IntersectionBooleanType)
        angled_hit=angled_collision.volume*1000 if angled_collision.faces.count else 0
        local_doc.close(False)
        label='masY' if side==1 else 'menosY'
        main_file=export_shape(main,f'electrodo-lateral-{label}-principal.step')
        angled_file=export_shape(angled,f'electrodo-lateral-{label}-superior-oblicuo.step')
        results.append({'lado':side,'area_proyeccion_exterior_nominal_mm2':outer_area,
            'bocas':'Frente continuo sobre huecos finales para retirar tapas de preforma; no se presuponen abiertas. Cota frontal+gap impide avanzar dentro de conductos.',
            'gap_diseno_mm':.01,'reserva_frontal_mm':.001,
            'area_frente_compensado_mm2':area,'volumen_electrodo_completo_mm3':electrode.volume*1000,
            'invasion_final_sin_partir_mm3':probe.volume*1000 if probe.faces.count else 0,
            'curvas_offset':len(offset),'perfiles':sketch.profiles.count,
            'principal':{'volumen_mm3':main.volume*1000,'invasion_final_mm3':main_hit,**main_file},
            'superior_oblicuo':{'volumen_mm3':angled.volume*1000,'angulo_salida_hacia_menosZ_grados':45,
                                'sobrepaso_superior_diseno_mm':2.011,
                                'invasion_final_mm3':angled_hit,**angled_file}})
    print(json.dumps(results));doc.close(False);assert app.activeDocument==initial
    (ROOT/'data/fabricacion/electrodos-laterales-fusion.json').write_text(json.dumps({
        'script':'scripts/fusion_electrodos_laterales.py','fuente':spec,'resultados':results,
        'estado':'Electrodos funcionales compensados y partidos; geometria sin receta EDM. Gap0.01 es dimension de diseno a contrastar con tecnologia, no valor medido en T5. STEP propios, sin modificar geometria de pieza ni originales.'},ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
