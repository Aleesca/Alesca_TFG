"""Mide en Fusion las caras posteriores al cruce del STEP de estudio.

Ejecutar mediante MCP Fusion sobre una importación nueva de ciguenal-estudio.step.
Los índices son locales a esta importación; las comprobaciones de topología
evitan reutilizarlos ciegamente en otra revisión. No modifica el documento.
"""

import hashlib
import json

import adsk.core
import adsk.fusion

STEP = r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\ciguenal-estudio.step"
SHA256 = "ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44"
GRUPOS = {"1": [19, 20, 22, 23], "2": [13, 14, 16, 17],
          "3": [7, 8, 10, 11], "4": [1, 2, 4, 5]}
BOCAS = {18: 103, 21: 95, 12: 125, 15: 111,
         6: 147, 9: 139, 0: 163, 3: 155}


def run(_context: str):
    with open(STEP, "rb") as stream:
        sha = hashlib.sha256(stream.read()).hexdigest()
    if sha != SHA256:
        raise ValueError("El STEP ha cambiado; revisar identidad y topología")
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    if root.bRepBodies.count != 1 or root.allOccurrences.count:
        raise ValueError("Se esperaba una importación con un único sólido")
    body = root.bRepBodies.item(0)
    if body.faces.count != 176 or abs(body.volume - 3552.02949865006) > 1e-6:
        raise ValueError("El sólido activo no coincide con la firma esperada")
    for i, exterior in BOCAS.items():
        face = body.faces.item(i)
        ids = {edge.faces.item(k).tempId for edge in face.edges for k in range(edge.faces.count)}
        if body.faces.item(exterior).tempId not in ids:
            raise ValueError("No coincide la adyacencia de boca")
    report = {"sha256_step": sha, "unidad": "mm", "resultados": {}}
    for name, indices in GRUPOS.items():
        candidates = []
        for i in indices:
            for j in range(24, body.faces.count):
                result = app.measureManager.measureMinimumDistance(body.faces.item(i), body.faces.item(j))
                if result is None:
                    raise RuntimeError(f"Mínimo indeterminado en caras {i}, {j}")
                candidates.append((result.value, i, j, result.positionOne, result.positionTwo))
        distance, i, j, p, q = min(candidates, key=lambda row: row[0])
        p_ok, p_uv = body.faces.item(i).evaluator.getParameterAtPoint(p)
        q_ok, q_uv = body.faces.item(j).evaluator.getParameterAtPoint(q)
        counts = {}
        for k in range(1, 1000):
            t = k / 1000
            point = adsk.core.Point3D.create(p.x + (q.x-p.x)*t, p.y + (q.y-p.y)*t, p.z + (q.z-p.z)*t)
            key = str(body.pointContainment(point))
            counts[key] = counts.get(key, 0) + 1
        report["resultados"][name] = {
            "caras_dominio": indices, "cara_min": i, "cara_exterior": j,
            "distancia_mm": distance*10, "p_mm": [v*10 for v in p.asArray()],
            "q_mm": [v*10 for v in q.asArray()], "pares": len(candidates),
            "contencion_muestras": counts,
            "p_en_cara": body.faces.item(i).isPointOnFace(p),
            "q_en_cara": body.faces.item(j).isPointOnFace(q),
            "p_en_cara_tolerancia_modelo": body.faces.item(i).isPointOnFace(p, app.pointTolerance),
            "q_en_cara_tolerancia_modelo": body.faces.item(j).isPointOnFace(q, app.pointTolerance),
            "p_parametro_en_cara": p_ok and body.faces.item(i).evaluator.isParameterOnFace(p_uv),
            "q_parametro_en_cara": q_ok and body.faces.item(j).evaluator.isParameterOnFace(q_uv),
        }
    report["limite"] = ("Caras posteriores al cruce y conos completos, no toda la red ni el dominio exacto nudo-fondo. "
        "Validar pertenencia a caras finitas. Las 999 muestras de contención no demuestran continuidad; incertidumbre y envolvente tolerada no determinadas. "
        "La huella del archivo y la firma del cuerpo no demuestran por sí solas identidad BRep completa.")
    print(json.dumps(report, ensure_ascii=False, indent=2))
