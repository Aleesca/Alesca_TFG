"""Comprueba en Fusion los discos documentados sobre el STEP que se ha mallado.

Ejecutar mediante fusion_mcp_execute, featureType=script. Importa el STEP a
un documento auxiliar sin guardar y solo hace booleanas en BRep temporales.
No define condiciones de contorno ni cambia el útil.
"""

import hashlib
import importlib.util
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
OUT = ROOT / "results/definicion-piezas/contactos-util-cul-02-step.json"


def check_pad(body, spec, helper):
    p, n = spec["punto_mm"], spec["normal_exterior"]
    radius = spec["diametro_contacto_mm"] / 2
    indexed = [
        (index, face)
        for index, face in enumerate(body.faces)
        if face.geometry.objectType == adsk.core.Plane.classType()
        and face.isPointOnFace(helper.point(p), 1e-6)
    ]
    matches = [face for _, face in indexed]
    normals = [helper.outward_normal(face, p) for face in matches]
    probe = helper.tool(helper.add(p, n, -0.1), helper.add(p, n, 0.1), radius)
    area = sum(
        sum(f.area for f in helper.intersect(face, probe).faces) * 100
        for face in matches
    )
    exterior = helper.tool(p, helper.add(p, n, 20), radius)
    obstruction = helper.intersect(exterior, body)
    correct_normal = any(
        normal is not None
        and sum(a * b for a, b in zip(n, normal, strict=True)) > 0.999
        for normal in normals
    )
    return {
        "punto_mm": p,
        "normal_exterior": n,
        "diametro_contacto_mm": radius * 2,
        "caras_indices_0": [index for index, _ in indexed],
        "normales_medidas": normals,
        "area_disco_mm2": math.pi * radius**2,
        "area_interseccion_caras_mm2": area,
        "caras_interferencia_exterior": obstruction.faces.count,
        "normal_correcta": correct_normal,
        "valido": bool(
            correct_normal
            and abs(area - math.pi * radius**2) < 0.001
            and obstruction.faces.count == 0
        ),
    }


def run(_context: str):
    app = adsk.core.Application.get()
    source = ROOT / "data/cad/entrega/culata-entrega.step"
    spec = importlib.util.spec_from_file_location(
        "contact_helpers_cul02", ROOT / "scripts/fusion_estudio_fabricacion.py"
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    doc = next(
        (
            d
            for d in app.documents
            if d.name == "Verificacion contactos STEP UTIL-CUL-02"
        ),
        None,
    )
    if doc is None:
        doc = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(source))
        )
    doc.name = "Verificacion contactos STEP UTIL-CUL-02"
    design = helper.design_of(doc)
    bodies = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].isSolid
    body = bodies[0]
    definition = json.loads(
        (ROOT / "data/fabricacion/rigidez-amarres.json").read_text(encoding="utf-8")
    )
    sampling = json.loads(
        (ROOT / "results/definicion-piezas/muestreo-rigidez-cad.json").read_text(
            encoding="utf-8"
        )
    )
    setup = next(
        s for s in sampling["contactos"] if s["montaje"] == "CUL guias y cajas"
    )
    pads = [
        (entry["grupo"], entry["definicion_original"]) for entry in setup["contactos"]
    ]
    geometry = definition["geometria_torsion"]
    pads += [
        ("brida_primaria", s)
        for s in geometry["bridas_primarias_culata"]["culata_entrega_801"]
    ]
    for pad in geometry["apoyos_adicionales_culata"]["culata_entrega_801"]:
        pads += [
            ("apoyo_adicional", pad),
            ("brida_coaxial_adicional", pad["brida_coaxial"]),
        ]
    contacts = [{"grupo": group, **check_pad(body, s, helper)} for group, s in pads]
    planes = []
    for index, face in enumerate(body.faces):
        if face.geometry.objectType == adsk.core.Plane.classType():
            p = face.pointOnFace
            box = face.boundingBox
            planes.append(
                {
                    "cara_indice_0": index,
                    "area_mm2": face.area * 100,
                    "punto_cara_mm": [p.x * 10, p.y * 10, p.z * 10],
                    "normal_exterior": helper.outward_normal(
                        face, [p.x * 10, p.y * 10, p.z * 10]
                    ),
                    "envolvente_mm": [
                        [box.minPoint.x * 10, box.minPoint.y * 10, box.minPoint.z * 10],
                        [box.maxPoint.x * 10, box.maxPoint.y * 10, box.maxPoint.z * 10],
                    ],
                }
            )
    paths = [
        "data/cad/entrega/culata-entrega.step",
        "data/fabricacion/rigidez-amarres.json",
        "results/definicion-piezas/muestreo-rigidez-cad.json",
        "scripts/fusion_verificar_contactos_util_cul_02.py",
        "scripts/fusion_estudio_fabricacion.py",
    ]
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "fusion_version": app.version,
        "solido": {
            "ruta": paths[0],
            "caras": body.faces.count,
            "lumps": body.lumps.count,
            "volumen_mm3": body.volume * 1000,
        },
        "montaje": setup["montaje"],
        "contactos": contacts,
        "todos_discos_validos": all(c["valido"] for c in contacts),
        "caras_planas": planes,
        "alcance": "Geometria de los discos documentados, sin cargas, apoyos numericos ni resolucion elastica. Los indices Fusion no son IDs Mechanical.",
        "huellas_sha256": {
            p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths
        },
    }
    OUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "archivo": str(OUT),
                "caras": body.faces.count,
                "discos": len(contacts),
                "invalidos": [c for c in contacts if not c["valido"]],
            },
            ensure_ascii=False,
        )
    )
    doc.close(False)
