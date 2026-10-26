"""Preformas y contactos nominales del estudio; ejecutar mediante MCP Fusion.

Los documentos de referencia no se editan. Los sólidos de estudio se crean
en documentos nuevos y se exportan aparte. Las reservas son hipótesis del
caso, no valores prescritos por una norma o un proveedor.
"""

import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
OUT = ROOT / "results/definicion-piezas/estudio-fabricacion-fusion.json"
CAD = ROOT / "data/cad/estudio"


def point(values):
    return adsk.core.Point3D.create(*(v / 10 for v in values))


def design_of(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))


def source_body(name, component=None):
    doc = next(d for d in adsk.core.Application.get().documents if d.name == name)
    design = design_of(doc)
    comp = (
        next(c for c in design.allComponents if c.name == component)
        if component
        else design.rootComponent
    )
    assert comp.bRepBodies.count == 1
    return doc, comp.bRepBodies.item(0)


def new_copy(source, name):
    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name = name
    design = design_of(doc)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    body = design.rootComponent.bRepBodies.add(
        adsk.fusion.TemporaryBRepManager.get().copy(source)
    )
    body.name = name
    return doc, design, body


def offset(design, body, select, distance, expected, label):
    faces = [f for f in body.faces if select(f)]
    assert len(faces) == expected, (label, len(faces), expected)
    manager = design.rootComponent.features.offsetFacesFeatures
    manager.add(
        manager.createInput(faces, adsk.core.ValueInput.createByReal(distance / 10))
    )
    assert body.isSolid and body.lumps.count == 1, label
    print(label, len(faces), "caras; desplazamiento_mm", distance)


def cylinder(face, diameter, axis=None):
    g = face.geometry
    return (
        g.objectType == adsk.core.Cylinder.classType()
        and abs(g.radius * 20 - diameter) < 1e-5
        and (axis is None or abs(abs(g.axis.asArray()[axis]) - 1) < 1e-6)
    )


def plane(face, axis, coordinate, min_area=0):
    g = face.geometry
    return (
        g.objectType == adsk.core.Plane.classType()
        and abs(abs(g.normal.asArray()[axis]) - 1) < 1e-6
        and abs(g.origin.asArray()[axis] * 10 - coordinate) < 1e-5
        and face.area * 100 > min_area
    )


def delete(design, faces):
    coll = adsk.core.ObjectCollection.create()
    for face in faces:
        coll.add(face)
    design.rootComponent.features.deleteFaceFeatures.add(coll)


def compare_stock(blank, final):
    tm = adsk.fusion.TemporaryBRepManager.get()
    missing = tm.copy(final)
    assert tm.booleanOperation(
        missing, blank, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )
    assert missing.faces.count == 0, "La preforma no contiene la entrega"
    removed = tm.copy(blank)
    assert tm.booleanOperation(
        removed, final, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )
    accuracy = adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    removed_persistent = blank.parentComponent.bRepBodies.add(removed)
    bp, fp, rp = [
        b.getPhysicalProperties(accuracy) for b in [blank, final, removed_persistent]
    ]
    bv, fv, rv = bp.volume, fp.volume, rp.volume
    assert rv > 0
    residual = bv - fv - rv
    assert abs(residual) < 0.0001 * (bv + fv + rv)
    removed_persistent.deleteMe()
    return {
        "entrega_menos_preforma_vacia": True,
        "volumen_preforma_cm3": bv,
        "volumen_entrega_cm3": fv,
        "volumen_retirado_cm3": rv,
        "precision_propiedades": "VeryHigh; margen de API 0,01%, no incertidumbre de pieza física",
        "centro_masa_preforma_mm": [v * 10 for v in bp.centerOfMass.asArray()],
        "centro_masa_entrega_mm": [v * 10 for v in fp.centerOfMass.asArray()],
        "balance_volumen_cm3": residual,
        "caras": blank.faces.count,
        "solido": blank.isSolid,
        "lumps": blank.lumps.count,
        "envolvente_mm": [
            [v * 10 for v in p.asArray()]
            for p in [blank.boundingBox.minPoint, blank.boundingBox.maxPoint]
        ],
    }


def export(doc, body, slug):
    CAD.mkdir(parents=True, exist_ok=True)
    doc.activate()
    d = design_of(doc)
    paths = []
    for extension in ["f3d", "step"]:
        path = CAD / (slug + "." + extension)
        opts = (
            d.exportManager.createFusionArchiveExportOptions(str(path), d.rootComponent)
            if extension == "f3d"
            else d.exportManager.createSTEPExportOptions(str(path), d.rootComponent)
        )
        assert d.exportManager.execute(opts)
        paths.append(path.relative_to(ROOT).as_posix())
    app = adsk.core.Application.get()
    opts = app.importManager.createSTEPImportOptions(str(CAD / (slug + ".step")))
    imported = app.importManager.importToNewDocument(opts)
    bodies = [b for c in design_of(imported).allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].isSolid
    tm = adsk.fusion.TemporaryBRepManager.get()
    for a, b in [(bodies[0], body), (body, bodies[0])]:
        difference = tm.copy(a)
        assert tm.booleanOperation(
            difference, b, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        assert difference.faces.count == 0
    imported.close(False)
    return {
        "archivos": paths,
        "reimportacion_step_diferencia_bidireccional_vacia": True,
    }


def add(a, b, factor=1):
    return [x + factor * y for x, y in zip(a, b, strict=True)]


def tool(a, b, radius, end_radius=None):
    return adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(
        point(a),
        radius / 10,
        point(b),
        (radius if end_radius is None else end_radius) / 10,
    )


def intersect(a, b):
    tm = adsk.fusion.TemporaryBRepManager.get()
    out = tm.copy(a)
    assert tm.booleanOperation(out, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return out


def clip(body, low, high):
    tm = adsk.fusion.TemporaryBRepManager.get()
    box = adsk.core.OrientedBoundingBox3D.create(
        point([(a + b) / 2 for a, b in zip(low, high, strict=True)]),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        *((b - a) / 10 for a, b in zip(low, high, strict=True)),
    )
    return intersect(body, tm.createBox(box))


def try_planar(body, p, n, radius=6):
    try:
        return planar_contact(body, p, n, radius)
    except AssertionError:
        return None


def outward_normal(face, sample_mm):
    """Normal de la cara sólida. Plane.normal puede apuntar al material."""
    found, parameter = face.evaluator.getParameterAtPoint(point(sample_mm))
    if not found:
        return None
    found, normal = face.evaluator.getNormalAtParameter(parameter)
    if not found:
        return None
    return [normal.x, normal.y, normal.z]


def opposing_pad(body, normal, guesses):
    """Disco en la cara mayor cuya normal exterior medida es la del cierre."""
    axis = next(index for index, value in enumerate(normal) if abs(value) == 1)
    candidates = []
    for face in body.faces:
        if face.geometry.objectType != adsk.core.Plane.classType():
            continue
        if face.area * 100 <= 200:
            continue
        centroid = [face.centroid.x * 10, face.centroid.y * 10, face.centroid.z * 10]
        if not face.isPointOnFace(point(centroid), 1e-4):
            continue
        measured = outward_normal(face, centroid)
        if measured is None:
            continue
        if sum(a * b for a, b in zip(measured, normal, strict=True)) <= 0.99:
            continue
        candidates.append((face.area, face, centroid, measured))
    assert candidates, ("Sin cara plana para el cierre", normal)
    candidates.sort(key=lambda item: item[0], reverse=True)
    for _, face, centroid, measured in candidates:
        coordinate = face.geometry.origin.asArray()[axis] * 10
        points = [centroid]
        for guess in guesses:
            point_mm = list(guess)
            point_mm[axis] = coordinate
            points.append(point_mm)
        box = face.boundingBox
        lows = [value * 10 for value in box.minPoint.asArray()]
        highs = [value * 10 for value in box.maxPoint.asArray()]
        free = [index for index in range(3) if index != axis]
        for u in (0.5, 0.25, 0.75):
            for v in (0.5, 0.25, 0.75):
                sample = [0.0, 0.0, 0.0]
                sample[axis] = coordinate
                sample[free[0]] = lows[free[0]] + u * (highs[free[0]] - lows[free[0]])
                sample[free[1]] = lows[free[1]] + v * (highs[free[1]] - lows[free[1]])
                points.append(sample)
        for point_mm in points:
            found = try_planar(body, point_mm, list(normal))
            if found:
                found["normal_medida"] = measured
                return found
    raise AssertionError(("El disco de cierre no cabe en la cara", normal))


def cylinder_contact(body, p, n, requested_half):
    """Punto, normal medida, generatriz útil y zapata exterior de un cilindro."""
    faces = [face for face in body.faces if face.isPointOnFace(point(p), 1e-4)]
    assert len(faces) == 1, (p, len(faces))
    face = faces[0]
    assert face.geometry.objectType == adsk.core.Cylinder.classType(), p
    found, parameter = face.evaluator.getParameterAtPoint(point(p))
    assert found, p
    found, normal = face.evaluator.getNormalAtParameter(parameter)
    assert found, p
    measured = [normal.x, normal.y, normal.z]
    assert sum(a * b for a, b in zip(measured, n, strict=True)) > 0.99, (
        measured,
        n,
    )
    low, high = 0.0, requested_half
    for _ in range(16):
        mid = (low + high) / 2
        ends = ([p[0] - mid, p[1], p[2]], [p[0] + mid, p[1], p[2]])
        if all(face.isPointOnFace(point(end), 1e-4) for end in ends):
            low = mid
        else:
            high = mid
    assert low >= 5, ("Generatriz útil menor de 10 mm", p, low)
    shoe = tool(add(p, n, 0.2), add(p, n, 20), 4)
    assert intersect(shoe, body).faces.count == 0, ("Zapata dentro de la pieza", p)
    return {
        "punto_mm": p,
        "normal_exterior": n,
        "normal_medida": measured,
        "generatriz_en_la_cara_mm": low * 2,
        "zapata_exterior_sin_interferencia": True,
    }


def planar_contact(body, p, n, radius=6):
    probe = tool(add(p, n, -0.1), add(p, n, 0.1), radius)
    matches = [
        f
        for f in body.faces
        if f.geometry.objectType == adsk.core.Plane.classType()
        and f.isPointOnFace(point(p), 1e-6)
    ]
    area = sum(
        sum(f.area for f in intersect(face, probe).faces) * 100 for face in matches
    )
    assert abs(area - math.pi * radius**2) < 0.001, (p, area)
    shoe = tool(p, add(p, n, 20), radius)
    assert intersect(shoe, body).faces.count == 0, ("Apoyo dentro de pieza", p)
    return {
        "punto_mm": p,
        "normal_exterior": n,
        "diametro_contacto_mm": radius * 2,
        "area_contacto_mm2": area,
        "apoyo_exterior_sin_interferencia": True,
    }


def head_contacts(blank):
    _, final = source_body("Culata entrega v1")
    stages = [blank]
    for low, high in [
        ([-1000, -200, 0], [0, 200, 100]),
        ([-1000, -200, 0], [0, 200, 80.55914617237852]),
        ([-1000, -200, 0], [0, 90, 80.55914617237852]),
        ([-1000, -90, 0], [0, 90, 80.55914617237852]),
    ]:
        stages.append(clip(stages[-1], low, high))
    rows = []
    for name, body, z, nz, side in [
        ("CUL inferior", stages[0], 83.55914617237852, 1, -92),
        ("CUL cierres", stages[1], 0, -1, -92),
        ("CUL primer lateral +Y", stages[2], 0, -1, -92),
        ("CUL segundo lateral -Y", stages[3], 0, -1, 90),
        ("CUL distribucion", stages[4], 0, -1, 90),
        ("CUL guias y cajas", final, 80.55914617237852, 1, 90),
    ]:
        specs = [
            ([x, y, z], [0, 0, nz]) for x, y in [(-550, -80), (-80, -80), (-350, 80)]
        ]
        specs += [([x, side, 30], [0, 1 if side > 0 else -1, 0]) for x in [-550, -320]]
        specs.append(([-591.418878305483, 0, 25], [-1, 0, 0]))
        contacts = [planar_contact(body, p, n) for p, n in specs]
        opposite_side = (
            92
            if abs(side) == 92
            else (-92 if name == "CUL segundo lateral -Y" else -90)
        )
        side_normal = [0, 1 if opposite_side > 0 else -1, 0]
        opposed = []
        for x in [-550, -320]:
            pad = planar_contact(body, [x, opposite_side, 30], side_normal)
            pad["tipo"] = "lateral"
            opposed.append(pad)
        axial_pad = planar_contact(body, [-59.5188783054833, 0, 25], [1, 0, 0])
        axial_pad["tipo"] = "axial"
        opposed.append(axial_pad)
        primary_pad = opposing_pad(
            body,
            [0, 0, -nz],
            [(-550, 0, 0), (-80, 0, 0), (-320, 110, 0), (-320, -110, 0)],
        )
        primary_pad["tipo"] = "opuesto_primario"
        opposed.append(primary_pad)
        rows.append(
            {
                "montaje": name,
                "contactos": contacts,
                "contrapuntos_apriete": opposed,
                "primarios": 3,
                "secundarios": 2,
                "terciarios": 1,
            }
        )
    return rows


def crank_contacts(blank):
    _, final = source_body("Estudio CIG conductos tolerados")
    rows = []
    for name, body, radius, pin_radius, axial in [
        ("CIG primer amarre sobre forja nominal", blank, 34.5, 32.5, -659.7),
        ("CIG amarre sobre apoyos de entrega", final, 32, 30, -656.7),
    ]:
        contacts = []
        widths = []
        for x in [-610, -110]:
            for sign in [-1, 1]:
                n = [0, sign / math.sqrt(2), -1 / math.sqrt(2)]
                p = [x, radius * n[1], radius * n[2]]
                flank = cylinder_contact(body, p, n, 18)
                flank["tipo"] = "flanco_v"
                contacts.append(flank)
                widths.append(flank["generatriz_en_la_cara_mm"])
        stop = planar_contact(body, [axial, 0, 0], [-1, 0, 0])
        stop["tipo"] = "tope_axial"
        contacts.append(stop)
        phase = cylinder_contact(body, [-526, pin_radius, 44], [0, 1, 0], 15)
        phase["tipo"] = "fase"
        contacts.append(phase)
        closures = []
        for x in [-610, -110]:
            upper = cylinder_contact(body, [x, 0, radius], [0, 0, 1], 18)
            upper["tipo"] = "superior_v"
            closures.append(upper)
        far_end = opposing_pad(
            body,
            [1, 0, 0],
            [(0, 0, 0), (0, 30, 0), (0, 0, 30), (0, -30, 20)],
        )
        far_end["tipo"] = "axial_opuesto"
        closures.append(far_end)
        phase_clamp = cylinder_contact(body, [-526, -pin_radius, 44], [0, -1, 0], 15)
        phase_clamp["tipo"] = "fase_opuesta"
        closures.append(phase_clamp)
        rows.append(
            {
                "montaje": name,
                "contactos": contacts,
                "cierres_opuestos": closures,
                "generatriz_min_v_mm": min(widths),
            }
        )
    return rows


def tool_clearance(body, mouth, direction):
    """Estación exterior del portaherramientas Ø16×60.

    `direction` apunta al nudo. El cuello Ø5,05 se mide aparte: en una
    entrada oblicua su primer tramo corta el labio y no es choque del
    portaherramientas. La estación adoptada deja libre el portaherramientas
    y el cuello situado más afuera que ese labio.
    """

    def hits(shape):
        return intersect(shape, body).faces.count > 0

    def holder_hits(distance):
        front = add(mouth, direction, -distance)
        return hits(tool(front, add(front, direction, -60), 8))

    def slice_hits(distance):
        front = add(mouth, direction, -distance)
        return hits(tool(front, add(front, direction, -(distance + 1)), 2.525))

    def first_clear(predicate):
        if not predicate(0.05):
            return 0.05
        if predicate(180):
            return None
        low, high = 0.05, 180.0
        for _ in range(14):
            mid = (low + high) / 2
            if predicate(mid):
                low = mid
            else:
                high = mid
        return high

    holder = first_clear(holder_hits)
    lip = first_clear(slice_hits)
    assert holder is not None and lip is not None, (
        "Sin estación libre a 180 mm",
        mouth,
    )

    def assembly_clear(distance):
        if holder_hits(distance):
            return False
        if distance <= lip + 0.05:
            return True
        front = add(mouth, direction, -distance)
        return not hits(tool(add(mouth, direction, -lip), front, 2.525))

    station = max(holder, lip)
    if not assembly_clear(station):
        assert assembly_clear(180), ("Sin estación libre a 180 mm", mouth)
        low, high = station, 180.0
        for _ in range(14):
            mid = (low + high) / 2
            if assembly_clear(mid):
                high = mid
            else:
                low = mid
        station = high
    return {
        "portaherramientas_libre_desde_mm": holder,
        "vastago_libre_desde_mm": lip,
        "estacion_adoptada_mm": station,
    }


def nearest_face_mm(body, location):
    """Mínima distancia a la región de una cara, no al plano infinito."""
    manager = adsk.core.Application.get().measureManager
    origin = point(location)
    nearest = None
    for face in body.faces:
        distance = manager.measureMinimumDistance(origin, face).value * 10
        if distance <= 1e-6 and not face.isPointOnFace(origin, 1e-6):
            distance = min(
                manager.measureMinimumDistance(origin, edge).value * 10
                for edge in face.edges
            )
        if nearest is None or distance < nearest:
            nearest = distance
    return nearest


def crank_tools():
    _, final = source_body("Ciguenal entrega v3")
    _, preform = source_body("Estudio PF-CIG-02")
    _, original = source_body("Ciguenal v1", "Ciguenal v1")
    check_doc, check_design, healed = new_copy(
        original, "Estudio CIG conductos tolerados"
    )
    delete(check_design, [healed.faces.item(i) for i in range(70, 94)])
    original_indices = list(range(70)) + list(range(94, 176))
    assert healed.faces.count == len(original_indices)
    data = json.loads(
        (ROOT / "results/definicion-piezas/revision-ciguenal-diseno.json").read_text(
            encoding="utf-8"
        )
    )
    tm = adsk.fusion.TemporaryBRepManager.get()
    rows = []
    envelopes = []
    nominal_networks = []
    for network in data["conjuntos"]:
        accepted = None
        rejected = []
        for z in [20, 16, 12, 8, 4, 0]:
            node = [network["nudo_mm"][0], 0, z if network["nudo_mm"][2] > 0 else -z]
            tools, nominal, entries = [], [], []
            for p, expected_face in zip(
                network["bocas_eje_superficie_mm"], network["pareja"], strict=True
            ):
                u = [(a - b) / math.dist(node, p) for a, b in zip(node, p, strict=True)]
                end = add(node, u, 5)
                length = math.dist(p, end)
                error = 0.05 + length * math.tan(math.radians(0.1)) + 0.02
                radius = 2.525 + error + 0.10
                tip = radius / math.tan(math.radians(70))
                end_envelope = add(end, u, 0.30)
                envelope = tool(add(p, u, -5), end_envelope, radius)
                cone = tool(end_envelope, add(end_envelope, u, tip), radius, 0)
                assert tm.booleanOperation(
                    envelope, cone, adsk.fusion.BooleanTypes.UnionBooleanType
                )
                crossed = [
                    f"F{original_indices[i]:03d}"
                    for i, face in enumerate(healed.faces)
                    if intersect(face, envelope).faces.count
                ]
                if crossed != [expected_face]:
                    rejected.append(
                        {
                            "nudo_mm": node,
                            "boca": expected_face,
                            "caras_cruzadas": crossed,
                        }
                    )
                    break
                print("holgura", expected_face, network["conjunto"])
                clearance_healed = tool_clearance(healed, p, u)
                clearance_preform = tool_clearance(preform, p, u)
                clearance_delivery = tool_clearance(final, p, u)
                print(
                    "holgura_mm",
                    round(clearance_healed["estacion_adoptada_mm"], 2),
                    round(clearance_preform["estacion_adoptada_mm"], 2),
                    round(clearance_delivery["estacion_adoptada_mm"], 2),
                )
                nominal_tool = tool(add(p, u, -5), end, 2.5)
                assert tm.booleanOperation(
                    nominal_tool,
                    tool(end, add(end, u, 2.5 / math.tan(math.radians(70))), 2.5, 0),
                    adsk.fusion.BooleanTypes.UnionBooleanType,
                )
                nominal.append(nominal_tool)
                tools.append(envelope)
                entries.append(
                    {
                        "boca_mm": p,
                        "direccion_entrada": u,
                        "fin_cilindrico_mm": end,
                        "longitud_desde_boca_entrega_mm": length,
                        "error_lateral_max_mm": error,
                        "margen_adicional_recentrado_mm": 0.10,
                        "punta_envolvente_140_grados_mm": tip,
                        "punta_nominal_140_grados_mm": 2.5 / math.tan(math.radians(70)),
                        "diametro_portaherramientas_mm": 16,
                        "radio_envolvente_mm": radius,
                        "alargue_extremo_ciego_envolvente_mm": 0.30,
                        "holgura_cuello_y_portaherramientas_mm": {
                            "cuerpo_saneado": clearance_healed,
                            "preforma": clearance_preform,
                            "entrega_v3": clearance_delivery,
                            "distancia_adoptada_mm": max(
                                clearance_healed["estacion_adoptada_mm"],
                                clearance_preform["estacion_adoptada_mm"],
                                clearance_delivery["estacion_adoptada_mm"],
                            ),
                        },
                        "caras_exteriores_cruzadas_por_envolvente": crossed,
                    }
                )
            if len(tools) != 2:
                continue
            network_envelope = tm.copy(tools[0])
            assert tm.booleanOperation(
                network_envelope, tools[1], adsk.fusion.BooleanTypes.UnionBooleanType
            )
            if network_envelope.lumps.count != 1 or any(
                intersect(network_envelope, old).faces.count for old in envelopes
            ):
                continue
            nominal_network = tm.copy(nominal[0])
            assert tm.booleanOperation(
                nominal_network, nominal[1], adsk.fusion.BooleanTypes.UnionBooleanType
            )
            assert nominal_network.lumps.count == 1
            inside = adsk.fusion.PointContainment.PointInsidePointContainment
            assert healed.pointContainment(point(node)) == inside, node
            for entry in entries:
                assert (
                    healed.pointContainment(point(entry["fin_cilindrico_mm"])) == inside
                ), entry["fin_cilindrico_mm"]
                approach = add(entry["boca_mm"], entry["direccion_entrada"], -2.5)
                assert healed.pointContainment(point(approach)) != inside, approach
            outside = tm.copy(network_envelope)
            assert tm.booleanOperation(
                outside,
                tm.copy(healed),
                adsk.fusion.BooleanTypes.DifferenceBooleanType,
            )
            exterior = check_design.rootComponent.bRepBodies.add(outside)
            exterior_volume = exterior.getPhysicalProperties(
                adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
            ).volume
            exterior.deleteMe()
            approach_volume = sum(
                math.pi * (entry["radio_envolvente_mm"] / 10) ** 2 * 0.5
                for entry in entries
            )
            assert 0 < exterior_volume < approach_volume * 1.25, (
                exterior_volume,
                approach_volume,
            )
            core_radius = (
                2.475 - max(entry["error_lateral_max_mm"] for entry in entries) - 0.10
            )
            assert core_radius > 0
            accepted = {
                "red": network["conjunto"],
                "nudo_mm": node,
                "taladros": entries,
                "nudo_dentro_del_solido_saneado": True,
                "final_cilindrico_dentro_del_solido": True,
                "tramo_exterior_fuera_del_solido": True,
                "volumen_exterior_de_envolvente_cm3": exterior_volume,
                "volumen_max_dos_tramos_de_5_mm_cm3": approach_volume,
                "distancia_minima_del_nudo_a_una_cara_mm": nearest_face_mm(
                    healed, node
                ),
                "radio_esfera_comun_min_mm": core_radius,
                "area_paso_inscrita_min_mm2": math.pi * core_radius**2,
                "envolvente_con_punta_y_error_conexa": True,
                "separada_de_redes_anteriores": True,
                "candidatos_descartados": rejected,
            }
            envelopes.append(network_envelope)
            nominal_networks.append(nominal_network)
            break
        assert accepted, ("Sin red robusta", network["conjunto"], rejected)
        rows.append(accepted)
    revised = tm.copy(healed)
    for network in nominal_networks:
        assert tm.booleanOperation(
            revised, network, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
    assert revised.isSolid and revised.lumps.count == 1
    new_body = check_design.rootComponent.bRepBodies.add(revised)
    new_body.name = "P-CIG-5-C estudio: nudos interiores y puntas 140 grados"
    healed.deleteMe()
    zones = correction_zones(check_design, new_body, envelopes)
    files = export(check_doc, new_body, "ciguenal-estudio")
    return {
        "revision": "P-CIG-5-C, revision 1 de estudio",
        "redes": rows,
        "zonas_correccion_equilibrado": zones,
        "solido": True,
        "caras": new_body.faces.count,
        **files,
    }


def correction_zones(design, body, networks):
    """Bolsillos radiales candidatos, no retiradas simultáneas ni equilibrado simulado."""
    tm = adsk.fusion.TemporaryBRepManager.get()
    out = []
    for x in [-556.25, -153.75]:
        pockets = []
        for angle in range(0, 360, 15):
            n = [0, math.sin(math.radians(angle)), math.cos(math.radians(angle))]
            at_r = lambda radius, u=n, v=x: [v, u[1] * radius, u[2] * radius]
            assert (
                body.pointContainment(point(at_r(0)))
                == adsk.fusion.PointContainment.PointInsidePointContainment
            )
            lo, hi = 0, 150
            for _ in range(35):
                middle = (lo + hi) / 2
                if (
                    body.pointContainment(point(at_r(middle)))
                    == adsk.fusion.PointContainment.PointInsidePointContainment
                ):
                    lo = middle
                else:
                    hi = middle
            cutter = tool(at_r(hi + 2), at_r(hi - 4), 4)
            removed = intersect(body, cutter)
            if not removed.faces.count or any(
                intersect(cutter, network).faces.count for network in networks
            ):
                continue
            remainder = tm.copy(body)
            assert tm.booleanOperation(
                remainder, cutter, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            if not remainder.isSolid or remainder.lumps.count != 1:
                continue
            measure = design.rootComponent.bRepBodies.add(removed)
            properties = measure.getPhysicalProperties(
                adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
            )
            volume = properties.volume
            center = [v * 10 for v in properties.centerOfMass.asArray()]
            measure.deleteMe()
            pockets.append(
                {
                    "angulo_desde_Z_hacia_Y_grados": angle,
                    "boca_nominal_mm": at_r(hi),
                    "fin_max_mm": at_r(hi - 4),
                    "diametro_max_mm": 8,
                    "profundidad_max_mm": 4,
                    "volumen_max_cm3": volume,
                    "centro_volumen_mm": center,
                    "masa_max_hipotetica_g": volume * 7.8,
                    "correccion_max_g_mm": volume
                    * 7.8
                    * math.hypot(center[1], center[2]),
                    "no_corta_envolvente_conductos": True,
                    "pieza_restante_un_solido": True,
                }
            )
        assert len(pockets) >= 4
        out.append(
            {
                "plano_x_mm": x,
                "bolsillos_candidatos": pockets,
                "regla": "Elegir volúmenes según vector medido, máximo dos bolsillos no solapados por plano. No sumar capacidades de bolsillos que se corten. Retener si la corrección excede la zona o el límite de entrega.",
            }
        )
    return out


def head_tools(contacts):
    _, body = source_body("Culata entrega v1")
    data = json.loads(
        (ROOT / "results/definicion-piezas/revision-culata-diseno.json").read_text(
            encoding="utf-8"
        )
    )
    pads = contacts[-1]["contactos"] + contacts[-1]["contrapuntos_apriete"]
    shoes = [
        tool(c["punto_mm"], add(c["punto_mm"], c["normal_exterior"], 20), 6)
        for c in pads
    ]
    out = []
    for row in data["interfaces"]:
        origin = row["eje_origen_mm"]
        direction = row["eje_direccion"]
        u = direction if direction[2] > 0 else [-v for v in direction]
        at_z = lambda z, o=origin, v=u: add(o, v, (z - o[2]) / v[2])
        shaft = tool(at_z(-20), at_z(55), 2.9)
        holder = tool(at_z(-75), at_z(-20), 10)
        assert intersect(shaft, body).faces.count == 0, ("Acceso guia", row["eje"])
        assert intersect(holder, body).faces.count == 0, (
            "Portaherramientas guia",
            row["eje"],
        )
        assert all(
            intersect(shaft, shoe).faces.count == 0
            and intersect(holder, shoe).faces.count == 0
            for shoe in shoes
        )
        floor = row["plano_fondo_punto_mm"]
        lower = add(floor, u, -35)
        box_tool = tool(
            lower, add(floor, u, -0.001), row["diametro_caja_estudio_mm"] / 2 - 0.001
        )
        assert intersect(box_tool, body).faces.count == 0, ("Acceso caja", row["eje"])
        assert all(intersect(box_tool, shoe).faces.count == 0 for shoe in shoes)
        out.append(
            {
                "eje": row["eje"],
                "acceso_guia_camara_eje_inclinado_libre": True,
                "vastago_comprobado_mm": 5.8,
                "portaherramientas_mm": 20,
                "portaherramientas_intervalo_z_mm": [-75, -20],
                "envolvente_caja_sin_interferencia": True,
                "sin_choque_con_apoyos_y_cierres": True,
                "hipotesis_radio_esquina_max_mm": 0.1,
                "hipotesis_llano_tras_radio_mm": 0.4,
            }
        )
    return out


def preform_head():
    _, original = source_body("Culata v2", "Culata")
    _, final = source_body("Culata entrega v1")
    doc, design, body = new_copy(original, "Estudio PF-CUL-02")
    offset(design, body, lambda f: plane(f, 2, 0, 10000), 3, 1, "CUL inferior")
    offset(
        design,
        body,
        lambda f: plane(f, 2, 80.55914617237852, 10000),
        3,
        2,
        "CUL cierres",
    )
    offset(
        design,
        body,
        lambda f: plane(f, 1, 90, 10000) or plane(f, 1, -90, 10000),
        2,
        2,
        "CUL laterales",
    )
    offset(
        design,
        body,
        lambda f: cylinder(f, 3.5) and abs(f.geometry.axis.z) > 0.9,
        0.25,
        8,
        "CUL prenucleos guia",
    )
    # Las paredes de cámara Ø30/34 se conservan: su diferencia respecto
    # a las cajas Ø31/35 ya proporciona reserva local, sin imponer un
    # mecanizado adicional sobre la porción que queda fuera de la caja.
    offset(design, body, lambda f: cylinder(f, 11, 0), 1, 14, "CUL distribucion")
    result = compare_stock(body, final)
    result.update(export(doc, body, "preforma-culata-estudio"))
    result["documento"] = doc.name
    return result


def preform_crank():
    _, original = source_body("Ciguenal v1", "Ciguenal v1")
    _, final = source_body("Ciguenal entrega v3")
    doc, design, body = new_copy(original, "Estudio PF-CIG-02")
    delete(design, [body.faces.item(i) for i in range(70, 94)])
    assert body.faces.count == 152
    delete(design, [f for f in body.faces if cylinder(f, 10, 0)])
    print("CIG conductos y diez fijaciones recibidos macizos")
    offset(
        design,
        body,
        lambda f: cylinder(f, 64, 0) or cylinder(f, 60, 0),
        2.5,
        9,
        "CIG munones",
    )
    offset(
        design,
        body,
        lambda f: cylinder(f, 152, 0) or cylinder(f, 32, 0),
        2,
        2,
        "CIG extremos radiales",
    )
    offset(
        design,
        body,
        lambda f: plane(f, 0, -656.7) or plane(f, 0, 70),
        3,
        2,
        "CIG extremos axiales",
    )
    result = compare_stock(body, final)
    result.update(export(doc, body, "preforma-ciguenal-estudio"))
    result["documento"] = doc.name
    return result


def run(_context: str):
    app = adsk.core.Application.get()
    for doc in list(app.documents):
        if doc.name in [
            "Estudio PF-CUL-02",
            "Estudio PF-CIG-02",
            "Estudio CIG conductos tolerados",
            "Estudio comprobacion conductos",
        ]:
            assert not doc.isSaved, "No cerrar un documento guardado por el usuario"
            doc.close(False)
    original_docs = {
        d.name: d.isModified for d in adsk.core.Application.get().documents
    }
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "nivel": "Diseño nominal de estudio TFG, no plano de moldeo o forja ni liberación industrial",
    }
    result["culata"] = preform_head()
    result["ciguenal"] = preform_crank()
    _, head_blank = source_body("Estudio PF-CUL-02")
    _, crank_blank = source_body("Estudio PF-CIG-02")
    result["amarres_culata"] = head_contacts(head_blank)
    result["aproximaciones_ciguenal"] = crank_tools()
    result["amarres_ciguenal"] = crank_contacts(crank_blank)
    _, studied_crank = source_body("Estudio CIG conductos tolerados")
    against_v3 = {
        key: result["ciguenal"][key]
        for key in [
            "entrega_menos_preforma_vacia",
            "volumen_preforma_cm3",
            "volumen_entrega_cm3",
            "volumen_retirado_cm3",
            "centro_masa_preforma_mm",
            "centro_masa_entrega_mm",
            "balance_volumen_cm3",
        ]
    }
    result["ciguenal"].update(compare_stock(crank_blank, studied_crank))
    result["ciguenal"]["balance_contra_entrega_v3"] = against_v3
    result["ciguenal"]["pieza_comparada"] = "P-CIG-5-C"
    result["ciguenal"]["entrega_estudio"] = "P-CIG-5-C, revision 1 de estudio"
    result["aproximaciones_culata"] = head_tools(result["amarres_culata"])
    for doc in adsk.core.Application.get().documents:
        if doc.name in original_docs:
            assert doc.isModified == original_docs[doc.name]
    paths = [
        "scripts/fusion_estudio_fabricacion.py",
        "data/cad/entrega/culata-entrega.f3d",
        "data/cad/entrega/ciguenal-entrega.f3d",
        "results/definicion-piezas/revision-entrega-fusion.json",
        "results/definicion-piezas/revision-ciguenal-diseno.json",
    ]
    for family in ["culata", "ciguenal"]:
        paths.extend(result[family]["archivos"])
    paths.extend(result["aproximaciones_ciguenal"]["archivos"])
    result["huellas_sha256"] = {
        p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths
    }
    OUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps({k: result[k] for k in ["culata", "ciguenal"]}, ensure_ascii=False)
    )
