"""Mide en Fusion las masas del cigüeñal terminado que fijan su desequilibrio.

Ejecutar en Fusion MCP como script (definir TFG_ROOT si el repositorio no está en
~/Projects/00_TFG). Trabaja en un documento nuevo que cierra sin guardar y emite un JSON que consume
scripts/fabricacion/calcular_equilibrado_ciguenal.py.
"""

import importlib.util
import json
import math
import sys
from pathlib import Path

import adsk.core
import adsk.fusion

sys.dont_write_bytecode = True
_ruta = Path(__file__).with_name("construir_preformas_fusion.py")
_spec = importlib.util.spec_from_file_location("construir_preformas_fusion", _ruta)
pf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pf)

# Cada brazo con sus dos collares, entre caras de hombro.
BRAZOS = (
    (-566.0, -546.5),
    (-505.5, -486.0),
    (-452.0, -432.5),
    (-391.5, -372.0),
    (-338.0, -318.5),
    (-277.5, -258.0),
    (-224.0, -204.5),
    (-163.5, -144.0),
)
# Núcleos macizos (x inicial, x final, z del eje, radio) que cierran las galerías del STEP original.
NUCLEOS = (
    *((x0, x1, 0.0, 32.0) for x0, x1 in ((-640.0, -564.0), (-488.0, -450.0), (-374.0, -336.0))),
    *((x0, x1, 0.0, 32.0) for x0, x1 in ((-260.0, -222.0), (-146.0, -76.0))),
    *((x0, x1, 44.0, 30.0) for x0, x1 in ((-548.5, -503.5), (-206.5, -161.5))),
    *((x0, x1, -44.0, 30.0) for x0, x1 in ((-434.5, -389.5), (-320.5, -275.5))),
)
# Galerías CIG-5 rectas: boca de muñequilla y boca de apoyo (x, z).
GALERIAS = (
    ((-184.0, 74.0), (-112.6, -32.0)),
    ((-298.0, -74.0), (-241.0, 32.0)),
    ((-412.0, -74.0), (-355.0, 32.0)),
    ((-526.0, 74.0), (-469.0, -32.0)),
)


def cilindro(a, b, radio):
    """Cilindro temporal entre dos puntos (x, z) del plano y = 0, en mm."""
    return adsk.fusion.TemporaryBRepManager.get().createCylinderOrCone(
        pf.punto(a[0], 0, a[1]), radio / 10, pf.punto(b[0], 0, b[1]), radio / 10
    )


def momentos(root, cuerpo):
    """Volumen (mm³), momentos estáticos (mm⁴) y productos x·y, x·z (mm⁵) respecto al eje."""
    p = pf.nuevo(root, cuerpo, "medida").bRepBodies[0]
    p = p.getPhysicalProperties(adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy)
    v, c, i = p.volume * 1000, p.centerOfMass, p.getXYZMomentsOfInertia()
    return {
        "volumen_mm3": round(v, 1),
        "estatico_mm4": [round(v * c.y * 10, 1), round(v * c.z * 10, 1)],
        "producto_x_mm5": [round(-i[4] / p.density * 1e5, 1), round(-i[6] / p.density * 1e5, 1)],
    }


def medir():
    """Reconstruye la pieza terminada con CIG-5 y la salida de forja y mide cada parte."""
    app = adsk.core.Application.get()
    documento = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = design.rootComponent
    anterior, entrega = (pf.importar(root, r) for r in pf.CIGUENAL[:2])
    caras = pf.caras_brazo(entrega)
    fondo = max(abs(p.y) * 10 for f in caras for arista in f.edges for p in pf.trazo(arista))
    q = entrega
    for x0, x1 in BRAZOS:
        # La preforma anterior es maciza y coincide con la entrega en el brazo, sin los collares.
        q = pf.operar(
            q,
            pf.operar(anterior, pf.caja(x0 + 2.0, x1 - 2.0, -100, 100, -100, 100), pf.INT),
            pf.UNI,
        )
    for x0, x1, z, r in NUCLEOS:
        q = pf.operar(q, cilindro((x0, z), (x1, z), r), pf.UNI)
    for f in caras:
        q = pf.operar(q, pf.cuna_salida(entrega, f, fondo), pf.UNI)
    for a, b in GALERIAS:
        u = [(p - r) / math.dist(a, b) * 5 for p, r in zip(a, b, strict=True)]
        broca = cilindro((a[0] + u[0], a[1] + u[1]), (b[0] - u[0], b[1] - u[1]), 2.5)
        q = pf.operar(q, broca, pf.DIF)
    brazos = []
    for x0, x1 in BRAZOS:
        tramo = pf.operar(q, pf.caja(x0, x1, -100, 100, -100, 100), pf.INT)
        brazos.append({"x_mm": [x0, x1], **momentos(root, tramo)})
    resultado = {
        "terminado": momentos(root, q),
        "brazos": brazos,
        "contorno_brazo": pf.seccion(anterior, "x", (BRAZOS[0][0] + BRAZOS[0][1]) / 2),
    }
    documento.close(False)
    return resultado


def run(_context):
    """Emite la captura para calcular_equilibrado_ciguenal.py."""
    print(json.dumps(medir(), ensure_ascii=False))
