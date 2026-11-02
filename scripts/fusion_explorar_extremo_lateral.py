"""Muestrea un desplazamiento de pasada y los tres cuerpos del conjunto.

Solo evalúa colisiones nominales en posiciones discretas del sólido final.
Ejecutar desde Fusion MCP, sin guardar documentos.
"""
import json
import tempfile
import zipfile
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
PACKAGE = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/conjunto-coromill-245-cat40-incompleto-gtc.zip"
ENTRY = "product_3d_models_basic/TFG CUL lateral 245 CAT40 INCOMPLETO.stp"


def run(_context: str):
    app = adsk.core.Application.get()
    manager = app.importManager
    tm = adsk.fusion.TemporaryBRepManager.get()
    doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(
        str(ROOT / "data/cad/estudio/culata-radios-estudio.f3d")))
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    pieces = [b for c in design.allComponents for b in c.bRepBodies]
    assert len(pieces) == 1 and pieces[0].faces.count == 817
    results = []
    with tempfile.TemporaryDirectory(prefix="tfg-extremo-lateral-") as directory:
        path = Path(directory) / "conjunto.stp"
        with zipfile.ZipFile(PACKAGE) as archive:
            path.write_bytes(archive.read(ENTRY))
        tool_doc = manager.importToNewDocument(manager.createSTEPImportOptions(str(path)))
        tool_design = adsk.fusion.Design.cast(tool_doc.products.itemByProductType("DesignProductType"))
        bodies = [b for c in tool_design.allComponents for b in c.bRepBodies]
        assert sorted(b.faces.count for b in bodies) == [15, 24, 37]
        for side in (-1, 1):
            for x in (-560, -555, -550, -545, -540, -535, -530, -525, -522):
                for body in bodies:
                    for z in (5, 20, 40, 60, 80.559146):
                        matrix = adsk.core.Matrix3D.create()
                        assert matrix.setWithArray([1, 0, 0, x/10,
                            0, 0, side, side*(90+100.8144387879)/10,
                            0, -side, 0, z/10, 0, 0, 0, 1])
                        probe = tm.copy(body)
                        assert tm.transform(probe, matrix)
                        assert tm.booleanOperation(probe, pieces[0], adsk.fusion.BooleanTypes.IntersectionBooleanType)
                        results.append({"lado": side, "x_mm": x, "z_mm": z,
                                        "caras_del_cuerpo": body.faces.count,
                                        "interseccion_mm3": probe.volume*1000})
        tool_doc.close(False)
    doc.close(False)
    print("RESULTADOS", json.dumps(results))
