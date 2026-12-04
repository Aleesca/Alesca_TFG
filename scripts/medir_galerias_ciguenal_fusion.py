"""Inspección de galerías en Fusion MCP, sin modificar el documento.

Ejecutar el contenido mediante fusion_mcp_execute en modo readOnly. Guardar
el JSON emitido y usar registrar_galerias_ciguenal.py para publicarlo.
Los promedios de arcos de las transiciones NURBS son una aproximación plana,
no una línea central demostrada de esas superficies.
"""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
sys.path.insert(0, str(ROOT))
from scripts.almacen_datos import digest, load

SOURCE = "data/definicion-piezas/resultados/ciguenal-fusion.json"
STEP = "data/cad/Ciguenal.step"
# Wall sequence runs from main journal to crankpin; mouths are intersections
# of each outer cylindrical wall axis with the corresponding journal cylinder.
NETWORKS = [
    {
        "id": "CIG-5-1",
        "walls": [71, 70, 72, 73, 74],
        "supports": [95, 103],
        "mouths": [[-112.6, 0, 32], [-184, 0, 74]],
    },
    {
        "id": "CIG-5-2",
        "walls": [77, [75, 76], 78, [79, 80], 81],
        "supports": [111, 125],
        "mouths": [[-241, 0, 32], [-298, 0, -14]],
    },
    {
        "id": "CIG-5-3",
        "walls": [87, [85, 86], 84, [82, 83], 88],
        "supports": [139, 147],
        "mouths": [[-355, 0, 32], [-412, 0, -14]],
    },
    {
        "id": "CIG-5-4",
        "walls": [90, 89, 91, 92, 93],
        "supports": [155, 163],
        "mouths": [[-469, 0, 32], [-526, 0, 74]],
    },
]


def xyz(p):
    """Extrae las tres coordenadas de un punto de Fusion en milímetros."""
    return [p.x * 10, p.y * 10, p.z * 10]


def distance(a, b):
    """Calcula la distancia euclídea entre dos puntos expresados en milímetros."""
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=False)))


def run(_context):
    """Mide las transiciones y comunicaciones internas del cigüeñal en Fusion."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    component = adsk.fusion.Design.cast(app.activeProduct).rootComponent
    body = component.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    reference = load(ROOT / SOURCE, pointer="/faces")
    assert len(reference) == body.faces.count == 176
    faces = [body.faces.item(i) for i in range(body.faces.count)]
    indices = {f.tempId: i for i, f in enumerate(faces)}
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(faces, reference, strict=False):
        box = face.boundingBox
        bbox = [xyz(box.minPoint), xyz(box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001

    def adjacent(edge, i):
        return [indices[f.tempId] for f in edge.faces if indices[f.tempId] != i]

    def centers(i, neighbours):
        found = [
            xyz(e.geometry.center)
            for e in faces[i].edges
            if set(adjacent(e, i)) & set(neighbours)
            and e.geometry.objectType.split("::")[-1] in ("Circle3D", "Arc3D")
        ]
        assert found and all(distance(found[0], p) < 1e-5 for p in found)
        return found[0]

    def as_list(item):
        return item if isinstance(item, list) else [item]

    networks = []
    for spec in NETWORKS:
        walls, mouths = spec["walls"], spec["mouths"]
        straight, transitions = [], []
        for pos in (0, 2, 4):
            i = walls[pos]
            geometry = faces[i].geometry
            assert geometry.objectType.endswith("Cylinder")
            ends = (
                [mouths[0], centers(i, as_list(walls[1]))]
                if pos == 0
                else [centers(i, as_list(walls[1])), centers(i, as_list(walls[3]))]
                if pos == 2
                else [centers(i, as_list(walls[3])), mouths[1]]
            )
            straight.append(
                {
                    "face": f"F{i:03d}",
                    "radius_mm": geometry.radius * 10,
                    "endpoints_mm": ends,
                    "axis_direction": [
                        geometry.axis.x,
                        geometry.axis.y,
                        geometry.axis.z,
                    ],
                    "length_mm": distance(*ends),
                }
            )
        for pos in (1, 3):
            item = walls[pos]
            if isinstance(item, int):
                g = faces[item].geometry
                assert g.objectType.endswith("Torus")
                center = xyz(g.origin)
                ends = [
                    centers(item, [walls[pos - 1]]),
                    centers(item, [walls[pos + 1]]),
                ]
                vectors = [[p[k] - center[k] for k in range(3)] for p in ends]
                angle = math.acos(
                    max(
                        -1,
                        min(
                            1,
                            sum(a * b for a, b in zip(*vectors, strict=False))
                            / math.prod(
                                math.sqrt(sum(x * x for x in v)) for v in vectors
                            ),
                        ),
                    )
                )
                transitions.append(
                    {
                        "faces": [f"F{item:03d}"],
                        "type": "Torus",
                        "center_mm": center,
                        "major_radius_mm": g.majorRadius * 10,
                        "minor_radius_mm": g.minorRadius * 10,
                        "angle_deg": math.degrees(angle),
                        "center_arc_length_mm": g.majorRadius * 10 * angle,
                    }
                )
            else:
                i, j = item
                arcs = []
                for e in faces[i].edges:
                    if j not in adjacent(e, i):
                        continue
                    a = e.geometry
                    assert a.objectType.endswith("Arc3D")
                    arcs.append(
                        {
                            "center_mm": xyz(a.center),
                            "radius_mm": a.radius * 10,
                            "angle_deg": math.degrees(a.endAngle - a.startAngle),
                            "length_mm": e.length * 10,
                        }
                    )
                assert (
                    len(arcs) == 2
                    and distance(arcs[0]["center_mm"], arcs[1]["center_mm"]) < 1e-5
                )
                transitions.append(
                    {
                        "faces": [f"F{i:03d}", f"F{j:03d}"],
                        "type": "NurbsSurface",
                        "meridian_arcs": arcs,
                        "mean_meridian_length_mm": sum(a["length_mm"] for a in arcs)
                        / 2,
                    }
                )
        openings = []
        for mouth, support, cylinder in zip(
            mouths, spec["supports"], (walls[0], walls[4]), strict=False
        ):
            p = adsk.core.Point3D.create(
                mouth[0] / 10, mouth[1] / 10, (mouth[2] + 0.001) / 10
            )
            hit_points = adsk.core.ObjectCollection.create()
            hits = component.findBRepUsingRay(
                p,
                adsk.core.Vector3D.create(0, 0, 1),
                adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
                1e-7,
                False,
                hit_points,
            )
            assert (
                body.pointContainment(p)
                == adsk.fusion.PointContainment.PointOutsidePointContainment
            )
            openings.append(
                {
                    "support": f"F{support:03d}",
                    "cylinder": f"F{cylinder:03d}",
                    "axis_intersection_mm": mouth,
                    "outward_axis": [0, 0, 1],
                    "ray_origin_offset_mm": 0.001,
                    "forward_central_ray_hits": [
                        {
                            "face": f"F{indices[hits.item(i).tempId]:03d}",
                            "distance_from_origin_mm": p.distanceTo(hit_points.item(i))
                            * 10,
                        }
                        for i in range(hits.count)
                    ],
                }
            )
        exact = all(t["type"] == "Torus" for t in transitions)
        total = sum(s["length_mm"] for s in straight) + sum(
            t["center_arc_length_mm"]
            if t["type"] == "Torus"
            else t["mean_meridian_length_mm"]
            for t in transitions
        )
        networks.append(
            {
                "id": spec["id"],
                "straight": straight,
                "transitions": transitions,
                "mouths": openings,
                "center_path_mm": total,
                "center_path_basis": "toroidal and straight centerline"
                if exact
                else "approximation using mean NURBS meridian arc lengths",
            }
        )
    result = {
        "document_id": doc.dataFile.id,
        "version": doc.dataFile.versionNumber,
        "document": doc.name,
        "body": body.name,
        "fusion_version": app.version,
        "source": SOURCE,
        "source_sha256": digest(ROOT / SOURCE),
        "step_sha256": hashlib.sha256((ROOT / STEP).read_bytes()).hexdigest(),
        "face_count": 176,
        "identity_max_area_delta_mm2": max_area,
        "identity_max_bbox_delta_mm": max_box,
        "identity_threshold_area_mm2": 0.001,
        "identity_threshold_bbox_mm": 0.001,
        "ray_tolerance_mm": 1e-6,
        "networks": networks,
        "scope": "axis rays do not establish tool clearance or process capability",
    }
    print(json.dumps(result, separators=(",", ":")))
