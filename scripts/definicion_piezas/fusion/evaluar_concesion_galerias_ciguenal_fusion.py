"""Evalúa en Fusion (readOnly=true) la frontera geométrica de galerías CIG-5:
1) Rechazo de la opción de dos taladros ciegos por las bocas originales (interferencia de vástago y soporte Ø16x60).
2) Verificación completa de la concesión aprobada: cuatro taladros rectos pasantes Ø5 mm sin tapones,
   desde la generatriz exterior de cada muñequilla hasta el apoyo opuesto.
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

JOURNAL_SPANS = [
    (-638.0, -566.0),  # F174
    (-486.0, -452.0),  # F155
    (-372.0, -338.0),  # F139
    (-258.0, -224.0),  # F111
    (-144.0, -78.0),  # F095
]
PIN_SPANS = [
    (-546.5, -505.5, 44.0),  # F163
    (-432.5, -391.5, -44.0),  # F147
    (-318.5, -277.5, -44.0),  # F125
    (-204.5, -163.5, 44.0),  # F103
]


def pt(p):
    """Convierte coordenadas de milímetros a un punto en las unidades de Fusion."""
    return adsk.core.Point3D.create(p[0] / 10.0, p[1] / 10.0, p[2] / 10.0)


def vec(v):
    """Construye un vector de Fusion a partir de sus tres componentes."""
    return adsk.core.Vector3D.create(v[0], v[1], v[2])


def cyl_mm(mgr, p1, p2, r_mm):
    """Crea un cilindro temporal con extremos y radio en milímetros."""
    return mgr.createCylinderOrCone(pt(p1), r_mm / 10.0, pt(p2), r_mm / 10.0)


def sleeve_mm(mgr, x1, x2, yc, zc, r_in, r_out):
    """Construye un anillo coaxial restando el cilindro interior al exterior."""
    c_out = cyl_mm(mgr, [x1, yc, zc], [x2, yc, zc], r_out)
    c_in = cyl_mm(mgr, [x1, yc, zc], [x2, yc, zc], r_in)
    assert mgr.booleanOperation(
        c_out, c_in, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )
    return c_out


def vol_inter(mgr, a, b):
    """Devuelve el volumen de intersección en mm³ o un negativo si falla."""
    t = mgr.copy(a)
    ok = mgr.booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if not ok:
        return -1.0
    return round(t.volume * 1000.0, 4) if t.lumps.count else 0.0


def run(_context):
    """Contrasta las variantes de galerías y emite las comprobaciones de la concesión."""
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
    UNION = adsk.fusion.BooleanTypes.UnionBooleanType
    DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType
    INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

    orig_copy = mgr.copy(body)

    pre_doc = app.importManager.importToNewDocument(
        app.importManager.createSTEPImportOptions(str(ROOT / STEP_PRE))
    )
    try:
        pre_root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
        pre_body = mgr.copy(pre_root.bRepBodies.item(0))

        # 1. Estado semiacabado (apoyos Ø64,8 mm, muñequillas Ø60,8 mm)
        semi_body = mgr.copy(pre_body)
        for x1, x2 in JOURNAL_SPANS:
            assert mgr.booleanOperation(
                semi_body, sleeve_mm(mgr, x1, x2, 0.0, 0.0, 32.4, 35.4), DIFF
            )
        for x1, x2, zc in PIN_SPANS:
            assert mgr.booleanOperation(
                semi_body, sleeve_mm(mgr, x1, x2, 0.0, zc, 30.4, 35.4), DIFF
            )

        # 2. Aislamiento exacto de los 4 huecos originales curvos
        diff_pre_orig = mgr.copy(pre_body)
        assert mgr.booleanOperation(diff_pre_orig, orig_copy, DIFF)
        oriented = adsk.core.OrientedBoundingBox3D.create(
            pt([-325.0, 0.0, 0.0]), vec([1, 0, 0]), vec([0, 1, 0]), 47.0, 17.0, 17.0
        )
        assert mgr.booleanOperation(diff_pre_orig, mgr.createBox(oriented), INTER)
        for x1, x2 in JOURNAL_SPANS:
            assert mgr.booleanOperation(
                diff_pre_orig,
                sleeve_mm(mgr, x1 - 1.0, x2 + 1.0, 0.0, 0.0, 32.0, 35.49),
                DIFF,
            )
        for x1, x2, zc in PIN_SPANS:
            assert mgr.booleanOperation(
                diff_pre_orig,
                sleeve_mm(mgr, x1 - 1.0, x2 + 1.0, 0.0, zc, 30.0, 35.49),
                DIFF,
            )

        void_parts = []
        for li in range(diff_pre_orig.lumps.count):
            lp = diff_pre_orig.lumps.item(li)
            vol = lp.volume * 1000.0
            if vol > 10.0:
                bb = lp.boundingBox
                void_parts.append(
                    {
                        "body": mgr.copy(lp),
                        "volume_mm3": round(vol, 4),
                        "x_mid_mm": (bb.minPoint.x + bb.maxPoint.x) * 5.0,
                    }
                )
        assert len(void_parts) == 4
        void_parts.sort(
            key=lambda r: -r["x_mid_mm"]
        )  # CIG-5-1 (-148), 2 (-269), 3 (-383), 4 (-497)

        filled_plus_orig = mgr.copy(orig_copy)
        for vp in void_parts:
            assert mgr.booleanOperation(filled_plus_orig, vp["body"], UNION)

        # 3. Rechazo de Opción A (2 taladros ciegos secantes por bocas originales)
        opt_a_seeds = [
            ("CIG-5-1", (-112.6, 0.0, 32.0), (-184.0, 0.0, 74.0), (-153.75, 0.0, 24.0)),
            (
                "CIG-5-2",
                (-241.0, 0.0, 32.0),
                (-298.0, 0.0, -14.0),
                (-267.75, 0.0, -29.0),
            ),
            (
                "CIG-5-3",
                (-355.0, 0.0, 32.0),
                (-412.0, 0.0, -14.0),
                (-381.75, 0.0, -29.0),
            ),
            ("CIG-5-4", (-469.0, 0.0, 32.0), (-526.0, 0.0, 74.0), (-495.75, 0.0, 6.0)),
        ]
        opt_a_res = []
        for nid, mj, pin, q in opt_a_seeds:
            legs = []
            for lname, mouth in [("journal", mj), ("pin", pin)]:
                dx, dz = q[0] - mouth[0], q[2] - mouth[2]
                L = math.hypot(dx, dz)
                ux, uz = dx / L, dz / L
                h_entry = cyl_mm(
                    mgr,
                    [mouth[0] - 5.0 * ux, 0.0, mouth[2] - 5.0 * uz],
                    [mouth[0] - 65.0 * ux, 0.0, mouth[2] - 65.0 * uz],
                    8.0,
                )
                overhang = 110.0
                front_b = [
                    mouth[0] - max(0.5, overhang - (L + 5.0)) * ux,
                    0.0,
                    mouth[2] - max(0.5, overhang - (L + 5.0)) * uz,
                ]
                h_bottom = cyl_mm(
                    mgr,
                    front_b,
                    [front_b[0] - 60.0 * ux, 0.0, front_b[2] - 60.0 * uz],
                    8.0,
                )
                s_check = cyl_mm(
                    mgr,
                    [mouth[0] - 3.0 * ux, 0.0, mouth[2] - 3.0 * uz],
                    [mouth[0] - 60.0 * ux, 0.0, mouth[2] - 60.0 * uz],
                    2.5,
                )
                legs.append(
                    {
                        "leg": lname,
                        "holder_entry_semi_mm3": vol_inter(mgr, h_entry, semi_body),
                        "holder_bottom_semi_mm3": vol_inter(mgr, h_bottom, semi_body),
                        "shank_ext_semi_mm3": vol_inter(mgr, s_check, semi_body),
                        "holder_entry_pre_mm3": vol_inter(mgr, h_entry, pre_body),
                    }
                )
            opt_a_res.append({"id": nid, "legs": legs})

        # 4. Concesión aprobada (Opción C: 4 taladros rectos pasantes Ø5 mm, 0 tapones)
        opt_c_specs = [
            (
                "CIG-5-1",
                (-184.0, 0.0, 74.0),
                (-112.6, 0.0, -32.0),
                103,
                95,
                44.0,
                "z=+32 -> z=-32 en F095",
            ),
            (
                "CIG-5-2",
                (-298.0, 0.0, -74.0),
                (-241.0, 0.0, 32.0),
                125,
                111,
                -44.0,
                "z=-14 -> z=-74 en F125",
            ),
            (
                "CIG-5-3",
                (-412.0, 0.0, -74.0),
                (-355.0, 0.0, 32.0),
                147,
                139,
                -44.0,
                "z=-14 -> z=-74 en F147",
            ),
            (
                "CIG-5-4",
                (-526.0, 0.0, 74.0),
                (-469.0, 0.0, -32.0),
                163,
                155,
                44.0,
                "z=+32 -> z=-32 en F155",
            ),
        ]
        opt_c_res = []
        opt_c_tools = []
        for idx, (nid, p_pin, p_jnl, fi_pin, fi_jnl, _zc_pin, boca_reloc) in enumerate(
            opt_c_specs
        ):
            vx, vz = p_jnl[0] - p_pin[0], p_jnl[2] - p_pin[2]
            L = math.hypot(vx, vz)
            ux, uz = vx / L, vz / L
            entry_angle_deg = round(math.degrees(math.acos(abs(uz))), 3)

            p_start = [p_pin[0] - 15.0 * ux, 0.0, p_pin[2] - 15.0 * uz]
            p_end = [p_jnl[0] + 15.0 * ux, 0.0, p_jnl[2] + 15.0 * uz]
            drill = cyl_mm(mgr, p_start, p_end, 2.5)
            opt_c_tools.append(drill)

            diff_orig = mgr.copy(drill)
            assert mgr.booleanOperation(diff_orig, orig_copy, DIFF)
            in_orig = mgr.copy(drill)
            assert mgr.booleanOperation(in_orig, orig_copy, INTER)

            diff_semi = mgr.copy(drill)
            assert mgr.booleanOperation(diff_semi, semi_body, DIFF)
            diff_pre = mgr.copy(drill)
            assert mgr.booleanOperation(diff_pre, pre_body, DIFF)

            touched_faces = []
            for fi in range(len(orig_faces)):
                if 70 <= fi <= 93:
                    continue
                sh = mgr.copy(orig_faces[fi])
                if (
                    mgr.booleanOperation(sh, drill, INTER)
                    and sh.faces.count
                    and sh.area * 100.0 > 0.0001
                ):
                    touched_faces.append(
                        {"face": f"F{fi:03d}", "area_mm2": round(sh.area * 100.0, 4)}
                    )

            min_ligs = []
            for fi in range(len(orig_faces)):
                if fi in (fi_pin, fi_jnl) or (70 <= fi <= 93):
                    continue
                d_mm = round(
                    app.measureManager.measureMinimumDistance(
                        in_orig, orig_faces[fi]
                    ).value
                    * 10.0,
                    4,
                )
                if d_mm < 15.0:
                    min_ligs.append({"face": f"F{fi:03d}", "dist_mm": d_mm})
            min_ligs.sort(key=lambda r: r["dist_mm"])

            sh_pin = mgr.copy(orig_faces[fi_pin])
            assert mgr.booleanOperation(sh_pin, drill, INTER)
            pin_circ_dists = [
                round(
                    app.measureManager.measureMinimumDistance(
                        sh_pin, orig_faces[fi_pin].edges.item(ei)
                    ).value
                    * 10.0,
                    4,
                )
                for ei in range(orig_faces[fi_pin].edges.count)
                if abs(
                    orig_faces[fi_pin].edges.item(ei).boundingBox.maxPoint.x
                    - orig_faces[fi_pin].edges.item(ei).boundingBox.minPoint.x
                )
                < 1e-4
            ]

            sh_jnl = mgr.copy(orig_faces[fi_jnl])
            assert mgr.booleanOperation(sh_jnl, drill, INTER)
            jnl_circ_dists = [
                round(
                    app.measureManager.measureMinimumDistance(
                        sh_jnl, orig_faces[fi_jnl].edges.item(ei)
                    ).value
                    * 10.0,
                    4,
                )
                for ei in range(orig_faces[fi_jnl].edges.count)
                if abs(
                    orig_faces[fi_jnl].edges.item(ei).boundingBox.maxPoint.x
                    - orig_faces[fi_jnl].edges.item(ei).boundingBox.minPoint.x
                )
                < 1e-4
            ]

            t_semi = (30.4 - 30.0) / abs(uz)
            h_semi_8 = cyl_mm(
                mgr,
                [p_pin[0] - (t_semi + 8.0) * ux, 0.0, p_pin[2] - (t_semi + 8.0) * uz],
                [p_pin[0] - (t_semi + 68.0) * ux, 0.0, p_pin[2] - (t_semi + 68.0) * uz],
                8.0,
            )
            h_semi_10 = cyl_mm(
                mgr,
                [p_pin[0] - (t_semi + 10.0) * ux, 0.0, p_pin[2] - (t_semi + 10.0) * uz],
                [p_pin[0] - (t_semi + 70.0) * ux, 0.0, p_pin[2] - (t_semi + 70.0) * uz],
                8.0,
            )

            hole_fin = mgr.copy(drill)
            assert mgr.booleanOperation(hole_fin, filled_plus_orig, INTER)
            orig_void_vol = void_parts[idx]["volume_mm3"]
            hole_fin_vol = round(hole_fin.volume * 1000.0, 4)
            extra_metal = round(in_orig.volume * 1000.0, 4)
            shared_void = round(hole_fin_vol - extra_metal, 4)
            old_filled = round(orig_void_vol - shared_void, 4)
            net_change = round(old_filled - extra_metal, 4)

            semi_cut = mgr.copy(drill)
            assert mgr.booleanOperation(semi_cut, semi_body, INTER)

            opt_c_res.append(
                {
                    "id": nid,
                    "pin_face": f"F{fi_pin:03d}",
                    "journal_face": f"F{fi_jnl:03d}",
                    "boca_reubicada_180_deg": boca_reloc,
                    "pin_mouth_mm": list(p_pin),
                    "journal_mouth_mm": list(p_jnl),
                    "length_between_finished_mouths_mm": round(L, 4),
                    "length_through_semi_mm": round(L + (0.4 + 0.4) / abs(uz), 4),
                    "entry_angle_from_normal_deg": entry_angle_deg,
                    "ext_lumps_orig": diff_orig.lumps.count,
                    "ext_lumps_semi": diff_semi.lumps.count,
                    "ext_lumps_pre": diff_pre.lumps.count,
                    "touched_orig_faces": touched_faces,
                    "pin_circ_edge_min_mm": min(pin_circ_dists),
                    "jnl_circ_edge_min_mm": min(jnl_circ_dists),
                    "min_ligaments_mm": min_ligs[:5],
                    "holder_16x60_at_8mm_hit_mm3": vol_inter(mgr, h_semi_8, semi_body),
                    "holder_16x60_at_10mm_hit_mm3": vol_inter(
                        mgr, h_semi_10, semi_body
                    ),
                    "semi_material_removed_mm3": round(semi_cut.volume * 1000.0, 4),
                    "orig_void_vol_mm3": orig_void_vol,
                    "hole_finished_vol_mm3": hole_fin_vol,
                    "shared_void_mm3": shared_void,
                    "old_curved_filled_mm3": old_filled,
                    "extra_metal_removed_mm3": extra_metal,
                    "net_piece_volume_change_mm3": net_change,
                }
            )

        inter_net = []
        for i in range(4):
            for j in range(i + 1, 4):
                inter_net.append(
                    {
                        "pair": [opt_c_res[i]["id"], opt_c_res[j]["id"]],
                        "overlap_mm3": vol_inter(mgr, opt_c_tools[i], opt_c_tools[j]),
                        "min_dist_mm": round(
                            app.measureManager.measureMinimumDistance(
                                opt_c_tools[i], opt_c_tools[j]
                            ).value
                            * 10.0,
                            4,
                        ),
                    }
                )

    finally:
        pre_doc.close(False)

    totals = {
        "orig_void_total_mm3": round(sum(r["orig_void_vol_mm3"] for r in opt_c_res), 4),
        "new_holes_finished_total_mm3": round(
            sum(r["hole_finished_vol_mm3"] for r in opt_c_res), 4
        ),
        "shared_void_total_mm3": round(sum(r["shared_void_mm3"] for r in opt_c_res), 4),
        "old_curved_filled_total_mm3": round(
            sum(r["old_curved_filled_mm3"] for r in opt_c_res), 4
        ),
        "extra_metal_removed_total_mm3": round(
            sum(r["extra_metal_removed_mm3"] for r in opt_c_res), 4
        ),
        "net_piece_volume_change_mm3": round(
            sum(r["net_piece_volume_change_mm3"] for r in opt_c_res), 4
        ),
        "net_piece_mass_change_g_at_7800": round(
            sum(r["net_piece_volume_change_mm3"] for r in opt_c_res) * 7.8e-3, 3
        ),
    }

    result = {
        "scope": "Verificacion BRep en Fusion (readOnly=true) de frontera de galerias CIG-5 y concesion aprobada por el usuario.",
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
        "option_a_2blind_rejected": opt_a_res,
        "option_c_4straight_approved": opt_c_res,
        "option_c_inter_network": inter_net,
        "option_c_totals": totals,
    }
    print(json.dumps(result, separators=(",", ":")))
