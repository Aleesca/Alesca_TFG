"""Lee bandas de apoyo H4 importado; ejecutar en Fusion mediante MCP."""

import hashlib
import json

import adsk.core
import adsk.fusion

STEP = r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio\estados-ciguenal-propuesta-A\reserva-local\H4-tras-M3.step"
SHA256 = "b17782e0e0e65d44019a2bb3aea6b33b17246fc28510e2d43b7f79e1202e45a5"


def run(_context: str):
    with open(STEP, "rb") as stream:
        sha = hashlib.sha256(stream.read()).hexdigest()
    if sha != SHA256:
        raise ValueError("El STEP ha cambiado")
    root = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).rootComponent
    if root.bRepBodies.count != 1 or root.allOccurrences.count:
        raise ValueError("Se esperaba un sólido importado")
    body = root.bRepBodies.item(0)
    if body.faces.count != 262 or abs(body.volume - 3662.9190637579404) > 1e-6:
        raise ValueError("La firma del cuerpo no coincide")
    faces = []
    for i in range(body.faces.count):
        face = body.faces.item(i)
        geom = face.geometry
        if geom.objectType != adsk.core.Cylinder.classType() or abs(geom.radius*10 - 32.3) > 1e-5:
            continue
        box = face.boundingBox
        loops = []
        for loop in face.loops:
            edges = []
            for edge in loop.edges:
                bounds = edge.boundingBox
                edges.append([bounds.minPoint.x*10, bounds.maxPoint.x*10])
            loops.append({"exterior": loop.isOuter, "intervalos_x_mm": edges})
        faces.append({"indice": i, "radio_mm": geom.radius*10,
                      "eje": list(geom.axis.asArray()),
                      "intervalo_x_mm": [box.minPoint.x*10, box.maxPoint.x*10],
                      "bucles": loops})
    print(json.dumps({"sha256_step": sha, "caras": faces,
                      "limite": "Identidad parcial, geometría nominal H4; no acredita apriete, carga, transmisión ni ausencia de interferencia del útil."}, ensure_ascii=False, indent=2))
