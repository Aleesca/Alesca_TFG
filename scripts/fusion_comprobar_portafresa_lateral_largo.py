"""Muestreo de interferencia del portafresa lateral en Fusion MCP.

No guarda el CAD ni sustituye el barrido completo o los amarres.
"""
import json
import tempfile
import zipfile
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
PACKAGE = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/conjunto-coromill-245-cat40-largo-incompleto-gtc.zip"
ENTRY = "product_3d_models_basic/TFG CUL lateral 245 CAT40 largo INCOMPLETO.stp"


def run(_context: str):
    app = adsk.core.Application.get()
    manager = app.importManager
    tm = adsk.fusion.TemporaryBRepManager.get()
    results = []
    with tempfile.TemporaryDirectory(prefix="tfg-fresa-lateral-") as directory:
        path = Path(directory) / "conjunto.stp"
        with zipfile.ZipFile(PACKAGE) as archive:
            path.write_bytes(archive.read(ENTRY))
        tool_doc = manager.importToNewDocument(manager.createSTEPImportOptions(str(path)))
        design = adsk.fusion.Design.cast(tool_doc.products.itemByProductType("DesignProductType"))
        tools = [b for c in design.allComponents for b in c.bRepBodies]
        holder = next(b for b in tools if b.faces.count == 28)
        for name, cad, faces in (("preforma", "preforma-culata-estudio.f3d", 791),
                                  ("final", "culata-radios-estudio.f3d", 817)):
            doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(str(ROOT / "data/cad/estudio" / cad)))
            model = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
            bodies = [b for c in model.allComponents for b in c.bRepBodies]
            assert len(bodies) == 1 and bodies[0].faces.count == faces
            for side in (-1, 1):
                for height in (0, 20, 40, 60, 80.559146):
                    origin = [-575.978878305483, side * (90 + 151.6144387879), height]
                    matrix = adsk.core.Matrix3D.create()
                    assert matrix.setWithArray([1, 0, 0, origin[0]/10, 0, 0, side, origin[1]/10,
                                                0, -side, 0, origin[2]/10, 0, 0, 0, 1])
                    probe = tm.copy(holder)
                    assert tm.transform(probe, matrix)
                    assert tm.booleanOperation(probe, bodies[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    results.append({"estado_pieza": name, "lado": side, "z_mm": height,
                                    "interseccion_mm3": probe.volume * 1000, "caras": probe.faces.count})
            doc.close(False)
        tool_doc.close(False)
    print("RESULTADOS", json.dumps(results, ensure_ascii=False))
