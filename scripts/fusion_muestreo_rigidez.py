"""Secciones reales y paredes de amarres; ejecutar con MCP Fusion, sin guardar CAD.

Las operaciones se limitan a BRep temporales y un documento auxiliar nuevo.
No sustituye un cálculo elástico, una constante de torsión ni una validación física.
"""

import hashlib
import json
import math
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
OUT = ROOT / "results/definicion-piezas/muestreo-rigidez-cad.json"
CONTACTS = ROOT / "results/definicion-piezas/estudio-fabricacion-fusion.json"
KEYS = ("xx", "yy", "zz", "xy", "yz", "xz")
PROBE_END_MM = 799
HEAD_CUTS = {
    "X": [-591.418878, -550, -450, -350, -215, -80, -59.518878],
    "Y": [-92, -80, 0, 80, 92],
    "Z": [-3, 0, 30, 40, 80.559146, 83.559146],
}
STAGE_BOXES = [
    ([-1000, -200, 0], [0, 200, 100]),
    ([-1000, -200, 0], [0, 200, 80.55914617237852]),
    ([-1000, -200, 0], [0, 90, 80.55914617237852]),
    ([-1000, -90, 0], [0, 90, 80.55914617237852]),
]


def point(values):
    return adsk.core.Point3D.create(*(v / 10 for v in values))


def vector(values):
    return adsk.core.Vector3D.create(*values)


def add(a, b, scale=1):
    return [x + scale * y for x, y in zip(a, b, strict=True)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def design_of(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))


def body_of(name, faces):
    doc = next(d for d in adsk.core.Application.get().documents if d.name == name)
    bodies = [b for c in design_of(doc).allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == faces, name
    return bodies[0]


def intersect(a, b):
    tm = adsk.fusion.TemporaryBRepManager.get()
    result = tm.copy(a)
    assert tm.booleanOperation(result, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return result


def clip(body, low, high):
    box = adsk.core.OrientedBoundingBox3D.create(
        point([(a + b) / 2 for a, b in zip(low, high, strict=True)]),
        vector([1, 0, 0]), vector([0, 1, 0]),
        *((b - a) / 10 for a, b in zip(low, high, strict=True)),
    )
    return intersect(body, adsk.fusion.TemporaryBRepManager.get().createBox(box))


def cylinder(p, n, radius, start=-1, end=PROBE_END_MM):
    return adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(
        point(add(p, n, start)), radius / 10,
        point(add(p, n, end)), radius / 10,
    )


def signature(body):
    return {
        "caras": body.faces.count, "lumps": body.lumps.count,
        "volumen_cm3": body.volume,
        "envolvente_mm": [
            [v * 10 for v in p.asArray()]
            for p in [body.boundingBox.minPoint, body.boundingBox.maxPoint]
        ],
    }


def physical(body, scratch):
    persistent = scratch.bRepBodies.add(body)
    properties = persistent.getPhysicalProperties(
        adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    )
    raw = properties.getXYZMomentsOfInertia()
    assert raw[0]
    inertia = dict(zip(KEYS, raw[1:], strict=True))
    c = list(properties.centerOfMass.asArray())
    m, rho = properties.mass, properties.density
    central = {
        "xx": inertia["xx"] - m * (c[1] ** 2 + c[2] ** 2),
        "yy": inertia["yy"] - m * (c[0] ** 2 + c[2] ** 2),
        "zz": inertia["zz"] - m * (c[0] ** 2 + c[1] ** 2),
        "xy": inertia["xy"] + m * c[0] * c[1],
        "yz": inertia["yz"] + m * c[1] * c[2],
        "xz": inertia["xz"] + m * c[0] * c[2],
    }
    out = {
        "volumen_cm3": properties.volume,
        "centro_masa_mm": [v * 10 for v in c],
        "densidad_kg_cm3": rho, "masa_kg": m,
        "inercia_origen_global_bruta_kg_cm2": inertia,
        "inercia_COM_ejes_globales_kg_cm2": central,
    }
    persistent.deleteMe()
    return out


def sample(body, axis, at, scratch, refined=False):
    index = "XYZ".index(axis)
    low, high = signature(body)["envolvente_mm"]
    low, high = [v - 100 for v in low], [v + 100 for v in high]
    low[index], high[index] = at - 1, at + 1
    cut = clip(body, low, high)
    out = {
        "eje": axis, "coordenada_mm": at, "espesor_mm": 2,
        "refinamiento_midpoint": refined, "vacio": cut.faces.count == 0,
        "caras": cut.faces.count, "lumps": cut.lumps.count,
    }
    if out["vacio"]:
        out["volumen_cm3"] = 0
        return out
    out.update(physical(cut, scratch))
    caps = []
    for coordinate in [at - 1, at + 1]:
        faces = [
            f for f in cut.faces
            if f.geometry.objectType == adsk.core.Plane.classType()
            and abs(abs(f.geometry.normal.asArray()[index]) - 1) < 1e-7
            and abs(f.geometry.origin.asArray()[index] * 10 - coordinate) < 1e-5
        ]
        caps.append({"coordenada_mm": coordinate, "caras": len(faces),
                     "area_mm2": sum(f.area * 100 for f in faces)})
    difference = abs(caps[0]["area_mm2"] - caps[1]["area_mm2"]) / max(
        caps[0]["area_mm2"], caps[1]["area_mm2"], 1e-30
    )
    out["tapas"] = {
        "inferior": caps[0], "superior": caps[1],
        "diferencia_relativa": difference, "no_prismatica": difference > 0.01,
    }
    factor = 1e5 / out["densidad_kg_cm3"] / 2
    out["geometria"] = {
        "area_media_mm2": out["volumen_cm3"] * 1000 / 2,
        "momentos_efectivos_COM_mm4": {
            k: v * factor for k, v in out["inercia_COM_ejes_globales_kg_cm2"].items()
        },
        "conversion": "A=V_cm3*1000/t_mm; Ief_mm4=I_COM_kg_cm2/rho_kg_cm3*100000/t_mm (cm5 a mm5 dividido por mm)",
        "espesor_no_resta_inercia": True,
    }
    return out


def sections(body, cuts, scratch, refine=False):
    rows = [sample(body, axis, at, scratch) for axis, values in cuts.items() for at in values]
    if refine:
        extra = []
        for a, b in pairwise(rows):
            aa = a.get("geometria", {}).get("area_media_mm2", 0)
            ab = b.get("geometria", {}).get("area_media_mm2", 0)
            if abs(aa - ab) / max(aa, ab, 1e-30) > 0.08:
                middle = (a["coordenada_mm"] + b["coordenada_mm"]) / 2
                extra.append(sample(body, "X", middle, scratch, True))
        rows += extra
    rows.sort(key=lambda row: (row["eje"], row["coordenada_mm"]))
    return {"cuerpo": signature(body), "cortes": rows}


def projected_intersection(body, probe, p, n):
    cut = intersect(body, probe)
    # Oriented boxes give actual extremal projection on n, including oblique surfaces.
    reference = [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0]
    perpendicular = add(reference, n, -dot(reference, n))
    length = math.sqrt(dot(perpendicular, perpendicular))
    perpendicular = [v / length for v in perpendicular]
    rows = []
    manager = adsk.core.Application.get().measureManager
    for lump in cut.lumps:
        box = manager.getOrientedBoundingBox(lump, vector(n), vector(perpendicular))
        center = [v * 10 for v in box.centerPoint.asArray()]
        middle = dot(add(center, p, -1), n)
        half = box.length * 5
        rows.append({
            "inicio_mm": middle - half, "fin_mm": middle + half,
            "longitud_mm": half * 2, "volumen_cm3": lump.volume,
            "caras": lump.faces.count,
        })
    rows.sort(key=lambda row: (max(row["inicio_mm"], -row["fin_mm"], 0), row["inicio_mm"]))
    first = rows[0] if rows else None
    return {
        "intervalos_lumps_mm": rows, "lumps": len(rows), "caras": cut.faces.count,
        "primer_lump": first,
        "longitud_pared_mm": first["longitud_mm"] if first else None,
        "longitud_total_proyectada_mm": sum(row["longitud_mm"] for row in rows),
        "volumen_interseccion_cm3": cut.volume if cut.faces.count else 0,
        "intervalo_sonda_mm": [-1, PROBE_END_MM],
    }


def contact(body, original, group, index, crank):
    app = adsk.core.Application.get()
    p = original["punto_mm"]
    n = [-v for v in original["normal_exterior"]]
    assert abs(dot(n, n) - 1) < 1e-8
    matches = [(i, f) for i, f in enumerate(body.faces) if f.isPointOnFace(point(p), 0.005)]
    nearest = min(
        ((app.measureManager.measureMinimumDistance(point(p), f).value * 10, i, f)
         for i, f in (matches if matches else enumerate(body.faces))), key=lambda x: x[0]
    )
    distance, face_index, face = nearest
    out = {
        "grupo": group, "indice": index, "definicion_original": original,
        "punto_superficial": distance <= 0.05,
        "distancia_superficie_mm": distance, "cara_mas_cercana_indice_0": face_index,
        "normal_interior": n, "punto_no_sustituido": True,
    }
    if out["punto_superficial"]:
        ok, param = face.evaluator.getParameterAtPoint(point(p))
        if ok:
            ok, measured = face.evaluator.getNormalAtParameter(param)
            if ok:
                exterior = list(measured.asArray())
                out["normal_exterior_medida"] = exterior
                out["producto_normal_guardada_medida"] = dot(original["normal_exterior"], exterior)
    needle, pad = cylinder(p, n, 0.5), cylinder(p, n, 6)
    out["aguja_r05"] = projected_intersection(body, needle, p, n)
    out["cilindro_D12"] = projected_intersection(body, pad, p, n)
    first = out["aguja_r05"]["primer_lump"]
    if first and first["fin_mm"] > 0:
        local = cylinder(p, n, 6, -0.001, first["fin_mm"])
        out["cilindro_D12_primera_pared"] = projected_intersection(body, local, p, n)
        out["cilindro_D12_primera_pared"]["limite"] = "Hasta fin proyectado de primera componente de aguja; el disco puede cruzar otros huecos. No es rigidez local ni área Hertz."
    zone_probe = cylinder(p, n, 6, -0.1, 0.1)
    zone_faces = []
    for i, f in matches:
        piece = intersect(f, zone_probe)
        area = sum(sf.area * 100 for sf in piece.faces)
        zone_faces.append({"cara_indice_0": i, "tipo_superficie": f.geometry.objectType,
                           "area_superficie_intersectada_mm2": area})
    line = "generatriz_en_la_cara_mm" in original
    out["zona_contacto"] = {
        "tipo": "linea_generatriz" if line else "disco_plano",
        "diametro_sonda_mm": 12, "banda_normal_mm": [-0.1, 0.1],
        "caras_intersectadas": zone_faces,
        "area_intersectada_es_patch_de_contacto": not line,
    }
    if line:
        out["zona_contacto"]["generatriz_guardada_mm"] = original["generatriz_en_la_cara_mm"]
        out["zona_contacto"]["area_patch_plano_mm2"] = None
    if crank:
        galleries = [
            (i, f) for i, f in enumerate(body.faces)
            if f.geometry.objectType == adsk.core.Cylinder.classType()
            and abs(f.geometry.radius * 20 - 5) < 1e-5
        ]
        out["galerias_D5"] = {"aplicable": bool(galleries), "caras": len(galleries)}
        if galleries:
            out["galerias_D5"]["distancia_min_punto_superficie_mm"] = min(
                app.measureManager.measureMinimumDistance(point(p), f).value * 10 for _, f in galleries
            )
            out["galerias_D5"]["distancia_min_cilindro_D12_superficie_mm"] = min(
                app.measureManager.measureMinimumDistance(pad, f).value * 10 for _, f in galleries
            )
            out["galerias_D5"]["indices_caras_0"] = [i for i, _ in galleries]
    return out


def run(_context: str):
    app = adsk.core.Application.get()
    original = [(d, d.isModified) for d in app.documents]
    tm = adsk.fusion.TemporaryBRepManager.get()
    head = tm.copy(body_of("preforma-culata-estudio cierre", 791))
    crank = tm.copy(body_of("preforma-ciguenal-estudio cierre", 133))
    crank_final = tm.copy(body_of("ciguenal-estudio cierre", 176))
    imported = next((d for d in app.documents if d.name == "Muestreo rigidez culata entrega 801"), None)
    if imported is None:
        imported = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(
            str(ROOT / "data/cad/entrega/culata-entrega.f3d")
        ))
        imported.name = "Muestreo rigidez culata entrega 801"
    head_final = tm.copy(body_of(imported.name, 801))
    scratch_doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    scratch_doc.name = "Muestreo rigidez propiedades temporal"
    scratch_design = design_of(scratch_doc)
    scratch_design.designType = adsk.fusion.DesignTypes.DirectDesignType
    scratch = scratch_design.rootComponent
    states = {"culata_preforma": head, "culata_entrega_801": head_final}
    previous = head
    for i, (low, high) in enumerate(STAGE_BOXES, 1):
        previous = clip(previous, low, high)
        states[f"culata_clip_{i}"] = previous
    states.update(ciguenal_preforma=crank, ciguenal_entrega_PCIG5C=crank_final)
    data = json.loads(CONTACTS.read_text(encoding="utf-8"))
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(), "estado": "en_curso",
        "unidades": {"longitud": "mm", "volumen": "cm3", "densidad": "kg/cm3",
                     "inercia_masica": "kg*cm2", "inercia_geometrica_efectiva": "mm4"},
        "metodo": {
            "espesor_clip_mm": 2, "margen_caja_envolvente_mm": 100,
            "precision": "VeryHighCalculationAccuracy",
            "refinamiento_ciguenal": "Un midpoint por intervalo inicial con diferencia de Amedia/max(A)>8%; no recursivo",
            "inercia_API": "Origen global; tensor con productos xy,yz,xz negativos. Traslado al COM por ejes paralelos, sin retirar espesor.",
            "calibracion_API": {"bloque_cm": [2, 4, 6], "densidad_kg_cm3": 0.00785,
                "centro_origen_inercias_kg_cm2": [1.6328, 1.256, 0.628, 0, 0, 0],
                "centro_trasladado_cm": [10, 20, 30],
                "inercias_trasladadas_kg_cm2": [491.4728, 378.056, 189.028, -75.36, -226.08, -113.04]},
            "torsion": "No se calcula constante de torsion; el momento polar no la sustituye.",
            "sonda": "Cilindro r0.5, longitud800, t=-1..799 mm desde punto por normal interior; primera componente por proximidad al punto. Proyeccion de lump, no rayo exacto.",
            "contacto_lineal": "Se conserva generatriz; area de superficie intersectada no representa patch plano ni anchura Hertz.",
            "estados_culata_clip": STAGE_BOXES,
        },
        "secciones": {}, "contactos": [],
        "limitaciones": [
            "Promedios de clips de 2 mm, no secciones infinitesimales; momentos transversales retienen contribucion de espesor.",
            "Una aguja de diametro1 mm puede salvar un hueco menor o devolver envolvente proyectada oblicua; no acredita espesor minimo global.",
            "Sonda800 mm: se registra llegada al extremo; su ausencia de truncado no elimina el efecto de radio de la aguja.",
            "Muestreo CAD nominal, sin material elastico, cargas, deformaciones ni constante de torsion.",
            "Las distancias a galerias corresponden a superficies cilindricas D5; no incluyen conos de punta u otras cavidades.",
        ],
    }
    def save():
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, body in states.items():
        cuts = {"X": sorted(set(range(-610, -109, 10)) | {-526})} if name.startswith("ciguenal") else HEAD_CUTS
        result["secciones"][name] = sections(body, cuts, scratch, name.startswith("ciguenal"))
        save()
        print("secciones", name, len(result["secciones"][name]["cortes"]))
    control = next(c for c in result["secciones"]["ciguenal_entrega_PCIG5C"]["cortes"]
                   if c["eje"] == "X" and c["coordenada_mm"] == -610)
    area_expected = math.pi * 32 ** 2
    inertia_expected = math.pi * 32 ** 4 / 4 + area_expected * 2 ** 2 / 12
    errors = [abs(control["geometria"]["area_media_mm2"] / area_expected - 1),
              abs(control["geometria"]["momentos_efectivos_COM_mm4"]["yy"] / inertia_expected - 1)]
    assert max(errors) < 1e-6, "Control independiente de unidades contra sección cilíndrica Ø64"
    result["control_analitico_cilindro_D64"] = {
        "estado": "ciguenal_entrega_PCIG5C", "x_mm": -610,
        "area_esperada_mm2": area_expected, "Iy_efectiva_esperada_mm4": inertia_expected,
        "errores_relativos_area_inercia": errors,
        "formula": "A=pi*32^2; Iy_ef=pi*32^4/4 + A*2^2/12. Retiene espesor del clip; contrasta conversión cm5/mm a mm4."
    }
    head_bodies = [head, states["culata_clip_1"], states["culata_clip_2"],
                   states["culata_clip_3"], states["culata_clip_4"], head_final]
    for family, bodies in [("amarres_culata", head_bodies), ("amarres_ciguenal", [crank, crank_final])]:
        for assembly, body in zip(data[family], bodies, strict=True):
            row = {"familia": family, "montaje": assembly["montaje"], "cuerpo": signature(body), "contactos": []}
            for group in ["contactos", "contrapuntos_apriete", "cierres_opuestos"]:
                for i, definition in enumerate(assembly.get(group, [])):
                    sampled = contact(body, definition, group, i, family == "amarres_ciguenal")
                    for key in ["aguja_r05", "cilindro_D12"]:
                        sampled[key]["alcanza_limite_sonda"] = any(
                            interval["fin_mm"] > PROBE_END_MM - 0.01 for interval in sampled[key]["intervalos_lumps_mm"]
                        )
                    row["contactos"].append(sampled)
            result["contactos"].append(row)
            save()
            print("contactos", assembly["montaje"], len(row["contactos"]))
    for doc, modified in original:
        assert doc.isModified == modified, doc.name
    result["documentos_originales_sin_cambio_isModified"] = True
    paths = ["scripts/fusion_muestreo_rigidez.py", "scripts/fusion_estudio_fabricacion.py",
             "results/definicion-piezas/estudio-fabricacion-fusion.json",
             "data/cad/entrega/culata-entrega.f3d", "data/cad/estudio/ciguenal-estudio.f3d",
             "data/cad/estudio/preforma-culata-estudio.f3d", "data/cad/estudio/preforma-ciguenal-estudio.f3d"]
    result["huellas_sha256"] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    result["estado"] = "completed"
    save()
    scratch_doc.close(False)
    print(json.dumps({"archivo": str(OUT), "secciones": sum(len(r["cortes"]) for r in result["secciones"].values()),
                      "contactos": sum(len(r["contactos"]) for r in result["contactos"])}))
