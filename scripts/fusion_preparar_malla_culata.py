"""Reexporta exclusivamente la entrega STEP mediante MCP Fusion, sin editarla.

Ejecutar run con el MCP de Fusion. Después, comprobar los STEP en otro núcleo:
scripts/uv.ps1 run --locked --extra cad python scripts/fusion_preparar_malla_culata.py --verificar-occ
No crea una malla ni acredita aptitud para elementos finitos.
"""

import hashlib
import importlib.util
import json
import math
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
SOURCE = "data/cad/entrega/culata-entrega.step"
OUTPUT = "data/cad/estudio/culata-mallado.step"
TRACE = "results/definicion-piezas/culata-mallado-fusion.json"
EXPECTED = "cd6e6f248249a9cfacb9287cdf86386c09533cfbaabe9b075b5a4d1eb9356aa4"
CONTACTS = "results/definicion-piezas/estudio-fabricacion-fusion.json"
PADS = "data/fabricacion/rigidez-amarres.json"


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def write(data):
    (ROOT / TRACE).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def bbox(body):
    box = getattr(body, "preciseBoundingBox", body.boundingBox)
    return [[v * 10 for v in p.asArray()] for p in (box.minPoint, box.maxPoint)]


def face_signature(face, index):
    g = face.geometry
    result = {
        "indice_1": index,
        "tipo": g.objectType.split("::")[-1],
        "area_mm2": face.area * 100,
        "bbox_mm": bbox(face),
        "bucles": face.loops.count,
        "aristas_mm": sorted(e.length * 10 for e in face.edges),
    }
    if result["tipo"] == "Cylinder":
        axis = list(g.axis.asArray())
        if next(v for v in axis if abs(v) > 1e-10) < 0:
            axis = [-v for v in axis]
        origin = [v * 10 for v in g.origin.asArray()]
        along = sum(a * b for a, b in zip(origin, axis, strict=True))
        result["cilindro"] = {
            "radio_mm": g.radius * 10,
            "eje": axis,
            "pie_eje_mm": [o - along * a for o, a in zip(origin, axis, strict=True)],
        }
    return result


def signature(body):
    import adsk.fusion

    pp = body.getPhysicalProperties(
        adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    )
    return {
        "solido": body.isSolid,
        "lumps": body.lumps.count,
        "shells": body.shells.count,
        "caras": body.faces.count,
        "aristas": body.edges.count,
        "vertices": body.vertices.count,
        "volumen_mm3": pp.volume * 1000,
        "exactitud_propiedades": "VeryHighCalculationAccuracy",
        "area_mm2": pp.area * 100,
        "envolvente_mm": bbox(body),
        "revision_cuerpo": body.revisionId,
        "tipos_caras": dict(
            Counter(f.geometry.objectType.split("::")[-1] for f in body.faces)
        ),
    }


def face_error(a, b):
    if (a["tipo"], a["bucles"], len(a["aristas_mm"])) != (
        b["tipo"],
        b["bucles"],
        len(b["aristas_mm"]),
    ):
        return math.inf
    errors = [abs(a["area_mm2"] - b["area_mm2"]) / 1e-5]
    errors += [
        abs(x - y) / 1e-3 for x, y in zip(a["aristas_mm"], b["aristas_mm"], strict=True)
    ]
    errors += [
        abs(x - y) / 1e-3
        for u, v in zip(a["bbox_mm"], b["bbox_mm"], strict=True)
        for x, y in zip(u, v, strict=True)
    ]
    if "cilindro" in a:
        ca, cb = a["cilindro"], b["cilindro"]
        errors.append(abs(ca["radio_mm"] - cb["radio_mm"]) / 1e-6)
        errors += [
            abs(x - y) / tol
            for key, tol in [("eje", 1e-10), ("pie_eje_mm", 1e-6)]
            for x, y in zip(ca[key], cb[key], strict=True)
        ]
    return max(errors)


def compare_faces(left, right):
    assert len(left) == len(right)
    remaining = {r["indice_1"]: r for r in right}
    pairs = []
    for a in left:
        b = min(remaining.values(), key=lambda item: face_error(a, item))
        error = face_error(a, b)
        assert error <= 1, (a["indice_1"], b["indice_1"], error)
        pairs.append(
            {
                "original_1": a["indice_1"],
                "reexportada_1": b["indice_1"],
                "max_error_normalizado": error,
                "diferencia_area_mm2": abs(a["area_mm2"] - b["area_mm2"]),
                "max_diferencia_aristas_mm": max(
                    abs(x - y)
                    for x, y in zip(a["aristas_mm"], b["aristas_mm"], strict=True)
                ),
                "max_diferencia_bbox_mm": max(
                    abs(x - y)
                    for p, q in zip(a["bbox_mm"], b["bbox_mm"], strict=True)
                    for x, y in zip(p, q, strict=True)
                ),
            }
        )
        del remaining[b["indice_1"]]
    return pairs


def check_contacts(body):
    spec = importlib.util.spec_from_file_location(
        "contactos_mallado", ROOT / "scripts/fusion_estudio_fabricacion.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    setup = next(
        row
        for row in load(CONTACTS)["amarres_culata"]
        if row["montaje"] == "CUL guias y cajas"
    )
    rows = [
        row
        for key in ["contactos", "contrapuntos_apriete", "cierres_opuestos"]
        for row in setup.get(key, [])
    ]
    extra = load(PADS)["geometria_torsion"]["apoyos_adicionales_culata"][
        "culata_entrega_801"
    ]
    rows += [item for row in extra for item in [row, row["brida_coaxial"]]]
    return [
        module.planar_contact(
            body,
            row["punto_mm"],
            row["normal_exterior"],
            row["diametro_contacto_mm"] / 2,
        )
        for row in rows
    ]


def run(_context: str):
    import adsk.core
    import adsk.fusion

    assert digest(SOURCE) == EXPECTED, (
        "La entrega ha cambiado; revisar antes de ejecutar"
    )
    app = adsk.core.Application.get()
    previous = app.activeDocument
    doc = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / SOURCE))
    )
    doc.name = "Entrega original - reexportacion para mallado"
    d = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [b for c in d.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1
    original = bodies[0]
    assert (
        original.isSolid and original.faces.count == 801 and original.lumps.count == 1
    )
    before = signature(original)
    faces_before = [face_signature(f, i + 1) for i, f in enumerate(original.faces)]
    assert d.exportManager.execute(
        d.exportManager.createSTEPExportOptions(str(ROOT / OUTPUT), d.rootComponent)
    )
    back = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / OUTPUT))
    )
    back.name = "Reimportacion STEP culata-mallado"
    bd = adsk.fusion.Design.cast(back.products.itemByProductType("DesignProductType"))
    out_bodies = [b for c in bd.allComponents for b in c.bRepBodies]
    assert len(out_bodies) == 1
    candidate = out_bodies[0]
    after = signature(candidate)
    assert after["solido"] and after["lumps"] == 1
    faces_after = [face_signature(f, i + 1) for i, f in enumerate(candidate.faces)]
    pairs = compare_faces(faces_before, faces_after)
    differences = []
    temp = adsk.fusion.TemporaryBRepManager.get()
    for name, target, tool in [
        ("original_menos_reexportada", original, candidate),
        ("reexportada_menos_original", candidate, original),
    ]:
        result = temp.copy(target)
        ok = temp.booleanOperation(
            result, tool, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        row = {
            "operacion": name,
            "correcta": ok,
            "caras_residuo": result.faces.count,
            "volumen_residuo_mm3": result.volume * 1000,
        }
        differences.append(row)
        assert ok and result.faces.count == 0, row
    volume_error = abs(after["volumen_mm3"] - before["volumen_mm3"])
    bbox_error = max(
        abs(x - y)
        for a, b in zip(before["envolvente_mm"], after["envolvente_mm"], strict=True)
        for x, y in zip(a, b, strict=True)
    )
    assert volume_error < 1e-3 and bbox_error < 1e-6
    contacts = {
        "original": check_contacts(original),
        "reexportada": check_contacts(candidate),
    }
    assert digest(SOURCE) == EXPECTED
    data = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "estado": "equivalente_en_fusion_mallabilidad_no_demostrada",
        "fusion_version": app.version,
        "metodo": "Importar STEP original en documento nuevo, exportar STEP sin operaciones geométricas y reimportar; sin guardado en nube ni edición de entrega o CUL-E-02.",
        "archivos": {
            p: digest(p)
            for p in [
                SOURCE,
                OUTPUT,
                CONTACTS,
                PADS,
                "scripts/fusion_estudio_fabricacion.py",
                "scripts/fusion_preparar_malla_culata.py",
            ]
        },
        "original_importada": before,
        "reexportada_reimportada": after,
        "diferencias_booleanas_fusion": differences,
        "diferencia_volumen_mm3": volume_error,
        "max_diferencia_envolvente_mm": bbox_error,
        "correspondencia_caras": pairs,
        "umbrales_correspondencia_caras": {
            "area_mm2": 1e-5,
            "longitud_arista_y_bbox_mm": 1e-3,
            "radio_y_pie_eje_cilindro_mm": 1e-6,
            "direccion_eje": 1e-10,
            "nota": "Umbrales de correspondencia topológica, no tolerancias de diseño. La equivalencia volumétrica exige diferencias booleanas vacías en ambos sentidos.",
        },
        "caras_original": faces_before,
        "caras_reexportada": faces_after,
        "contactos_recomprobados": contacts,
        "limites": [
            "La equivalencia se evalúa a la tolerancia del núcleo; las importaciones pueden aplicar healing del traductor.",
            "Se conservan las 801 caras, sus tipos, bucles, áreas, envolventes y longitudes de arista; se comparan además ejes y radios de todos los cilindros.",
            "No se han simplificado ni tapado galerías ni cambiado cotas. No se acredita mejora para mallado ni tetraedros válidos.",
            "Los índices Fusion no identifican por sí mismos las superficies de Gmsh.",
        ],
    }
    write(data)
    previous.activate()
    print(
        json.dumps(
            {
                "estado": data["estado"],
                "caras": after["caras"],
                "booleanas": differences,
                "contactos_por_modelo": len(contacts["original"]),
                "traza": TRACE,
                "step_sha256": digest(OUTPUT),
            }
        )
    )


def verify_occ():
    """Verifica los archivos STEP, no copias previamente curadas por Fusion."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRep import BRep_Tool
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS

    data = load(TRACE)
    for path, expected in data["archivos"].items():
        assert digest(path) == expected, path

    def items(shape, kind):
        it = TopExp_Explorer(shape, kind)
        result = []
        while it.More():
            result.append(it.Current())
            it.Next()
        return result

    def volume(shape):
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, props)
        return props.Mass()

    def info(shape):
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(shape, box, False, False)
        faces = items(shape, TopAbs_FACE)
        return {
            "solidos": len(items(shape, TopAbs_SOLID)),
            "caras": len(faces),
            "valido_estandar": BRepCheck_Analyzer(shape).IsValid(),
            "valido_exacto": BRepCheck_Analyzer(shape, True, False, True).IsValid(),
            "volumen_mm3": volume(shape),
            "envolvente_mm": [
                list(box.CornerMin().Coord()),
                list(box.CornerMax().Coord()),
            ],
            "max_tolerancia_cara_mm": max(
                BRep_Tool.Tolerance_s(TopoDS.Face(f)) for f in faces
            ),
            "aristas_degeneradas_referencias": sum(
                BRep_Tool.Degenerated_s(TopoDS.Edge(e))
                for e in items(shape, TopAbs_EDGE)
            ),
        }

    shapes, summaries = [], []
    for path in [SOURCE, OUTPUT]:
        reader = STEPControl_Reader()
        assert reader.ReadFile(str(ROOT / path)) == IFSelect_RetDone
        assert reader.TransferRoots() == 1
        shape = reader.OneShape()
        shapes.append(shape)
        summaries.append(info(shape))
    differences = []
    for i, j in [(0, 1), (1, 0)]:
        cut = BRepAlgoAPI_Cut(shapes[i], shapes[j])
        assert cut.IsDone()
        result = cut.Shape()
        differences.append(
            {
                "sentido": f"{i}_menos_{j}",
                "operacion_correcta": True,
                "caras_residuo": len(items(result, TopAbs_FACE)),
                "volumen_residuo_mm3": volume(result),
            }
        )
    valid = all(s["valido_exacto"] and s["solidos"] == 1 for s in summaries)
    equivalent = all(d["caras_residuo"] == 0 for d in differences)
    data["verificacion_archivos_opencascade"] = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "orden_archivos": [SOURCE, OUTPUT],
        "resumenes": summaries,
        "diferencias_booleanas": differences,
        "ambos_validos_exactos": valid,
        "ambas_diferencias_vacias": equivalent,
    }
    data["estado"] = (
        "equivalente_en_dos_nucleos_mallabilidad_no_demostrada"
        if valid and equivalent
        else "equivalencia_no_acreditada_en_opencascade"
    )
    write(data)
    print(
        json.dumps(
            {
                "estado": data["estado"],
                "occ": data["verificacion_archivos_opencascade"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    import sys

    if "--verificar-occ" in sys.argv:
        verify_occ()
