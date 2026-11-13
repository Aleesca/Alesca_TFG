"""Compara las sombras de hombros con H0–H4 y el objetivo mediante Fusion.

Ejecutar en Fusion con su MCP. El cálculo usa cuerpos temporales, en cm,
y no guarda cambios en los modelos STEP importados.
"""

import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion


ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
STATES = ROOT / "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"
FILES = [
    STATES / "H0-entrada-CIG-02M.step",
    STATES / "H1-tras-M1.step",
    STATES / "H2-tras-M4.step",
    STATES / "H3-tras-M2.step",
    STATES / "H4-tras-M3.step",
    ROOT / "data/cad/estudio/ciguenal-estudio.step",
]
PINS = [(1, -526, 44), (4, -184, 44), (2, -412, -44), (3, -298, -44)]


def run(context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    difference = adsk.fusion.BooleanTypes.DifferenceBooleanType
    union = adsk.fusion.BooleanTypes.UnionBooleanType

    def point(x, z):
        return adsk.core.Point3D.create(x / 10, 0, z / 10)

    def cylinder(x1, x2, z, r1, r2):
        return manager.createCylinderOrCone(point(x1, z), r1 / 10, point(x2, z), r2 / 10)

    def boolean(a, b, kind):
        if not a or not b or not manager.booleanOperation(a, b, kind):
            raise RuntimeError("No se pudo completar la operación booleana")

    start = math.sqrt(0.29)
    end = 1.2
    cone_end = 32.6 - (end - start) / math.tan(math.radians(3))
    shadows = []
    for pin, mid, z in PINS:
        for side in (-1, 1):
            base = mid + side * 19
            x1, x2 = base + side * start, base + side * end
            shell = cylinder(x1, x2, z, 32.6, 32.6)
            boolean(shell, cylinder(x1, x2, z, 32.6, cone_end), difference)
            outer = manager.copy(shell)
            boolean(outer, cylinder(x1, x2, z, 31.5, 31.5), difference)
            inner = manager.copy(shell)
            torus = manager.createTorus(point(base, z), adsk.core.Vector3D.create(1, 0, 0), 3.15, 0.12)
            boolean(inner, torus, intersection)
            boolean(outer, inner, union)
            shadows.append((pin, side, outer))

    output = []
    for path in FILES:
        document = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(path))
        )
        try:
            design = adsk.fusion.Design.cast(app.activeProduct)
            bodies = design.rootComponent.bRepBodies
            if bodies.count != 1:
                raise RuntimeError("Se esperaba un único cuerpo en " + str(path))
            body = manager.copy(bodies.item(0))
            measurements = []
            for pin, side, shadow in shadows:
                overlap = manager.copy(shadow)
                boolean(overlap, body, intersection)
                measurements.append({"munequilla": pin, "signo": side,
                                     "sombra_mm3": round(shadow.volume * 1000, 6),
                                     "interseccion_mm3": round(overlap.volume * 1000, 6)})
            output.append({"archivo": path.relative_to(ROOT).as_posix(),
                           "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                           "mediciones": measurements})
        finally:
            document.close(False)
    print(json.dumps(output, ensure_ascii=False))
