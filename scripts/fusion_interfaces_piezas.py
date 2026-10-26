"""Comprueba interfaces pendientes mediante el MCP de Fusion, sin editar el CAD.

Enviar el contenido como script con readOnly=true. Requiere los dos documentos
abiertos y las mediciones originales. Escribe evidencia, no un plano aprobado.
"""

import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
NUMERICAL_MM = 1e-6
AXIS_COMPARISON_MM = 1e-5


def xyz(point):
    return [value * 10 for value in point.asArray()]


def checked_body(app, document_name, component_name, source):
    doc = next(d for d in app.documents if d.name == document_name)
    design = adsk.fusion.Design.cast(
        doc.products.itemByProductType("DesignProductType")
    )
    component = next(c for c in design.allComponents if c.name == component_name)
    assert component.bRepBodies.count == 1
    body = component.bRepBodies.item(0)
    previous = json.loads((ROOT / source).read_text(encoding="utf-8"))
    assert doc.dataFile.id == previous["datafile_id"]
    assert doc.dataFile.versionNumber == previous["version"]
    assert body.faces.count == previous["faces_count"]
    # Comprueba el recorrido antes de reutilizar Fxxx. El umbral es numérico,
    # no una tolerancia de aceptación de la pieza ni una prueba de identidad BRep.
    for index, old in enumerate(previous["faces"]):
        face = body.faces.item(index)
        assert face.geometry.objectType.split("::")[-1] == old["type"]
        bounds = [xyz(face.boundingBox.minPoint), xyz(face.boundingBox.maxPoint)]
        assert (
            max(
                abs(a - b)
                for p, q in zip(bounds, old["bbox_mm"], strict=True)
                for a, b in zip(p, q, strict=True)
            )
            < NUMERICAL_MM
        )
        assert abs(face.area * 100 - old["area_mm2"]) < 1e-5
        if old["type"] == "Cylinder":
            assert abs(face.geometry.radius * 20 - old["diameter_mm"]) < NUMERICAL_MM
    return doc, design, body


def crankshaft_channels(body):
    ids = {f.tempId: f"F{i:03d}" for i, f in enumerate(body.faces)}
    selected = {f"F{i:03d}" for i in range(70, 94)}
    rows = {}
    states = {
        int(adsk.fusion.PointContainment.PointInsidePointContainment): "material",
        int(
            adsk.fusion.PointContainment.PointOutsidePointContainment
        ): "fuera_del_material",
        int(adsk.fusion.PointContainment.PointOnPointContainment): "frontera",
        int(adsk.fusion.PointContainment.UnknownPointContainment): "desconocido",
    }
    for index in range(70, 94):
        face = body.faces.item(index)
        geometry = face.geometry
        neighbors = sorted(
            {
                ids[n.tempId]
                for edge in face.edges
                for n in edge.faces
                if n.tempId != face.tempId
            }
        )
        ok, normal = face.evaluator.getNormalAtPoint(face.pointOnFace)
        assert ok
        probes = []
        for sign in (1, -1):
            point = face.pointOnFace.copy()
            offset = normal.copy()
            offset.scaleBy(sign * 0.01)  # 0,1 mm, solo sondeo local.
            point.translateBy(offset)
            probes.append(
                {
                    "point_mm": xyz(point),
                    "normal_offset_mm": sign * 0.1,
                    "classification": states[int(body.pointContainment(point))],
                }
            )
        assert {p["classification"] for p in probes} == {
            "material",
            "fuera_del_material",
        }
        row = {
            "type": geometry.objectType.split("::")[-1],
            "token": face.entityToken,
            "neighbors": neighbors,
            "bbox_mm": [xyz(face.boundingBox.minPoint), xyz(face.boundingBox.maxPoint)],
            "local_probes": probes,
        }
        if row["type"] == "Cylinder":
            row.update(
                diameter_mm=20 * geometry.radius,
                origin_mm=xyz(geometry.origin),
                axis=geometry.axis.asArray(),
            )
        if row["type"] == "Torus":
            row.update(
                major_radius_mm=10 * geometry.majorRadius,
                minor_radius_mm=10 * geometry.minorRadius,
                origin_mm=xyz(geometry.origin),
                axis=geometry.axis.asArray(),
            )
        rows[ids[face.tempId]] = row
    groups = []
    remaining = set(selected)
    while remaining:
        pending = [min(remaining)]
        group = set()
        while pending:
            current = pending.pop()
            if current in group:
                continue
            group.add(current)
            pending.extend(set(rows[current]["neighbors"]) & selected - group)
        remaining -= group
        mouths = sorted({n for f in group for n in rows[f]["neighbors"]} - selected)
        groups.append(
            {
                "id": f"CIG-5-{len(groups) + 1}",
                "wall_faces": sorted(group),
                "mouth_journal_faces": mouths,
                "cylindrical_faces": sorted(
                    f for f in group if rows[f]["type"] == "Cylinder"
                ),
                "transition_faces": sorted(
                    f for f in group if rows[f]["type"] != "Cylinder"
                ),
            }
        )
    assert [g["mouth_journal_faces"] for g in groups] == [
        ["F095", "F103"],
        ["F111", "F125"],
        ["F139", "F147"],
        ["F155", "F163"],
    ]
    return {
        "wall_faces": rows,
        "connected_wall_groups": groups,
        "cylindrical_face_count": sum(r["type"] == "Cylinder" for r in rows.values()),
        "transition_types": sorted({r["type"] for r in rows.values()} - {"Cylinder"}),
        "interpretation": "Cuatro conjuntos conexos de paredes de conducto, con dos bocas por conjunto sobre los apoyos y muñequillas indicados.",
        "limits": [
            "La adyacencia BRep y los sondeos locales no son un cálculo de caudal, pérdida de carga o sección mínima.",
            "No acredita limpieza, estanqueidad o fabricación física. Los tramos curvos no definen una ruta de taladrado recto.",
            "No se ha acreditado una comunicación interior entre los cuatro conjuntos ni una alimentación desde el quinto apoyo F174.",
        ],
    }


def head_valves(design, body):
    occurrences = list(design.rootComponent.allOccurrences)
    head = next(o for o in occurrences if o.component.name == "Culata")
    valves = [
        o
        for o in occurrences
        if o.component.name in ("Valvula admision", "Valvula escape")
    ]
    assert len(valves) == 8
    matches = []
    for index in range(693, 701):
        native = body.faces.item(index)
        local = native.geometry
        geometry = native.createForAssemblyContext(head).geometry
        coaxial = []
        for other_index, other in enumerate(body.faces):
            candidate = other.geometry
            if candidate.objectType != adsk.core.Cylinder.classType():
                continue
            parallel = abs(abs(local.axis.dotProduct(candidate.axis)) - 1) < 1e-9
            distance = (
                candidate.origin.vectorTo(local.origin).crossProduct(local.axis).length
                * 10
            )
            if parallel and distance < AXIS_COMPARISON_MM:
                radial = candidate.origin.vectorTo(other.pointOnFace)
                axial = candidate.axis.copy()
                axial.scaleBy(radial.dotProduct(candidate.axis))
                radial.subtract(axial)
                radial.normalize()
                ok, normal = other.evaluator.getNormalAtPoint(other.pointOnFace)
                assert ok
                normal_dot_radial = normal.dotProduct(radial)
                assert abs(abs(normal_dot_radial) - 1) < 1e-8
                coaxial.append(
                    {
                        "face": f"F{other_index:03d}",
                        "diameter_mm": candidate.radius * 20,
                        "bbox_component_mm": [
                            xyz(other.boundingBox.minPoint),
                            xyz(other.boundingBox.maxPoint),
                        ],
                        "normal_dot_radial": normal_dot_radial,
                        "cylindrical_material_side": "interior_radial"
                        if normal_dot_radial > 0
                        else "exterior_radial",
                        "axis_distance_mm": distance,
                    }
                )
        expected_diameters = [3.5, 12, 30 if index < 697 else 34]
        assert len(coaxial) == 3
        assert all(
            abs(a - b) < NUMERICAL_MM
            for a, b in zip(
                sorted(f["diameter_mm"] for f in coaxial),
                expected_diameters,
                strict=True,
            )
        )
        assert all(
            (f["normal_dot_radial"] > 0) == (abs(f["diameter_mm"] - 12) < NUMERICAL_MM)
            for f in coaxial
        )
        candidates = []
        for occurrence in valves:
            # F002 de cada componente de válvula es un tramo de vástago Ø3,5.
            stem_face = occurrence.component.bRepBodies.item(0).faces.item(2)
            stem = stem_face.createForAssemblyContext(occurrence).geometry
            angle = math.degrees(
                math.acos(min(1, abs(geometry.axis.dotProduct(stem.axis))))
            )
            separation = (
                stem.origin.vectorTo(geometry.origin).crossProduct(geometry.axis).length
                * 10
            )
            candidates.append(
                {
                    "occurrence": occurrence.name,
                    "component": occurrence.component.name,
                    "stem_native_face_index": 2,
                    "stem_face_token": stem_face.entityToken,
                    "stem_diameter_mm": stem.radius * 20,
                    "axis_distance_mm": separation,
                    "axis_angle_deg": angle,
                    "stem_axis_assembly": stem.axis.asArray(),
                    "stem_origin_assembly_mm": xyz(stem.origin),
                }
            )
        match = min(candidates, key=lambda r: r["axis_distance_mm"])
        assert match["axis_distance_mm"] < NUMERICAL_MM
        assert match["axis_angle_deg"] < 1e-5
        matches.append(
            {
                "body_face": f"F{index:03d}",
                "body_face_token": native.entityToken,
                "body_diameter_mm": geometry.radius * 20,
                "body_axis_assembly": geometry.axis.asArray(),
                "body_origin_assembly_mm": xyz(geometry.origin),
                "coaxial_body_cylinders": coaxial,
                "valve": match,
                "nominal_diametral_difference_mm": geometry.radius * 20
                - match["stem_diameter_mm"],
            }
        )
    assert len({m["valve"]["occurrence"] for m in matches}) == 8
    return {
        "coordinate_system": "Comparación mediante proxies en el mismo contexto de ensamblaje; los índices Fxxx pertenecen al cuerpo nativo de culata.",
        "matches": matches,
        "assembly_component_names": sorted({o.component.name for o in occurrences}),
        "interpretation": "Los ocho tramos interiores Ø3,5 coinciden nominalmente con los ejes y diámetros de ocho vástagos del ensamblaje. Cada eje tiene además una superficie exterior Ø12 y una interior Ø30 (escape) o Ø34 (admisión). El Ø12 es exterior de saliente, no agujero de guía; no se acreditan alojamientos de entrega para insertos concretos.",
        "limits": [
            "La coincidencia de ejes y diámetros no es una comprobación de holgura física ni de interferencias en todo el conjunto.",
            "No se han dimensionado guías ni asientos; la ausencia de un componente nombrado no prueba por sí sola su ausencia geométrica.",
            "No se valida la compatibilidad del conjunto ni se asignan funciones a todos los circuitos de culata.",
        ],
    }


def run(_context: str):
    app = adsk.core.Application.get()
    sources = [
        "results/definicion-piezas/ciguenal-fusion.json",
        "results/definicion-piezas/culata-fusion.json",
    ]
    gd, _, gb = checked_body(app, "Ciguenal v1", "Ciguenal v1", sources[0])
    hd, design, hb = checked_body(app, "Culata v2", "Culata", sources[1])
    before = {d.name: d.isModified for d in (gd, hd)}
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "fusion_version": app.version,
        "estado": "Inspección geométrica de interfaces; no modifica ni guarda documentos.",
        "documents": [
            {
                "name": d.name,
                "datafile_id": d.dataFile.id,
                "version": d.dataFile.versionNumber,
            }
            for d in (gd, hd)
        ],
        "numerical_comparison_mm": NUMERICAL_MM,
        "axis_comparison_mm": AXIS_COMPARISON_MM,
        "numerical_limit": "Umbral de comparación computacional, no tolerancia de fabricación ni certificado de identidad topológica.",
        "ciguenal": crankshaft_channels(gb),
        "culata": head_valves(design, hb),
        "document_modified_before": before,
        "document_modified_after": {d.name: d.isModified for d in (gd, hd)},
    }
    assert result["document_modified_after"] == before
    paths = sources + ["scripts/fusion_interfaces_piezas.py"]
    result["huellas_sha256"] = {
        p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths
    }
    out = ROOT / "results/definicion-piezas/interfaces-fusion.json"
    out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "resultado": str(out.relative_to(ROOT)),
                "conductos_ciguenal": result["ciguenal"]["connected_wall_groups"],
                "coincidencias_culata_vastagos": len(result["culata"]["matches"]),
                "documentos_sin_cambio_de_estado": True,
            },
            ensure_ascii=False,
        )
    )
