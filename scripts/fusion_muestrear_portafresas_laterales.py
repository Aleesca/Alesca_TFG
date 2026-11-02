"""Muestrea posiciones de dos portafresas en el sólido final, sin guardar CAD.

La ausencia de choques en muestras no demuestra un barrido ni su maquinabilidad.
Ejecutar únicamente a través del MCP de Fusion.
"""
import json
import tempfile
import zipfile
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
SOURCE = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones"
TOOLS = (
    ("051", "conjunto-coromill-245-cat40-incompleto-gtc.zip",
     "product_3d_models_basic/TFG CUL lateral 245 CAT40 INCOMPLETO.stp", 15, 100.8144387879),
    ("101", "conjunto-coromill-245-cat40-largo-incompleto-gtc.zip",
     "product_3d_models_basic/TFG CUL lateral 245 CAT40 largo INCOMPLETO.stp", 28, 151.6144387879),
)


def run(_context: str):
    app = adsk.core.Application.get()
    manager = app.importManager
    tm = adsk.fusion.TemporaryBRepManager.get()
    doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(
        str(ROOT / "data/cad/estudio/culata-radios-estudio.f3d")))
    model = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    bodies = [b for c in model.allComponents for b in c.bRepBodies]
    assert len(bodies) == 1 and bodies[0].faces.count == 817
    results = []
    with tempfile.TemporaryDirectory(prefix="tfg-fresas-") as directory:
        for code, package, entry, face_count, length in TOOLS:
            file = Path(directory) / "assembly.stp"
            with zipfile.ZipFile(SOURCE / package) as archive:
                file.write_bytes(archive.read(entry))
            tool_doc = manager.importToNewDocument(manager.createSTEPImportOptions(str(file)))
            design = adsk.fusion.Design.cast(tool_doc.products.itemByProductType("DesignProductType"))
            candidates = [b for c in design.allComponents for b in c.bRepBodies if b.faces.count == face_count]
            assert len(candidates) == 1
            holder = candidates[0]
            for side in (-1, 1):
                for i in range(8):
                    x = -575.978878305483 + i * 70.88
                    for height in (0, 20, 40, 60, 80.559146):
                        matrix = adsk.core.Matrix3D.create()
                        assert matrix.setWithArray([1, 0, 0, x/10, 0, 0, side, side*(90+length)/10,
                                                    0, -side, 0, height/10, 0, 0, 0, 1])
                        probe = tm.copy(holder)
                        assert tm.transform(probe, matrix)
                        assert tm.booleanOperation(probe, bodies[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
                        results.append({"portafresa": code, "lado": side, "pasada": i+1,
                                        "x_mm": x, "z_mm": height, "interseccion_mm3": probe.volume*1000})
            tool_doc.close(False)
    doc.close(False)
    print("RESULTADOS", json.dumps(results, ensure_ascii=False))
