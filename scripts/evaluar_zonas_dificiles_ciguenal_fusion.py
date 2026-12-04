"""Comprueba en Fusion (readOnly=true) los puntos difíciles (Intención 3 y 5):
- Espesor normal de preforma en los 17 acuerdos R1,5 y 17 collares Ø71 mm.
- Diámetros de volteo de la preforma alrededor del eje principal y ambos ejes de muñequilla.
- Acceso al rincón vivo nariz F068-F069 en preforma y estado previo al acabado.
- Corredor entre contrapesos para las 4 muñequillas (34 mm) y los 5 apoyos (30/60 mm),
  además de interferencia de muela CBN Ø500 mm en apoyos y muñequillas.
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
STEP_ORIG = "data/cad/Ciguenal.step"
STEP_PRE = "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"

INNER_FILLETS = [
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
COLLAR_LANDS = [
    20,
    21,
    36,
    37,
    58,
    59,
    98,
    105,
    114,
    118,
    130,
    133,
    142,
    149,
    158,
    167,
    171,
]

JOURNAL_SPANS = [
    ("F174", -638.0, -566.0, -602.0, 60.0),
    ("F155", -486.0, -452.0, -469.0, 30.0),
    ("F139", -372.0, -338.0, -355.0, 30.0),
    ("F111", -258.0, -224.0, -241.0, 30.0),
    ("F095", -144.0, -78.0, -110.25, 60.0),
]
PIN_SPANS = [
    ("F163", -546.5, -505.5, -526.0, 44.0),
    ("F147", -432.5, -391.5, -412.0, -44.0),
    ("F125", -318.5, -277.5, -298.0, -44.0),
    ("F103", -204.5, -163.5, -184.0, 44.0),
]


def pt(p):
    """Convierte coordenadas de milímetros a un punto en las unidades de Fusion."""
    return adsk.core.Point3D.create(p[0] / 10.0, p[1] / 10.0, p[2] / 10.0)


def cyl_mm(mgr, p1, p2, r_mm):
    """Crea un cilindro temporal entre dos puntos con radio en milímetros."""
    return mgr.createCylinderOrCone(pt(p1), r_mm / 10.0, pt(p2), r_mm / 10.0)


def sleeve_mm(mgr, x1, x2, yc, zc, r_in, r_out):
    """Construye una envolvente anular coaxial mediante una diferencia booleana."""
    c_out = cyl_mm(mgr, [x1, yc, zc], [x2, yc, zc], r_out)
    c_in = cyl_mm(mgr, [x1, yc, zc], [x2, yc, zc], r_in)
    assert mgr.booleanOperation(
        c_out, c_in, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )
    return c_out


def vol_inter(mgr, a, b):
    """Mide la intersección en mm³ y devuelve un negativo si falla la operación."""
    t = mgr.copy(a)
    ok = mgr.booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if not ok:
        return -1.0
    return round(t.volume * 1000.0, 4) if t.lumps.count else 0.0


def max_radius_around_axis(body, yc_mm, zc_mm):
    """Busca el vértice de mayor radio respecto a un eje paralelo a X."""
    max_r = 0.0
    worst_pt = None
    for i in range(body.vertices.count):
        p = body.vertices.item(i).geometry
        r = math.hypot(p.y * 10.0 - yc_mm, p.z * 10.0 - zc_mm)
        if r > max_r:
            max_r = r
            worst_pt = [
                round(p.x * 10.0, 3),
                round(p.y * 10.0, 3),
                round(p.z * 10.0, 3),
            ]
    for fi in range(body.faces.count):
        f = body.faces.item(fi)
        ev = f.evaluator
        pr = ev.parametricRange()
        for iu in (0.0, 0.25, 0.5, 0.75, 1.0):
            for iv in (0.0, 0.25, 0.5, 0.75, 1.0):
                uv = adsk.core.Point2D.create(
                    pr.minPoint.x + iu * (pr.maxPoint.x - pr.minPoint.x),
                    pr.minPoint.y + iv * (pr.maxPoint.y - pr.minPoint.y),
                )
                ok, p = ev.getPointAtParameter(uv)
                if ok and ev.isParameterOnFace(uv):
                    r = math.hypot(p.y * 10.0 - yc_mm, p.z * 10.0 - zc_mm)
                    if r > max_r:
                        max_r = r
                        worst_pt = [
                            round(p.x * 10.0, 3),
                            round(p.y * 10.0, 3),
                            round(p.z * 10.0, 3),
                        ]
    return round(max_r, 4), worst_pt


def sample_normal_stock(mgr, app, face, pre_body):
    """Muestrea la reserva en normales de la cara y devuelve sus extremos."""
    ev = face.evaluator
    pr = ev.parametricRange()
    dists = []
    for iu in (0.2, 0.5, 0.8):
        for iv in (0.2, 0.5, 0.8):
            uv = adsk.core.Point2D.create(
                pr.minPoint.x + iu * (pr.maxPoint.x - pr.minPoint.x),
                pr.minPoint.y + iv * (pr.maxPoint.y - pr.minPoint.y),
            )
            if not ev.isParameterOnFace(uv):
                continue
            ok1, p = ev.getPointAtParameter(uv)
            ok2, n = ev.getNormalAtParameter(uv)
            if not (ok1 and ok2):
                continue
            p_end = adsk.core.Point3D.create(
                p.x + n.x * 1.5, p.y + n.y * 1.5, p.z + n.z * 1.5
            )
            ray = mgr.createCylinderOrCone(p, 0.002, p_end, 0.002)
            assert mgr.booleanOperation(
                ray, pre_body, adsk.fusion.BooleanTypes.IntersectionBooleanType
            )
            if not ray.lumps.count:
                dists.append(0.0)
                continue
            lp_min = min(
                (ray.lumps.item(k) for k in range(ray.lumps.count)),
                key=lambda lp: app.measureManager.measureMinimumDistance(p, lp).value,
            )
            d_near = app.measureManager.measureMinimumDistance(p, lp_min).value * 10.0
            if d_near > 0.05:
                dists.append(0.0)
                continue
            max_d = 0.0
            for vi in range(lp_min.vertices.count):
                d = p.distanceTo(lp_min.vertices.item(vi).geometry) * 10.0
                max_d = max(max_d, d)
            dists.append(round(max_d, 4))
    return {"samples": len(dists), "min_mm": min(dists), "max_mm": max(dists)}


def run(_context):
    """Emite los cribados de acceso y reserva de las zonas difíciles del cigüeñal."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(app.activeProduct)
    body = design.rootComponent.bRepBodies.item(0)
    assert doc.dataFile.id == "urn:adsk.wipprod:dm.lineage:gbxOKw3WQQ6zH6kUEYDjsg"
    assert doc.dataFile.versionNumber == 1 and body.name == "Cuerpo1"

    refs = load(ROOT / SOURCE, pointer="/faces")
    assert len(refs) == body.faces.count == 176
    orig_faces = [body.faces.item(i) for i in range(body.faces.count)]
    max_area, max_box = 0.0, 0.0
    for face, ref in zip(orig_faces, refs, strict=False):
        box = face.boundingBox
        bbox = [
            [p.x * 10.0, p.y * 10.0, p.z * 10.0] for p in (box.minPoint, box.maxPoint)
        ]
        da = abs(face.area * 100.0 - ref["area_mm2"])
        db = max(
            abs(bbox[j][k] - ref["bbox_mm"][j][k]) for j in range(2) for k in range(3)
        )
        max_area, max_box = max(max_area, da), max(max_box, db)
        assert face.geometry.objectType.split("::")[-1] == ref["type"]
        assert da <= 0.001 and db <= 0.001

    mgr = adsk.fusion.TemporaryBRepManager.get()
    DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
    orig_copy = mgr.copy(body)

    pre_doc = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / STEP_PRE))
    )
    try:
        pre_root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        pre_body = mgr.copy(pre_root.bRepBodies.item(0))

        # 1. Muestreo normal en 17 acuerdos R1,5 y 17 collares Ø71
        fillets_stock = [
            {
                "face": f"F{fi:03d}",
                **sample_normal_stock(mgr, app, orig_faces[fi], pre_body),
            }
            for fi in INNER_FILLETS
        ]
        collars_stock = [
            {
                "face": f"F{fi:03d}",
                **sample_normal_stock(mgr, app, orig_faces[fi], pre_body),
            }
            for fi in COLLAR_LANDS
        ]

        # 2. Volteo de preforma
        r_main, pt_main = max_radius_around_axis(pre_body, 0.0, 0.0)
        r_pin_pos, pt_pin_pos = max_radius_around_axis(pre_body, 0.0, 44.0)
        r_pin_neg, pt_pin_neg = max_radius_around_axis(pre_body, 0.0, -44.0)

        # 3. Estado semiacabado (apoyos Ø64,8, muñequillas Ø60,8)
        semi_body = mgr.copy(pre_body)
        for _, x1, x2, _, _ in JOURNAL_SPANS:
            assert mgr.booleanOperation(
                semi_body, sleeve_mm(mgr, x1, x2, 0.0, 0.0, 32.4, 35.4), DIFF
            )
        for _, x1, x2, _, zc in PIN_SPANS:
            assert mgr.booleanOperation(
                semi_body, sleeve_mm(mgr, x1, x2, 0.0, zc, 30.4, 35.4), DIFF
            )

        # 4. Rincón vivo nariz F068-F069 (sólido de revolución de inserto y soporte alrededor de X)
        insert_rev = sleeve_mm(mgr, -76.0, -73.0, 0.0, 0.0, 16.0, 19.0)
        holder_rev = sleeve_mm(mgr, -76.0, -73.0, 0.0, 0.0, 19.0, 29.0)
        pre_finish_r18 = mgr.copy(semi_body)
        assert mgr.booleanOperation(
            pre_finish_r18, sleeve_mm(mgr, -75.8, 73.5, 0.0, 0.0, 16.3, 20.0), DIFF
        )
        assert mgr.booleanOperation(
            pre_finish_r18, sleeve_mm(mgr, -76.0, -75.0, 0.0, 0.0, 18.0, 30.0), DIFF
        )
        nose_checks = {
            "preform_insert_rev_hit_mm3": vol_inter(mgr, insert_rev, pre_body),
            "preform_holder_rev_hit_mm3": vol_inter(mgr, holder_rev, pre_body),
            "prefinish_r18_insert_rev_hit_mm3": vol_inter(
                mgr, insert_rev, pre_finish_r18
            ),
            "prefinish_r18_holder_rev_hit_mm3": vol_inter(
                mgr, holder_rev, pre_finish_r18
            ),
            "finished_insert_rev_hit_mm3": vol_inter(mgr, insert_rev, orig_copy),
            "finished_holder_rev_hit_mm3": vol_inter(mgr, holder_rev, orig_copy),
            "r_eps_0_20_residual_vol_mm3": round(
                2.0 * math.pi * 16.0 * (1.0 - math.pi / 4.0) * 0.2**2, 4
            ),
        }

        # 5. Corredores en todas las muñequillas y apoyos
        pin_corridors = []
        for label, _x1, _x2, xc, zc in PIN_SPANS:
            disc = sleeve_mm(mgr, xc - 17.0, xc + 17.0, 0.0, zc, 30.4, 130.0)
            pin_corridors.append(
                {
                    "face": label,
                    "xc_mm": xc,
                    "zc_mm": zc,
                    "disc_width_mm": 34.0,
                    "preform_hit_mm3": vol_inter(mgr, disc, pre_body),
                    "semi_hit_mm3": vol_inter(mgr, disc, semi_body),
                }
            )

        jnl_corridors = []
        for label, _x1, _x2, xc, w in JOURNAL_SPANS:
            disc = sleeve_mm(mgr, xc - w / 2.0, xc + w / 2.0, 0.0, 0.0, 32.4, 100.0)
            jnl_corridors.append(
                {
                    "face": label,
                    "xc_mm": xc,
                    "disc_width_mm": w,
                    "preform_hit_mm3": vol_inter(mgr, disc, pre_body),
                    "semi_hit_mm3": vol_inter(mgr, disc, semi_body),
                }
            )

        # 6. Muela CBN Ø500 mm (con guarda vs esquina viva sin radio R1,5)
        wheel_j3_308_pz = cyl_mm(
            mgr, [-355.0 - 15.4, 0.0, 282.0], [-355.0 + 15.4, 0.0, 282.0], 250.0
        )
        wheel_j3_338_pz = cyl_mm(
            mgr, [-355.0 - 16.9, 0.0, 282.0], [-355.0 + 16.9, 0.0, 282.0], 250.0
        )
        wheel_j3_338_py = cyl_mm(
            mgr, [-355.0 - 16.9, 282.0, 0.0], [-355.0 + 16.9, 282.0, 0.0], 250.0
        )
        wheel_p1_378_pz = cyl_mm(
            mgr, [-184.0 - 18.9, 0.0, 324.0], [-184.0 + 18.9, 0.0, 324.0], 250.0
        )
        wheel_p1_408_pz = cyl_mm(
            mgr, [-184.0 - 20.4, 0.0, 324.0], [-184.0 + 20.4, 0.0, 324.0], 250.0
        )
        wheel_p1_378_nz = cyl_mm(
            mgr, [-184.0 - 18.9, 0.0, -236.0], [-184.0 + 18.9, 0.0, -236.0], 250.0
        )

        cbn_checks = {
            "wheel_500_j3_w30_8_pz_orig_mm3": vol_inter(
                mgr, wheel_j3_308_pz, orig_copy
            ),
            "wheel_500_j3_w33_8_pz_orig_mm3": vol_inter(
                mgr, wheel_j3_338_pz, orig_copy
            ),
            "wheel_500_j3_w33_8_py_orig_mm3": vol_inter(
                mgr, wheel_j3_338_py, orig_copy
            ),
            "wheel_500_j3_w33_8_pz_semi_mm3": vol_inter(
                mgr, wheel_j3_338_pz, semi_body
            ),
            "wheel_500_p1_w37_8_pz_orig_mm3": vol_inter(
                mgr, wheel_p1_378_pz, orig_copy
            ),
            "wheel_500_p1_w40_8_pz_orig_mm3": vol_inter(
                mgr, wheel_p1_408_pz, orig_copy
            ),
            "wheel_500_p1_w37_8_nz_orig_mm3": vol_inter(
                mgr, wheel_p1_378_nz, orig_copy
            ),
        }

    finally:
        pre_doc.close(False)

    result = {
        "scope": "Comprobacion BRep en Fusion (readOnly=true) de reservas en acuerdos/collares, volteo, rincon nariz F068-F069, corredores y muela CBN.",
        "document_id": doc.dataFile.id,
        "version": doc.dataFile.versionNumber,
        "body": body.name,
        "fusion_version": app.version,
        "face_count": len(refs),
        "identity_max_area_delta_mm2": max_area,
        "identity_max_bbox_delta_mm": max_box,
        "source": SOURCE,
        "source_sha256": digest(ROOT / SOURCE),
        "step_orig_sha256": hashlib.sha256((ROOT / STEP_ORIG).read_bytes()).hexdigest(),
        "step_pre_sha256": hashlib.sha256((ROOT / STEP_PRE).read_bytes()).hexdigest(),
        "inner_fillets_R1_5_stock": fillets_stock,
        "collars_phi71_stock": collars_stock,
        "swing_preform_mm": {
            "main_axis_max_r_mm": r_main,
            "main_axis_diam_mm": round(2.0 * r_main, 4),
            "main_axis_worst_pt": pt_main,
            "pin_pos44_max_r_mm": r_pin_pos,
            "pin_pos44_diam_mm": round(2.0 * r_pin_pos, 4),
            "pin_pos44_worst_pt": pt_pin_pos,
            "pin_neg44_max_r_mm": r_pin_neg,
            "pin_neg44_diam_mm": round(2.0 * r_pin_neg, 4),
            "pin_neg44_worst_pt": pt_pin_neg,
        },
        "nose_corner_F068_F069": nose_checks,
        "crankpin_corridors_34mm": pin_corridors,
        "journal_corridors": jnl_corridors,
        "cbn_wheel_500mm_checks": cbn_checks,
    }
    print(json.dumps(result, separators=(",", ":")))
