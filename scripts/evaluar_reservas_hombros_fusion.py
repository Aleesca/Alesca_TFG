"""Compara una preforma nominal con adiciones anulares temporales en Fusion.

Ejecutar en Fusion MCP como script. El JSON emitido se registra mediante
registrar_reservas_hombros.py. Las adiciones son geométricas, no un diseño
de matriz ni una tolerancia de suministro. No se modifica el STEP original.
"""

import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
sys.path.insert(0, str(ROOT))
from scripts.almacen_datos import digest, load

SOURCE = "data/definicion-piezas/resultados/ciguenal-fusion.json"
ORIGINAL = "data/cad/Ciguenal.step"
PREFORMA = "data/cad/estudio/preforma-ciguenal-estudio.step"
CANDIDATE = "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"
MAIN = [94, 108, 110, 136, 138, 152, 154, 165, 173]
PINS = [100, 102, 122, 124, 144, 146, 160, 162]


def run(_context):
    """Evalúa reservas axiales, refrentado y accesos en una sesión de Fusion."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    refs = load(ROOT / SOURCE, pointer="/faces")
    assert len(refs) == body.faces.count == 176
    faces = [body.faces.item(i) for i in range(body.faces.count)]
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(faces, refs, strict=False):
        box = face.boundingBox
        bounds = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bounds[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    specs = []
    for i in MAIN + PINS + [170]:
        face = faces[i]
        ok, normal = face.evaluator.getNormalAtPoint(face.pointOnFace)
        assert ok and abs(abs(normal.x) - 1) < 1e-8
        zc = 0 if i in MAIN or i == 170 else (44 if i in [100, 102, 160, 162] else -44)
        inner, outer = (
            (33.5, 35.5) if i in MAIN else (31.5, 35.5) if i in PINS else (37, 76)
        )
        radii = (
            [35, 35.4]
            if i in MAIN
            else [33.5, 34, 35]
            if i in PINS
            else [40, 50, 65, 70]
        )
        specs.append(
            {
                "face": f"F{i:03d}",
                "x_mm": face.boundingBox.minPoint.x * 10,
                "normal_x": normal.x,
                "axis_z_mm": zc,
                "inner_radius_mm": inner,
                "outer_radius_mm": outer,
                "sample_radii_mm": radii,
            }
        )
    mgr = adsk.fusion.TemporaryBRepManager.get()
    original = mgr.copy(body)
    was_modified = doc.isModified
    tmp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        component = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = component.bRepBodies.item(0)
        assert component.bRepBodies.count == 1 and preform.faces.count == 133
        candidate = mgr.copy(preform)
        additions = []
        for spec in specs:
            x, n, zc = spec["x_mm"], spec["normal_x"], spec["axis_z_mm"]
            a = adsk.core.Point3D.create((x - 0.001 * n) / 10, 0, zc / 10)
            b = adsk.core.Point3D.create((x + 0.5 * n) / 10, 0, zc / 10)
            outer = mgr.createCylinderOrCone(
                a, spec["outer_radius_mm"] / 10, b, spec["outer_radius_mm"] / 10
            )
            inner = mgr.createCylinderOrCone(
                a, spec["inner_radius_mm"] / 10, b, spec["inner_radius_mm"] / 10
            )
            assert mgr.booleanOperation(
                outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            before = candidate.volume
            assert mgr.booleanOperation(
                candidate, outer, adsk.fusion.BooleanTypes.UnionBooleanType
            )
            additions.append(
                {"face": spec["face"], "added_mm3": (candidate.volume - before) * 1000}
            )
        differences = {}
        for name, stock in (("initial", preform), ("candidate", candidate)):
            remaining = mgr.copy(original)
            assert mgr.booleanOperation(
                remaining, stock, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            differences[name] = {
                "volume_mm3": remaining.volume * 1000 if remaining.lumps.count else 0,
                "lumps": remaining.lumps.count,
            }
        samples = []
        inside = adsk.fusion.PointContainment.PointInsidePointContainment
        outside = adsk.fusion.PointContainment.PointOutsidePointContainment
        for spec in specs:
            i = int(spec["face"][1:])
            x, n, zc = spec["x_mm"], spec["normal_x"], spec["axis_z_mm"]
            for radius in spec["sample_radii_mm"]:
                for angle in (0, 90, 180, 270):
                    theta = math.radians(angle)
                    y, z = radius * math.cos(theta), zc + radius * math.sin(theta)
                    surface = adsk.core.Point3D.create(x / 10, y / 10, z / 10)
                    assert faces[i].isPointOnFace(surface, 1e-6)
                    offset = adsk.core.Point3D.create(
                        (x + 0.0001 * n) / 10, y / 10, z / 10
                    )
                    state = preform.pointContainment(offset)
                    row = {
                        "face": spec["face"],
                        "radius_mm": radius,
                        "angle_deg": angle,
                        "initial_at_surface_state": preform.pointContainment(surface),
                        "initial_at_0_0001_mm_state": state,
                    }
                    if state == inside:
                        far = adsk.core.Point3D.create(
                            (x + 200 * n) / 10, y / 10, z / 10
                        )
                        hits = adsk.core.ObjectCollection.create()
                        component.findBRepUsingRay(
                            far,
                            adsk.core.Vector3D.create(-n, 0, 0),
                            adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
                            1e-6,
                            False,
                            hits,
                        )
                        ds = [
                            (p.x * 10 - x) * n
                            for p in hits
                            if (p.x * 10 - x) * n > 0.0001
                        ]
                        assert ds
                        d = min(ds)
                        after = adsk.core.Point3D.create(
                            (x + (d + 0.001) * n) / 10, y / 10, z / 10
                        )
                        assert preform.pointContainment(after) == outside
                        row["initial_first_exit_mm"] = d
                    else:
                        assert state == outside
                        row["initial_first_exit_mm"] = None
                    probe = adsk.core.Point3D.create(
                        (x + 0.499 * n) / 10, y / 10, z / 10
                    )
                    row["candidate_at_0_499_mm_state"] = candidate.pointContainment(
                        probe
                    )
                    assert row["candidate_at_0_499_mm_state"] == inside
                    samples.append(row)

        # Refrentado ideal: frontal completa y anillo posterior, sin cortar
        # el apoyo central ni el sólido acabado. No se modelan trayectorias.
        def cyl(x1, x2, radius):
            return mgr.createCylinderOrCone(
                adsk.core.Point3D.create(x1 / 10, 0, 0),
                radius / 10,
                adsk.core.Point3D.create(x2 / 10, 0, 0),
                radius / 10,
            )

        front_facing = cyl(-659.7, -656.7, 100)
        back_facing = cyl(-640, -639.5, 78)
        assert mgr.booleanOperation(
            back_facing,
            cyl(-640, -639.5, 37),
            adsk.fusion.BooleanTypes.DifferenceBooleanType,
        )
        faced = mgr.copy(candidate)
        facing = []
        for name, cut in (("front", front_facing), ("back_annulus", back_facing)):
            protected = mgr.copy(cut)
            assert mgr.booleanOperation(
                protected, original, adsk.fusion.BooleanTypes.IntersectionBooleanType
            )
            assert not protected.lumps.count
            volume_before = faced.volume
            assert mgr.booleanOperation(
                faced, cut, adsk.fusion.BooleanTypes.DifferenceBooleanType
            )
            facing.append(
                {
                    "side": name,
                    "removed_mm3": (volume_before - faced.volume) * 1000,
                    "finished_intersection_mm3": 0,
                }
            )
        remaining = mgr.copy(original)
        assert mgr.booleanOperation(
            remaining, faced, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        assert not remaining.lumps.count
        tip_length = 5 / math.tan(math.radians(67.5))
        tip_x = -640 + 1 + tip_length
        holder_front = tip_x - 43
        drilling = []
        for i in [1, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
            geo = faces[i].geometry

            def at(x, geo=geo):
                return adsk.core.Point3D.create(x / 10, geo.origin.y, geo.origin.z)

            drill = mgr.createCylinderOrCone(
                at(holder_front), 0.5, at(tip_x - tip_length), 0.5
            )
            cone = mgr.createCylinderOrCone(at(tip_x - tip_length), 0.5, at(tip_x), 0)
            assert mgr.booleanOperation(
                drill, cone, adsk.fusion.BooleanTypes.UnionBooleanType
            )
            holder = mgr.createCylinderOrCone(
                at(-656.7 - 43 - 30), 1, at(holder_front), 1
            )
            checks = {}
            for name, tool in (("drill", drill), ("swept_holder", holder)):
                cut = mgr.copy(tool)
                assert mgr.booleanOperation(
                    cut, faced, adsk.fusion.BooleanTypes.IntersectionBooleanType
                )
                checks[name] = cut.volume * 1000 if cut.lumps.count else 0
            drilling.append(
                {
                    "face": f"F{i:03d}",
                    "drill_intersection_mm3": checks["drill"],
                    "swept_holder_intersection_mm3": checks["swept_holder"],
                }
            )

        # Exportar primero a un archivo temporal y comprobarlo con Fusion.
        # El nombre funcional existente solo se reutiliza si es geométricamente
        # idéntico; no se sobrescribe ningún archivo previo.
        destination = ROOT / CANDIDATE
        with tempfile.TemporaryDirectory(prefix="tfg_preforma_") as temporary:
            exported = Path(temporary) / "preforma.step"
            export_doc = app.documents.add(
                adsk.core.DocumentTypes.FusionDesignDocumentType
            )
            try:
                export_design = adsk.fusion.Design.cast(app.activeProduct)
                export_design.designType = adsk.fusion.DesignTypes.DirectDesignType
                assert export_design.rootComponent.bRepBodies.add(candidate)
                options = export_design.exportManager.createSTEPExportOptions(
                    str(exported)
                )
                assert (
                    export_design.exportManager.execute(options) and exported.is_file()
                )
            finally:
                export_doc.close(False)
            verification = app.importManager.importToNewDocument(
                app.importManager.createSTEPImportOptions(str(exported))
            )
            try:
                checked = adsk.fusion.Design.cast(
                    app.activeProduct
                ).rootComponent.bRepBodies.item(0)
                assert checked.isSolid
                comparisons = {}
                for name, left, right in (
                    ("candidate_minus_reimport", candidate, checked),
                    ("reimport_minus_candidate", checked, candidate),
                    ("original_minus_reimport", original, checked),
                ):
                    test = mgr.copy(left)
                    assert mgr.booleanOperation(
                        test, right, adsk.fusion.BooleanTypes.DifferenceBooleanType
                    )
                    comparisons[name] = {
                        "volume_mm3": test.volume * 1000 if test.lumps.count else 0,
                        "lumps": test.lumps.count,
                    }
                    assert not test.lumps.count
                reimport_volume = checked.volume * 1000
                reimport_faces = checked.faces.count
            finally:
                verification.close(False)
            if destination.exists():
                existing = app.importManager.importToNewDocument(
                    app.importManager.createSTEPImportOptions(str(destination))
                )
                try:
                    prior = adsk.fusion.Design.cast(
                        app.activeProduct
                    ).rootComponent.bRepBodies.item(0)
                    for left, right in ((candidate, prior), (prior, candidate)):
                        test = mgr.copy(left)
                        assert mgr.booleanOperation(
                            test, right, adsk.fusion.BooleanTypes.DifferenceBooleanType
                        )
                        assert not test.lumps.count
                finally:
                    existing.close(False)
                created = False
            else:
                with destination.open("xb") as output:
                    output.write(exported.read_bytes())
                created = True
        export_result = {
            "path": CANDIDATE,
            "created": created,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
            "reimport_volume_mm3": reimport_volume,
            "reimport_face_count": reimport_faces,
            "comparisons": comparisons,
        }
        box = candidate.boundingBox
        result = {
            "scope": "nominal geometry; no die, supply or stock variation validation",
            "nominal_axial_addition_mm": 0.5,
            "back_overlap_mm": 0.001,
            "specs": specs,
            "additions": additions,
            "samples": samples,
            "initial_volume_mm3": preform.volume * 1000,
            "candidate_volume_mm3": candidate.volume * 1000,
            "added_total_mm3": (candidate.volume - preform.volume) * 1000,
            "candidate_face_count": candidate.faces.count,
            "candidate_lumps": candidate.lumps.count,
            "candidate_bbox_mm": [
                [p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)
            ],
            "original_minus_stock": differences,
            "candidate_mass_kg_at_7800": candidate.volume * 0.0078,
            "export": export_result,
            "facing": facing,
            "faced_volume_mm3": faced.volume * 1000,
            "drill_after_facing": {
                "diameter_mm": 10,
                "tip_angle_deg": 135,
                "tip_length_mm": tip_length,
                "tip_x_mm": tip_x,
                "feed_from_faced_front_mm": tip_x - (-656.7),
                "full_diameter_overtravel_mm": 1,
                "cutting_length_mm": 43,
                "assumed_holder_diameter_mm": 20,
                "assumed_holder_length_mm": 30,
                "holder_front_x_mm": holder_front,
                "rows": drilling,
            },
            "document_id": doc.dataFile.id,
            "version": doc.dataFile.versionNumber,
            "body": body.name,
            "fusion_version": app.version,
            "face_count": len(refs),
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "step_sha256": {
                p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                for p in (ORIGINAL, PREFORMA)
            },
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        tmp.close(False)
    assert doc.isModified == was_modified
