"""Cotas de acceso de una fresa esférica funcional, no catálogo.

Ejecutar mediante MCP Fusion. CUL-E-02 se importa temporalmente y se cierra
sin guardar. Las cajas contienen los barridos de la herramienta supuesta.
"""
import json
import math

import adsk.core
import adsk.fusion

CAD = "G:/Mi unidad/00_Mecanica/00_TFG/data/cad/estudio/culata-radios-estudio.f3d"


def box(low, high):
    center = adsk.core.Point3D.create(*[(a + b) / 20 for a, b in zip(low, high)])
    bounds = adsk.core.OrientedBoundingBox3D.create(
        center, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        *[(high[i] - low[i]) / 10 for i in range(3)],
    )
    return adsk.fusion.TemporaryBRepManager.get().createBox(bounds)


def run(_context: str):
    app = adsk.core.Application.get()
    manager = app.importManager
    doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(CAD))
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [body for component in design.allComponents for body in component.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 817
    body = bodies[0]
    assert abs(body.volume * 1000 - 5335771.687254947) < 0.1
    tm = adsk.fusion.TemporaryBRepManager.get()
    results = []

    def intersect(side, part, low, high):
        probe = box(low, high)
        assert tm.booleanOperation(probe, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        results.append({"lado": side, "parte": part, "caras": probe.faces.count,
                        "aristas": probe.edges.count, "vertices": probe.vertices.count,
                        "volumen_mm3": probe.volume * 1000 if probe.faces.count else 0.0})

    for side in (-1, 1):
        # El centro del extremo esférico recorre x=[-560,-50], z=[7,5,62,5].
        # Herramienta Ø5: centro y=92,501; mango de 35 mm. La salida axial de
        # 20 mm y el portaherramientas Ø12 entre 35 y 70 mm están contenidos.
        for part, radius, near, far in (("fresa_recta", 2.5, 90.001, 147.501),
                                        ("portaherramienta_recto", 6, 127.501, 182.501)):
            low = [-560 - radius, near if side == 1 else -far, 7.5 - radius]
            high = [-50 + radius, far if side == 1 else -near, 62.5 + radius]
            intersect(side, part, low, high)

        # Eje a 35° de la normal exterior, inclinado hacia −Z. Centros en
        # x=[-560,-522], z=[76,80]; salida de 20 mm a lo largo del eje.
        # Cada caja de 1 mm en el eje contiene el cilindro/esfera, incluso
        # radios y extremos en X; la unión cubre ambos desplazamientos continuos.
        cosine = math.cos(math.radians(35))
        sine = math.sin(math.radians(35))
        for part, start, end, radius in (("fresa_inclinada", 0, 55, 2.5),
                                         ("portaherramienta_inclinado", 35, 90, 6)):
            for t in range(start, end):
                near = 92.501 + t * cosine - radius
                far = 92.501 + (t + 1) * cosine + radius
                low_z = 76 - (t + 1) * sine - radius
                high_z = 80 - t * sine + radius
                low = [-560 - radius, near if side == 1 else -far, low_z]
                high = [-522 + radius, far if side == 1 else -near, high_z]
                intersect(side, part, low, high)

    print("RESULTADOS", json.dumps(results))
    doc.close(False)
