"""Medición de reserva lateral mediante MCP Fusion, sin modificar originales.

Recorta las bandas nominales de 2 mm en dominios de acceso anteriores.
No genera trayectorias ni convierte una caja de acceso en superficie cubierta.
"""
import hashlib
import json
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def box(low, high):
    bounds = adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(*[(a + b) / 20 for a, b in zip(low, high)]),
        adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        *[(high[i] - low[i]) / 10 for i in range(3)],
    )
    return adsk.fusion.TemporaryBRepManager.get().createBox(bounds)


def run(_context: str):
    app = adsk.core.Application.get()
    tm = adsk.fusion.TemporaryBRepManager.get()
    bodies, sources = [], []
    for filename, faces, volume in (
        ("preforma-culata-estudio.f3d", 791, 5882129.18477822),
        ("culata-radios-estudio.f3d", 817, 5335771.687254947),
    ):
        path = ROOT / "data/cad/estudio" / filename
        doc = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
        design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
        found = [b for c in design.allComponents for b in c.bRepBodies]
        assert len(found) == 1
        body = found[0]
        assert body.faces.count == faces and abs(body.volume * 1000 - volume) < 0.1
        sources.append({"archivo": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                        "cuerpo": body.name, "caras": body.faces.count, "volumen_mm3": body.volume * 1000})
        bodies.append(tm.copy(body))
        doc.close(False)
    rows = []
    # Los dos rectángulos no se solapan. El resto se obtiene por diferencia.
    domains = [("banda_completa", -612, -44, -3, 84),
               ("recto_previo", -560, -50, 7.5, 62.5),
               ("inclinado_previo", -560, -522, 76, 80)]
    for side in (-1, 1):
        for label, xmin, xmax, zmin, zmax in domains:
            low = [xmin, 90 if side == 1 else -92, zmin]
            high = [xmax, 92 if side == 1 else -90, zmax]
            clips = []
            for body in bodies:
                probe = box(low, high)
                assert tm.booleanOperation(probe, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                clips.append(probe)
            stock_volume = clips[0].volume * 1000 if clips[0].faces.count else 0.0
            final_volume = clips[1].volume * 1000 if clips[1].faces.count else 0.0
            # Diferencia local real, no diferencia escalar de volúmenes.
            if clips[1].faces.count:
                assert tm.booleanOperation(clips[0], clips[1], adsk.fusion.BooleanTypes.DifferenceBooleanType)
            removed = clips[0].volume * 1000 if clips[0].faces.count else 0.0
            rows.append({"lado": side, "dominio": label, "caja_mm": [low, high],
                         "preforma_mm3": stock_volume, "final_mm3": final_volume,
                         "reserva_mm3": removed})
        subset = rows[-3:]
        residual = subset[0]["reserva_mm3"] - sum(r["reserva_mm3"] for r in subset[1:])
        assert residual >= -0.1
        rows.append({"lado": side, "dominio": "resto_banda", "reserva_mm3": residual})
    access = []
    for side in (-1, 1):
        low = [-566, 127.501 if side == 1 else -182.501, 1.5]
        high = [-44, 182.501 if side == 1 else -127.501, 68.5]
        for state, body in zip(("preforma", "final"), bodies):
            probe = box(low, high)
            assert tm.booleanOperation(probe, body, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            access.append({"lado": side, "estado": state, "caja_portaherramienta_recto_mm": [low, high],
                           "caras": probe.faces.count, "aristas": probe.edges.count,
                           "vertices": probe.vertices.count,
                           "volumen_interseccion_mm3": probe.volume * 1000 if probe.faces.count else 0.0})
    states = []
    for side in (-1, 1):
        for depth in (0.5, 1.0, 1.5, 2.0):
            near = 92 - depth
            low = [-612, near if side == 1 else -92, -3]
            high = [-44, 92 if side == 1 else -near, 84]
            removal = box(low, high)
            assert tm.booleanOperation(removal, bodies[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
            assert tm.booleanOperation(removal, bodies[1], adsk.fusion.BooleanTypes.DifferenceBooleanType)
            state = tm.copy(bodies[0])
            assert tm.booleanOperation(state, removal, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            missing = tm.copy(bodies[1])
            assert tm.booleanOperation(missing, state, adsk.fusion.BooleanTypes.DifferenceBooleanType)
            outside = missing.volume * 1000 if missing.faces.count else 0.0
            assert outside < 0.1
            states.append({"lado": side, "profundidad_acumulada_mm": depth,
                           "volumen_retirado_mm3": removal.volume * 1000,
                           "volumen_estado_mm3": state.volume * 1000,
                           "objetivo_fuera_estado_mm3": outside})
    result = {"estados_ideales": states, "fuentes": sources, "dominios": rows, "acceso_portaherramienta": access,
              "metodo": "Coordenadas originales comunes, sin transformación; cajas en mm y BRep en cm. Intersección local y diferencia preforma menos final. Resto = banda menos dos rectángulos disjuntos.",
              "limites": "Bandas y=90..92 y -92..-90 únicamente. No incluyen radios o reservas exteriores a esas bandas. Rectángulos son dominios de centros de acceso previo, no huellas de mecanizado. No se descuentan huecos finales de la preforma. No define estado intermedio ejecutable, recorrido, montaje ni tiempo."}
    print(json.dumps(result, ensure_ascii=False))
