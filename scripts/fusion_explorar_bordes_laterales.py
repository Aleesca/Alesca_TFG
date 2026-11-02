"""Cotas de acceso a bordes de los laterales de CUL-E-02 mediante Fusion MCP.

Importa y cierra una copia de la pieza sin guardarla; no genera CAM ni mallas.
Las geometrías de herramienta son especificaciones funcionales de estudio.
"""
import json

import adsk.core
import adsk.fusion

CAD = "G:/Mi unidad/00_Mecanica/00_TFG/data/cad/estudio/culata-radios-estudio.f3d"


def point(x, y, z):
    return adsk.core.Point3D.create(x / 10, y / 10, z / 10)


def box(low, high):
    center = point(*[(a + b) / 2 for a, b in zip(low, high)])
    bounds = adsk.core.OrientedBoundingBox3D.create(
        center, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        *[(high[i] - low[i]) / 10 for i in range(3)],
    )
    return adsk.fusion.TemporaryBRepManager.get().createBox(bounds)


def run(_context: str):
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(CAD))
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [body for component in design.allComponents for body in component.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 817
    body = bodies[0]
    assert abs(body.volume * 1000 - 5335771.687254947) < 0.1
    tm = adsk.fusion.TemporaryBRepManager.get()
    out = []
    for side, face_index in ((-1, 299), (1, 52)):
        face = body.faces.item(face_index)
        for label, x, z in (("borde_inferior", -300, 5.001),
                            ("borde_izquierdo", -566.418, 30)):
            p = point(x, side * 90, z)
            ok, parameter = face.evaluator.getParameterAtPoint(p)
            assert ok and face.evaluator.isParameterOnFace(parameter)
            probe = tm.createSphere(point(x, side * 92.501, z), 0.25)
            assert tm.booleanOperation(probe, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            out.append({"lado": side, "caso": label, "tipo": "esfera Ø5",
                        "punto_en_cara_mm": [x, side * 90, z],
                        "volumen_interseccion_mm3": probe.volume * 1000 if probe.faces.count else 0.0,
                        "caras": probe.faces.count})
        # Conjunto cilíndrico funcional Ø5, incluidos extremos y retirada axial.
        for label, xmin, xmax, zmin, zmax in (
                ("eje_X_en_borde_izquierdo", -566.417, -476.417, 5, 65),
                ("eje_Z_en_borde_inferior", -552.5, -47.5, 5.001, 60.001)):
            low = [xmin, 90.001 if side == 1 else -95.001, zmin]
            high = [xmax, 95.001 if side == 1 else -90.001, zmax]
            probe = box(low, high)
            assert tm.booleanOperation(probe, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            out.append({"lado": side, "caso": label, "tipo": "caja conservadora Ø5",
                        "caja_mm": [low, high], "caras": probe.faces.count,
                        "aristas": probe.edges.count, "vertices": probe.vertices.count,
                        "volumen_interseccion_mm3": probe.volume * 1000 if probe.faces.count else 0.0})
    print("RESULTADOS", json.dumps(out))
    doc.close(False)
