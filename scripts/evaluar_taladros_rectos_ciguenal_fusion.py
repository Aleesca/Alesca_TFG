"""Candidata de tres taladros por comunicación, en copias BRep temporales.

Ejecutar en Fusion MCP con readOnly=true. Los cilindros representan volúmenes
ideales de retirada, no brocas ni trayectorias validadas. El resultado mide
el material original que intersecta esos volúmenes; no incluye el material
que debe rellenar las galerías curvas ni el efecto de cerrar los accesos.
"""

import hashlib
import json
import math
import os
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT", r"G:\Mi unidad\00_Mecanica\00_TFG"))
sys.path.insert(0, str(ROOT))
from scripts.almacen_datos import digest, load

SOURCE = "data/definicion-piezas/resultados/ciguenal-fusion.json"
PATHS = "data/definicion-piezas/resultados/trayectorias-galerias-ciguenal-fusion.json"
STEP = "data/cad/Ciguenal.step"


def point(p):
    return adsk.core.Point3D.create(*[v / 10 for v in p])


def run(_context):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    component = adsk.fusion.Design.cast(app.activeProduct).rootComponent
    body = component.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    refs = load(ROOT / SOURCE, pointer="/faces")
    networks = load(ROOT / PATHS, pointer="/networks")
    assert len(refs) == body.faces.count == 176 and len(networks) == 4
    faces = [body.faces.item(i) for i in range(body.faces.count)]
    indices = {f.tempId: i for i, f in enumerate(faces)}
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(faces, refs):
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(abs(bbox[j][k] - ref["bbox_mm"][j][k])
                 for j in range(2) for k in range(3))
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    mgr = adsk.fusion.TemporaryBRepManager.get()
    union = adsk.fusion.BooleanTypes.UnionBooleanType
    diff = adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
    tools, rows = [], []
    for index, network in enumerate(networks):
        a, b = [m["axis_intersection_mm"] for m in network["mouths"]]
        if index == 3:
            p1, p2 = [a[0], 0, -20.0], [b[0], 0, 45.0]
        else:
            line = network["straight"][1]
            origin, axis = line["endpoints_mm"][0], line["axis_direction"]
            p1, p2 = [[origin[k] + (mouth[0] - origin[0]) / axis[0] * axis[k]
                       for k in range(3)] for mouth in (a, b)]
        vector = [p2[k] - p1[k] for k in range(3)]
        length = math.sqrt(sum(x*x for x in vector))
        direction = [x / length for x in vector]
        axial1 = mgr.createCylinderOrCone(point([a[0], 0, a[2] + 5]), 0.25,
                                          point([p1[0], 0, p1[2] - 3]), 0.25)
        axial2 = mgr.createCylinderOrCone(point([b[0], 0, b[2] + 5]), 0.25,
                                          point([p2[0], 0, p2[2] - 3]), 0.25)
        begin = [p1[k] - 3 * direction[k] for k in range(3)]
        end = [p2[k] + 200 * direction[k] for k in range(3)]
        diagonal = mgr.createCylinderOrCone(point(begin), 0.25, point(end), 0.25)
        tool = mgr.copy(axial1)
        assert mgr.booleanOperation(tool, axial2, union)
        assert mgr.booleanOperation(tool, diagonal, union) and tool.lumps.count == 1
        target = mgr.copy(body)
        assert mgr.booleanOperation(target, tool, diff)
        touched, failed = [], []
        for i, face in enumerate(faces):
            sheet = mgr.copy(face)
            if not mgr.booleanOperation(sheet, tool, intersection):
                failed.append(f"F{i:03d}")
            elif sheet.faces.count and sheet.area * 100 > 0.0001:
                touched.append({"face": f"F{i:03d}", "area_mm2": sheet.area * 100})
        hits_points = adsk.core.ObjectCollection.create()
        v = adsk.core.Vector3D.create(*[-x for x in direction])
        hits = component.findBRepUsingRay(point(end), v,
            adsk.fusion.BRepEntityTypes.BRepFaceEntityType, 1e-6, False, hits_points)
        ray = [{"face": f"F{indices[hits.item(i).tempId]:03d}",
                "point_mm": [hits_points.item(i).x * 10, hits_points.item(i).y * 10,
                             hits_points.item(i).z * 10],
                "distance_from_start_mm": point(end).distanceTo(hits_points.item(i)) * 10}
               for i in range(hits.count)]
        rows.append({"id": network["id"], "diameter_mm": 5,
                     "mouth_centers_mm": [a, b], "axis_intersections_mm": [p1, p2],
                     "axial_depths_to_intersection_mm": [a[2] - p1[2], b[2] - p2[2]],
                     "axial_end_extension_mm": 3, "diagonal_vector": direction,
                     "diagonal_between_intersections_mm": length,
                     "diagonal_start_mm": begin, "diagonal_end_mm": end,
                     "access_ray_hits": ray, "original_material_removed_mm3":
                     (body.volume - target.volume) * 1000, "tool_lumps": tool.lumps.count,
                     "intersected_original_faces": touched, "failed_face_booleans": failed})
        tools.append(tool)
    overlaps = []
    for i in range(4):
        for j in range(i + 1, 4):
            test = mgr.copy(tools[i])
            assert mgr.booleanOperation(test, tools[j], intersection)
            overlaps.append({"ids": [networks[i]["id"], networks[j]["id"]],
                             "volume_mm3": test.volume * 1000 if test.lumps.count else 0})
    result = {"scope": "geometric candidate; no proof of drilling, plugging or functional acceptance",
              "volume_scope": "original material intersecting ideal cylinders; excludes filled original galleries and closures",
              "document_id": doc.dataFile.id, "version": doc.dataFile.versionNumber,
              "body": body.name, "fusion_version": app.version, "face_count": len(refs),
              "identity_max_area_delta_mm2": max_area, "identity_max_bbox_delta_mm": max_box,
              "source": SOURCE, "source_sha256": digest(ROOT / SOURCE),
              "paths": PATHS, "paths_sha256": digest(ROOT / PATHS),
              "step_sha256": hashlib.sha256((ROOT / STEP).read_bytes()).hexdigest(),
              "networks": rows, "inter_network_tool_overlap": overlaps}
    print(json.dumps(result, separators=(",", ":")))
