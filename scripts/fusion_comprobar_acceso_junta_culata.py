"""Measure the full lateral joint and test a thin disk through Fusion MCP.

Run with fusion_mcp_execute, not the repository Python environment.
Only imported study documents and temporary BRep bodies are used.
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
        result = mgr.copy(a)
        assert mgr.booleanOperation(result, mgr.copy(b), op)
        return result

    def cylinder(x, z, y0, y1, radius):
        return mgr.createCylinderOrCone(adsk.core.Point3D.create(x/10, y0/10, z/10),
            radius/10, adsk.core.Point3D.create(x/10, y1/10, z/10), radius/10)

    def sweep(x, z0, z1, y0, y1, radius):
        result = box(x-radius, x+radius, min(y0, y1), max(y0, y1), z0, z1)
        for z in (z0, z1):
            result = boolean(result, cylinder(x, z, y0, y1, radius), ops.UnionBooleanType)
        return result

    final_path = ROOT/'data/cad/estudio/culata-radios-estudio.f3d'
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(final_path)))
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    final = mgr.copy(body)
    faces = []
    for face in body.faces:
        bb = face.boundingBox
        if abs(abs(bb.minPoint.y*10)-90) < 0.001 and abs(bb.maxPoint.y-bb.minPoint.y) < 1e-6:
            faces.append({'area_mm2': face.area*100,
                'bbox_mm': [[v*10 for v in p.asArray()] for p in (bb.minPoint, bb.maxPoint)]})
    assert len(faces) == 2
    doc.close(False)
    preform_path = ROOT/'data/cad/estudio/preforma-culata-laterales.step'
    doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(preform_path)))
    preform = mgr.copy(adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0))
    doc.close(False)
    stock = boolean(preform, final, ops.DifferenceBooleanType)
    x0 = -566.418878305483
    ztop = 80.55914617237852
    rows = []
    for sign in (-1, 1):
        target = boolean(stock, box(x0+0.001, -510, *sorted((sign*90.001, sign*91.999)), 5.001, ztop-0.001), ops.IntersectionBooleanType)
        bb = target.boundingBox
        assert bb.minPoint.x*10 >= x0-0.001 and bb.maxPoint.x*10 <= -509.999
        assert bb.minPoint.z*10 >= 5 and bb.maxPoint.z*10 <= ztop
        assert all(90 <= abs(p.y*10) <= 92 for p in (bb.minPoint, bb.maxPoint))
        # Thin head normal to Y; its left and bottom limits are tangent to the
        # final wall and lower flange. Neck stays to the right of the overhang.
        head = sweep(x0+40, 45, ztop, sign*90, sign*98, 40)
        neck = sweep(x0+40, 45, ztop, sign*98, sign*180, 8)
        remaining = boolean(target, head, ops.DifferenceBooleanType)
        # A rectangular clearance window is an access measurement only, not a tool.
        window = box(x0+0.001, -510, *sorted((sign*90.001, sign*100)), 5.001, ztop-0.001)
        rows.append({'lado': sign, 'reserva_extremo_mm3': target.volume*1000,
            'interseccion_cabeza_final_mm3': boolean(head, final, ops.IntersectionBooleanType).volume*1000,
            'interseccion_cuello_final_mm3': boolean(neck, final, ops.IntersectionBooleanType).volume*1000,
            'reserva_sin_retirar_mm3': remaining.volume*1000,
            'interseccion_ventana_rectangular_final_mm3': boolean(window, final, ops.IntersectionBooleanType).volume*1000})
    result = {'estado': 'disco_fino_libre_pero_cobertura_incompleta',
        'objetivo': 'Ensayo conservador de cobertura de los dos planos completos de CUL-E-02; no determina la extension funcional de sellado ni adopta una ruta.',
        'entradas_sha256': {str(p.relative_to(ROOT)).replace('\\', '/'): hashlib.sha256(p.read_bytes()).hexdigest() for p in (final_path, preform_path)},
        'volumen_final_mm3': final.volume*1000, 'caras_junta': faces,
        'disco': {'diametro_mm': 80, 'espesor_mm': 8, 'centro_x_mm': x0+40, 'centros_z_mm': [45, ztop],
            'cuello_diametro_mm': 16, 'cuello_y_abs_mm': [98, 180]},
        'metodo': 'Barrido continuo exacto de cilindros en Z: caja mas cilindros de extremos. Booleanos contra CUL-E-02 y reserva lateral del extremo X=-566.418878..-510. Unidades internas Fusion cm; salida mm y mm3.',
        'banda_numerica_excluida_mm': 0.001,
        'alcance_reserva': 'Se recorta 0.001 mm en X minimo, Z minimo y maximo e Y minimo y maximo para evitar caras coincidentes; la reserva medida es interior y no el total exacto. Se comprueba que el resultado queda dentro de la caja de consulta.',
        'resultados': rows,
        'limites': 'Cabeza y cuello ideales; no herramienta comercial, porta, husillo, amarre ni entradas/salidas. La ventana rectangular no constituye una herramienta ni una trayectoria. Tangencias nominales sin margen de proceso. No demuestra imposibilidad de otras estrategias.',
        'conclusion': 'El disco fino evita el resalte en este barrido pero deja reserva junto a la esquina inferior izquierda. No permite sustituir los 12 s por un tiempo de acabado demostrado.'}
    output = ROOT/'data/fabricacion/acceso-junta-lateral-culata.json'
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    initial.activate()
