"""Diseño y comprobación de revisiones por el MCP de Autodesk Fusion.

Las cotas de comparación son decisiones geométricas del estudio, no ajustes
ni dimensiones de componentes comerciales. Ejecutar en Fusion, con escritura.
"""

import json
import math
import hashlib
import importlib.util
import time
from datetime import datetime, timezone
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def work_document(prefix):
    return next(d for d in adsk.core.Application.get().documents if d.name.startswith(prefix))


def prepare_crank():
    app = adsk.core.Application.get()
    spec = importlib.util.spec_from_file_location(
        "interfaces_piezas", ROOT / "scripts/fusion_interfaces_piezas.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for doc_name, component, source in [
        ("Ciguenal v1", "Ciguenal v1", "ciguenal-fusion.json"),
        ("Culata v2", "Culata", "culata-fusion.json"),
    ]:
        module.checked_body(app, doc_name, component, "results/definicion-piezas/" + source)
    original_doc = next(d for d in app.documents if d.name == "Ciguenal v1")
    original_design = adsk.fusion.Design.cast(original_doc.products.itemByProductType("DesignProductType"))
    original = next(c for c in original_design.allComponents if c.name == "Ciguenal v1").bRepBodies.item(0)
    doc = next((d for d in app.documents if d.name.startswith("Ciguenal entrega")), None)
    if not doc:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = "Ciguenal entrega diseno"
    doc.activate()
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    for old in list(design.rootComponent.bRepBodies):
        old.deleteMe()
    body = design.rootComponent.bRepBodies.add(adsk.fusion.TemporaryBRepManager.get().copy(original))
    body.name = "Base sin galerias originales"
    faces = adsk.core.ObjectCollection.create()
    for i in range(70, 94):
        faces.add(body.faces.item(i))
    design.rootComponent.features.deleteFaceFeatures.add(faces)
    assert body.isSolid and body.lumps.count == 1 and body.faces.count == 152
    assert not any(f.geometry.objectType == adsk.core.Cylinder.classType() and
                   abs(f.geometry.radius * 20 - 5) < 1e-6 for f in body.faces)


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def scale(a, s):
    return [x * s for x in a]


def norm(a):
    return math.sqrt(sum(x * x for x in a))


def unit(a):
    return scale(a, 1 / norm(a))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def point(a):
    return adsk.core.Point3D.create(*(x / 10 for x in a))


def cylinder(a, b, radius=2.5):
    return adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(
        point(a), radius / 10, point(b), radius / 10)


def screen(body, p, k):
    direction = unit(sub(k, p))
    v = unit(cross(direction, [0, 1, 0]))
    w = cross(direction, v)
    length = norm(sub(k, p)) + 5
    for t in range(6, math.ceil(length) + 1, 3):
        center = add(p, scale(direction, min(t, length)))
        for r in range(9):
            angle = 2 * math.pi * r / 8
            pos = center if r == 8 else add(center, add(scale(v, 2.5 * math.cos(angle)), scale(w, 2.5 * math.sin(angle))))
            if body.pointContainment(point(pos)) != adsk.fusion.PointContainment.PointInsidePointContainment:
                return False
    return True


def scan():
    app = adsk.core.Application.get()
    doc = work_document("Ciguenal entrega")
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    body = design.rootComponent.bRepBodies.item(0)
    data = json.loads((ROOT / "results/definicion-piezas/fabricabilidad-fusion.json").read_text(encoding="utf-8"))
    output = []
    for index, group in enumerate(data["ciguenal"]):
        mouths = group["segmented_candidate"]["vertices_mm"]
        good = []
        rod_center = 44 if mouths[-1][2] > 0 else -44
        for angle_degrees in (0, 45, 90, 135, 180, 225, 270, 315):
            angle = math.radians(angle_degrees)
            p = [mouths[0][0], 32 * math.sin(angle), 32 * math.cos(angle)]
            q = [mouths[-1][0], 30 * math.sin(angle), rod_center + 30 * math.cos(angle)]
            for x in range(math.ceil(min(p[0], q[0]) + 5), math.floor(max(p[0], q[0]) - 5), 5):
                for z in range(-60 if rod_center < 0 else -25, 10 if rod_center < 0 else 65, 5):
                    k = [x, 0, z]
                    if screen(body, p, k) and screen(body, q, k):
                        good.append({"nudo_mm": k, "bocas_mm": [p, q],
                                     "angulo_circunferencial_grados": angle_degrees,
                                     "longitud_mm": norm(sub(k, p)) + norm(sub(k, q))})
        good.sort(key=lambda row: row["longitud_mm"])
        output.append({"conjunto": index + 1, "candidatos": good})
        print("conjunto", index + 1, "candidatos", len(good), "primeros", good[:3])
    return output


def overlap_bounds(a, b):
    aa, bb = a.boundingBox, b.boundingBox
    return all(aa.minPoint.asArray()[i] <= bb.maxPoint.asArray()[i] + 1e-7 and
               bb.minPoint.asArray()[i] <= aa.maxPoint.asArray()[i] + 1e-7
               for i in range(3))


def validate_tool(body, tool, journal, mouth, direction):
    tm = adsk.fusion.TemporaryBRepManager.get()
    pierced = []
    original_indices = list(range(70)) + list(range(94, 176))
    for i, face in enumerate(body.faces):
        if not overlap_bounds(face, tool):
            continue
        sheet = tm.copy(face)
        assert tm.booleanOperation(sheet, tool, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        if sheet.faces.count:
            pierced.append(original_indices[i])
    if pierced != [journal]:
        return None
    outside = tm.copy(tool)
    assert tm.booleanOperation(outside, body, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    if outside.lumps.count != 1:
        return None
    ts = [sum((v.geometry.asArray()[i] * 10 - mouth[i]) * direction[i]
              for i in range(3)) for v in outside.vertices]
    if not ts or max(ts) > 10:
        return None
    approach = cylinder(add(mouth, scale(direction, -100)),
                        add(mouth, scale(direction, -5)))
    assert tm.booleanOperation(approach, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if approach.faces.count:
        return None
    return {"caras_exteriores_cruzadas": [f"F{i:03d}" for i in pierced],
            "porciones_exteriores": outside.lumps.count,
            "aproximacion_cilindrica_libre_mm": 95}


def verify_mouths(final, original):
    rows = []
    for index in [95, 103, 111, 125, 139, 147, 155, 163, 174]:
        old = original.faces.item(index)
        matched = [face for face in final.faces if face.geometry.objectType == adsk.core.Cylinder.classType()
                   and abs(face.geometry.radius - old.geometry.radius) < 1e-7
                   and abs(face.boundingBox.minPoint.x - old.boundingBox.minPoint.x) < 1e-7
                   and abs(face.boundingBox.maxPoint.x - old.boundingBox.maxPoint.x) < 1e-7]
        assert len(matched) == 1
        inner = [loop for loop in matched[0].loops if not loop.isOuter]
        assert len(inner) == (0 if index == 174 else 1)
        rows.append({"cara_referencia": f"F{index:03d}", "lazos_interiores": len(inner),
                     "aristas_por_boca": [loop.edges.count for loop in inner]})
    return rows


def design_crank(nodes):
    app = adsk.core.Application.get()
    doc = work_document("Ciguenal entrega")
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    body = design.rootComponent.bRepBodies.item(0)
    assert body.faces.count == 152
    tm = adsk.fusion.TemporaryBRepManager.get()
    original_doc = next(d for d in app.documents if d.name == "Ciguenal v1")
    original_design = adsk.fusion.Design.cast(original_doc.products.itemByProductType("DesignProductType"))
    original = next(c for c in original_design.allComponents if c.name == "Ciguenal v1").bRepBodies.item(0)
    old_indices = list(range(70)) + list(range(94, 176))
    for i, face in enumerate(body.faces):
        old = original.faces.item(old_indices[i])
        assert face.geometry.objectType == old.geometry.objectType
        for a, b in [(face.boundingBox.minPoint, old.boundingBox.minPoint),
                     (face.boundingBox.maxPoint, old.boundingBox.maxPoint)]:
            assert max(abs(x - y) for x, y in zip(a.asArray(), b.asArray())) < 1e-6
    data = json.loads((ROOT / "results/definicion-piezas/fabricabilidad-fusion.json").read_text(encoding="utf-8"))
    pairs = [(95, 103), (111, 125), (139, 147), (155, 163)]
    solutions = []
    tools = []
    for i, row in enumerate(nodes):
        vertices = data["ciguenal"][i]["segmented_candidate"]["vertices_mm"]
        accepted = None
        for candidate in row["candidatos"]:
            mouths = candidate["bocas_mm"]
            k = candidate["nudo_mm"]
            directions = [unit(sub(k, p)) for p in mouths]
            ends = [add(k, scale(u, 5)) for u in directions]
            cylinders = [cylinder(add(p, scale(u, -5)), end)
                         for p, u, end in zip(mouths, directions, ends)]
            checks = [validate_tool(body, tool, journal, mouth, u)
                      for tool, journal, mouth, u in zip(cylinders, pairs[i], mouths, directions)]
            if not all(checks):
                continue
            joint = tm.copy(cylinders[0])
            assert tm.booleanOperation(joint, cylinders[1], adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if not joint.isSolid or joint.lumps.count != 1 or joint.volume < 1e-7:
                continue
            network = tm.copy(cylinders[0])
            assert tm.booleanOperation(network, cylinders[1], adsk.fusion.BooleanTypes.UnionBooleanType)
            collision = False
            for previous in tools:
                intersection = tm.copy(network)
                assert tm.booleanOperation(intersection, previous, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                if intersection.faces.count:
                    collision = True
            if collision:
                continue
            accepted = {"conjunto": i + 1, "pareja": [f"F{j:03d}" for j in pairs[i]],
                        "diametro_comparacion_mm": 5, "nudo_mm": k,
                        "bocas_eje_superficie_mm": mouths, "direcciones_entrada": directions,
                        "finales_cilindricos_mm": ends, "solape_finito_verificado": True,
                        "comprobaciones": checks, "acceso_auxiliar": False,
                        "cierre_auxiliar": "No requerido: dos entradas en bocas funcionales"}
            tools.append(network)
            break
        assert accepted, f"Sin solución continua para el conjunto {i + 1}"
        solutions.append(accepted)
        print("SOLUCION", i + 1, "nudo_mm", accepted["nudo_mm"])
    revised = tm.copy(body)
    for tool in tools:
        assert tm.booleanOperation(revised, tool, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert revised.isSolid and revised.lumps.count == 1
    final = design.rootComponent.bRepBodies.add(revised)
    final.name = "Ciguenal entrega - 4 redes de 2 taladros - diametro comparacion 5 mm"
    body.isVisible = False
    final.isVisible = True
    wall_count = 0
    for row in solutions:
        counts = []
        for p, u in zip(row["bocas_eje_superficie_mm"], row["direcciones_entrada"]):
            walls = [face for face in final.faces if face.geometry.objectType == adsk.core.Cylinder.classType()
                     and abs(face.geometry.radius * 20 - 5) < 1e-5
                     and norm(cross(list(face.geometry.axis.asArray()), u)) < 1e-6
                     and norm(cross(sub([x * 10 for x in face.geometry.origin.asArray()], p), u)) < 1e-5]
            assert walls
            counts.append(len(walls))
        row["caras_cilindricas_por_taladro"] = counts
        wall_count += sum(counts)
    assert wall_count == sum(face.geometry.objectType == adsk.core.Cylinder.classType() and
                             abs(face.geometry.radius * 20 - 5) < 1e-5 for face in final.faces)
    result = {"revision": "P-CIG-5-B revision geometrica 2", "conjuntos": solutions,
              "bocas_en_solido_revisado": verify_mouths(final, original),
              "galerias_originales_sustituidas": True,
              "solido_entrega": {"cuerpo": final.name, "es_solido": final.isSolid,
                                 "lumps": final.lumps.count, "caras": final.faces.count,
                                 "caras_cilindricas_diametro_5": wall_count},
              "verificacion": "Booleanos cilindro/caras del cuerpo curado: solo las bocas de cada pareja. Solape sólido positivo y redes disjuntas. Aproximación cilíndrica comprobada; no incluye portaherramientas.",
              "pendientes": ["Dimensionado hidráulico y alimentación", "Fatiga y efecto de bocas tras inducción", "Geometría de fondo según proceso", "Desbarbado, limpieza, inspección y aceptación"]}
    (ROOT / "results/definicion-piezas/revision-ciguenal-diseno.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def design_head():
    app = adsk.core.Application.get()
    original_doc = next(d for d in app.documents if d.name == "Culata v2")
    original_design = adsk.fusion.Design.cast(original_doc.products.itemByProductType("DesignProductType"))
    original = next(c for c in original_design.allComponents if c.name == "Culata").bRepBodies.item(0)
    tm = adsk.fusion.TemporaryBRepManager.get()
    revised = tm.copy(original)
    data = json.loads((ROOT / "results/definicion-piezas/fabricabilidad-fusion.json").read_text(encoding="utf-8"))
    rows = []
    for i, row in enumerate(data["culata"]):
        stem = next(c for c in row["coaxial_cylinders"] if abs(c["diameter_mm"] - 3.5) < 1e-4)
        chamber = next(c for c in row["coaxial_cylinders"] if c["diameter_mm"] > 20)
        guide_axis = stem["axis"]
        lo, hi = stem["sampled_axial_interval_mm"]
        start = add(stem["origin_mm"], scale(guide_axis, lo - 5))
        end = add(stem["origin_mm"], scale(guide_axis, hi + 5))
        guide = cylinder(start, end, 3)
        pierced = []
        for j, face in enumerate(original.faces):
            if not overlap_bounds(face, guide):
                continue
            sheet = tm.copy(face)
            assert tm.booleanOperation(sheet, guide, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if sheet.faces.count:
                pierced.append(f"F{j:03d}")
        stem_face = original.faces.item(int(row["stem_face"][1:]))
        adjacent = {face.tempId for edge in stem_face.edges for face in edge.faces}
        assert set(pierced) == {f"F{j:03d}" for j, face in enumerate(original.faces) if face.tempId in adjacent}
        assert tm.booleanOperation(revised, guide, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert revised.isSolid and revised.lumps.count == 1
        inward = chamber["axis"] if chamber["axis"][2] > 0 else scale(chamber["axis"], -1)
        t = 6 if i < 4 else 4.5
        origin = chamber["origin_mm"]
        floor = add(origin, scale(inward, t))
        radius = chamber["diameter_mm"] / 2 + 0.5
        tool = cylinder(add(origin, scale(inward, -20)), floor, radius)
        seat_pierced = []
        chamber_face = original.faces.item(int(chamber["face"][1:]))
        allowed_seat = {face.tempId for edge in chamber_face.edges for face in edge.faces}
        for j, face in enumerate(original.faces):
            if not overlap_bounds(face, tool):
                continue
            sheet = tm.copy(face)
            assert tm.booleanOperation(sheet, tool, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if sheet.faces.count:
                assert face.tempId in allowed_seat, f"Caja cruza F{j:03d}"
                seat_pierced.append(f"F{j:03d}")
        cap = next(f for f in tool.faces if f.geometry.objectType == adsk.core.Plane.classType() and
                   abs(sum((f.geometry.origin.asArray()[j] * 10 - floor[j]) * inward[j] for j in range(3))) < 1e-5)
        annulus = tm.copy(cap)
        inner = cylinder(add(floor, scale(inward, -1)), add(floor, scale(inward, 1)), radius - 0.5)
        assert tm.booleanOperation(annulus, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        area = annulus.area
        assert tm.booleanOperation(annulus, original, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        assert annulus.faces.count == 1 and abs(annulus.area - area) < 1e-7
        assert tm.booleanOperation(revised, tool, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert revised.isSolid and revised.lumps.count == 1
        rows.append({"eje": i + 1, "pared_original_vastago": row["stem_face"],
                     "diametro_guia_estudio_mm": 6, "ajuste_guia_mm": None,
                     "caras_cruzadas_herramienta_guia_original": pierced,
                     "eje_origen_mm": stem["origin_mm"], "eje_direccion": stem["axis"],
                     "diametro_caja_estudio_mm": radius * 2, "ajuste_asiento_mm": None,
                     "caras_cruzadas_herramienta_caja_original": seat_pierced,
                     "origen_cilindro_camara_mm": origin, "direccion_hacia_cuerpo": inward,
                     "plano_fondo_punto_mm": floor, "plano_fondo_cota_axial_mm": t,
                     "anillo_completo_booleano": True, "ancho_radial_anillo_estudio_mm": 0.5,
                     "longitud_guia_conjugada_mm": None, "retencion": None,
                     "pared_minima_admisible_mm": None})
        print("CULATA", i + 1, "guide_faces", pierced, "seat_D", radius * 2, "floor", floor)
    for row in rows:
        floor = row["plano_fondo_punto_mm"]
        u = row["direccion_hacia_cuerpo"]
        floors = [face for face in revised.faces if face.geometry.objectType == adsk.core.Plane.classType()
                  and face.boundingBox.minPoint.x * 10 < floor[0] < face.boundingBox.maxPoint.x * 10
                  and abs(abs(sum(a * b for a, b in zip(face.geometry.normal.asArray(), u))) - 1) < 1e-6
                  and abs(sum((face.geometry.origin.asArray()[j] * 10 - floor[j]) * u[j] for j in range(3))) < 1e-5]
        assert len(floors) == 1 and floors[0].loops.count == 2
        row["fondo_real_en_solido"] = {"caras_coincidentes": len(floors), "lazos": floors[0].loops.count}
    for row in rows:
        walls = [face for face in revised.faces if face.geometry.objectType == adsk.core.Cylinder.classType()
                 and abs(face.geometry.radius * 20 - 6) < 1e-5
                 and norm(cross(sub([x * 10 for x in face.geometry.origin.asArray()], row["eje_origen_mm"]), row["eje_direccion"])) < 1e-5
                 and norm(cross(list(face.geometry.axis.asArray()), row["eje_direccion"])) < 1e-6]
        assert len(walls) == 1
        row["pared_guia_real_en_solido"] = {"caras_coaxiales": len(walls), "diametro_mm": 6}
    assert not any(f.geometry.objectType == adsk.core.Cylinder.classType() and abs(f.geometry.radius * 20 - 3.5) < 1e-5 for f in revised.faces)
    doc = next((d for d in app.documents if d.name.startswith("Culata entrega")), None)
    if not doc:
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = "Culata entrega diseno"
    doc.activate()
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    for old_body in list(design.rootComponent.bRepBodies):
        old_body.deleteMe()
    final = design.rootComponent.bRepBodies.add(revised)
    final.name = "Culata entrega - alojamientos y fondos - cotas de estudio"
    result = {"revision": "CUL-E-01 revision geometrica 2", "interfaces": rows,
              "solido_entrega": {"cuerpo": final.name, "es_solido": final.isSolid,
                                 "lumps": final.lumps.count, "caras": final.faces.count},
              "estado_cotas": "6, 31 y 35 mm son cotas de estudio geométrico; no dimensiones comerciales ni ajustes adoptados. El cuerpo permite comprobar la topología de entrega; la adaptación al conjugado requiere nueva verificación.",
              "pendientes": ["Planos de guía e inserto", "Ajustes, retención y longitudes útiles", "Pared estructural mínima y térmica", "Tolerancias, textura y aceptación"]}
    (ROOT / "results/definicion-piezas/revision-culata-diseno.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def head_scope():
    app = adsk.core.Application.get()
    doc = next(d for d in app.documents if d.name == "Culata v2")
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    body = next(c for c in design.allComponents if c.name == "Culata").bRepBodies.item(0)
    ids = {f.tempId: f"F{i:03d}" for i, f in enumerate(body.faces)}
    gases = set(range(279, 283)) | set(range(494, 498))
    seats = set(range(592, 600))
    guides = set(range(693, 701))
    distribution = {257, 329, 638, 649, 666, 675, 686} | set(range(736, 743))
    unknown = []
    loops = []
    for i, face in enumerate(body.faces):
        g = face.geometry
        if g.objectType == adsk.core.Cylinder.classType():
            p = face.pointOnFace
            ok, normal = face.evaluator.getNormalAtPoint(p)
            assert ok
            radial = sub(list(p.asArray()), list(g.origin.asArray()))
            axis = list(g.axis.asArray())
            radial = sub(radial, scale(axis, sum(a * b for a, b in zip(radial, axis))))
            if sum(a * b for a, b in zip(normal.asArray(), radial)) < 0 and i not in gases | seats | guides | distribution:
                unknown.append({"cara": f"F{i:03d}", "diametro_mm": g.radius * 20,
                                "origen_eje_mm": [x * 10 for x in g.origin.asArray()],
                                "eje": axis, "funcion": None, "mecanizado_entrega": "excluido"})
        if g.objectType == adsk.core.Plane.classType():
            for index, loop in enumerate(face.loops):
                if loop.isOuter:
                    continue
                adjacent = sorted({ids[f.tempId] for edge in loop.edges for f in edge.faces if f.tempId != face.tempId})
                gas = any(int(n[1:]) in gases for n in adjacent)
                guide = any(int(n[1:]) in guides for n in adjacent)
                loops.append({"cara_plana": f"F{i:03d}", "lazo": index,
                              "caras_contiguas": adjacent,
                              "funcion": "boca de gases" if gas else "entrada de guía" if guide else None,
                              "mecanizado_entrega": "interfaz identificada" if gas or guide else "excluido por función sin definir"})
    result = {"referencia": "Culata v2 revision 2, Cuerpo1",
              "superficies_distribucion": [f"F{i:03d}" for i in sorted(distribution)],
              "planos_laterales_gases": ["F004", "F251"],
              "bocas_gases": [f"F{i:03d}" for i in sorted(gases)],
              "paredes_cilindricas_interiores_sin_funcion": unknown,
              "contornos_interiores_en_caras_planas": loops,
              "regla_entrega": "Se mecanizan los alojamientos nuevos, los planos laterales de unión de gases y solo las superficies parciales de distribución identificadas. Los demás contornos y paredes conservan la forma de referencia; su mecanizado de entrega se excluye mientras no tengan función e interfaz definidas. Ninguna cara lisa se designa rosca.",
              "cavidades_CUL6": "Se conserva la geometría existente; no se asignan refrigeración/lubricación ni se prescribe mecanizado o ensayo sin identificar el circuito."}
    (ROOT / "results/definicion-piezas/alcance-culata-entrega.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ALCANCE", len(unknown), "paredes cilíndricas sin función y", len(loops), "contornos planos")


def verify_export(path, expected):
    manager = adsk.core.Application.get().importManager
    options = (manager.createSTEPImportOptions(str(path)) if path.suffix == ".step" else
               manager.createFusionArchiveImportOptions(str(path)))
    doc = manager.importToNewDocument(options)
    assert doc
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [body for component in design.allComponents for body in component.bRepBodies]
    assert len(bodies) == 1
    body = bodies[0]
    assert body.isSolid and body.lumps.count == 1
    assert body.faces.count == expected.faces.count
    tm = adsk.fusion.TemporaryBRepManager.get()
    for a, b in [(body, expected), (expected, body)]:
        difference = tm.copy(a)
        assert tm.booleanOperation(difference, b, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert difference.faces.count == 0
    result = {"archivo": path.relative_to(ROOT).as_posix(), "cuerpos": len(bodies),
              "solido": body.isSolid, "caras": body.faces.count,
              "diferencia_booleana_en_ambos_sentidos_vacia": True,
              "limite": "Comparación de ida y vuelta con el núcleo BRep; no tolerancia de fabricación."}
    doc.close(False)
    return result


def save_revisions():
    app = adsk.core.Application.get()
    directory = ROOT / "data/cad/entrega"
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for prefix, source_name, name, slug, trace in [
        ("Ciguenal entrega", "Ciguenal v1", "Ciguenal entrega", "ciguenal-entrega", "revision-ciguenal-diseno.json"),
        ("Culata entrega", "Culata v2", "Culata entrega", "culata-entrega", "revision-culata-diseno.json"),
    ]:
        doc = work_document(prefix)
        doc.activate()
        design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        for body in list(design.rootComponent.bRepBodies):
            if body.name == "Base sin galerias originales":
                body.deleteMe()
        assert design.rootComponent.bRepBodies.count == 1
        body = design.rootComponent.bRepBodies.item(0)
        assert body.isSolid and body.lumps.count == 1
        record = json.loads((ROOT / "results/definicion-piezas" / trace).read_text(encoding="utf-8"))
        payload = json.dumps(record, ensure_ascii=False)
        attribute = body.attributes.itemByName("TFG_entrega", "definicion")
        if not attribute or attribute.value != payload:
            body.attributes.add("TFG_entrega", "definicion", payload)
        source = next(d for d in app.documents if d.name == source_name)
        if not doc.isSaved:
            assert doc.saveAs(name, source.dataFile.parentFolder,
                              "Revisión geométrica de entrega; cotas de estudio y requisitos pendientes en atributos y repositorio.", "TFG")
        elif doc.isModified:
            assert doc.save("Revisión geométrica de entrega; cotas de estudio, sin liberación industrial")
        deadline = time.monotonic() + 20
        while not doc.dataFile.isComplete and time.monotonic() < deadline:
            adsk.doEvents()
            time.sleep(0.1)
        assert doc.dataFile.isComplete, "Guardado pendiente de procesar: repetir save_revisions sin recalcular"
        manager = design.exportManager
        archive = directory / (slug + ".f3d")
        step = directory / (slug + ".step")
        assert manager.execute(manager.createFusionArchiveExportOptions(str(archive), design.rootComponent))
        assert manager.execute(manager.createSTEPExportOptions(str(step), design.rootComponent))
        exports = [verify_export(path, body) for path in (archive, step)]
        doc.activate()
        camera = app.activeViewport.camera
        camera.viewOrientation = (adsk.core.ViewOrientations.BottomViewOrientation
                                  if prefix == "Culata entrega" else
                                  adsk.core.ViewOrientations.IsoTopRightViewOrientation)
        camera.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        if prefix == "Culata entrega":
            bounds = body.boundingBox
            center = [(a + b) / 2 for a, b in zip(bounds.minPoint.asArray(), bounds.maxPoint.asArray())]
            camera.target = adsk.core.Point3D.create(*center)
            camera.eye = adsk.core.Point3D.create(center[0], center[1], center[2] - 100)
            camera.upVector = adsk.core.Vector3D.create(0, 1, 0)
        camera.isSmoothTransition = False
        camera.isFitView = True
        app.activeViewport.camera = camera
        app.activeViewport.refresh()
        adsk.doEvents()
        image = ROOT / "results/definicion-piezas/vistas" / (slug + ".png")
        assert app.activeViewport.saveAsImageFile(str(image), 1600, 1000)
        records.append({"documento": doc.name, "datafile_id": doc.dataFile.id,
                        "version": doc.dataFile.versionNumber,
                        "cuerpo": body.name, "solido": body.isSolid,
                        "caras": body.faces.count, "lumps": body.lumps.count,
                        "archivo_fusion": archive.relative_to(ROOT).as_posix(),
                        "archivo_step": step.relative_to(ROOT).as_posix(),
                        "traza": "results/definicion-piezas/" + trace,
                        "reimportacion": exports,
                        "imagen": image.relative_to(ROOT).as_posix()})
    paths = ["scripts/fusion_diseno_entrega.py", "scripts/fusion_interfaces_piezas.py",
             "results/definicion-piezas/culata-fusion.json", "results/definicion-piezas/ciguenal-fusion.json",
             "results/definicion-piezas/fabricabilidad-fusion.json",
             "results/definicion-piezas/alcance-culata-entrega.json"]
    for row in records:
        paths.extend(row[key] for key in ("archivo_fusion", "archivo_step", "traza", "imagen"))
    manifest = {"fecha_utc": datetime.now(timezone.utc).isoformat(), "documentos": records,
                "estado": "Revisiones geométricas modeladas; pendientes de aceptación del autor y de las cotas/requisitos externos declarados.",
                "huellas_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}}
    (ROOT / "results/definicion-piezas/revision-entrega-fusion.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("REVISIONES GUARDADAS", records)


def run(_context: str):
    prepare_crank()
    design_crank(scan())
    design_head()
    head_scope()
    save_revisions()
