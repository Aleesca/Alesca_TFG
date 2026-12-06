"""Lectura en Fusion MCP: identidad de caras y geometría exterior relevante.

Ejecutar el contenido con fusion_mcp_execute, featureType=script y readOnly=true.
El texto JSON emitido se incorpora con registrar_inspeccion_ciguenal.py.
Las distancias internas de Fusion se convierten de cm a mm.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
sys.path.insert(0, str(ROOT))
from scripts.almacen_datos import digest, load

SOURCE = "data/definicion-piezas/resultados/ciguenal-fusion.json"
SHOULDERS = [
    94,
    100,
    102,
    108,
    110,
    122,
    124,
    136,
    138,
    144,
    146,
    152,
    154,
    160,
    162,
    165,
    173,
]
FILLETS = [
    96,
    101,
    104,
    109,
    112,
    123,
    126,
    137,
    140,
    145,
    148,
    153,
    156,
    161,
    164,
    166,
    175,
]
IMPORTANT = sorted(
    set(
        [
            0,
            1,
            2,
            3,
            *range(4, 13),
            67,
            68,
            69,
            95,
            103,
            111,
            125,
            139,
            147,
            155,
            163,
            170,
            174,
        ]
        + SHOULDERS
        + FILLETS
    )
)


def run(_context):
    """Contrasta la identidad del cuerpo activo y vuelca su inventario de caras."""
    expected = load(ROOT / SOURCE, pointer="/faces")
    app = adsk.core.Application.get()
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(app.activeProduct)
    body = design.rootComponent.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"
    assert body.faces.count == len(expected) == 176
    faces = [body.faces.item(i) for i in range(body.faces.count)]
    face_index = {f.tempId: i for i, f in enumerate(faces)}
    differences = []
    max_area, max_box = 0.0, 0.0
    measured = {}
    for i, (face, ref) in enumerate(zip(faces, expected, strict=False)):
        box = face.boundingBox
        points = (box.minPoint, box.maxPoint)
        bbox = [[p.x * 10, p.y * 10, p.z * 10] for p in points]
        geom = face.geometry
        typ = geom.objectType.split("::")[-1]
        area = face.area * 100
        da = abs(area - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        if typ != ref["type"] or da > 0.001 or db > 0.001:
            differences.append(
                {
                    "index": i,
                    "type": typ,
                    "expected_type": ref["type"],
                    "area_delta_mm2": da,
                    "bbox_delta_mm": db,
                }
            )
        if i not in IMPORTANT:
            continue
        row = {
            "type": typ,
            "area_mm2": area,
            "bbox_mm": bbox,
            "adjacent": sorted(
                {
                    face_index[f.tempId]
                    for e in face.edges
                    for f in e.faces
                    if f.tempId != face.tempId
                }
            ),
        }
        if typ == "Cylinder":
            row["radius_mm"] = geom.radius * 10
            row["axis_origin_mm"] = [
                geom.origin.x * 10,
                geom.origin.y * 10,
                geom.origin.z * 10,
            ]
        if typ == "Torus":
            row["major_radius_mm"] = geom.majorRadius * 10
            row["minor_radius_mm"] = geom.minorRadius * 10
        if typ == "Cone":
            row["half_angle_rad"] = geom.halfAngle
        if i == 0:
            row["loops"] = face.loops.count
            row["edges"] = [
                {
                    "type": e.geometry.objectType.split("::")[-1],
                    "length_mm": e.length * 10,
                    "radius_mm": e.geometry.radius * 10,
                }
                for e in face.edges
            ]
        measured[f"F{i:03d}"] = row
    step = ROOT / "data/cad/Ciguenal.step"
    result = {
        "source": SOURCE,
        "source_sha256": digest(ROOT / SOURCE),
        "step_sha256": hashlib.sha256(step.read_bytes()).hexdigest(),
        "document": doc.name,
        "document_id": doc.dataFile.id,
        "version": doc.dataFile.versionNumber,
        "body": body.name,
        "face_count": len(faces),
        "fusion_version": app.version,
        "comparison": {
            "area_threshold_mm2": 0.001,
            "bbox_threshold_mm": 0.001,
            "max_area_delta_mm2": max_area,
            "max_bbox_delta_mm": max_box,
            "differences": differences,
        },
        "faces": measured,
    }
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
