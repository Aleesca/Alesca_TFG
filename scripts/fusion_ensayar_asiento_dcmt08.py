"""Criba de asiento de DCMT 070208 en SDJCR 2020K07; ejecutar en Fusion.

Importa y cierra documentos temporales. No acredita asiento ni trayectoria.
"""

import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
FOLDER = ROOT / "data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local"


def run(_context: str):
    app = adsk.core.Application.get()
    manager = adsk.fusion.TemporaryBRepManager.get()
    documents = []
    for filename in ("SDJCR-2020K07-fabricante.stp", "DCMT-070208-PM-4335-fabricante.stp"):
        document = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(FOLDER / filename))
        )
        documents.append(document)
        design = adsk.fusion.Design.cast(app.activeProduct)
        if len(documents) == 1:
            cut = next(b for c in design.allComponents if c.name == "CUT" for b in c.bRepBodies)
            holder = next(b for c in design.allComponents if c.name == "NOCUT" for b in c.bRepBodies)
        else:
            insert = next(b for c in design.allComponents if c.name == "IsoTurningInsert" for b in c.bRepBodies)

    def overlap(a, b):
        result = manager.copy(a)
        assert manager.booleanOperation(result, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return result.volume * 1000

    rows = []
    for i in range(21):
        angle = 86 + i / 10
        t = math.radians(angle)
        ux, uz = math.cos(t), math.sin(t)
        vx, vz = math.sin(t), -math.cos(t)
        matrix = adsk.core.Matrix3D.create()
        matrix.setWithArray([
            ux, vx, 0, (-21.8995045359955 - ux * 6.099118253133451 - vx * 3.175) / 10,
            0, 0, 1, 2,
            uz, vz, 0, (-120.76910615784 - uz * 6.099118253133451 - vz * 3.175) / 10,
            0, 0, 0, 1,
        ])
        body = manager.copy(insert)
        assert manager.transform(body, matrix)
        rows.append({"angulo_grados": angle, "comun_con_CUT_mm3": overlap(body, cut),
                     "interferencia_con_NOCUT_mm3": overlap(body, holder)})
    print(json.dumps(rows))
    for document in reversed(documents):
        document.close(False)
