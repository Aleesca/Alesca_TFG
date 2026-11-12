"""Criba discreta de enlaces de cara CIG-02E; ejecutar por MCP Fusion.

El material previo se actualiza con toros ideales, no con viruta real. Las
posiciones y giros son discretos; no acredita una trayectoria continua.
"""
import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG\data\cad\estudio")
FILES = {
    "h4": ROOT / "estados-ciguenal-propuesta-A/reserva-local/H4-tras-M3.step",
    "conjunto": ROOT / "estados-ciguenal-propuesta-A/reserva-local/SDJCR-DCMT08-conjunto-detallado.stp",
    "objetivo": ROOT / "ciguenal-estudio.step",
}


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    axis = adsk.core.Vector3D.create(1, 0, 0)
    docs = []

    def load(key):
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(FILES[key])))
        docs.append(doc)
        return adsk.fusion.Design.cast(app.activeProduct)

    def single(design):
        bodies = [body for comp in design.allComponents for body in comp.bRepBodies]
        assert len(bodies) == 1
        return bodies[0]

    stock = single(load("h4"))
    assembly = load("conjunto")
    parts = {}
    for occurrence in assembly.rootComponent.allOccurrences:
        for body in occurrence.component.bRepBodies:
            copy = manager.copy(body)
            assert manager.transform(copy, occurrence.transform2)
            parts[occurrence.component.name] = copy
    holder = parts["SDJCR 2020K 07"]
    insert = parts["DCMT 07 02 08-PM    4335"]
    target = single(load("objetivo"))
    region = manager.createCylinderOrCone(point(-7.6, 0, 0), 5, point(-7.5, 0, 0), 5)
    core = manager.createCylinderOrCone(point(-7.6, 0, 0), 1.6, point(-7.5, 0, 0), 1.6)
    assert manager.booleanOperation(region, core, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    local = manager.copy(stock)
    fixed = manager.copy(stock)
    assert manager.booleanOperation(local, region, adsk.fusion.BooleanTypes.IntersectionBooleanType)
    assert manager.booleanOperation(fixed, region, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    rings = []
    for x1, x2 in [(-135, -120), (-625, -610)]:
        ring = manager.createCylinderOrCone(point(x1 / 10, 0, 0), 4, point(x2 / 10, 0, 0), 4)
        bore = manager.createCylinderOrCone(point(x1 / 10, 0, 0), 3.23, point(x2 / 10, 0, 0), 3.23)
        assert manager.booleanOperation(ring, bore, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        rings.append(ring)

    def overlap(a, b):
        copy = manager.copy(a)
        try:
            if manager.booleanOperation(copy, b, adsk.fusion.BooleanTypes.IntersectionBooleanType):
                return copy.volume * 1000
        except RuntimeError:
            pass
        return None

    def combined(values, reducer):
        return None if any(value is None for value in values) else reducer(values)

    def placed(body, face, radius, angle):
        copy = manager.copy(body)
        matrix = adsk.core.Matrix3D.create()
        matrix.translation = adsk.core.Vector3D.create(
            (face + .79375 + 24.51689350514221 - 9.9375) / 10,
            (-20 + 19.875) / 10,
            (radius + 125.21255087969145 - 108.63946096) / 10)
        assert manager.transform(copy, matrix)
        rotation = adsk.core.Matrix3D.create()
        assert rotation.setToRotation(math.radians(angle), axis, point(0, 0, 0))
        assert manager.transform(copy, rotation)
        return copy

    rows = []

    def check(label, face, radius):
        maxima = {"mango_vs_material_mm3": 0.0, "plaquita_vs_material_mm3": 0.0,
                  "plaquita_vs_objetivo_mm3": 0.0, "herramienta_vs_anillos_mm3": 0.0}
        worst = {}
        uncertain = {key: [] for key in maxima}
        for angle in range(0, 360, 30):
            h, i = placed(holder, face, radius, angle), placed(insert, face, radius, angle)
            values = {"mango_vs_material_mm3": combined([overlap(h, fixed), overlap(h, local)], sum),
                      "plaquita_vs_material_mm3": combined([overlap(i, fixed), overlap(i, local)], sum),
                      "plaquita_vs_objetivo_mm3": overlap(i, target),
                      "herramienta_vs_anillos_mm3": combined([overlap(tool, ring) for tool in (h, i) for ring in rings], max)}
            for key, value in values.items():
                if value is None:
                    uncertain[key].append(angle)
                elif value > maxima[key]:
                    maxima[key], worst[key] = value, angle
        rows.append({"tramo": label, "cara_equivalente_x_mm": face, "centro_radio_mm": radius,
                     "maximos_resueltos": maxima, "angulo_maximo_grados": worst,
                     "angulos_indeterminados": {k: v for k, v in uncertain.items() if v}})

    faces = [-75.25, -75.5, -75.75, -76.0]
    stop = 17.79375
    for k, face in enumerate(faces):
        # Al entrar desde R36 se comprueba el acercamiento final de 1 mm.
        for step in range(5):
            check("aproximacion", face + 1 - step * .25, 36)
        # Construcción ideal del estado tras el corte, sin declarar el filo.
        count = math.ceil((34.4 - stop) / .2)
        for n in range(count + 1):
            radius = max(stop, 34.4 - n * .2)
            torus = manager.createTorus(point((face + .79375) / 10, 0, 0), axis,
                                        radius / 10, .79375 / 10)
            assert manager.booleanOperation(local, torus, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        for step in range(5):
            check("retirada_axial", face + step * .25, stop)
        for step in range(10):
            check("retorno_radial", face + 1, stop + (36 - stop) * step / 9)
        if k < len(faces) - 1:
            check("cambio_capa", faces[k + 1] + 1, 36)
    print(json.dumps({"sha256": {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in FILES.items()},
                      "paso_angular_grados": 30, "paso_axial_mm": .25,
                      "radios_retorno": 10, "paso_corte_ideal_mm": .2,
                      "radio_centro_final_mm": stop, "filas": rows,
                      "limite": "Contacto plaquita-material no distingue filo de flanco; estados con toros ideales, muestreo discreto, sin sincronizar giro y avance ni validar amarre."}, ensure_ascii=False))
    for doc in reversed(docs):
        doc.close(False)
