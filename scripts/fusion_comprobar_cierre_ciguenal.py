"""Criba local del mango CIG-02E y cajera/diente R3; no cambia archivos CAD.

Ejecutar por MCP Fusion, featureType=script. Importa copias locales y cierra
solo los documentos que crea. Las poses no certifican un barrido continuo.
"""

import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
FOLDER = "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    point = adsk.core.Point3D.create
    documents = []
    signatures = {}

    def load(path):
        file = ROOT / path
        signatures[path] = hashlib.sha256(file.read_bytes()).hexdigest()
        doc = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(file))
        )
        documents.append(doc)
        return adsk.fusion.Design.cast(app.activeProduct)

    h4 = load(f"{FOLDER}/H4-tras-M3.step")
    stock = next(b for c in h4.allComponents for b in c.bRepBodies)
    target_design = load("data/cad/estudio/ciguenal-estudio.step")
    target = next(b for c in target_design.allComponents for b in c.bRepBodies)
    holder_design = load(f"{FOLDER}/SDJCR-2020K07-fabricante.stp")
    holder = next(
        b
        for c in holder_design.allComponents
        if c.name == "NOCUT"
        for b in c.bRepBodies
    )
    insert_design = load(f"{FOLDER}/DCMT-070208-PM-4335-fabricante.stp")
    insert = next(b for c in insert_design.allComponents if c.name == "IsoTurningInsert" for b in c.bRepBodies)
    angle = math.radians(87)
    ux, uz, vx, vz = math.cos(angle), math.sin(angle), math.sin(angle), -math.cos(angle)
    seat = adsk.core.Matrix3D.create()
    seat.setWithArray([
        ux, vx, 0, (-21.8995045359955 - ux * 6.099118253133451 - vx * 3.175) / 10,
        0, 0, 1, 2,
        uz, vz, 0, (-120.76910615784 - uz * 6.099118253133451 - vz * 3.175) / 10,
        0, 0, 0, 1,
    ])
    seated = manager.copy(insert)
    assert manager.transform(seated, seat)

    def placed_insert(x, delta):
        r = -x - 46 + delta
        xc = x + 0.79375 / math.sqrt(2)
        rc = r + 0.79375 / math.sqrt(2)
        matrix = adsk.core.Matrix3D.create()
        matrix.translation = adsk.core.Vector3D.create(
            (xc + 24.51689350514221) / 10, -2, (rc + 125.21255087969145) / 10
        )
        copy = manager.copy(seated)
        assert manager.transform(copy, matrix)
        return copy

    def placed_holder(x, delta):
        r = -x - 46 + delta
        xc = x + 0.79375 / math.sqrt(2)
        rc = r + 0.79375 / math.sqrt(2)
        matrix = adsk.core.Matrix3D.create()
        matrix.translation = adsk.core.Vector3D.create(
            (xc + 24.51689350514221) / 10,
            -2,
            (rc + 125.21255087969145) / 10,
        )
        copy = manager.copy(holder)
        assert manager.transform(copy, matrix)
        return copy

    def overlap(a, b):
        copy = manager.copy(a)
        assert manager.booleanOperation(
            copy, b, adsk.fusion.BooleanTypes.IntersectionBooleanType
        )
        return copy.volume * 1000

    initial = [
        {
            "x_mm": x,
            "mango_vs_H4_mm3": overlap(placed_holder(x, 0), stock),
            "mango_vs_objetivo_mm3": overlap(placed_holder(x, 0), target),
        }
        for x in [-78, -77.5, -77, -76.5, -76]
    ]
    stage = manager.copy(stock)
    passes = []
    for delta in [1.4, 0.7, 0]:
        volumes = [
            overlap(placed_holder(-78 + i / 10, delta), stage) for i in range(31)
        ]
        passes.append(
            {
                "offset_radial_mm": delta,
                "poses": 31,
                "mango_vs_estado_previo_max_mm3": max(volumes),
                "plaquita_vs_objetivo_max_mm3": max(
                    overlap(placed_insert(-78 + i / 10, delta), target)
                    for i in range(31)
                ),
            }
        )
        # Retirada ideal local para construir el estado anterior de la siguiente
        # pasada; no sustituye un barrido del filo ni mecaniza el labio.
        core = manager.createCylinderOrCone(
            point(-7.8, 0, 0),
            (32 + delta) / 10,
            point(-7.5, 0, 0),
            (29 + delta) / 10,
        )
        cut = manager.createCylinderOrCone(point(-7.8, 0, 0), 10, point(-7.5, 0, 0), 10)
        assert manager.booleanOperation(
            cut, core, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )
        passes[-1]["retirada_ideal_vs_objetivo_mm3"] = overlap(cut, target)
        assert manager.booleanOperation(
            stage, cut, adsk.fusion.BooleanTypes.DifferenceBooleanType
        )

    def box(x, y, z, dx, dy, dz):
        return manager.createBox(
            adsk.core.OrientedBoundingBox3D.create(
                point(x / 10, y / 10, z / 10),
                adsk.core.Vector3D.create(1, 0, 0),
                adsk.core.Vector3D.create(0, 1, 0),
                dx / 10,
                dy / 10,
                dz / 10,
            )
        )

    slot = box(-657.95, 60, 0, 1.5, 14, 8)
    assert manager.booleanOperation(
        slot, box(-657.95, 60, 0, 1.5, 20, 2), adsk.fusion.BooleanTypes.UnionBooleanType
    )
    for y in [53, 67]:
        for z in [-1, 1]:
            cylinder = manager.createCylinderOrCone(
                point(-65.87, y / 10, z / 10),
                0.3,
                point(-65.72, y / 10, z / 10),
                0.3,
            )
            assert manager.booleanOperation(
                slot, cylinder, adsk.fusion.BooleanTypes.UnionBooleanType
            )
    tooth = box(-658.1, 60, 0, 1.2, 11, 7.95)
    remainder = manager.copy(tooth)
    assert manager.booleanOperation(
        remainder, slot, adsk.fusion.BooleanTypes.DifferenceBooleanType
    )

    print(
        json.dumps(
            {
                "script": "scripts/fusion_comprobar_cierre_ciguenal.py",
                "sha256_entradas": signatures,
                "pose_final_contra_reserva_sin_desbastar": initial,
                "pasadas_locales": passes,
                "cajera_R3_propuesta": {
                    "volumen_mm3": slot.volume * 1000,
                    "volumen_teorico_mm3": (160 - (4 - math.pi) * 9) * 1.5,
                    "diente_fuera_cajera_nominal_mm3": remainder.volume * 1000,
                    "solidos_cajera": slot.lumps.count,
                    "limite": "Prismas nominales; no incluye tolerancias, rebaba, radio de fondo real de la fresa, plato, deformación ni ensayo. Propuesta sin adopción en CAD vigente.",
                },
                "lectura": "La interferencia inicial del mango se evita en esta criba con tres estados previos; no se rechaza el proceso por el volumen aislado.",
                "limite": "Mango NOCUT y plaquita R08 en la pose ensayada de 87 grados, sin acreditar asiento. Retirada ideal entre poses: no demuestra que el filo la realice, ni barrido continuo, entradas, amarre o transferencia. No cambia CAD o tiempos vigentes.",
            }
        )
    )
    for doc in reversed(documents):
        doc.close(False)
