"""Compare la muela perfilada de estudio con los candidatos de capa 9.

Ejecutar en Fusion. El perfil de revolución es ideal; las poses de la muela
completa se muestrean cada 30 grados y no simulan el arranque ni la máquina.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
CAD = ROOT / "data/cad/estudio"
TARGET = CAD / "ciguenal-estudio.step"
STATES = CAD / "estados-ciguenal-propuesta-A/desbaste-candidato"
PINS = [(1, -526, 44), (4, -184, 44), (2, -412, -44), (3, -298, -44)]


def run(_context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point, vector = adsk.core.Point3D.create, adsk.core.Vector3D.create
    difference = adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    union = adsk.fusion.BooleanTypes.UnionBooleanType

    def load(path):
        doc = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(path))
        )
        try:
            bodies = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies
            if bodies.count != 1:
                raise RuntimeError("Se esperaba un cuerpo")
            return manager.copy(bodies.item(0))
        finally:
            doc.close(False)

    def boolean(a, b, operation):
        result = manager.copy(a)
        if not manager.booleanOperation(result, b, operation):
            raise RuntimeError("Falló la operación booleana")
        return result

    def unite(a, b):
        if not manager.booleanOperation(a, b, union):
            raise RuntimeError("Falló la unión")

    def volume(body):
        return body.volume * 1000 if body.faces.count else 0.0

    target = load(TARGET)
    paths = [TARGET] + [STATES / f"M{pin}-capa9.step" for pin, _, _ in PINS]
    result = {
        "sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "perfil_mm": {"diametro": 650, "llano": 38, "radio_borde": 1.5},
        "muestras": [],
    }
    for pin, mid, z in PINS:
        stock = load(STATES / f"M{pin}-capa9.step")

        # Sección puntual para dimensionar la reserva que recibiría inducción.
        def section_radius(body):
            inside = []
            for step in range(580, 701):
                radius = step * 0.05
                p = point((mid + 18.5) / 10, radius / 10, z / 10)
                if body.pointContainment(p) != adsk.fusion.PointContainment.PointOutsidePointContainment:
                    inside.append(radius)
            return max(inside) if inside else None

        def cyl(x1, x2, radius):
            return manager.createCylinderOrCone(
                point(x1 / 10, 0, z / 10), radius / 10,
                point(x2 / 10, 0, z / 10), radius / 10,
            )

        swept = boolean(cyl(mid - 19, mid + 19, 35), cyl(mid - 19, mid + 19, 30), difference)
        for side in (-1, 1):
            x1, x2 = sorted((mid + side * 19, mid + side * 20.5))
            inner = cyl(x1, x2, 31.5)
            segment = boolean(cyl(x1, x2, 35), inner, difference)
            torus = manager.createTorus(point((mid + side * 19) / 10, 0, z / 10), vector(1, 0, 0), 3.15, 0.15)
            unite(segment, boolean(torus, inner, intersection))
            unite(swept, segment)

        window = cyl(mid - 20.5, mid + 20.5, 35)
        before = boolean(stock, window, intersection)
        goal = boolean(target, window, intersection)
        after = boolean(before, swept, difference)
        core = cyl(mid - 19, mid + 19, 30)
        core_excess = boolean(boolean(stock, core, intersection), boolean(target, core, intersection), difference)

        def center(x):
            return point(x / 10, 35.5, z / 10)

        wheel = manager.createCylinderOrCone(center(mid - 20.5), 32.35, center(mid + 20.5), 32.35)
        unite(wheel, manager.createCylinderOrCone(center(mid - 19), 32.5, center(mid + 19), 32.5))
        for side in (-1, 1):
            unite(wheel, manager.createTorus(center(mid + side * 19), vector(1, 0, 0), 32.35, 0.15))

        samples = []
        for offset in (2.0, 2.5):
            displaced = manager.copy(wheel)
            translation = adsk.core.Matrix3D.create()
            translation.translation = vector(0, offset / 10, 0)
            if not manager.transform(displaced, translation):
                raise RuntimeError("Falló desplazamiento")
            overlaps = []
            for phase in range(0, 360, 30):
                rotated = manager.copy(stock)
                turn = adsk.core.Matrix3D.create()
                turn.setToRotation(math.radians(phase), vector(1, 0, 0), point(mid / 10, 0, z / 10))
                if not manager.transform(rotated, turn):
                    raise RuntimeError("Falló giro")
                overlaps.append(volume(boolean(displaced, rotated, intersection)))
            samples.append({"desplazamiento_mm": offset, "maximo_mm3": max(overlaps)})
        result["muestras"].append({
            "munequilla": pin,
            "seccion_x_centro_mas_18_5_mas_y_radios_mm": [section_radius(stock), section_radius(target)],
            "retirada_ideal_local_mm3": volume(boolean(before, swept, intersection)),
            "objetivo_envolvente_mm3": volume(boolean(target, swept, intersection)),
            "exceso_restante_local_mm3": volume(boolean(after, goal, difference)),
            "objetivo_ausente_local_mm3": volume(boolean(goal, after, difference)),
            "exceso_interno_R30_mm3": volume(core_excess),
            "aproximacion": samples,
        })
    print(json.dumps(result, ensure_ascii=False))
