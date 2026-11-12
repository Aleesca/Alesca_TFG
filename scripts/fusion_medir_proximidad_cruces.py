"""Mide pares conducto–acuerdo seleccionados en el STEP de estudio en Fusion."""

import hashlib
import json

import adsk.core
import adsk.fusion

STEP = r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\ciguenal-estudio.step"
SHA256 = "ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44"
PARES = {"1": (18, 96), "2": (12, 112), "3": (6, 140), "4": (0, 156)}


def run(_context: str):
    with open(STEP, "rb") as stream:
        sha = hashlib.sha256(stream.read()).hexdigest()
    if sha != SHA256:
        raise ValueError("La huella del STEP no coincide")
    app = adsk.core.Application.get()
    root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
    if root.bRepBodies.count != 1 or root.allOccurrences.count:
        raise ValueError("Se requiere un único cuerpo importado")
    body = root.bRepBodies.item(0)
    if body.faces.count != 176 or abs(body.volume - 3552.02949865006) > 1e-6:
        raise ValueError("La firma del sólido activo no coincide")
    resultados = {}
    for red, (i, j) in PARES.items():
        inside, outside = body.faces.item(i), body.faces.item(j)
        if (inside.geometry.objectType != adsk.core.Cylinder.classType()
                or abs(inside.geometry.radius*10 - 2.5) > 1e-5
                or outside.geometry.objectType != adsk.core.Torus.classType()):
            raise ValueError(f"La geometría de caras de red {red} no coincide")
        r = app.measureManager.measureMinimumDistance(inside, outside)
        if r is None:
            raise RuntimeError(f"Mínimo indeterminado en red {red}")
        p, q = r.positionOne, r.positionTwo
        counts = {}
        for k in range(1, 1000):
            t = k/1000
            point = adsk.core.Point3D.create(p.x+t*(q.x-p.x), p.y+t*(q.y-p.y), p.z+t*(q.z-p.z))
            key = str(body.pointContainment(point))
            counts[key] = counts.get(key, 0)+1
        p_ok, p_uv = inside.evaluator.getParameterAtPoint(p)
        q_ok, q_uv = outside.evaluator.getParameterAtPoint(q)
        resultados[red] = {"caras": [i, j], "distancia_mm": r.value*10,
                           "p_mm": [v*10 for v in p.asArray()],
                           "q_mm": [v*10 for v in q.asArray()], "muestras_contencion": counts,
                           "p_en_cara": inside.isPointOnFace(p),
                           "q_en_cara": outside.isPointOnFace(q),
                           "p_en_cara_tolerancia_modelo": inside.isPointOnFace(p, app.pointTolerance),
                           "q_en_cara_tolerancia_modelo": outside.isPointOnFace(q, app.pointTolerance),
                           "p_parametro_en_cara": p_ok and inside.evaluator.isParameterOnFace(p_uv),
                           "q_parametro_en_cara": q_ok and outside.evaluator.isParameterOnFace(q_uv)}
    print(json.dumps({"sha256_step": sha, "tolerancia_punto_mm": app.pointTolerance*10, "resultados": resultados,
                      "limite": "Pares seleccionados, no mínimo global de toda la red; validar pertenencia a caras finitas. 999 muestras no garantizan continuidad ni incertidumbre. La firma no acredita identidad BRep completa."}, ensure_ascii=False, indent=2))
