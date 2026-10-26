"""Revisa interfaces y candidatos de conducto por MCP; no edita ni guarda CAD.

Ejecutar en Fusion como script con readOnly=true y ambos documentos abiertos.
Los candidatos son geometría calculada, no revisiones liberadas del cuerpo.
"""

import hashlib
import importlib.util
import itertools
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
BASE = "results/definicion-piezas/"


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def add(a, b):
    return [x + y for x, y in zip(a, b, strict=True)]


def scale(a, s):
    return [x * s for x in a]


def unit(a):
    return scale(a, 1 / math.sqrt(dot(a, a)))


def cross(a, b):
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    ]


def xyz(p):
    return [v * 10 for v in p.asArray()]


def boundary_points(face):
    points = []
    for edge in face.edges:
        ok, lo, hi = edge.evaluator.getParameterExtents()
        assert ok
        points.extend(xyz(v.geometry) for v in (edge.startVertex, edge.endVertex))
        for i in range(129):
            ok, point = edge.evaluator.getPointAtParameter(
                lo + (hi - lo) * (i + 0.5) / 129
            )
            assert ok
            points.append(xyz(point))
    return points


def axis_row(face, index):
    g = face.geometry
    origin, axis = xyz(g.origin), list(g.axis.asArray())
    ts = [dot(sub(p, origin), axis) for p in boundary_points(face)]
    return {
        "face": f"F{index:03d}",
        "diameter_mm": g.radius * 20,
        "origin_mm": origin,
        "axis": axis,
        "sampled_axial_interval_mm": [min(ts), max(ts)],
        "sampled_axial_extent_mm": max(ts) - min(ts),
    }


def mouth(body, channel_indices, journal_index):
    journal = body.faces.item(journal_index)
    connected = [
        i
        for i in channel_indices
        if any(
            n.tempId == journal.tempId
            for e in body.faces.item(i).edges
            for n in e.faces
        )
    ]
    assert len(connected) == 1
    terminal = body.faces.item(connected[0])
    assert terminal.geometry.objectType == adsk.core.Cylinder.classType()
    # Intersección del eje del tramo terminal con el cilindro del muñón.
    p, u = xyz(terminal.geometry.origin), list(terminal.geometry.axis.asArray())
    q, v = xyz(journal.geometry.origin), list(journal.geometry.axis.asArray())
    w = sub(p, q)
    up, wp = sub(u, scale(v, dot(u, v))), sub(w, scale(v, dot(w, v)))
    a, b, c = (
        dot(up, up),
        2 * dot(up, wp),
        dot(wp, wp) - (journal.geometry.radius * 10) ** 2,
    )
    assert a > 1e-12 and b * b - 4 * a * c > 0
    roots = [(-b + s * math.sqrt(b * b - 4 * a * c)) / (2 * a) for s in (-1, 1)]
    shared = [
        e for e in terminal.edges if any(n.tempId == journal.tempId for n in e.faces)
    ]
    assert shared
    centres = []
    for edge in shared:
        ok, lo, hi = edge.evaluator.getParameterExtents()
        assert ok
        ok, point = edge.evaluator.getPointAtParameter((lo + hi) / 2)
        assert ok
        centres.append(xyz(point))
    candidates = [add(p, scale(u, t)) for t in roots]
    centre = min(
        candidates, key=lambda x: min(dot(sub(x, y), sub(x, y)) for y in centres)
    )
    return {
        "journal_face": f"F{journal_index:03d}",
        "terminal_face": f"F{connected[0]:03d}",
        "axis_surface_intersection_mm": centre,
        "method": "Intersección analítica eje terminal/cilindro de muñón; raíz próxima a la arista de boca. No centroide de área de boca.",
    }


def candidate_screen(body, component, mouths, face_ids):
    gallery_ranges = {
        "F071": range(70, 75),
        "F077": range(75, 82),
        "F087": range(82, 89),
        "F090": range(89, 94),
    }
    own_gallery = {f"F{i:03d}" for i in gallery_ranges[mouths[0]["terminal_face"]]}
    p, q = [m["axis_surface_intersection_mm"] for m in mouths]
    u = unit(sub(q, p))
    length = math.sqrt(dot(sub(q, p), sub(q, p)))
    v = unit(cross(u, [1, 0, 0] if abs(u[0]) < 0.9 else [0, 1, 0]))
    w = cross(u, v)
    rows = []
    # El diámetro heredado es SOLO un candidato. Los rayos son un cribado
    # discreto; no prueban espesor continuo ni fabricabilidad del taladro.
    for k in range(17):
        offset = (
            [0, 0, 0]
            if k == 0
            else add(
                scale(v, 2.5 * math.cos(2 * math.pi * (k - 1) / 16)),
                scale(w, 2.5 * math.sin(2 * math.pi * (k - 1) / 16)),
            )
        )
        start = add(add(p, offset), scale(u, -10))
        points = adsk.core.ObjectCollection.create()
        hits = component.findBRepUsingRay(
            adsk.core.Point3D.create(*scale(start, 0.1)),
            adsk.core.Vector3D.create(*u),
            adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
            1e-5,
            False,
            points,
        )
        control_points = adsk.core.ObjectCollection.create()
        control = component.findBRepUsingRay(
            adsk.core.Point3D.create(*scale(start, 0.1)),
            adsk.core.Vector3D.create(*u),
            adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
            1e-4,
            False,
            control_points,
        )
        control_match = [f.tempId for f in hits] == [f.tempId for f in control]
        if k == 0:
            assert hits.count > 0, "El rayo central debe detectar límites del cuerpo"
        relevant = []
        for collection, hit_points in ((hits, points), (control, control_points)):
            for i in range(collection.count):
                f = collection.item(i)
                native = f.nativeObject if f.nativeObject else f
                if native.tempId not in face_ids:
                    continue
                t = dot(sub(xyz(hit_points.item(i)), p), u)
                if 1e-5 < t < length - 1e-5:
                    row = {"face": face_ids[native.tempId], "axial_position_mm": t}
                    if row not in relevant:
                        relevant.append(row)
        rows.append(
            {
                "ray": k,
                "radial_offset_mm": offset,
                "hits_total": hits.count,
                "control_faces_match": control_match,
                "hits_between_end_planes": relevant,
            }
        )
    target = {m["journal_face"] for m in mouths}
    unexpected = sorted(
        {
            h["face"]
            for row in rows
            for h in row["hits_between_end_planes"]
            if h["face"] not in target and h["face"] not in own_gallery
        }
    )
    return {
        "status": "Propuesta geométrica, sin modificar el CAD",
        "endpoints_mm": [p, q],
        "axis": u,
        "length_between_endpoints_mm": length,
        "candidate_diameter_mm": 5,
        "diameter_status": "Heredado del CAD solo para comparar; no dimensionado hidráulico.",
        "screening_rays": rows,
        "incidental_boundary_faces": unexpected,
        "excluded_gallery_faces": sorted(own_gallery),
        "screening_status": "Rechazado por cruce de caras ajenas al conducto y sus muñones"
        if unexpected
        else "Sin caras incidentales detectadas; no validado",
        "ray_tolerances_cm": [1e-5, 1e-4],
        "control": "Se consultan dos tolerancias; se conserva la unión de impactos y se registra si coinciden las listas de caras. Se exige impacto en el rayo central. Son umbrales de consulta, no tolerancias de fabricación.",
        "rays_with_control_differences": [
            r["ray"] for r in rows if not r["control_faces_match"]
        ],
        "screening_limit": "17 rayos paralelos: centro y 16 en r=2,5 mm. findBRepUsingRay devuelve solo el primer impacto por cara. No prueba ausencia continua de salidas laterales, espesor mínimo, acceso de herramienta, caudal, fatiga o limpieza. Las paredes de las galerías originales no son exterior libre al valorar una sustitución.",
    }


def intersect_axes(a, b):
    p, u, q, v = a["origin_mm"], a["axis"], b["origin_mm"], b["axis"]
    delta, d = sub(q, p), dot(u, v)
    assert 1 - d * d > 1e-10
    t = (dot(delta, u) - d * dot(delta, v)) / (1 - d * d)
    point = add(p, scale(u, t))
    assert math.sqrt(dot(cross(sub(point, q), v), cross(sub(point, q), v))) < 1e-5
    return point


def segmented_candidate(body, axes, mouths, face_ids):
    terminals = {m["terminal_face"] for m in mouths}
    middle = next(a for a in axes if a["face"] not in terminals)
    gallery_ranges = {
        "F071": range(70, 75),
        "F077": range(75, 82),
        "F087": range(82, 89),
        "F090": range(89, 94),
    }
    own_gallery = {f"F{i:03d}" for i in gallery_ranges[mouths[0]["terminal_face"]]}
    by_face = {a["face"]: a for a in axes}
    corners = [intersect_axes(middle, by_face[m["terminal_face"]]) for m in mouths]
    vertices = [
        mouths[0]["axis_surface_intersection_mm"],
        *corners,
        mouths[1]["axis_surface_intersection_mm"],
    ]
    segments = []
    for p, q in itertools.pairwise(vertices):
        ends = [
            {**m, "axis_surface_intersection_mm": point}
            for m, point in zip(mouths, (p, q), strict=True)
        ]
        segments.append(candidate_screen(body, body.parentComponent, ends, face_ids))
    u = unit(sub(corners[1], corners[0]))
    options = []
    for side, corner, sign in (("antes", corners[0], -1), ("despues", corners[1], 1)):
        points = adsk.core.ObjectCollection.create()
        hits = body.parentComponent.findBRepUsingRay(
            adsk.core.Point3D.create(*scale(corner, 0.1)),
            adsk.core.Vector3D.create(*scale(u, sign)),
            adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
            1e-5,
            False,
            points,
        )
        for i in range(hits.count):
            f = hits.item(i)
            native = f.nativeObject if f.nativeObject else f
            identity = face_ids[native.tempId]
            if identity in own_gallery:
                continue
            point = xyz(points.item(i))
            options.append(
                {
                    "side": side,
                    "face": identity,
                    "boundary_kind": "galeria_ajena"
                    if 70 <= int(identity[1:]) <= 93
                    else "superficie_del_cuerpo_ajena_a_esta_galeria",
                    "point_mm": point,
                    "extension_from_corner_mm": math.sqrt(
                        dot(sub(point, corner), sub(point, corner))
                    ),
                }
            )
            break
    return {
        "status": "Propuesta de tres cilindros rectos sobre los ejes existentes; sin CAD revisado",
        "vertices_mm": vertices,
        "segments": segments,
        "middle_axis_face": middle["face"],
        "middle_axis_boundary_hits": options,
        "closure_requirement": "Una perforación de acceso al tramo intermedio requeriría especificar su prolongación y cierre; no se selecciona tapón, ajuste ni sistema de retención.",
        "limit": "Intersecciones de prolongaciones de ejes, no de caras finitas. Cribado discreto. Se localizan primeros impactos ajenos al propio conjunto, no accesos acreditados desde el exterior. No se comprueba volumen completo de aproximación o cierre ni fabricación, estanqueidad, caudal, fatiga o limpieza.",
    }


def run(_context: str):
    spec = importlib.util.spec_from_file_location(
        "interfaces", ROOT / "scripts/fusion_interfaces_piezas.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    app = adsk.core.Application.get()
    gd, _design_g, gb = module.checked_body(
        app, "Ciguenal v1", "Ciguenal v1", BASE + "ciguenal-fusion.json"
    )
    hd, _design_h, hb = module.checked_body(
        app, "Culata v2", "Culata", BASE + "culata-fusion.json"
    )
    assert gb.name == "Cuerpo1" and hb.name == "Cuerpo1"
    before = {d.name: d.isModified for d in (gd, hd)}
    face_ids = {f.tempId: f"F{i:03d}" for i, f in enumerate(gb.faces)}
    groups = []
    for indices, journals in [
        ([71, 72, 74], [95, 103]),
        ([77, 78, 81], [111, 125]),
        ([84, 87, 88], [139, 147]),
        ([90, 91, 93], [155, 163]),
    ]:
        axes = [axis_row(gb.faces.item(i), i) for i in indices]
        pairs = []
        for a, b in itertools.combinations(axes, 2):
            n = cross(a["axis"], b["axis"])
            nlen = math.sqrt(dot(n, n))
            delta = sub(b["origin_mm"], a["origin_mm"])
            distance = (
                abs(dot(delta, n)) / nlen
                if nlen > 1e-10
                else math.sqrt(dot(cross(delta, a["axis"]), cross(delta, a["axis"])))
            )
            pairs.append(
                {
                    "faces": [a["face"], b["face"]],
                    "unoriented_angle_deg": math.degrees(
                        math.acos(min(1, abs(dot(a["axis"], b["axis"]))))
                    ),
                    "infinite_axis_distance_mm": distance,
                }
            )
        mouths = [mouth(gb, indices, j) for j in journals]
        groups.append(
            {
                "id": f"CIG-5-{len(groups) + 1}",
                "cylinders": axes,
                "axis_pairs": pairs,
                "mouths": mouths,
                "straight_candidate": candidate_screen(
                    gb, gb.parentComponent, mouths, face_ids
                ),
                "segmented_candidate": segmented_candidate(gb, axes, mouths, face_ids),
            }
        )
    head = []
    for i in range(693, 701):
        base = hb.faces.item(i).geometry
        coaxial = []
        for j, face in enumerate(hb.faces):
            g = face.geometry
            if g.objectType != adsk.core.Cylinder.classType():
                continue
            if (
                abs(abs(base.axis.dotProduct(g.axis)) - 1) > 1e-9
                or g.origin.vectorTo(base.origin).crossProduct(base.axis).length * 10
                > 1e-5
            ):
                continue
            row = axis_row(face, j)
            radial = g.origin.vectorTo(face.pointOnFace)
            axial = g.axis.copy()
            axial.scaleBy(radial.dotProduct(g.axis))
            radial.subtract(axial)
            radial.normalize()
            ok, normal = face.evaluator.getNormalAtPoint(face.pointOnFace)
            assert ok
            row["normal_dot_radial"] = normal.dotProduct(radial)
            row["surface_side"] = (
                "exterior_de_saliente"
                if row["normal_dot_radial"] > 0
                else "pared_interior"
            )
            neighbors = {
                n.tempId: n
                for e in face.edges
                for n in e.faces
                if n.tempId != face.tempId
            }
            row["adjacent_planes"] = [
                {
                    "face": f"F{k:03d}",
                    "area_mm2": n.area * 100,
                    "abs_normal_dot_axis": abs(n.geometry.normal.dotProduct(g.axis)),
                    "loops_count": n.loops.count,
                }
                for k, n in enumerate(hb.faces)
                if n.tempId in neighbors
                and n.geometry.objectType == adsk.core.Plane.classType()
            ]
            coaxial.append(row)
        head.append(
            {
                "stem_face": f"F{i:03d}",
                "angle_to_z_deg": math.degrees(math.acos(abs(base.axis.z))),
                "coaxial_cylinders": coaxial,
            }
        )
    paths = [
        BASE + "culata-fusion.json",
        BASE + "ciguenal-fusion.json",
        BASE + "interfaces-fusion.json",
        "scripts/fusion_interfaces_piezas.py",
        "scripts/fusion_preformas_fabricabilidad.py",
    ]
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "fusion_version": app.version,
        "estado": "Revisión geométrica y candidatos calculados; sin editar ni guardar CAD",
        "documents": [
            {
                "document": d.name,
                "datafile_id": d.dataFile.id,
                "version": d.dataFile.versionNumber,
                "latest_version": d.dataFile.latestVersionNumber,
                "body": b.name,
                "body_revision_id": b.revisionId,
            }
            for d, b in ((hd, hb), (gd, gb))
        ],
        "validation": "Se contrastaron todas las caras con checked_body: tipos, envolventes, áreas y diámetros; no certifica identidad BRep.",
        "boundary_sampling": "129 puntos por arista; extensiones axiales muestreadas, no cotas de aceptación.",
        "culata": head,
        "ciguenal": groups,
        "document_modified_before": before,
        "document_modified_after": {d.name: d.isModified for d in (gd, hd)},
        "huellas_sha256": {
            p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths
        },
    }
    assert result["document_modified_after"] == before
    out = ROOT / BASE / "fabricabilidad-fusion.json"
    out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "resultado": str(out.relative_to(ROOT)),
                "documents": result["documents"],
                "culata_ejes": len(head),
                "ciguenal": [
                    {
                        "id": g["id"],
                        "axis_pairs": g["axis_pairs"],
                        "mouths": g["mouths"],
                        "candidate_length_mm": g["straight_candidate"][
                            "length_between_endpoints_mm"
                        ],
                        "incidental_boundary_faces": g["straight_candidate"][
                            "incidental_boundary_faces"
                        ],
                    }
                    for g in groups
                ],
                "estado_documentos_conservado": True,
            },
            ensure_ascii=False,
        )
    )
