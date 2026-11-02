"""Comprobación de caras finitas para punta hipotética mínima de 120 grados.

Ejecutar mediante MCP Fusion. Solo importa copias y opera con BRep temporales;
no guarda la nube ni modifica los originales. No es medida de un rotor físico.
"""

import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
CAD = "data/cad/estudio/ciguenal-estudio.f3d"
DATA = "data/fabricacion/comprobacion-conductos.json"


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    size = norm(a)
    return [x / size for x in a]


def distance_line(point, origin, u):
    delta = sub(point, origin)
    along = dot(delta, u)
    return norm([a - along * b for a, b in zip(delta, u, strict=True)])


def run(_context: str):
    class M:
        @staticmethod
        def add(p,u,t):
            return [a+t*b for a,b in zip(p,u)]
        @staticmethod
        def tool(a,b,r):
            point = lambda p: adsk.core.Point3D.create(*[v/10 for v in p])
            return adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(point(a),r/10,point(b),r/10)
    m = M()
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT / CAD)))
    doc.name = "CIG redes y equilibrado - copia nominal sin modificar"
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 176 and bodies[0].isSolid
    body = bodies[0]
    data = json.loads((ROOT / DATA).read_text(encoding="utf-8-sig"))
    tm = adsk.fusion.TemporaryBRepManager.get()
    mouths = []
    for network in data["redes"]:
        for mouth in network["bocas"]["ensayos_previos"]:
            p, node = mouth["punto_mm"], mouth["nudo_mm"]
            u = unit(sub(node, p))
            assert distance_line(node, p, u) < 1e-6
            mouths.append({"red": network["red"], "boca": mouth["boca"], "p": p, "node": node, "u": u})
    assert len(mouths) == 8
    alpha = math.radians(0.1)
    tip = 2.525 / math.tan(math.radians(60))
    reports = []
    for mouth in mouths:
        p, u = mouth["p"], mouth["u"]
        d = math.dist(p, mouth["node"])
        L = d + 5 + 0.2 + tip
        cap = 0.15 + 2.525 * math.sin(alpha) + 0.001
        outer_radius = 2.525 + 0.15 + 2 * (L + 5 + cap) * math.sin(alpha / 2)
        envelope = m.tool(m.add(p, u, -5 - cap), m.add(p, u, L + cap), outer_radius)
        hits = []
        for index, face in enumerate(body.faces):
            face_copy = tm.copy(face)
            assert tm.booleanOperation(face_copy, envelope, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if face_copy.faces.count == 0:
                continue
            g = face.geometry
            surface_type = g.objectType.split("::")[-1]
            matched_bores = []
            exterior = False
            if surface_type in ("Cylinder", "Cone"):
                axis = list(g.axis.asArray())
                origin = [x * 10 for x in g.origin.asArray()]
                for candidate in mouths:
                    if (abs(abs(dot(axis, candidate["u"])) - 1) < 1e-7
                            and distance_line(origin, candidate["p"], candidate["u"]) < 1e-4):
                        if surface_type == "Cylinder" and abs(g.radius * 10 - 2.5) < 1e-4:
                            matched_bores.append([candidate["red"], candidate["boca"]])
                        elif surface_type == "Cone" and abs(abs(g.halfAngle) - math.radians(70)) < 1e-5:
                            matched_bores.append([candidate["red"], candidate["boca"]])
                if surface_type == "Cylinder" and abs(abs(axis[0]) - 1) < 1e-7:
                    radius = g.radius * 10
                    exterior = (min(abs(radius - 30), abs(radius - 32)) < 1e-4
                                and abs(distance_line(p, origin, axis) - radius) < 1e-4
                                and face.boundingBox.minPoint.x * 10 - 1e-4 <= p[0] <= face.boundingBox.maxPoint.x * 10 + 1e-4)
            classification = "entrada exterior prevista" if exterior else "conducto de la misma red" if matched_bores and all(x[0] == mouth["red"] for x in matched_bores) else "AJENA O SIN CLASIFICAR"
            hits.append({"cara_indice_importacion": index, "tipo": surface_type,
                         "clasificacion": classification, "ejes_de_taladro_coincidentes": matched_bores,
                         "area_interseccion_mm2": sum(f.area for f in face_copy.faces) * 100})
        foreign = [h for h in hits if h["clasificacion"] == "AJENA O SIN CLASIFICAR"]
        entries = [h for h in hits if h["clasificacion"] == "entrada exterior prevista"]
        assert not foreign and len(entries) == 1, ("Revisar caras de la red", mouth["red"], mouth["boca"], hits)
        entry_face = body.faces.item(entries[0]["cara_indice_importacion"])
        loops = []
        for loop in entry_face.loops:
            edge_distances = []
            for edge in loop.edges:
                measurement = app.measureManager.measureMinimumDistance(envelope, edge)
                assert measurement
                edge_distances.append(measurement.value * 10)
            assert edge_distances
            loops.append({"exterior": loop.isOuter, "distancias_mm": edge_distances})
        assert sum(not loop["exterior"] for loop in loops) == 1
        assert any(loop["exterior"] for loop in loops)
        boundary_min = min(value for loop in loops if loop["exterior"] for value in loop["distancias_mm"])
        assert boundary_min > 0
        distances = []
        intersected = {h["cara_indice_importacion"] for h in hits}
        for i, face in enumerate(body.faces):
            if i not in intersected:
                measurement = app.measureManager.measureMinimumDistance(envelope, face)
                if measurement:
                    distances.append((measurement.value * 10, i))
        assert len(distances) == body.faces.count - len(intersected)
        nearest = min(distances)
        displacement = 0.15 + (d + 2.475) * math.sin(alpha)
        common = 2.475 - displacement
        assert common > 0 and 5 - 0.2 - displacement > common
        reports.append({"red": mouth["red"], "boca": mouth["boca"], "punto_mm": p, "direccion": u,
                        "distancia_nudo_mm": d, "intervalo_axial_envolvente_mm": [-5 - cap, L + cap],
                        "radio_envolvente_mm": outer_radius, "margen_axial_anadido_mm": cap,
                        "radio_esfera_comun_interior_mm": common, "caras_intersectadas": hits,
                        "caras_ajenas": 0,
                        "lazos_de_cara_entrada": loops,
                        "distancia_minima_borde_exterior_entrada_mm": boundary_min,
                        "distancia_minima_a_cara_no_intersectada_mm": nearest[0],
                        "indice_cara_no_intersectada_mas_proxima": nearest[1]})
        print("Caras clasificadas red/boca", mouth["red"], mouth["boca"], len(hits), "intersecciones")
    print("RESULTS_JSON", json.dumps(reports, ensure_ascii=False))
    doc.close(False)
