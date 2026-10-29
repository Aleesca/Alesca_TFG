"""Materializa la OPCIÓN de equilibrado CAD sin cambiar el diseño vigente.

Exporta una propuesta separada con cuatro bolsillos: uno en el primer plano
y tres en el segundo. La ampliación de dos a tres requiere decisión del
usuario. No es autorización de mecanizado ni validación de fatiga.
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
CAD = "data/cad/estudio/ciguenal-estudio.f3d"
PROPOSAL = "data/fabricacion/correccion-equilibrado-nominal.json"
MEASURED = "data/fabricacion/conductos-y-equilibrado-nominal.json"
OUT = ROOT / "data/fabricacion/equilibrado-propuesta-fusion.json"
EXPORT = ROOT / "data/cad/estudio/ciguenal-equilibrado-propuesta.step"


def physical(body):
    pp = body.getPhysicalProperties(adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)
    raw = pp.getXYZMomentsOfInertia()
    assert raw[0]
    J = dict(zip(("xx", "yy", "zz", "xy", "yz", "xz"), raw[1:], strict=True))
    mass_g = pp.volume * 7.8
    scale = mass_g / (1000 * pp.mass)
    center = [v * 10 for v in pp.centerOfMass.asArray()]
    S = [mass_g * center[1], mass_g * center[2]]
    P = [-J["xy"] * scale * 100000, -J["xz"] * scale * 100000]
    x1, x2 = -556.25, -153.75
    u2 = [(p - x1 * s) / (x2 - x1) for p, s in zip(P, S, strict=True)]
    u1 = [s - b for s, b in zip(S, u2, strict=True)]
    return {"masa_g": mass_g, "centro_masa_mm": center, "planos": [
        {"x_mm": x, "U_YZ_g_mm": vector, "modulo_g_mm": math.hypot(*vector)}
        for x, vector in [(x1, u1), (x2, u2)]]}


def run(_context: str):
    spec = importlib.util.spec_from_file_location("equilibrado_propuesta_geometry", ROOT / "scripts/fusion_estudio_fabricacion.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT / CAD)))
    doc.name = "CIG equilibrado OPCIÓN tres bolsillos - no adoptada"
    d = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [b for c in d.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 176
    source = bodies[0]
    tm = adsk.fusion.TemporaryBRepManager.get()
    proposal = json.loads((ROOT / PROPOSAL).read_text(encoding="utf-8-sig"))
    measured = json.loads((ROOT / MEASURED).read_text(encoding="utf-8-sig"))
    envelopes = [m.tool(m.add(b["punto_mm"], b["direccion"], b["intervalo_axial_envolvente_mm"][0]),
                        m.add(b["punto_mm"], b["direccion"], b["intervalo_axial_envolvente_mm"][1]),
                        b["radio_envolvente_mm"]) for b in measured["conductos"]["bocas"]]
    cutters = []
    records = []
    remaining = tm.copy(source)
    for plane in proposal["planos"]:
        option = plane["opcion_discreta_bolsillos_completos"]
        assert option is not None
        for item in option["bolsillos"]:
            p, end = item["boca_nominal_mm"], item["fin_max_mm"]
            u = [(b - a) / 4 for a, b in zip(p, end, strict=True)]
            cutter = m.tool(m.add(p, u, -2), end, 4)
            assert all(m.intersect(cutter, envelope).faces.count == 0 for envelope in envelopes)
            assert all(m.intersect(cutter, previous).faces.count == 0 for previous in cutters)
            removed = m.intersect(remaining, cutter)
            holder = d.rootComponent.bRepBodies.add(removed)
            pp = holder.getPhysicalProperties(adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)
            volume = pp.volume
            holder.deleteMe()
            assert math.isclose(volume, item["volumen_max_cm3"], rel_tol=0.001)
            assert tm.booleanOperation(remaining, cutter, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            assert remaining.isSolid and remaining.lumps.count == 1
            records.append({"plano_x_mm": plane["x_plano_mm"], "angulo_grados": item["angulo_desde_Z_hacia_Y_grados"],
                            "diametro_mm": 8, "profundidad_mm": 4, "boca_mm": p, "fin_mm": end,
                            "volumen_retirado_cm3": volume, "sin_solape": True,
                            "no_corta_8_envolventes_toleradas": True})
            cutters.append(cutter)
    result_body = d.rootComponent.bRepBodies.add(remaining)
    result_body.name = "OPCIÓN: un bolsillo plano1 y tres plano2; no cambia original"
    before, after = physical(source), physical(result_body)
    for actual, plane in zip(after["planos"], proposal["planos"], strict=True):
        assert actual["modulo_g_mm"] <= plane["maximo_guardado_g_mm"]
        actual["limite_guardado_g_mm"] = plane["maximo_guardado_g_mm"]
    # Exportar exclusivamente el resultado, sin la copia de referencia.
    export_doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    export_doc.name = "CIG equilibrado propuesta - solo sólido corregido"
    export_design = adsk.fusion.Design.cast(export_doc.products.itemByProductType("DesignProductType"))
    export_design.designType = adsk.fusion.DesignTypes.DirectDesignType
    export_body = export_design.rootComponent.bRepBodies.add(tm.copy(result_body))
    export_body.name = result_body.name
    assert export_design.exportManager.execute(export_design.exportManager.createSTEPExportOptions(str(EXPORT), export_design.rootComponent))
    sources = [CAD, PROPOSAL, MEASURED, "scripts/fusion_corregir_equilibrado_nominal.py", "scripts/fusion_estudio_fabricacion.py"]
    result = {"fecha_utc": datetime.now(UTC).isoformat(),
              "estado": "opcion_geometrica_CAD_comprobada_pendiente_decision",
              "cambio_propuesto": "En el segundo plano, tres bolsillos Ø8×4 en vez del máximo vigente de dos. Primer plano: uno. Se mantienen planos, zonas cribadas y envolventes de los conductos.",
              "antes": before, "despues": after, "bolsillos": records,
              "geometria": {"un_solido": result_body.isSolid, "lumps": result_body.lumps.count,
                            "caras": result_body.faces.count, "original_modificado": False},
              "modelo": EXPORT.relative_to(ROOT).as_posix(), "sha256_modelo": hashlib.sha256(EXPORT.read_bytes()).hexdigest(),
              "limites": "Densidad homogénea7800kg/m3, rotor desnudo sobreX. No mide residual físico ni demuestra fatiga, rigidez dinámica, ensayo de balanceadora o comportamiento del motor montado. Una fresa planaØ8 reproduce el fondo modelado; una broca con punta sin compensación no reproduce este bolsillo.",
              "huellas_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in sources}}
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"opcion_no_adoptada": True, "antes_g_mm": [p["modulo_g_mm"] for p in before["planos"]],
                      "despues_g_mm": [p["modulo_g_mm"] for p in after["planos"]], "modelo": str(EXPORT)}))
