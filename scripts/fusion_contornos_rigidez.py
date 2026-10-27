"""Extract actual section loops for Saint-Venant warping, using temporary BRep.

Run through Fusion MCP. Only the authorised rigidity definition JSON is written.
Original documents and bodies are neither edited nor saved.
"""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def run(_context):
    """Read loops on one face of a 2 mm temporary section."""
    # Import helpers without the older sampling entry point.
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "rigidity_sampling_helpers", ROOT / "scripts/fusion_muestreo_rigidez.py"
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    app = adsk.core.Application.get()
    original = [(doc, doc.isModified) for doc in app.documents]
    manager = adsk.fusion.TemporaryBRepManager.get()
    states = {
        "culata_preforma": manager.copy(
            helper.body_of("preforma-culata-estudio cierre", 791)
        ),
        "culata_entrega_801": manager.copy(
            helper.body_of("Muestreo rigidez culata entrega 801", 801)
        ),
        "ciguenal_preforma": manager.copy(
            helper.body_of("preforma-ciguenal-estudio cierre", 133)
        ),
        "ciguenal_entrega_PCIG5C": manager.copy(
            helper.body_of("ciguenal-estudio cierre", 176)
        ),
    }
    previous = states["culata_preforma"]
    for index, (low, high) in enumerate(helper.STAGE_BOXES, 1):
        previous = helper.clip(previous, low, high)
        states[f"culata_clip_{index}"] = previous
    sample_path = ROOT / "results/definicion-piezas/muestreo-rigidez-cad.json"
    sampling = json.loads(sample_path.read_text(encoding="utf-8"))
    target = ROOT / "data/fabricacion/rigidez-amarres.json"
    definition = json.loads(target.read_text(encoding="utf-8"))
    geometry = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "estado": "in_progress",
        "sagita_max_mm": 0.02,
        "espesor_temporal_mm": 2,
        "muestreo_sha256": hashlib.sha256(sample_path.read_bytes()).hexdigest(),
        "metodo": "Contornos ordenados de caras tapa X del BRep temporal; yz global en mm. Se usa la tapa x+1 mm, no una proyección de la envolvente.",
        "secciones": {},
    }
    for name, body in states.items():
        rows = []
        for cut in sampling["secciones"][name]["cortes"]:
            if cut["eje"] != "X" or cut.get("vacio"):
                continue
            at = cut["coordenada_mm"]
            low, high = helper.signature(body)["envolvente_mm"]
            low, high = [v - 10 for v in low], [v + 10 for v in high]
            low[0], high[0] = at - 1, at + 1
            section = helper.clip(body, low, high)
            faces = [
                face
                for face in section.faces
                if face.geometry.objectType == adsk.core.Plane.classType()
                and abs(abs(face.geometry.normal.x) - 1) < 1e-7
                and abs(face.geometry.origin.x * 10 - high[0]) < 1e-5
            ]
            loops = []
            join_max = 0.0
            for face in faces:
                for loop in face.loops:
                    points = []
                    for coedge in loop.coEdges:
                        evaluator = coedge.edge.evaluator
                        ok, start, end = evaluator.getParameterExtents()
                        assert ok
                        ok, strokes = evaluator.getStrokes(start, end, 0.002)
                        assert ok
                        values = [[p.y * 10, p.z * 10] for p in strokes]
                        if coedge.isOpposedToEdge:
                            values.reverse()
                        if points:
                            error = sum(
                                (a - b) ** 2
                                for a, b in zip(points[-1], values[0], strict=True)
                            )
                            join_max = max(join_max, error**0.5)
                            assert error < 0.5**2, (name, at, error)
                            if error < 1e-10:
                                values = values[1:]
                        points.extend(values)
                    loops.append({"exterior": loop.isOuter, "yz_mm": points})
            rows.append(
                {
                    "x_mm": at,
                    "x_tapa_mm": high[0],
                    "area_tapa_mm2": sum(face.area * 100 for face in faces),
                    "caras_tapa": len(faces),
                    "lumps_clip": section.lumps.count,
                    "salto_union_strokes_max_mm": join_max,
                    "contornos": loops,
                }
            )
        geometry["secciones"][name] = rows
        print(name, len(rows))
    assert all(doc.isModified == modified for doc, modified in original)
    geometry["documentos_originales_sin_cambio"] = True
    features = []
    for face_index, face in enumerate(states["culata_entrega_801"].faces):
        cylinder = adsk.core.Cylinder.cast(face.geometry)
        if cylinder is None or not any(
            abs(cylinder.radius * 10 - radius) < 1e-4 for radius in [3, 11, 15.5, 17.5]
        ):
            continue
        origin = [v * 10 for v in cylinder.origin.asArray()]
        axis = list(cylinder.axis.asArray())
        projections = []
        for edge in face.edges:
            ok, start, end = edge.evaluator.getParameterExtents()
            assert ok
            ok, points = edge.evaluator.getStrokes(start, end, 0.002)
            assert ok
            projections.extend(
                sum((p.asArray()[j] * 10 - origin[j]) * axis[j] for j in range(3))
                for p in points
            )
        features.append(
            {
                "cara_indice_0": face_index,
                "radio_mm": cylinder.radius * 10,
                "origen_eje_mm": origin,
                "direccion_eje": axis,
                "intervalo_axial_mm": [min(projections), max(projections)],
            }
        )
    geometry["cilindros_funcionales_culata"] = features
    geometry["estado"] = "completed"
    geometry["codigo_sha256"] = hashlib.sha256(
        (ROOT / "scripts/fusion_contornos_rigidez.py").read_bytes()
    ).hexdigest()
    definition["geometria_torsion"] = geometry
    target.write_text(
        json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "archivo": str(target),
                "secciones": sum(map(len, geometry["secciones"].values())),
            }
        )
    )
    read_functional_cylinders()
    read_local_annuli()
    read_fixture_candidates()


def read_functional_cylinders():
    """Read cylinder axes and trimmed axial extents for local/end analogs."""
    app = adsk.core.Application.get()
    target = ROOT / "data/fabricacion/rigidez-amarres.json"
    definition = json.loads(target.read_text(encoding="utf-8"))
    output = {}
    for state, document_name in [
        ("culata_entrega_801", "Muestreo rigidez culata entrega 801"),
        ("ciguenal_entrega_PCIG5C", "ciguenal-estudio cierre"),
        ("ciguenal_preforma", "preforma-ciguenal-estudio cierre"),
    ]:
        document = next(d for d in app.documents if d.name == document_name)
        design = adsk.fusion.Design.cast(
            document.products.itemByProductType("DesignProductType")
        )
        body = next(
            b for component in design.allComponents for b in component.bRepBodies
        )
        features = []
        for face_index, face in enumerate(body.faces):
            cylinder = adsk.core.Cylinder.cast(face.geometry)
            if cylinder is None:
                continue
            origin = [v * 10 for v in cylinder.origin.asArray()]
            axis = list(cylinder.axis.asArray())
            projections = []
            for edge in face.edges:
                ok, start, end = edge.evaluator.getParameterExtents()
                assert ok
                ok, points = edge.evaluator.getStrokes(start, end, 0.002)
                assert ok
                projections.extend(
                    sum((p.asArray()[j] * 10 - origin[j]) * axis[j] for j in range(3))
                    for p in points
                )
            features.append(
                {
                    "cara_indice_0": face_index,
                    "radio_mm": cylinder.radius * 10,
                    "origen_eje_mm": origin,
                    "direccion_eje": axis,
                    "intervalo_axial_mm": [min(projections), max(projections)],
                }
            )
        output[state] = features
    definition["geometria_torsion"]["cilindros_funcionales"] = output
    definition["geometria_torsion"]["codigo_sha256"] = hashlib.sha256(
        (ROOT / "scripts/fusion_contornos_rigidez.py").read_bytes()
    ).hexdigest()
    target.write_text(
        json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({state: len(features) for state, features in output.items()}))


def read_local_annuli():
    """Check complete material annuli, not projected probe lengths."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "rigidity_sampling_helpers", ROOT / "scripts/fusion_muestreo_rigidez.py"
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    manager = adsk.fusion.TemporaryBRepManager.get()
    target = ROOT / "data/fabricacion/rigidez-amarres.json"
    definition = json.loads(target.read_text(encoding="utf-8"))
    head = helper.body_of("Muestreo rigidez culata entrega 801", 801)

    def ring(origin, axis, start, end, inner, outer):
        first = helper.point(helper.add(origin, axis, start))
        last = helper.point(helper.add(origin, axis, end))
        result = manager.createCylinderOrCone(first, outer / 10, last, outer / 10)
        void = manager.createCylinderOrCone(first, inner / 10, last, inner / 10)
        assert manager.booleanOperation(
            result, void, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        return result

    results = []
    for feature in definition["geometria_torsion"]["cilindros_funcionales"][
        "culata_entrega_801"
    ]:
        radius = feature["radio_mm"]
        axis = feature["direccion_eje"]
        valve = (
            any(abs(radius - value) < 1e-5 for value in [3, 15.5, 17.5])
            and abs(abs(axis[1]) - 0.1391731) < 1e-5
        )
        distribution = abs(radius - 5.5) < 1e-5 and abs(axis[0]) > 0.99
        if not (valve or distribution):
            continue
        start, end = feature["intervalo_axial_mm"]
        samples = []
        width = min(1.0, (end - start) / 5)
        for fraction in [0.2, 0.5, 0.8]:
            at = start + fraction * (end - start)
            trials = []
            good = 0.0
            for ligament in [0.5, 1, 2, 3, 5, 8, 10]:
                annulus = ring(
                    feature["origen_eje_mm"],
                    axis,
                    at - width / 2,
                    at + width / 2,
                    radius + 0.05,
                    radius + ligament,
                )
                expected = annulus.volume
                try:
                    retained = helper.intersect(annulus, head).volume
                except RuntimeError as error:
                    trials.append(
                        {"ligamento_mm": ligament, "error_booleano": str(error)}
                    )
                    break
                fraction_solid = retained / expected
                trials.append(
                    {
                        "ligamento_mm": ligament,
                        "fraccion_volumen_material": fraction_solid,
                    }
                )
                if fraction_solid < 0.9999:
                    break
                good = ligament
            samples.append(
                {
                    "coordenada_axial_mm": at,
                    "ancho_lamina_mm": width,
                    "ligamento_completo_comprobado_mm": good,
                    "pruebas": trials,
                }
            )
        results.append(
            {
                **feature,
                "tipo": "valvula" if valve else "distribucion",
                "laminas": samples,
            }
        )
    crank = helper.body_of("ciguenal-estudio cierre", 176)
    backing = ring([-640, 0, 0], [1, 0, 0], -0.2, -0.01, 66, 72)
    external = ring([-640, 0, 0], [1, 0, 0], 0.01, 20, 66, 72)
    definition["geometria_torsion"]["anillos_material_culata"] = results
    definition["geometria_torsion"]["respaldo_brida_ciguenal"] = {
        "plano_x_mm": -640,
        "radios_mm": [66, 72],
        "fraccion_material_lamina_interior": helper.intersect(backing, crank).volume
        / backing.volume,
        "volumen_interferencia_anillo_exterior_cm3": helper.intersect(
            external, crank
        ).volume,
        "longitud_exterior_mm": 20,
    }
    definition["geometria_torsion"]["codigo_sha256"] = hashlib.sha256(
        (ROOT / "scripts/fusion_contornos_rigidez.py").read_bytes()
    ).hexdigest()
    target.write_text(
        json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "anillos_culata": len(results),
                "respaldo_brida": definition["geometria_torsion"][
                    "respaldo_brida_ciguenal"
                ],
            }
        )
    )


def read_fixture_candidates():
    """Validate extra head pads and positive web-drive contact candidates."""
    import importlib.util
    import math

    def module(name, filename):
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
        loaded = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(loaded)
        return loaded

    helper = module("rigidity_sampling_helpers", "fusion_muestreo_rigidez.py")
    original = module("fixture_geometry_helpers", "fusion_estudio_fabricacion.py")
    tm = adsk.fusion.TemporaryBRepManager.get()
    target = ROOT / "data/fabricacion/rigidez-amarres.json"
    definition = json.loads(target.read_text(encoding="utf-8"))
    blank = helper.body_of("preforma-culata-estudio cierre", 791)
    states = {"culata_preforma": blank}
    previous = blank
    for index, (low, high) in enumerate(helper.STAGE_BOXES, 1):
        previous = helper.clip(previous, low, high)
        states[f"culata_clip_{index}"] = previous
    states["culata_entrega_801"] = helper.body_of(
        "Muestreo rigidez culata entrega 801", 801
    )
    pads = {}
    primary_clamps = {}
    for state, body in states.items():
        level = (
            83.55914617237852
            if state == "culata_preforma"
            else (80.55914617237852 if state == "culata_entrega_801" else 0)
        )
        normal = [0, 0, 1 if level else -1]
        checked = []
        for x in [-450, -215]:
            for y in [-80, 80]:
                point = [x, y, level]
                try:
                    contact = original.planar_contact(body, point, normal)
                    face = next(
                        face
                        for face in body.faces
                        if face.geometry.objectType == adsk.core.Plane.classType()
                        and face.isPointOnFace(helper.point(point), 1e-6)
                    )
                    measured = original.outward_normal(face, point)
                    assert (
                        sum(a * b for a, b in zip(normal, measured, strict=True))
                        > 0.999
                    )
                    checked.append(
                        {"valido": True, **contact, "normal_medida": measured}
                    )
                    bounds = helper.signature(body)["envolvente_mm"]
                    opposite_point = [
                        x,
                        y,
                        bounds[0][2] if normal[2] > 0 else bounds[1][2],
                    ]
                    try:
                        checked[-1]["brida_coaxial"] = original.planar_contact(
                            body, opposite_point, [0, 0, -normal[2]]
                        )
                        checked[-1]["brida_coaxial_valida"] = True
                    except (AssertionError, RuntimeError) as error:
                        checked[-1]["brida_coaxial_valida"] = False
                        checked[-1]["brida_error"] = str(error)
                except (AssertionError, RuntimeError) as error:
                    checked.append(
                        {"valido": False, "punto_mm": point, "error": str(error)}
                    )
        pads[state] = checked
        clamps = []
        for x, y in [(-550, -80), (-80, -80), (-350, 80)]:
            bounds = helper.signature(body)["envolvente_mm"]
            p = [x, y, bounds[0][2] if normal[2] > 0 else bounds[1][2]]
            try:
                clamps.append(
                    {
                        "valido": True,
                        **original.planar_contact(body, p, [0, 0, -normal[2]]),
                    }
                )
            except (AssertionError, RuntimeError) as error:
                clamps.append({"valido": False, "punto_mm": p, "error": str(error)})
        primary_clamps[state] = clamps
    web = {}
    for state, name, faces in [
        ("ciguenal_preforma", "preforma-ciguenal-estudio cierre", 133),
        ("ciguenal_entrega_PCIG5C", "ciguenal-estudio cierre", 176),
    ]:
        body = helper.body_of(name, faces)
        candidates = []
        for feature in definition["geometria_torsion"]["cilindros_funcionales"][state]:
            cy, cz = feature["origen_eje_mm"][1:]
            radial = math.hypot(cy, cz)
            if not (
                10 < feature["radio_mm"] < 20
                and 55 < radial < 75
                and abs(feature["direccion_eje"][0]) > 0.99
            ):
                continue
            x = (
                feature["origen_eje_mm"][0]
                + feature["direccion_eje"][0] * sum(feature["intervalo_axial_mm"]) / 2
            )
            face = body.faces.item(feature["cara_indice_0"])
            checks = []
            n = [-cz / radial, cy / radial]
            for sign in [-1, 1]:
                p = [
                    x,
                    cy + sign * feature["radio_mm"] * n[0],
                    cz + sign * feature["radio_mm"] * n[1],
                ]
                on_face = face.isPointOnFace(helper.point(p), 1e-5)
                check = {"punto_mm": p, "sobre_cara": on_face}
                if on_face:
                    normal = original.outward_normal(face, p)
                    check["normal_exterior"] = normal
                    check["brazo_torsor_mm"] = abs(p[1] * normal[2] - p[2] * normal[1])
                    shoe = tm.createCylinderOrCone(
                        helper.point(helper.add(p, normal, 0.2)),
                        0.3,
                        helper.point(helper.add(p, normal, 10)),
                        0.3,
                    )
                    check["volumen_interferencia_zapata_cm3"] = helper.intersect(
                        shoe, body
                    ).volume
                checks.append(check)
            scanned = []
            for step in range(72):
                angle = 2 * math.pi * step / 72
                p = [
                    x,
                    cy + feature["radio_mm"] * math.cos(angle),
                    cz + feature["radio_mm"] * math.sin(angle),
                ]
                if not face.isPointOnFace(helper.point(p), 1e-5):
                    continue
                normal = original.outward_normal(face, p)
                lever = p[1] * normal[2] - p[2] * normal[1]
                if abs(lever) < 20:
                    continue
                shoe = tm.createCylinderOrCone(
                    helper.point(helper.add(p, normal, 0.2)),
                    0.7,
                    helper.point(helper.add(p, normal, 30)),
                    0.7,
                )
                if helper.intersect(shoe, body).volume > 1e-8:
                    continue
                scanned.append(
                    {
                        "punto_mm": p,
                        "normal_exterior": normal,
                        "brazo_torsor_con_signo_mm": lever,
                        "zapata_exterior_sin_interferencia": True,
                        "sonda_portazapata_D_L_mm": [14, 30],
                    }
                )
            candidates.append(
                {
                    **feature,
                    "x_contacto_mm": x,
                    "contactos": checks,
                    "par_opuesto_valido": all(
                        check.get("sobre_cara")
                        and check.get("volumen_interferencia_zapata_cm3", 1) < 1e-8
                        for check in checks
                    ),
                    "candidatos_contacto": scanned,
                }
            )
        web[state] = candidates
    definition["geometria_torsion"]["apoyos_adicionales_culata"] = pads
    definition["geometria_torsion"]["bridas_primarias_culata"] = primary_clamps
    definition["geometria_torsion"]["accionamientos_almas"] = web
    # Repeat the ring check in the raw state instead of transferring the result.
    raw = helper.body_of("preforma-ciguenal-estudio cierre", 133)

    def raw_annulus(start, end):
        first, last = (
            helper.point([-640 + start, 0, 0]),
            helper.point([-640 + end, 0, 0]),
        )
        annulus = tm.createCylinderOrCone(first, 7.2, last, 7.2)
        void = tm.createCylinderOrCone(first, 6.6, last, 6.6)
        assert tm.booleanOperation(
            annulus, void, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        return annulus

    inside, outside = raw_annulus(-0.2, -0.01), raw_annulus(0.01, 20)
    definition["geometria_torsion"]["respaldo_brida_preforma"] = {
        "plano_x_mm": -640,
        "radios_mm": [66, 72],
        "fraccion_material_lamina_interior": helper.intersect(inside, raw).volume
        / inside.volume,
        "volumen_interferencia_anillo_exterior_cm3": helper.intersect(
            outside, raw
        ).volume,
        "longitud_exterior_mm": 20,
    }
    definition["geometria_torsion"]["codigo_sha256"] = hashlib.sha256(
        (ROOT / "scripts/fusion_contornos_rigidez.py").read_bytes()
    ).hexdigest()
    target.write_text(
        json.dumps(definition, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "pads_validos": {
                    state: sum(pad["valido"] for pad in records)
                    for state, records in pads.items()
                },
                "pares_almas_validos": {
                    state: sum(record["par_opuesto_valido"] for record in records)
                    for state, records in web.items()
                },
                "brida_preforma": definition["geometria_torsion"][
                    "respaldo_brida_preforma"
                ],
            }
        )
    )
