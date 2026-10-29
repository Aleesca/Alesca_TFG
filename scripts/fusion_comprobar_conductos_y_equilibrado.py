"""Caras finitas de las redes y magnitudes de equilibrado del CAD nominal.

Ejecutar mediante MCP Fusion. Solo importa copias y opera con BRep temporales;
no guarda la nube ni modifica los originales. No es medida de un rotor físico.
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
DATA = "data/fabricacion/comprobacion-conductos-2026-10-29.json"
OUT = ROOT / "data/fabricacion/conductos-y-equilibrado-nominal.json"


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    size = norm(a)
    return [x / size for x in a]


def distance_line(point, origin, u):
    delta = sub(point, origin)
    along = dot(delta, u)
    return norm([a - along * b for a, b in zip(delta, u, strict=True)])


def run(_context: str):
    spec = importlib.util.spec_from_file_location("redes_nominal_geometry", ROOT / "scripts/fusion_estudio_fabricacion.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    app = adsk.core.Application.get()
    doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT / CAD)))
    doc.name = "CIG redes y equilibrado - copia nominal sin modificar"
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 176 and bodies[0].isSolid
    body = bodies[0]
    data = json.loads((ROOT / DATA).read_text(encoding="utf-8-sig"))
    tm = adsk.fusion.TemporaryBRepManager.get()
    mouths = []
    for network in data["redes"]:
        for mouth in network["bocas"]["ensayos_previos"]:
            p, node = mouth["punto_mm"], mouth["nudo_mm"]
            u = unit(sub(node, p))
            assert distance_line(node, p, u) < 1e-6
            mouths.append({"red": network["red"], "boca": mouth["boca"], "p": p, "node": node, "u": u})
    assert len(mouths) == 8
    alpha = math.radians(0.1)
    tip = 2.525 / math.tan(math.radians(70))
    reports = []
    for mouth in mouths:
        p, u = mouth["p"], mouth["u"]
        d = math.dist(p, mouth["node"])
        L = d + 5 + 0.2 + tip
        cap = 0.15 + 2.525 * math.sin(alpha) + 0.001
        outer_radius = 2.525 + 0.15 + 2 * (L + 5 + cap) * math.sin(alpha / 2)
        envelope = m.tool(m.add(p, u, -5 - cap), m.add(p, u, L + cap), outer_radius)
        hits = []
        for index, face in enumerate(body.faces):
            face_copy = tm.copy(face)
            assert tm.booleanOperation(face_copy, envelope, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if face_copy.faces.count == 0:
                continue
            g = face.geometry
            surface_type = g.objectType.split("::")[-1]
            matched_bores = []
            exterior = False
            if surface_type in ("Cylinder", "Cone"):
                axis = list(g.axis.asArray())
                origin = [x * 10 for x in g.origin.asArray()]
                for candidate in mouths:
                    if (abs(abs(dot(axis, candidate["u"])) - 1) < 1e-7
                            and distance_line(origin, candidate["p"], candidate["u"]) < 1e-4):
                        if surface_type == "Cylinder" and abs(g.radius * 10 - 2.5) < 1e-4:
                            matched_bores.append([candidate["red"], candidate["boca"]])
                        elif surface_type == "Cone" and abs(abs(g.halfAngle) - math.radians(70)) < 1e-5:
                            matched_bores.append([candidate["red"], candidate["boca"]])
                if surface_type == "Cylinder" and abs(abs(axis[0]) - 1) < 1e-7:
                    radius = g.radius * 10
                    exterior = (min(abs(radius - 30), abs(radius - 32)) < 1e-4
                                and abs(distance_line(p, origin, axis) - radius) < 1e-4
                                and face.boundingBox.minPoint.x * 10 - 1e-4 <= p[0] <= face.boundingBox.maxPoint.x * 10 + 1e-4)
            classification = "entrada exterior prevista" if exterior else "conducto de la misma red" if matched_bores and all(x[0] == mouth["red"] for x in matched_bores) else "AJENA O SIN CLASIFICAR"
            hits.append({"cara_indice_importacion": index, "tipo": surface_type,
                         "clasificacion": classification, "ejes_de_taladro_coincidentes": matched_bores,
                         "area_interseccion_mm2": sum(f.area for f in face_copy.faces) * 100})
        foreign = [h for h in hits if h["clasificacion"] == "AJENA O SIN CLASIFICAR"]
        entries = [h for h in hits if h["clasificacion"] == "entrada exterior prevista"]
        assert not foreign and len(entries) == 1, ("Revisar caras de la red", mouth["red"], mouth["boca"], hits)
        displacement = 0.15 + (d + 2.475) * math.sin(alpha)
        common = 2.475 - displacement
        assert common > 0 and 5 - 0.2 - displacement > common
        reports.append({"red": mouth["red"], "boca": mouth["boca"], "punto_mm": p, "direccion": u,
                        "distancia_nudo_mm": d, "intervalo_axial_envolvente_mm": [-5 - cap, L + cap],
                        "radio_envolvente_mm": outer_radius, "margen_axial_anadido_mm": cap,
                        "radio_esfera_comun_interior_mm": common, "caras_intersectadas": hits,
                        "caras_ajenas": 0})
        print("Caras clasificadas red/boca", mouth["red"], mouth["boca"], len(hits), "intersecciones")
    props = body.getPhysicalProperties(adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)
    inertia_raw = props.getXYZMomentsOfInertia()
    assert inertia_raw[0]
    inertia = dict(zip(("xx", "yy", "zz", "xy", "yz", "xz"), inertia_raw[1:], strict=True))
    mass_g = props.volume * 7.8
    scale = (mass_g / 1000) / props.mass
    center = [x * 10 for x in props.centerOfMass.asArray()]
    S = [mass_g * center[1], mass_g * center[2]]
    # API: componentes xy y xz del tensor = -integral(x*y*dm), -integral(x*z*dm).
    P = [-inertia["xy"] * scale * 100000, -inertia["xz"] * scale * 100000]
    x1, x2 = -556.25, -153.75
    U2 = [(p - x1 * s) / (x2 - x1) for p, s in zip(P, S, strict=True)]
    U1 = [s - v for s, v in zip(S, U2, strict=True)]
    input_names = [CAD, DATA, "scripts/fusion_comprobar_conductos_y_equilibrado.py", "scripts/fusion_estudio_fabricacion.py"]
    result = {
        "fecha_utc": datetime.now(UTC).isoformat(),
        "fuente": {"archivo": CAD, "caras": body.faces.count, "revision_cuerpo_importado": body.revisionId,
                   "precision": "VeryHigh; propiedades nominales del CAD, no medida de lote"},
        "conductos": {"parametros": {"diametro_mm": [4.95, 5.05], "traslacion_entrada_mm": 0.05,
                                     "recentrado_adicional_mm": 0.10, "direccion_grados": 0.1,
                                     "profundidad_mm": 0.20, "punta_grados": 140},
                       "metodo": "Cilindro exterior con radio y tapas ampliados para contener todas las perturbaciones; intersección de cada cara BRep finita. Clasificación por eje, radio, semiángulo y tramo exterior, sin trasladar índices STEP a F3D.",
                       "resultado": "Ocho entradas previstas, paredes y conos de su propia red; ninguna cara ajena intersectada por las envolventes. Esferas interiores positivas prueban comunicación del intervalo.",
                       "limite": "Sobre el CAD final nominal identificado, sin margen de pared mínima ni hidráulica/fatiga; la preforma y el estado previo real de taladrado no se reconstruyen aquí. No sustituye inspección/desbarbado ni aceptación física.",
                       "bocas": reports},
        "equilibrado_nominal": {"densidad_elegida_g_cm3": 7.8, "masa_g": mass_g, "centro_masa_mm": center,
                                 "inercia_bruta_API_kg_cm2": inertia, "masa_API_kg": props.mass,
                                 "factor_para_densidad_elegida": scale,
                                 "primer_momento_YZ_g_mm": S, "modulo_estatico_g_mm": norm(S),
                                 "productos_xy_xz_integrales_g_mm2": P,
                                 "convencion": "Vector(Y,Z), ángulo atan2(Y,Z) desde+Z hacia+Y. Retirar masa del lado del vector positivo de cada plano.",
                                 "planos": [{"x_mm": x1, "U_YZ_g_mm": U1, "modulo_g_mm": norm(U1)},
                                            {"x_mm": x2, "U_YZ_g_mm": U2, "modulo_g_mm": norm(U2)}],
                                 "limite": "Rotación sobre X del rotor desnudo, densidad homogénea; no desequilibrio real ni cálculo del motor montado."},
        "huellas_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in input_names},
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("COMPLETADO: ocho bocas y vectores de desequilibrio nominal por dos planos", [(x1, norm(U1)), (x2, norm(U2))])
