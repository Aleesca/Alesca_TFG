"""Check a candidate lateral facing and linear shaping strategy in Fusion MCP.

Temporary solids are nominal envelopes, including space for cutting reliefs.
This checks access, not the capability of a machine or a physical cutting edge.
"""
import adsk.core
import adsk.fusion
import hashlib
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
        out = mgr.copy(a)
        assert mgr.booleanOperation(out, mgr.copy(b), op)
        return out

    def sweep_x(x0, x1, z, y0, y1, r):
        out = box(x0, x1, min(y0, y1), max(y0, y1), z-r, z+r)
        for x in (x0, x1):
            cyl = mgr.createCylinderOrCone(adsk.core.Point3D.create(x/10, y0/10, z/10), r/10,
                adsk.core.Point3D.create(x/10, y1/10, z/10), r/10)
            out = boolean(out, cyl, ops.UnionBooleanType)
        return out

    def hit(a, b):
        return boolean(a, b, ops.IntersectionBooleanType).volume*1000

    final_path = ROOT/'data/cad/estudio/culata-radios-estudio.f3d'
    preform_path = ROOT/'data/cad/estudio/preforma-culata-laterales.step'
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(final_path)))
    final = mgr.copy(adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0))
    doc.close(False)
    doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(preform_path)))
    preform = mgr.copy(adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0))
    doc.close(False)
    stock = boolean(preform, final, ops.DifferenceBooleanType)
    xleft, xright, ztop = -566.418878305483, -44.5188783054833, 80.55914617237852
    height = (ztop-5)/8
    rows = []
    upper_obstacles = []
    for face in final.faces:
        bb = face.boundingBox
        if bb.minPoint.x*10 > -546.419 and bb.maxPoint.y*10 > 90.001 and bb.maxPoint.z*10 > 70 and bb.minPoint.z*10 > 60:
            upper_obstacles.append({'tipo': face.geometry.objectType,
                'bbox_mm': [[v*10 for v in p.asArray()] for p in (bb.minPoint, bb.maxPoint)]})
    for sign in (-1, 1):
        def yr(a, b):
            return sorted((sign*a, sign*b))

        target = boolean(stock, box(xleft+0.001, xright-0.001, *yr(90.001, 91.999), 5.001, ztop-0.001), ops.IntersectionBooleanType)
        bb = target.boundingBox
        assert bb.minPoint.x*10 >= xleft and bb.maxPoint.x*10 <= xright
        assert bb.minPoint.z*10 >= 5 and bb.maxPoint.z*10 <= ztop
        assert all(90 <= abs(p.y*10) <= 92 for p in (bb.minPoint, bb.maxPoint))
        main_cut = None
        facing = []
        for z in (36.5, ztop-31.5):
            head = sweep_x(-510, xright, z, sign*90, sign*140, 31.5)
            neck = sweep_x(-510, xright, z, sign*140, sign*200, 10)
            holder = sweep_x(-510, xright, z, sign*200, sign*260, 25)
            spindle = sweep_x(-510, xright, z, sign*260, sign*400, 60)
            facing.append({'z_mm': z, 'cabeza_final_mm3': hit(head, final),
                'cuello_final_mm3': hit(neck, final), 'porta_final_mm3': hit(holder, final),
                'husillo_final_mm3': hit(spindle, final)})
            main_cut = head if main_cut is None else boolean(main_cut, head, ops.UnionBooleanType)
        shaping = []
        for i in range(8):
            lo = ztop-(i+1)*height
            hi = ztop-i*height
            # Continuous X cut, Y penetration and retract: includes all depths.
            # Tip moves from -509.9 towards the left wall; the arm trails in +X.
            blade = box(xleft, -508.4, *yr(90, 100.5), lo, hi)
            arm = box(xleft+1.5, -448.481121694517, *yr(90.2, 100.5), lo+0.2, lo+18)
            neck = sweep_x(-505, -448.481121694517, lo+9, sign*98, sign*182.5, 8)
            holder = sweep_x(-505, -448.481121694517, lo+9, sign*180, sign*242.5, 25)
            spindle = sweep_x(-505, -448.481121694517, lo+9, sign*240, sign*402.5, 60)
            shaping.append({'capa': i+1, 'z_mm': [lo, hi],
                'labio_final_mm3': hit(blade, final), 'brazo_final_mm3': hit(arm, final),
                'mango_final_mm3': hit(neck, final), 'porta_final_mm3': hit(holder, final),
                'husillo_final_mm3': hit(spindle, final)})
        end_cut = box(xleft, -508.4, *yr(90, 100.5), 5, ztop)
        remaining = boolean(boolean(target, main_cut, ops.DifferenceBooleanType), end_cut, ops.DifferenceBooleanType)
        # Layer changes at retracted Y: arm, holder and spindle envelopes above
        # contain the continuous Z links when neighbouring layers are united.
        links = box(xleft, -448.481121694517, *yr(92.5, 100.5), 5, ztop+18)
        rows.append({'lado': sign, 'reserva_interior_mm3': target.volume*1000,
            'planeado': facing, 'cepillado': shaping, 'enlaces_labio_brazo_final_mm3': hit(links, final),
            'reserva_interior_restante_mm3': remaining.volume*1000})
    result = {
        'estado': 'candidato_geometrico_no_adoptado',
        'entradas_sha256': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in (final_path, preform_path)},
        'objetivo': 'Ensayo conservador de cobertura de los dos planos completos F004/F251 de CUL-E-02; no determina la extension funcional de sellado ni adopta una ruta.',
        'planeado': {'diametro_mm': 63, 'cuerpo_largo_mm': 50, 'centros_x_mm': [-510, xright], 'centros_z_mm': [36.5, ztop-31.5]},
        'cepillado': {'giro_rpm': 0, 'direccion_corte': '-X', 'capas_z': 8, 'altura_arista_mm': height,
            'penetracion_por_carrera_mm': 0.01, 'carrera_x_mm': [-509.9, xleft], 'retirada_y_abs_mm': 92.5,
            'labio_espesor_y_mm': 8, 'mango_diametro_mm': 16, 'mango_offset_x_mm': 61.418878305483,
            'mango_offset_z_desde_base_arista_mm': 9,
            'secuencia': 'Por cada profundidad Y, ocho bandas Z de arriba abajo; posicionar en X=-509.9 con Y=92.5, penetrar a la profundidad de corte, cortar en -X hasta la pared, retirar en Y a 92.5 y volver en +X. La banda derecha se planea antes.',
            'no_cortantes': 'El brazo empieza 0.2 mm detras de la arista en Y, fuera del plano ya retirado en la pasada anterior de 0.01 mm; mango en |Y|>=98, X>=-513. Bridas y accionamiento no definidos.'},
        'resultados': rows,
        'obstaculos_superiores_lado_positivo': upper_obstacles,
        'dictamen': 'La pasada alta del plato interfiere: la cobertura del stock no permite adoptar el conjunto. El cepillado del extremo y la pasada baja no intersectan el nominal en las envolventes ensayadas.',
        'fuente_cinematica': {
            'url': 'https://revtool.eu/en/rev-broaching-tool-on-milling-machines/assembly-on-milling-machines.html',
            'hecho': 'REV documenta montaje en centro CNC y orientacion de husillo para brochado con desplazamiento de ejes.',
            'limite': 'Aplicacion a chaveteros; no valida herramienta acodada, carga, avance ni superficie de esta culata.'},
        'banda_reserva_excluida_mm': 0.001,
        'limites': 'Envolventes ideales conservadoras para alojar alivios, no herramienta fabricada. Porta y husillo son cilindros de estudio. Retirada del interior comprobado; banda numerica y esquinas exactas requieren control propio. No se comprueban amarre, giro del pallet ni rigidez, bloqueo del husillo, chip ni tiempo. Las aproximaciones globales desde cambiador no se incluyen. Los enlaces de mango/porta/husillo se deben comprobar por separado. No se selecciona maquina ni se cierra capacidad.'}
    path = ROOT/'data/fabricacion/cepillado-junta-lateral-culata.json'
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    initial.activate()
