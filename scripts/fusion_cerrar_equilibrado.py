"""Comprueba y exporta la corrección elegida del estudio mediante MCP Fusion.

Las inclusiones de cilindros bajo los fondos son continuas, no un muestreo
de rayos. No guarda ni modifica los documentos originales de Fusion.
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
CON = "data/fabricacion/conductos-y-equilibrado-nominal.json"
OUT = ROOT / "data/fabricacion/equilibrado-estudio.json"
STEP = ROOT / "data/cad/estudio/ciguenal-equilibrado.step"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classify(face):
    """Clases geométricas; no atribuye a todo cilindro una función de apoyo."""
    g = face.geometry
    kind = g.objectType.split("::")[-1]
    if kind == "Plane" and abs(g.normal.x) > 0.999999:
        return "cara lateral axial del brazo/contrapeso"
    if kind == "Torus":
        return "acuerdo toroidal, protegido sin retirada"
    if kind == "Cylinder":
        r = g.radius * 10
        if abs(r - 2.5) < 1e-5:
            return "pared de conducto, protegida"
        if abs(abs(g.axis.x) - 1) < 1e-6 and min(abs(r - 30), abs(r - 32)) < 1e-5:
            return "diámetro de apoyo o muñequilla, protegido"
        return "contorno cilíndrico original, protegido sin atribuirle función"
    return "otra cara original protegida"


def run(_context: str):
    m = module("geometria_equilibrado_final", "scripts/fusion_estudio_fabricacion.py")
    eq = module("tensor_equilibrado_final", "scripts/fusion_corregir_equilibrado_nominal.py")
    ld = module("describir_equilibrado_final", "scripts/fusion_ligamentos_equilibrado.py")
    con = json.loads((ROOT / CON).read_text(encoding="utf-8-sig"))
    for path, expected in con["huellas_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT / CAD)))
    doc.name = "CIG corrección elegida de estudio - copia local"
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bs = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(bs) == 1 and bs[0].faces.count == 176
    source = bs[0]
    tm = adsk.fusion.TemporaryBRepManager.get()
    comp = design.rootComponent
    remaining = tm.copy(source)
    records, cuts, removals = [], [], []
    # Parámetros elegidos del proceso. Se reconstruyen las bocas sobre
    # caras finitas actuales; no se importan índices de otra medición.
    for i, (axial, angle) in enumerate(((-556.25, 255), (-153.75, 244), (-153.75, 255), (-153.75, 270))):
        radial = [0, math.sin(math.radians(angle)), math.cos(math.radians(angle))]
        at_r = lambda r: [axial, radial[1] * r, radial[2] * r]
        lo, hi = 0, 150
        assert source.pointContainment(m.point(at_r(lo))) == adsk.fusion.PointContainment.PointInsidePointContainment
        for _ in range(45):
            mid = (lo + hi) / 2
            if source.pointContainment(m.point(at_r(mid))) == adsk.fusion.PointContainment.PointInsidePointContainment:
                lo = mid
            else:
                hi = mid
        candidates = [(j, f) for j, f in enumerate(source.faces)
                      if all(a * 10 - 2e-5 <= x <= b * 10 + 2e-5
                             for a, x, b in zip(f.boundingBox.minPoint.asArray(), at_r(hi), f.boundingBox.maxPoint.asArray(), strict=True))
                      and app.measureManager.measureMinimumDistance(m.point(at_r(hi)), f).value * 10 < 2e-5]
        assert len(candidates) == 1, (axial, angle, lo, hi, [(j, f.geometry.objectType) for j, f in candidates])
        entry_index, entry = candidates[0]
        assert entry.geometry.objectType == adsk.core.Plane.classType()
        normal = list(entry.geometry.normal.asArray())
        origin = [v * 10 for v in entry.geometry.origin.asArray()]
        r_exact = sum(normal[k] * origin[k] for k in (1, 2)) / sum(normal[k] * radial[k] for k in (1, 2))
        p, u, radius = at_r(r_exact), [-v for v in radial], 3.7
        assert entry.isPointOnFace(m.point(p), 1e-6)
        end = m.add(p, u, 4)
        cut = m.tool(m.add(p, u, -2), end, radius)
        removed = comp.bRepBodies.add(m.intersect(source, cut))
        removals.append(removed)
        cuts.append(comp.bRepBodies.add(cut))
        assert tm.booleanOperation(remaining, cut, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        # La entrada es una cara plana de la periferia del contrapeso.
        assert entry.geometry.objectType == adsk.core.Plane.classType()
        on = app.measureManager.measureMinimumDistance(m.point(p), entry)
        assert on.value * 10 < 1e-5
        normal = list(entry.geometry.normal.asArray())
        assert abs(normal[0]) < 1e-6
        assert abs(sum(a * b for a, b in zip(normal, u, strict=True))) > 0.5
        near = []
        for j, face in enumerate(source.faces):
            if j == entry_index:
                continue
            distance = app.measureManager.measureMinimumDistance(removed, face).value * 10
            assert distance >= 4 - 1e-6, (i, j, distance)
            near.append({"cara": ld.describe(face, j), "clase": classify(face), "distancia_mm": distance})
        # Exclusión robusta: solo se corta la entrada. Todas las demás caras,
        # sus bordes y acuerdos se conservan con distancia mínima >=4 mm.
        # Extender TODO el disco del fondo 4 mm hacia el interior y restar
        # la pieza restante prueba su inclusión volumétrica continua.
        core = m.tool(end, m.add(end, u, 4), radius)
        excess = tm.copy(core)
        assert tm.booleanOperation(excess, remaining, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert excess.faces.count == 0, ("Falta material bajo el fondo", i)
        records.append({
            "plano_x_mm": p[0], "angulo_grados": angle,
            "diametro_mm": 7.4, "profundidad_mm": 4, "boca_mm": p, "fin_mm": end,
            "entrada": ld.describe(entry, entry_index),
            "clase_entrada": "cara plana periférica del contrapeso, normal sin componente axial",
            "caras_proximas": sorted(near, key=lambda x: x["distancia_mm"])[:8],
            "minimo_a_todas_otras_caras_mm": min(x["distancia_mm"] for x in near),
            "fondo_cilindro_macizo_incluido_mm": 4,
            "volumen_retirado_cm3": removed.volume,
        })
    assert remaining.isSolid and remaining.lumps.count == 1
    # Repetir inclusiones contra el resultado CONJUNTO, no solo cada corte.
    for rec in records:
        p, end = rec["boca_mm"], rec["fin_mm"]
        u = [(b - a) / 4 for a, b in zip(p, end, strict=True)]
        core = m.tool(end, m.add(end, u, 4), 3.7)
        assert tm.booleanOperation(core, remaining, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        assert core.faces.count == 0
    pair_distances = [app.measureManager.measureMinimumDistance(a, b).value * 10
                      for i, a in enumerate(removals) for b in removals[i + 1:]]
    assert min(pair_distances) >= 4
    oil_distances = []
    for mouth in con["conductos"]["bocas"]:
        p, u = mouth["punto_mm"], mouth["direccion"]
        lo, hi = mouth["intervalo_axial_envolvente_mm"]
        env = comp.bRepBodies.add(m.tool(m.add(p, u, lo), m.add(p, u, hi), mouth["radio_envolvente_mm"]))
        oil_distances.extend(app.measureManager.measureMinimumDistance(c, env).value * 10 for c in cuts)
        env.deleteMe()
    assert min(oil_distances) >= 4
    result = comp.bRepBodies.add(remaining)
    before, after = eq.physical(source), eq.physical(result)
    for p, limit in zip(after["planos"], (53.08, 46.134), strict=True):
        assert p["modulo_g_mm"] <= limit
        p["limite_guardado_g_mm"] = limit
    out_doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    out_doc.name = "CIG equilibrado elegido - exportación local"
    od = adsk.fusion.Design.cast(out_doc.products.itemByProductType("DesignProductType"))
    od.designType = adsk.fusion.DesignTypes.DirectDesignType
    ob = od.rootComponent.bRepBodies.add(tm.copy(result))
    ob.name = "Estudio: uno y tres fresados Ø7,4x4; sin validación de fatiga"
    assert od.exportManager.execute(od.exportManager.createSTEPExportOptions(str(STEP), od.rootComponent))
    inputs = [CAD, CON, "scripts/fusion_cerrar_equilibrado.py",
              "scripts/fusion_estudio_fabricacion.py", "scripts/fusion_corregir_equilibrado_nominal.py",
              "scripts/fusion_ligamentos_equilibrado.py"]
    output = {
        "estado": "geometria_y_equilibrado_nominal_comprobados_para_estudio",
        "fecha_utc": datetime.now(UTC).isoformat(),
        "criterio_elegido": "Máximo uno en primer plano y tres en segundo, Ø7,4×4 mm a los ángulos registrados. Margen geométrico mínimo elegido 4 mm a todas las caras originales excepto entrada, a otros bolsillos y a envolventes de aceite; espesor dirigido bajo TODO el fondo >=4 mm. Es una elección geométrica de estudio, no límite normativo de fatiga.",
        "antes": before, "despues": after, "bolsillos": records,
        "minimo_entre_bolsillos_mm": min(pair_distances),
        "minimo_a_envolventes_toleradas_aceite_mm": min(oil_distances),
        "masa_retirada_g": before["masa_g"] - after["masa_g"],
        "un_solido": result.isSolid and result.lumps.count == 1,
        "original_modificado": False,
        "metodo": "Distancias mínimas de BRep finitas; exclusión únicamente de la cara plana que contiene la boca. Inclusión de cilindro Ø7,4 de 4 mm de longitud bajo cada fondo mediante diferencia vacía con el sólido corregido conjunto. No muestrea rayos ni confunde distancia euclídea con espesor dirigido.",
        "limites": "Geometría nominal, densidad homogénea 7800 kg/m3 y rotor desnudo rígido como hipótesis. No demuestra fatiga, tensiones de servicio ni residual físico; el fresado se gobierna por el vector medido y la entrega por una segunda medición. No se adopta el límite de pared del motor Cummins como requisito de este cigüeñal.",
        "modelo": STEP.relative_to(ROOT).as_posix(),
        "sha256_modelo": hashlib.sha256(STEP.read_bytes()).hexdigest(),
        "huellas_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs},
    }
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fondos_continuos": True, "otras_caras_min_mm": min(r["minimo_a_todas_otras_caras_mm"] for r in records),
                      "pares_min_mm": min(pair_distances), "aceite_min_mm": min(oil_distances),
                      "U_g_mm": [p["modulo_g_mm"] for p in after["planos"]]}))
