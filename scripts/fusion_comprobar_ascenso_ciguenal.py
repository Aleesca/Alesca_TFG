"""Comprueba en Fusion las poses de la plaquita contra H1–H4 actuales.

Son muestras discretas, no un barrido continuo ni una simulación CAM.
Solo se cierran los documentos STEP importados por esta ejecución.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
DIR = ROOT / "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"
TOOL = DIR / "SDJCR-1212K07-S-fabricante.stp"
STATES = [(1, -526, 44, "H1-tras-M1.step"),
          (4, -184, 44, "H2-tras-M4.step"),
          (2, -412, -44, "H3-tras-M2.step"),
          (3, -298, -44, "H4-tras-M3.step")]
ANGLES = [0, 10, 16.512, 20, 30, 32.7438, 45, 90]
NOSE = [-11.602621132831188, 12.0, -124.60323325236922]
RN = 0.396875


def run(context):
    app = adsk.core.Application.get()
    tb = adsk.fusion.TemporaryBRepManager.get()

    def load(path):
        document = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(path)))
        try:
            root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
            items = [tb.copy(b) for b in root.bRepBodies]
            for occurrence in root.allOccurrences:
                for body in occurrence.component.bRepBodies:
                    copy = tb.copy(body)
                    if not tb.transform(copy, occurrence.transform2):
                        raise RuntimeError("No se pudo aplicar la transformación de instancia")
                    items.append(copy)
            return items
        finally:
            document.close(False)

    def volume_intersection(a, b):
        result = tb.copy(a)
        if not tb.booleanOperation(result, b, adsk.fusion.BooleanTypes.IntersectionBooleanType):
            raise RuntimeError("Falló la intersección")
        return round(result.volume * 1000, 6) if result.faces.count else 0.0

    items = load(TOOL)
    if len(items) != 2:
        raise RuntimeError("Se esperaban dos cuerpos de herramienta, no " + str(len(items)))
    insert, holder = sorted(items, key=lambda b: b.volume)
    result = {"herramienta": {"archivo": TOOL.relative_to(ROOT).as_posix(),
                               "sha256": hashlib.sha256(TOOL.read_bytes()).hexdigest()},
              "muestras": []}
    for pin, mid, z, filename in STATES:
        path = DIR / filename
        bodies = load(path)
        if len(bodies) != 1:
            raise RuntimeError("Se esperaba un sólido de pieza: " + filename)
        state = bodies[0]
        rows = []
        for side in (1, -1):
            for angle in ANGLES:
                theta = math.radians(angle)
                xi = (1.2 - RN) * math.sin(theta)
                rc = 31.5 - (1.2 - RN) * math.cos(theta)
                xc = mid - side * 19 - side * xi
                matrix = adsk.core.Matrix3D.create()
                matrix.setWithArray([
                    side, 0, 0, (xc - side * NOSE[0]) / 10,
                    0, 0, 1, (rc - NOSE[2]) / 10,
                    0, -side, 0, (z + side * NOSE[1]) / 10,
                    0, 0, 0, 1,
                ])
                placed_insert, placed_holder = tb.copy(insert), tb.copy(holder)
                if not tb.transform(placed_insert, matrix) or not tb.transform(placed_holder, matrix):
                    raise RuntimeError("No se pudo colocar la herramienta")
                rows.append({"lado": side, "angulo_grados": angle,
                             "plaquita_mm3": volume_intersection(placed_insert, state),
                             "portaherramientas_mm3": volume_intersection(placed_holder, state)})
        result["muestras"].append({"munequilla": pin, "archivo": path.relative_to(ROOT).as_posix(),
                                   "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "poses": rows})
    # Sustracción acumulada de la plaquita completa, en poses y giros discretos,
    # sobre la sombra de un hombro de M1. No distingue filo activo de flanco.
    def point(x, z):
        return adsk.core.Point3D.create(x / 10, 0, z / 10)

    def cylinder(x1, x2, z, r1, r2):
        return tb.createCylinderOrCone(point(x1, z), r1 / 10, point(x2, z), r2 / 10)

    def boolean(a, b, kind):
        if not tb.booleanOperation(a, b, kind):
            raise RuntimeError("Falló la booleana de sombra")

    difference = adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    union = adsk.fusion.BooleanTypes.UnionBooleanType
    start, end, base, z = math.sqrt(0.29), 1.2, -545, 44
    x1, x2 = base - start, base - end
    cone_end = 32.6 - (end - start) / math.tan(math.radians(3))
    shell = cylinder(x1, x2, z, 32.6, 32.6)
    boolean(shell, cylinder(x1, x2, z, 32.6, cone_end), difference)
    shadow = tb.copy(shell)
    boolean(shadow, cylinder(x1, x2, z, 31.5, 31.5), difference)
    inner = tb.copy(shell)
    torus = tb.createTorus(point(base, z), adsk.core.Vector3D.create(1, 0, 0), 3.15, 0.12)
    boolean(inner, torus, intersection)
    boolean(shadow, inner, union)
    initial = round(shadow.volume * 1000, 6)
    sampled = []
    for angle in [0, 10, 16.512, 20, 30, 32.7438]:
        theta = math.radians(angle)
        xi = (1.2 - RN) * math.sin(theta)
        rc = 31.5 - (1.2 - RN) * math.cos(theta)
        xc = base - xi
        pose = adsk.core.Matrix3D.create()
        pose.setWithArray([1, 0, 0, (xc - NOSE[0]) / 10,
                           0, 0, 1, (rc - NOSE[2]) / 10,
                           0, -1, 0, (z + NOSE[1]) / 10,
                           0, 0, 0, 1])
        for phi in range(0, 360, 30):
            placed = tb.copy(insert)
            if not tb.transform(placed, pose):
                raise RuntimeError("No se pudo colocar la plaquita")
            rotation = adsk.core.Matrix3D.create()
            if not rotation.setToRotation(math.radians(phi), adsk.core.Vector3D.create(1, 0, 0), point(base, z)):
                raise RuntimeError("No se pudo construir el giro")
            if not tb.transform(placed, rotation):
                raise RuntimeError("No se pudo girar la plaquita")
            boolean(shadow, placed, difference)
        sampled.append({"angulo_grados": angle, "sombra_restante_mm3": round(shadow.volume * 1000, 6)})
    result["sustraccion_discreta_M1"] = {
        "sombra_inicial_mm3": initial, "paso_giro_grados": 30,
        "limite": "Sustituye la arista por todo el sólido de plaquita y muestrea poses; no representa barrido continuo ni corte real.",
        "acumulado": sampled,
    }
    print(json.dumps(result, ensure_ascii=False))
