"""Comprueba posiciones finales del portabrocas en Fusion, sin guardar CAD.

Ejecutar mediante MCP Fusion. El paquete de fabricante se extrae a temporal.
No verifica el barrido completo, el husillo ni la capacidad del amarre.
"""
import json
import math
import tempfile
import zipfile
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")
PACKAGE = ROOT / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/conjunto-corodrill-861-cat40-gtc.zip"
GEOMETRY = ROOT / "data/fabricacion/comprobacion-conductos.json"
PREFORM = ROOT / "data/cad/estudio/preforma-ciguenal-estudio.f3d"
ENTRY = "product_3d_models_basic/TFG CIG broca 861 portaherramientas CAT40.stp"


def normalize(a):
    length = math.sqrt(sum(x * x for x in a))
    return [v / length for v in a]


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def run(_context: str):
    app = adsk.core.Application.get()
    manager = app.importManager
    tm = adsk.fusion.TemporaryBRepManager.get()
    with tempfile.TemporaryDirectory(prefix="tfg-corodrill-") as directory:
        with zipfile.ZipFile(PACKAGE) as archive:
            extracted = Path(directory) / "conjunto.stp"
            extracted.write_bytes(archive.read(ENTRY))
        tool_doc = manager.importToNewDocument(manager.createSTEPImportOptions(str(extracted)))
        design = adsk.fusion.Design.cast(tool_doc.products.itemByProductType("DesignProductType"))
        tools = [body for component in design.allComponents for body in component.bRepBodies]
        assert len(tools) == 3 and sorted(x.faces.count for x in tools) == [5, 6, 26]
        holder = next(x for x in tools if x.faces.count == 26)
        shank = next(x for x in tools if x.faces.count == 6)
        work_doc = manager.importToNewDocument(manager.createFusionArchiveImportOptions(str(PREFORM)))
        work_design = adsk.fusion.Design.cast(work_doc.products.itemByProductType("DesignProductType"))
        bodies = [body for component in work_design.allComponents for body in component.bRepBodies]
        assert len(bodies) == 1 and bodies[0].faces.count == 133
        piece = bodies[0]
        geometry = json.loads(GEOMETRY.read_text(encoding="utf-8-sig"))
        reports = []
        for network in geometry["redes"]:
            for bore in network["bocas"]["ensayos_previos"]:
                p, node = bore["punto_mm"], bore["nudo_mm"]
                u = normalize([node[i] - p[i] for i in range(3)])
                z = [-x for x in u]
                ref = [0, 0, 1] if abs(z[2]) < 0.9 else [0, 1, 0]
                x = normalize(cross(ref, z))
                y = cross(z, x)
                tip_length = 2.5 / math.tan(math.radians(70))
                tip = [node[i] + u[i] * (5 + tip_length) for i in range(3)]
                origin = [tip[i] - 189.0 * u[i] for i in range(3)]
                transform = adsk.core.Matrix3D.create()
                assert transform.setWithArray([x[0], y[0], z[0], origin[0]/10,
                                               x[1], y[1], z[1], origin[1]/10,
                                               x[2], y[2], z[2], origin[2]/10,
                                               0, 0, 0, 1])
                parts = []
                for name, body in (("portaherramientas", holder), ("mango", shank)):
                    probe = tm.copy(body)
                    assert tm.transform(probe, transform)
                    assert tm.booleanOperation(probe, piece, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    parts.append({"pieza": name, "volumen_mm3": probe.volume * 1000,
                                  "caras": probe.faces.count, "aristas": probe.edges.count, "vertices": probe.vertices.count})
                # Cotas cilíndricas que contienen cada componente durante toda
                # la traslación coaxial desde punta 5 mm fuera hasta fin nominal.
                stroke = math.dist(p, node) + 5 + tip_length + 5
                sweep = []
                for name, radius, local_start, local_end in (("portaherramientas", 31.751, -68.0, 68.25),
                                                              ("mango", 3.001, -88.19, -32.0)):
                    start = adsk.core.Point3D.create(*[(origin[i] + z[i] * local_start)/10 for i in range(3)])
                    end = adsk.core.Point3D.create(*[(origin[i] + z[i] * (local_end + stroke))/10 for i in range(3)])
                    probe = tm.createCylinderOrCone(start, radius/10, end, radius/10)
                    assert tm.booleanOperation(probe, piece, adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    sweep.append({"pieza": name, "radio_cota_mm": radius, "carrera_mm": stroke,
                                  "volumen_mm3": probe.volume * 1000, "caras": probe.faces.count,
                                  "aristas": probe.edges.count, "vertices": probe.vertices.count})
                reports.append({"red": network["red"], "boca": bore["boca"],
                                "punta_mm": tip, "intersecciones_posicion_final": parts,
                                "intersecciones_cota_barrido": sweep})
        print("RESULTADOS", json.dumps(reports, ensure_ascii=False))
        work_doc.close(False)
        tool_doc.close(False)
