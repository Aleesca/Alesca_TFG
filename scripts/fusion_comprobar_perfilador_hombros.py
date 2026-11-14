"""Criba posiciones del conjunto comercial de perfilado respecto al objetivo.

Solo comprueba poses discretas del mango y plaquita. No simula la retirada,
los enlaces ni las posiciones intermedias de la pieza o de la herramienta.
"""
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
TOOLS = {
    1: ROOT / "estados-ciguenal-propuesta-A/reserva-local/CoroCut2-C2R-RS12-E2N-0200-RO.stp",
    -1: ROOT / "estados-ciguenal-propuesta-A/reserva-local/CoroCut2-C2R-RS12-RE12DB-E2N-0200-RO.stp",
}
TARGET = ROOT.parent / "Ciguenal.step"
PINS = [(1, -526, 44), (4, -184, 44), (2, -412, -44), (3, -298, -44)]


def run(_context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()

    def imported(path, tool=False):
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        try:
            root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
            if not tool:
                return manager.copy(root.bRepBodies.item(0))
            parts = {}
            for occurrence in root.allOccurrences:
                if occurrence.name.startswith("C2R-"):
                    parts["holder"] = manager.copy(occurrence.bRepBodies.item(0))
                if occurrence.name.startswith("C2I-"):
                    parts["insert"] = manager.copy(occurrence.bRepBodies.item(0))
            if set(parts) != {"holder", "insert"}:
                raise RuntimeError("El STEP no contiene el mango y la plaquita esperados")
            return parts
        finally:
            doc.close(False)

    tools = {side: imported(path, True) for side, path in TOOLS.items()}
    goal = imported(TARGET)
    results = []
    for pin, mid, axis_z in PINS:
        for side in (-1, 1):
            parts = tools[side]
            min_distance = [float("inf"), float("inf")]
            max_overlap = [0.0, 0.0]
            for theta in (0, 30, 60, 90):
                angle = math.radians(theta)
                x = mid + side * (19 + 0.2 * math.sin(angle))
                z = axis_z + 31.5 - 0.2 * math.cos(angle)
                transform = adsk.core.Matrix3D.create()
                transform.setWithArray([
                    1, 0, 0, (x - side * 6.0625) / 10,
                    0, 1, 0, -0.018,
                    0, 0, 1, (z + 42.201) / 10,
                    0, 0, 0, 1,
                ])
                for phase in (0, 90, 180, 270):
                    rotation = adsk.core.Matrix3D.create()
                    rotation.setToRotation(math.radians(phase), adsk.core.Vector3D.create(1, 0, 0),
                                           adsk.core.Point3D.create(mid / 10, 0, axis_z / 10))
                    rotated = manager.copy(goal)
                    if not manager.transform(rotated, rotation):
                        raise RuntimeError("Falló la rotación")
                    for i, name in enumerate(("holder", "insert")):
                        tool = manager.copy(parts[name])
                        if not manager.transform(tool, transform):
                            raise RuntimeError("Falló la posición de herramienta")
                        distance = app.measureManager.measureMinimumDistance(tool, rotated).value * 10
                        min_distance[i] = min(min_distance[i], distance)
                        overlap = manager.copy(tool)
                        if not manager.booleanOperation(overlap, rotated, adsk.fusion.BooleanTypes.IntersectionBooleanType):
                            raise RuntimeError("Falló la intersección")
                        if overlap.faces.count:
                            max_overlap[i] = max(max_overlap[i], overlap.volume * 1000)
            results.append({"munequilla": pin, "lado": side,
                            "distancia_minima_mango_plaquita_mm": min_distance,
                            "interseccion_maxima_mango_plaquita_mm3": max_overlap})
    print(json.dumps({"theta_grados": [0, 30, 60, 90], "fase_grados": [0, 90, 180, 270],
                      "resultados": results}, ensure_ascii=False))
