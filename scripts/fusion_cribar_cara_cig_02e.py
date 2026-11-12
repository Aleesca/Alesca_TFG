"""Criba discreta de refrentado de CIG-02E; ejecutar mediante MCP Fusion.

Los estados entre capas se construyen idealmente y no demuestran el corte.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
FILES = {
    "conjunto": "estados-ciguenal-propuesta-A/reserva-local/SDJCR-DCMT08-conjunto-detallado.stp",
    "h4": "estados-ciguenal-propuesta-A/reserva-local/H4-tras-M3.step",
    "objetivo": "ciguenal-estudio.step",
}


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    documents = []

    def load(key):
        path = ROOT / FILES[key]
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        documents.append(doc)
        return adsk.fusion.Design.cast(app.activeProduct)

    assembly = load("conjunto")
    parts = {}
    for occurrence in assembly.rootComponent.allOccurrences:
        for body in occurrence.component.bRepBodies:
            copy = manager.copy(body)
            assert manager.transform(copy, occurrence.transform2)
            parts[occurrence.component.name] = copy
    holder = parts["SDJCR 2020K 07"]
    insert = parts["DCMT 07 02 08-PM    4335"]
    arcs = []
    for edge in insert.edges:
        geometry = edge.geometry
        if "Arc3D" in geometry.objectType and abs(geometry.radius * 10 - 0.79375) < 0.00001:
            if geometry.center.x * 10 < -14.5 and geometry.center.z * 10 < -16:
                arcs.append({"centro_mm": [geometry.center.x * 10, geometry.center.y * 10, geometry.center.z * 10],
                             "radio_mm": geometry.radius * 10,
                             "extremos_grados": [math.degrees(math.atan2(p.z - geometry.center.z, p.x - geometry.center.x))
                                                  for p in [geometry.startPoint, geometry.endPoint]],
                             "longitud_mm": edge.length * 10})
    assert len(arcs) == 1

    def single_body(design):
        bodies = [b for component in design.allComponents for b in component.bRepBodies]
        assert len(bodies) == 1
        return bodies[0]

    stock = single_body(load("h4"))
    target = single_body(load("objetivo"))

    def ring(x1, x2):
        outer = manager.createCylinderOrCone(point(x1 / 10, 0, 0), 4, point(x2 / 10, 0, 0), 4)
        inner = manager.createCylinderOrCone(point(x1 / 10, 0, 0), 3.23, point(x2 / 10, 0, 0), 3.23)
        assert manager.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        return outer

    # Envolventes conceptuales, no un diseño de plato ni de transmisión de par.
    fixtures = [ring(-135, -120), ring(-625, -610)]

    def intersection(a, b):
        copy = manager.copy(a)
        assert manager.booleanOperation(copy, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return copy.volume * 1000

    seat_intersection = intersection(holder, insert)
    fixture_vs_stock = [intersection(fixture, stock) for fixture in fixtures]

    def placed(body, face_x, radius, angle):
        copy = manager.copy(body)
        transform = adsk.core.Matrix3D.create()
        transform.translation = adsk.core.Vector3D.create(
            (face_x + 0.79375 + 24.51689350514221 - 9.9375) / 10,
            (-20 + 19.875) / 10,
            (radius + 125.21255087969145 - 108.63946096) / 10,
        )
        assert manager.transform(copy, transform)
        rotation = adsk.core.Matrix3D.create()
        assert rotation.setToRotation(angle, adsk.core.Vector3D.create(1, 0, 0), point(0, 0, 0))
        assert manager.transform(copy, rotation)
        return copy

    stage = manager.copy(stock)
    rows = []
    for face in [-75.25, -75.5, -75.75, -76.0]:
        holder_max = 0.0
        insert_goal_max = 0.0
        tool_fixture_max = 0.0
        holder_worst = None
        for radius in [17.0, 17.4, 17.6, 17.8, 20, 22, 24, 26, 28, 30, 32, 34]:
            for angle in range(0, 360, 30):
                h = placed(holder, face, radius, math.radians(angle))
                v = intersection(h, stage)
                if v > holder_max:
                    holder_max = v
                    holder_worst = [radius, angle]
                i = placed(insert, face, radius, math.radians(angle))
                insert_goal_max = max(insert_goal_max, intersection(i, target))
                for fixture in fixtures:
                    tool_fixture_max = max(tool_fixture_max, intersection(h, fixture), intersection(i, fixture))
        rows.append({"cara_x_mm": face, "mango_vs_estado_max_mm3": holder_max,
                     "peor_radio_y_angulo": holder_worst, "plaquita_vs_objetivo_max_mm3": insert_goal_max,
                     "herramienta_vs_amarres_max_mm3": tool_fixture_max})
        # Retirada ideal de la capa: no es barrido de filo ni resultado de CAM.
        outer = manager.createCylinderOrCone(point(face / 10, 0, 0), 5, point(-7.5, 0, 0), 5)
        inner = manager.createCylinderOrCone(point(face / 10, 0, 0), 1.7, point(-7.5, 0, 0), 1.7)
        assert manager.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert manager.booleanOperation(stage, outer, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    print(json.dumps({"sha256": {k: hashlib.sha256((ROOT / v).read_bytes()).hexdigest() for k, v in FILES.items()},
                      "interseccion_componentes_mm3": seat_intersection,
                      "arco_nariz": arcs[0],
                      "amarres": {"intervalos_x_mm": [[-135, -120], [-625, -610]], "radios_mm": [32.3, 40],
                                  "interseccion_H4_mm3": fixture_vs_stock},
                      "radios_mm": [17.0, 17.4, 17.6, 17.8, 20, 22, 24, 26, 28, 30, 32, 34],
                      "angulos_grados": list(range(0, 360, 30)), "capas": rows,
                      "limite": "Estados previos ideales; no comprueba retirada, giro continuo, enlaces, reservas ni transmisión de par o transferencia de amarre."}, ensure_ascii=False))
    for document in reversed(documents):
        document.close(False)
