"""Criba externa de pose ensayada de DCMT R0,8; ejecutar con MCP Fusion.

No corrige el asiento ni demuestra un barrido continuo o el amarre.
"""
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
FOLDER = ROOT / "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"


def run(_context):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    docs = []

    def load(path, component=None):
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        docs.append(doc)
        design = adsk.fusion.Design.cast(app.activeProduct)
        return next(b for c in design.allComponents if component is None or c.name == component for b in c.bRepBodies)

    def common(a, b):
        copy = manager.copy(a)
        assert manager.booleanOperation(copy, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return copy.volume * 1000

    try:
        stock = load(FOLDER / "H4-tras-M3.step")
        target = load(ROOT / "data/cad/estudio/ciguenal-estudio.step")
        insert = load(FOLDER / "DCMT-070208-PM-4335-fabricante.stp", "IsoTurningInsert")
        angle = math.radians(87)
        ux, uz = math.cos(angle), math.sin(angle)
        vx, vz = math.sin(angle), -math.cos(angle)
        seat = adsk.core.Matrix3D.create()
        seat.setWithArray([
            ux, vx, 0, (-21.8995045359955 - ux * 6.099118253133451 - vx * 3.175) / 10,
            0, 0, 1, 2,
            uz, vz, 0, (-120.76910615784 - uz * 6.099118253133451 - vz * 3.175) / 10,
            0, 0, 0, 1,
        ])
        seated = manager.copy(insert)
        assert manager.transform(seated, seat)
        samples = []
        for x in [-78, -77.5, -77, -76.5, -76]:
            r = -x - 46
            xc = x + 0.79375 / math.sqrt(2)
            rc = r + 0.79375 / math.sqrt(2)
            position = adsk.core.Matrix3D.create()
            position.translation = adsk.core.Vector3D.create((xc + 24.51689350514221) / 10, -2, (rc + 125.21255087969145) / 10)
            placed = manager.copy(seated)
            assert manager.transform(placed, position)
            samples.append({"x_mm": x, "plaquita_vs_H4_mm3": common(placed, stock), "plaquita_vs_objetivo_mm3": common(placed, target)})
        print(json.dumps({"pose": "87 grados, coaxial al CUT; sin acreditar asiento", "muestras": samples, "limite": "Muestras de pose final sin desbastar; el contacto con reserva puede ser corte. El objetivo completo no debe invadirse. No prueba trayectoria ni amarre."}))
    finally:
        for doc in reversed(docs):
            doc.close(False)
