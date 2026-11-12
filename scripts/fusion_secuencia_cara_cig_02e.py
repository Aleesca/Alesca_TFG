"""Ensayo local ideal de refrentado; ejecutar mediante MCP Fusion.

Cada estación resta el toro completo de la nariz. Se comprueba el mango antes
de restarlo; los toros no sustituyen una simulación del filo activo.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
FILES = {
    "h4": "estados-ciguenal-propuesta-A/reserva-local/H4-tras-M3.step",
    "conjunto": "estados-ciguenal-propuesta-A/reserva-local/SDJCR-DCMT08-conjunto-detallado.stp",
    "objetivo": "ciguenal-estudio.step",
}


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    axis = adsk.core.Vector3D.create(1, 0, 0)
    docs = []

    def load(key):
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(ROOT / FILES[key])))
        docs.append(doc)
        return adsk.fusion.Design.cast(app.activeProduct)

    def one(design):
        bodies = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies) == 1
        return bodies[0]

    stock = one(load("h4"))
    supports = []
    for face in stock.faces:
        geometry = face.geometry
        if (geometry.objectType == "adsk::core::Cylinder"
                and abs(geometry.radius * 10 - 32.3) < .001
                and abs(geometry.axis.x) > .999999
                and abs(geometry.origin.y) < .0001 and abs(geometry.origin.z) < .0001):
            bounds = face.boundingBox
            supports.append([bounds.minPoint.x * 10, bounds.maxPoint.x * 10])
    assert len(supports) == 5
    support_end = max(interval[1] for interval in supports)
    assembly = load("conjunto")
    parts = {}
    for occurrence in assembly.rootComponent.allOccurrences:
        for body in occurrence.component.bRepBodies:
            copy = manager.copy(body)
            assert manager.transform(copy, occurrence.transform2)
            parts[occurrence.component.name] = copy
    holder = parts["SDJCR 2020K 07"]
    insert = parts["DCMT 07 02 08-PM    4335"]
    target = one(load("objetivo"))
    # Espacio local: el cilindro R16 es parte protegida del objetivo.
    region = manager.createCylinderOrCone(point(-7.6, 0, 0), 5, point(-7.5, 0, 0), 5)
    inner = manager.createCylinderOrCone(point(-7.6, 0, 0), 1.6, point(-7.5, 0, 0), 1.6)
    assert manager.booleanOperation(region, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    local = manager.copy(stock)
    assert manager.booleanOperation(local, region, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    fixed = manager.copy(stock)
    assert manager.booleanOperation(fixed, region, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    ring = manager.createCylinderOrCone(point(-13.5, 0, 0), 4, point(-12, 0, 0), 4)
    bore = manager.createCylinderOrCone(point(-13.5, 0, 0), 3.23, point(-12, 0, 0), 3.23)
    assert manager.booleanOperation(ring, bore, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    lip_region = manager.copy(region)
    lip_inner = manager.createCylinderOrCone(point(-7.6, 0, 0), 1.7, point(-7.5, 0, 0), 1.7)
    assert manager.booleanOperation(lip_region, lip_inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)

    def overlap(a, b):
        result = manager.copy(a)
        assert manager.booleanOperation(result, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return result.volume * 1000

    def placed(body, face, radius, angle):
        result = manager.copy(body)
        t = adsk.core.Matrix3D.create()
        t.translation = adsk.core.Vector3D.create(
            (face + .79375 + 24.51689350514221 - 9.9375) / 10,
            (-20 + 19.875) / 10,
            (radius + 125.21255087969145 - 108.63946096) / 10,
        )
        assert manager.transform(result, t)
        r = adsk.core.Matrix3D.create()
        assert r.setToRotation(math.radians(angle), axis, point(0, 0, 0))
        assert manager.transform(result, r)
        return result

    rows = []
    initial = local.volume * 1000
    for face in [-75.25, -75.5, -75.75, -76]:
        max_holder = 0.0
        max_goal = 0.0
        max_ring = 0.0
        max_insert_stock = 0.0
        insert_min_x = float("inf")
        worst = None
        for n in range(88):
            radius = 34.4 - n * .2  # de 34,4 hasta 17 mm
            # Refinamiento angular solo en seis radios; las demás estaciones
            # siguen a 30°. No convierte el muestreo en un barrido continuo.
            angle_step = 15 if n in [0, 12, 32, 52, 72, 87] else 30
            for angle in range(0, 360, angle_step):
                h = placed(holder, face, radius, angle)
                i = placed(insert, face, radius, angle)
                insert_min_x = min(insert_min_x, i.boundingBox.minPoint.x * 10)
                amount = overlap(h, fixed) + overlap(h, local)
                if amount > max_holder:
                    max_holder, worst = amount, [radius, angle]
                max_goal = max(max_goal, overlap(i, target))
                if angle % 90 == 0:
                    # Contacto total del sólido: incluye corte y posibles
                    # zonas no cortantes; no es diagnóstico de colisión.
                    max_insert_stock = max(max_insert_stock, overlap(i, fixed) + overlap(i, local))
                max_ring = max(max_ring, overlap(h, ring), overlap(i, ring))
            torus = manager.createTorus(point((face + .79375) / 10, 0, 0), axis, radius / 10, .79375 / 10)
            assert manager.booleanOperation(local, torus, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        rows.append({"cara_x_mm": face, "mango_max_mm3": max_holder, "peor_r_angulo": worst,
                     "plaquita_objetivo_max_mm3": max_goal, "herramienta_anillo_max_mm3": max_ring,
                     "plaquita_vs_estado_max_mm3_4_angulos": max_insert_stock,
                     "plaquita_x_min_mm": insert_min_x,
                     "distancia_axial_a_apoyos_mm": insert_min_x - support_end,
                     "material_local_restante_mm3": local.volume * 1000,
                     "franja_R_mayor_17_restante_mm3": overlap(local, lip_region)})
    print(json.dumps({"sha256": {k: hashlib.sha256((ROOT / v).read_bytes()).hexdigest() for k, v in FILES.items()},
                      "material_local_inicial_mm3": initial, "paso_radial_mm": .2,
                      "paso_angular_grados": 30,
                      "radios_refinados_15_grados_mm": [34.4, 32, 28, 24, 20, 17], "capas": rows,
                      "apoyos_R32_3_intervalos_x_mm": supports,
                      "alcance_apoyos": "Distancia axial a caras cilíndricas R32,3; no valida cono, enlaces ni amarre.",
                      "limite": "Toro de disco completo y estaciones discretas; pieza local ideal, giro muestreado; no modela filo activo, enlaces ni transferencia."}, ensure_ascii=False))
    for doc in reversed(docs):
        doc.close(False)
