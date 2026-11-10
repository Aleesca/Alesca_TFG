"""Build and check nominal lateral sealing interfaces through Fusion MCP.

The intake gasket is a study design, derived from the existing exhaust
interface. This is a manufacturing definition, not engine sealing validation.
"""
import adsk.core
import adsk.fusion
import hashlib
import json
import math
from pathlib import Path

ROOT = Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app = adsk.core.Application.get()
    initial = app.activeDocument
    mgr = adsk.fusion.TemporaryBRepManager.get()
    ops = adsk.fusion.BooleanTypes

    def boolean(a, b, op):
        result = mgr.copy(a)
        assert mgr.booleanOperation(result, mgr.copy(b), op)
        return result

    def box(x0, x1, y0, y1, z0, z1):
        return mgr.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create((x0+x1)/20, (y0+y1)/20, (z0+z1)/20),
            adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
            (x1-x0)/10, (y1-y0)/10, (z1-z0)/10))

    def cylinder(x, z, y0, y1, radius):
        return mgr.createCylinderOrCone(adsk.core.Point3D.create(x/10, y0/10, z/10), radius/10,
            adsk.core.Point3D.create(x/10, y1/10, z/10), radius/10)

    def sweep(x0, x1, z, y0, y1, radius):
        result = box(x0, x1, min(y0, y1), max(y0, y1), z-radius, z+radius)
        for x in (x0, x1):
            result = boolean(result, cylinder(x, z, y0, y1, radius), ops.UnionBooleanType)
        return result

    assembly_path = ROOT/'data/cad/Culata.step'
    final_path = ROOT/'data/cad/estudio/culata-radios-estudio.f3d'
    doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(assembly_path)))
    root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
    original = next(o for o in root.allOccurrences if o.name == 'Culata:1').bRepBodies.item(0)
    gasket = next(o for o in root.allOccurrences if o.name == 'Junta Colector:1').bRepBodies.item(0)
    manifold = next(o for o in root.allOccurrences if o.name == 'Colector Escape:1').bRepBodies.item(0)
    lat = next(f for f in original.faces if abs(f.area*100-30830.978) < 0.01)
    floor = next(f for f in original.faces if abs(f.area*100-96911.836) < 0.01)
    matrix = adsk.core.Matrix3D.create()
    matrix.setToRotation(math.radians(8), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 0))
    p, q = lat.pointOnFace.copy(), floor.pointOnFace.copy()
    p.transformBy(matrix)
    q.transformBy(matrix)
    matrix.translation = adsk.core.Vector3D.create(-23.6394269357519, 9-p.y, -q.z)
    exhaust = mgr.copy(gasket)
    exhaust_manifold = mgr.copy(manifold)
    assert mgr.transform(exhaust, matrix) and mgr.transform(exhaust_manifold, matrix)
    doc.close(False)
    intake = mgr.copy(exhaust)
    mirror = adsk.core.Matrix3D.create()
    mirror.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 3))
    assert mgr.transform(intake, mirror)
    centers = [-490.918878305483, -376.918878305483, -262.918878305483, -148.918878305483]
    for x in centers:
        intake = boolean(intake, cylinder(x, 30.5, -94, -88, 17), ops.DifferenceBooleanType)
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(final_path)))
    design = adsk.fusion.Design.cast(app.activeProduct)
    final_body = design.rootComponent.bRepBodies.item(0)
    final = mgr.copy(final_body)
    lateral_faces = []
    reserves = []
    for sign in (1, -1):
        face = next(f for f in final_body.faces if abs(f.boundingBox.minPoint.y-sign*9) < 1e-6
            and abs(f.boundingBox.maxPoint.y-sign*9) < 1e-6 and f.area > 100)
        lateral_faces.append({'lado': sign, 'area_mm2': face.area*100})
        inp = design.rootComponent.features.extrudeFeatures.createInput(face, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.2))
        feature = design.rootComponent.features.extrudeFeatures.add(inp)
        reserve = mgr.copy(feature.bodies.item(0))
        assert max(abs(reserve.boundingBox.minPoint.y), abs(reserve.boundingBox.maxPoint.y)) > 9.19
        reserves.append((sign, reserve))
    doc.close(False)
    rows = []
    local_reserves = []
    for sign, seal in ((1, exhaust), (-1, intake)):
        face = next(f for f in seal.faces if abs(f.boundingBox.minPoint.y-sign*9) < 1e-5
            and abs(f.boundingBox.maxPoint.y-sign*9) < 1e-5 and f.area > 100)
        imprint = mgr.imprintOverlapBodies(seal, final, True)
        assert imprint[0]
        contact_area = sum(f.area*100 for f in imprint[3])
        rings = []
        radius = 15 if sign == 1 else 17
        port_z = 30 if sign == 1 else 30.5
        for x in centers:
            ring = boolean(cylinder(x, port_z, sign*90.01, sign*91.99, radius+5),
                cylinder(x, port_z, sign*89, sign*93, radius+0.001), ops.DifferenceBooleanType)
            rings.append(boolean(ring, seal, ops.DifferenceBooleanType).volume*1000)
        # Margin: 1 mm in X and above; 0.5 mm below the whole gasket.
        pad = box(-535.918878305483, -103.918878305483, *sorted((sign*85, sign*95)), 7.0, 53.5)
        reserve = boolean(next(b for s, b in reserves if s == sign), pad, ops.IntersectionBooleanType)
        datum = boolean(next(b for s, b in reserves if s == sign),
            cylinder(-550, 30, sign*85, sign*95, 8), ops.IntersectionBooleanType)
        local_reserves.append(boolean(reserve, datum, ops.UnionBooleanType))
        head = sweep(-533.5, -70, 37.2, sign*90, sign*140, 31.5)
        neck = sweep(-533.5, -70, 37.2, sign*140, sign*200, 16)
        holder = sweep(-533.5, -70, 37.2, sign*200, sign*260, 25)
        spindle = sweep(-533.5, -70, 37.2, sign*260, sign*400, 60)
        rows.append({'lado': sign, 'area_junta_mm2': face.area*100, 'area_contacto_nominal_mm2': contact_area,
            'anillos_5mm_fuera_junta_mm3': rings, 'reserva_pad_mm3': reserve.volume*1000,
            'reserva_fuera_barrido_mm3': boolean(reserve, sweep(-533.5, -70, 37.2, sign*90, sign*140, 30.7), ops.DifferenceBooleanType).volume*1000,
            'reserva_datum_mm3': datum.volume*1000,
            'reserva_datum_fuera_corte_mm3': boolean(datum, sweep(-533.5, -70, 37.2, sign*90, sign*140, 30.7), ops.DifferenceBooleanType).volume*1000,
            'intersecciones_final_mm3': {name: boolean(b, final, ops.IntersectionBooleanType).volume*1000
                for name, b in (('cabeza', head), ('cuello', neck), ('porta', holder), ('husillo', spindle))}})
    previous_path = ROOT/'data/cad/estudio/preforma-culata-laterales.step'
    doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(previous_path)))
    preform = mgr.copy(adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0))
    doc.close(False)
    for sign, reserve in reserves:
        preform = boolean(preform, reserve, ops.DifferenceBooleanType)
    for reserve in local_reserves:
        preform = boolean(preform, reserve, ops.UnionBooleanType)
    for row in rows:
        sign = row['lado']
        # The right approach is outside the reserved patch. The head retracts
        # normally on the left after the cut; these volumes include the links.
        entry = cylinder(-70, 37.2, sign*90, sign*550, 31.5)
        exit_body = cylinder(-533.5, 37.2, sign*90, sign*550, 31.5)
        rear = sweep(-533.5, -70, 37.2, sign*93, sign*140, 31.5)
        row['enlaces_cabeza_final_mm3'] = {
            'aproximacion_derecha': boolean(entry, final, ops.IntersectionBooleanType).volume*1000,
            'retirada_izquierda': boolean(exit_body, final, ops.IntersectionBooleanType).volume*1000}
        row['cuerpo_no_cortante_preforma_mm3'] = boolean(rear, preform, ops.IntersectionBooleanType).volume*1000
        row['aproximacion_derecha_preforma_mm3'] = boolean(entry, preform, ops.IntersectionBooleanType).volume*1000
    missing = boolean(final, preform, ops.DifferenceBooleanType).volume*1000
    assert missing < 0.01
    exports = []
    for body, name in ((preform, 'preforma-culata-juntas.step'), (intake, 'junta-admision-estudio.step')):
        outdoc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        outdesign = adsk.fusion.Design.cast(app.activeProduct)
        outdesign.designType = adsk.fusion.DesignTypes.DirectDesignType
        saved = outdesign.rootComponent.bRepBodies.add(body)
        path = ROOT/'data/cad/estudio'/name
        assert outdesign.exportManager.execute(outdesign.exportManager.createSTEPExportOptions(str(path)))
        outdoc.close(False)
        checkdoc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        checkbody = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
        delta = [boolean(a, b, ops.DifferenceBooleanType).volume*1000 for a, b in ((body, checkbody), (checkbody, body))]
        assert max(delta) < 0.01
        exports.append({'archivo': path.relative_to(ROOT).as_posix(), 'diferencias_reimportacion_mm3': delta})
        checkdoc.close(False)
    result = {'estado': 'interfaz_nominal_propuesta_comprobacion_geometrica',
        'entradas_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in (assembly_path, final_path, previous_path)},
        'escape': 'Huella completa de Junta Colector:1 del STEP de ensamblaje; no se reduce el contorno para evitar obstaculos.',
        'admision': 'Diseno de estudio: giro de la junta de escape 180 grados alrededor de X por z=30 mm y sustitucion de las cuatro aberturas por diametro 34 con centros en z=30.5 mm, medidos en CUL-E-02. No es un colector de admision existente ni una especificacion de fabricante.',
        'criterio_sellado': 'Se propone conservar un anillo continuo nominal de al menos 5 mm alrededor de cada boca, incluido en toda la huella de junta. Valor propio del estudio, no anchura universal ni demostracion termomecanica de estanqueidad.',
        'huella_envolvente_xz_mm': [[-534.918878305483, 7.5], [-104.918878305483, 52.5]],
        'pad_proceso_xz_mm': [[-535.918878305483, 7.0], [-103.918878305483, 53.5]],
        'datum_adicional': 'Reserva local circular de 2 mm, diametro 16 en X=-550 Z=30 por lado, retirada por la misma pasada de plato. Conserva las huellas B existentes de diametro 12; no forma parte del sellado. La segunda huella B en X=-320 Z=30 queda en el pad principal.',
        'preforma': {'volumen_mm3': preform.volume*1000, 'final_fuera_preforma_mm3': missing,
            'metodo': 'Variante lateral anterior menos las dos extrusiones completas de F004/F251; union de sus reservas recortadas al pad y al datum local. Conserva restantes reservas y el nominal final.'},
        'exportaciones': exports,
        'centros_bocas_x_mm': centers, 'centros_bocas_z_por_lado_mm': {'escape': 30, 'admision': 30.5},
        'fresado': {'diametro_mm': 63, 'cuerpo_longitud_mm': 50, 'centros_x_mm': [-533.5, -70], 'centro_z_mm': 37.2,
            'diametro_frontal_plano_conservador_mm': 61.4, 'radio_esquina_maximo_mm': 0.8,
            'retranqueo_axial_cuerpo_no_cortante_mm': 3,
            'recorrido': 'Aproximar por Y a la derecha, centro X=-70 Z=37.2 sin reserva delante; cortar en -X hasta -533.5 y retirar en Y. Por capa axial hasta 1.2 mm; dos capas cubren la reserva maxima de 2.4 mm. El frente anular barre toda la huella al recorrer mas de un diametro.',
            'parque_indexado': 'Frente de herramienta a |Y|=500 antes de girar el pallet; requiere verificar envolvente del amarre y movimiento de maquina.',
            'cuello_diametro_mm': 32, 'cuello_y_abs_mm': [140, 200], 'porta_diametro_mm': 50,
            'porta_y_abs_mm': [200, 260], 'husillo_diametro_mm': 120, 'husillo_y_abs_mm': [260, 400]},
        'resultados': rows, 'transformacion_ensamblaje_a_culata_cm': matrix.asArray(),
        'herramienta_de_contraste': {
            'referencia': 'CoroMill 390 R390-063Q22-17M',
            'url': 'https://www.sandvik.coromant.com/en-gb/product-details?c=R390-063Q22-17M&m=5745554',
            'datos_catalogo': 'DC 63 mm, KAPR 90 grados, cinco filos, LF/OAL 40 mm, interfaz de arbol 22 mm.',
            'limite': 'La envolvente ensayada es una especificacion funcional de estudio; no modelo GTC del conjunto. HTML no publica DCX. No se atribuye el cuello de 32 mm ni el porta de estudio al fabricante. No se transfieren condiciones de corte de la 245 de 76 mm.'},
        'limites': 'No adopta preforma ni ruta; falta integrar entradas/salidas, amarre, fuerzas y tiempos. Las superficies de F004/F251 fuera del pad y del datum se proponen coladas, conservando nominal; su holgura respecto a conjugados debe comprobarse. El anillo y el contacto son comprobaciones geometricas, no presion, precarga, material de junta ni estanqueidad en servicio.'}
    output = ROOT/'data/fabricacion/interfaces-laterales-culata.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    initial.activate()
