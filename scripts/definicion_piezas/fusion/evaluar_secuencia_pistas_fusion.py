"""Comprueba tres pistas axiales y transferencias ideales en Fusion MCP.

El STEP se importa en un documento temporal que se cierra sin guardar. La
retirada se representa como anillo, sin herramienta, máquina ni trayectorias.
Las envolventes completas no son un diseño de luneta ni verifican fuerzas.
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
STOCK_DATA = "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
PREFORMA = "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"
PLANS = [
    {"cut_x": -355, "supports": [(-602, 34.5, 20), (-110, 34.5, 20)]},
    {"cut_x": -602, "supports": [(-355, 32.4, 18), (-110, 34.5, 20)]},
    {"cut_x": -110, "supports": [(-355, 32.4, 18), (-602, 32.4, 18)]},
]


def run(_context):
    """Contrasta en Fusion las etapas de mecanizado previo de las pistas."""
    app = adsk.core.Application.get()
    old = app.activeDocument
    body = adsk.fusion.Design.cast(app.activeProduct).rootComponent.bRepBodies.item(0)
    assert old.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert old.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    refs = load(ROOT / SOURCE, pointer="/faces")
    assert len(refs) == body.faces.count == 176
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(body.faces, refs, strict=False):
        box = face.boundingBox
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in (box.minPoint, box.maxPoint)]
        da = abs(face.area * 100 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001
    for index, x in [(174, -602), (139, -355), (95, -110)]:
        face = body.faces.item(index)
        assert face.geometry.objectType.endswith("Cylinder")
        assert abs(face.geometry.radius * 10 - 32) < 1e-6
        assert face.boundingBox.minPoint.x * 10 < x - 10
        assert face.boundingBox.maxPoint.x * 10 > x + 10
    reference = load(ROOT / STOCK_DATA, pointer="/export")
    step_hash = hashlib.sha256((ROOT / PREFORMA).read_bytes()).hexdigest()
    assert reference["path"] == PREFORMA and reference["sha256"] == step_hash
    mgr = adsk.fusion.TemporaryBRepManager.get()
    objective = mgr.copy(body)
    was_modified = old.isModified
    tmp = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / PREFORMA))
    )
    try:
        root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        preform = root.bRepBodies.item(0)
        assert (
            root.bRepBodies.count == 1
            and preform.faces.count == reference["reimport_face_count"]
        )
        assert abs(preform.volume * 1000 - reference["reimport_volume_mm3"]) < 0.001
        intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
        difference = adsk.fusion.BooleanTypes.DifferenceBooleanType

        def annulus(center, width, inner, outer):
            a = adsk.core.Point3D.create((center - width / 2) / 10, 0, 0)
            b = adsk.core.Point3D.create((center + width / 2) / 10, 0, 0)
            tool = mgr.createCylinderOrCone(a, outer / 10, b, outer / 10)
            hole = mgr.createCylinderOrCone(a, inner / 10, b, inner / 10)
            assert mgr.booleanOperation(tool, hole, difference)
            return tool

        def overlap(first, second):
            copy = mgr.copy(first)
            assert mgr.booleanOperation(copy, second, intersection)
            return {
                "volume_mm3": copy.volume * 1000 if copy.lumps.count else 0,
                "lumps": copy.lumps.count,
            }

        def support(stock, spec):
            center, radius, width = spec
            tool = annulus(center, width, radius, 45)
            contacts, errors = [], []
            for index, face in enumerate(stock.faces):
                sheet = mgr.copy(face)
                if not mgr.booleanOperation(sheet, tool, intersection):
                    errors.append(index)
                elif sheet.faces.count and sheet.area * 100 > 0.0001:
                    geometry = face.geometry
                    contacts.append(
                        {
                            "temporary_face_index": index,
                            "type": geometry.objectType.split("::")[-1],
                            "radius_mm": geometry.radius * 10
                            if hasattr(geometry, "radius")
                            else None,
                            "area_mm2": sheet.area * 100,
                        }
                    )
            return {
                "center_x_mm": center,
                "inner_radius_mm": radius,
                "outer_radius_mm": 45,
                "width_mm": width,
                "expected_cylindrical_area_mm2": 2 * math.pi * radius * width,
                "stock_intersection": overlap(tool, stock),
                "contacts": contacts,
                "face_boolean_errors": errors,
            }

        state = mgr.copy(preform)
        steps = []
        for plan in PLANS:
            active = plan["supports"]
            cut = annulus(plan["cut_x"], 20, 32.4, 34.5)
            before = [support(state, item) for item in active]
            cut_vs_supports = [
                overlap(cut, annulus(center, width, radius, 45))
                for center, radius, width in active
            ]
            cut_vs_objective = overlap(cut, objective)
            old_volume = state.volume
            assert mgr.booleanOperation(state, cut, difference)
            remaining = mgr.copy(objective)
            assert mgr.booleanOperation(remaining, state, difference)
            after = [support(state, item) for item in active]
            steps.append(
                {
                    "cut_center_x_mm": plan["cut_x"],
                    "cut_width_mm": 20,
                    "cut_radii_mm": [32.4, 34.5],
                    "removed_mm3": (old_volume - state.volume) * 1000,
                    "cut_intersection_objective": cut_vs_objective,
                    "cut_intersections_active_supports": cut_vs_supports,
                    "objective_minus_state": {
                        "volume_mm3": remaining.volume * 1000
                        if remaining.lumps.count
                        else 0,
                        "lumps": remaining.lumps.count,
                    },
                    "supports_before_cut": before,
                    "supports_after_cut": after,
                    "state_volume_mm3": state.volume * 1000,
                }
            )
        final = [support(state, (center, 32.4, 18)) for center in (-355, -602, -110)]
        result = {
            "scope": "axisymmetric ideal bands; no actual tooling, forces, dynamics or motion",
            "phase": "invariant under rotation about X because all envelopes are axisymmetric",
            "radial_finish_reserve_mm": 0.3,
            "radial_distortion_allowance_mm": 0.1,
            "reserve_basis": "study budget; distortion allowance is not a prediction",
            "steps": steps,
            "final_supports": final,
            "preform_volume_mm3": preform.volume * 1000,
            "final_volume_mm3": state.volume * 1000,
            "total_removed_mm3": (preform.volume - state.volume) * 1000,
            "document_id": old.dataFile.id,
            "version": old.dataFile.versionNumber,
            "identity_max_area_delta_mm2": max_area,
            "identity_max_bbox_delta_mm": max_box,
            "face_count": len(refs),
            "preform_face_count": preform.faces.count,
            "source": SOURCE,
            "source_sha256": digest(ROOT / SOURCE),
            "stock_data": STOCK_DATA,
            "stock_data_sha256": digest(ROOT / STOCK_DATA),
            "step": PREFORMA,
            "step_sha256": step_hash,
            "fusion_version": app.version,
        }
        print(json.dumps(result, separators=(",", ":")))
    finally:
        tmp.close(False)
    assert old.isModified == was_modified
