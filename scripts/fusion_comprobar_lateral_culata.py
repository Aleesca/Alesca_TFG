"""Execute through Fusion MCP; generate and check the lateral study preform."""
import adsk.core
import adsk.fusion
import json
from pathlib import Path

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    initial = app.activeDocument
    mgr = adsk.fusion.TemporaryBRepManager.get()
    ops = adsk.fusion.BooleanTypes

    def box(x0, x1, y0, y1, z0, z1):
        return mgr.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create((x0+x1)/20, (y0+y1)/20, (z0+z1)/20),
            adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
            (x1-x0)/10, (y1-y0)/10, (z1-z0)/10))

    def boolean(a, b, op):
        result = mgr.copy(a)
        assert mgr.booleanOperation(result, mgr.copy(b), op)
        return result

    def swept_cylinder(x, z0, z1, y0, y1, radius):
        result = box(x-radius, x+radius, min(y0,y1), max(y0,y1), z0, z1)
        for z in (z0, z1):
            cyl = mgr.createCylinderOrCone(adsk.core.Point3D.create(x/10,y0/10,z/10),
                radius/10, adsk.core.Point3D.create(x/10,y1/10,z/10), radius/10)
            assert mgr.booleanOperation(result, cyl, ops.UnionBooleanType)
        return result

    def imported(name):
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(
            str(ROOT/'data/cad/estudio'/name)))
        design = adsk.fusion.Design.cast(app.activeProduct)
        return doc, design, design.rootComponent.bRepBodies.item(0)

    doc, design, body = imported('culata-radios-estudio.f3d')
    final = mgr.copy(body)
    face_tokens = []
    for face in body.faces:
        bb = face.boundingBox
        if abs(abs(bb.minPoint.y*10)-90)<0.01 and abs(bb.maxPoint.y-bb.minPoint.y)<1e-6:
            face_tokens.append(face.entityToken)
    reserves = []
    for token in face_tokens:
        face = design.findEntityByToken(token)[0]
        ex = design.rootComponent.features.extrudeFeatures
        inp = ex.createInput(face, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.2))
        feature = ex.add(inp)
        reserve = mgr.copy(feature.bodies.item(0))
        reserves.append(reserve)
    print(json.dumps({'reserve_bounds':[[b.boundingBox.minPoint.y*10,b.boundingBox.maxPoint.y*10] for b in reserves]}))
    doc.close(False)
    doc, design, body = imported('preforma-culata-estudio.f3d')
    variant = mgr.copy(body)
    stock = boolean(variant, final, ops.DifferenceBooleanType)
    for sign in (-1,1):
        slab = box(-700,100,90 if sign>0 else -92,92 if sign>0 else -90,-100,200)
        lateral = boolean(stock, slab, ops.IntersectionBooleanType)
        variant = boolean(variant, lateral, ops.DifferenceBooleanType)
    for reserve in reserves:
        variant = boolean(variant, reserve, ops.UnionBooleanType)
    doc.close(False)
    stock = boolean(variant, final, ops.DifferenceBooleanType)
    rows = []
    for sign in (-1,1):
        slab = box(-566.419,-510,90 if sign>0 else -92,92 if sign>0 else -90,-10,100)
        target = boolean(stock, slab, ops.IntersectionBooleanType)
        for diameter, xs, z0, z1 in (
            (25, (-553.919,-533.919,-513.919),17.5,68.059146),
            (10, (-561.419,-553.419,-545.419,-537.419,-529.419,-521.419,-513.419,-505.419),10,75.559146)):
            remaining = mgr.copy(target)
            hits = []
            for x in xs:
                cut = swept_cylinder(x,z0,z1,sign*90,sign*140,diameter/2)
                hit = boolean(cut, final, ops.IntersectionBooleanType)
                remaining = boolean(remaining,cut,ops.DifferenceBooleanType)
                hits.append({'x_mm':x,'collision_mm3':round(hit.volume*1000,1)})
            rows.append({'side':sign,'diameter_mm':diameter,'z_centros_mm':[z0,z1],'target_mm3':round(target.volume*1000,1),
                'remaining_mm3':round(remaining.volume*1000,1),'positions':hits})
    missing = boolean(final, variant, ops.DifferenceBooleanType)
    outdoc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    outdesign=adsk.fusion.Design.cast(app.activeProduct)
    outdesign.designType=adsk.fusion.DesignTypes.DirectDesignType
    saved=outdesign.rootComponent.bRepBodies.add(variant)
    saved.name='PF-CUL lateral: reserva 2 mm solo planos de junta'
    output=ROOT/'data/cad/estudio/preforma-culata-laterales.step'
    assert outdesign.exportManager.execute(outdesign.exportManager.createSTEPExportOptions(str(output)))
    outdoc.close(False)
    checkdoc=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(output)))
    checked=adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    reimport_missing=boolean(variant,checked,ops.DifferenceBooleanType).volume*1000
    reimport_extra=boolean(checked,variant,ops.DifferenceBooleanType).volume*1000
    checkdoc.close(False)
    result={'estado':'preforma_modelada_desahogo_rectilineo_interfiere','unidades':'mm y mm3',
        'preforma_step':output.relative_to(ROOT).as_posix(),
        'metodo_preforma':'PF-CUL-02 menos su reserva lateral en bandas y=+-90..92, mas extrusion normal 2 mm de los dos planos del final CUL-E-02; conserva las restantes reservas.',
        'metodo_barrido':'Envolvente continua de cilindro de corte y=+-90..140, trasladado en Z; union exacta de caja y cilindros de extremos. No incluye giro de filos, porta ni husillo.',
        'final_fuera_preforma_mm3':round(missing.volume*1000,3),
        'diferencias_reimportacion_mm3':[round(reimport_missing,3),round(reimport_extra,3)],
        'final_mm3':round(final.volume*1000,1),'variant_mm3':round(variant.volume*1000,1),'rows':rows,
        'conclusion':'La cobertura geometrica no equivale a mecanizado viable: los barridos invaden el resalte frontal. Reducir a diametro 10 con esta trayectoria tampoco lo resuelve. Los 12 s de desahogo siguen siendo una hipotesis sin trayectoria compatible demostrada.',
        'limites':'Se comprueban estas envolventes rectilineas; no se demuestra imposibilidad de otras orientaciones, herramientas o trayectorias. Sin FEM porque una deformacion elastica no resuelve interseccion geometrica nominal.'}
    (ROOT/'data/fabricacion/comprobacion-desahogo-lateral-culata.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))
    initial.activate()
