"""Sondea accesos candidatos desde el exterior; no modifica el CAD.

Ejecutar mediante MCP de Fusion con readOnly=true. Son rayos discretos,
no una comprobación del volumen de acceso ni de la solución de cierre.
"""

import hashlib
import importlib.util
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def run(_context: str):
    module_path = ROOT / "scripts/fusion_interfaces_piezas.py"
    spec = importlib.util.spec_from_file_location("interfaces_piezas", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    doc, design, body = module.checked_body(
        adsk.core.Application.get(), "Ciguenal v1", "Ciguenal v1",
        "results/definicion-piezas/ciguenal-fusion.json",
    )
    component = next(c for c in design.allComponents if c.name == "Ciguenal v1")
    ids = {face.tempId: f"F{i:03d}" for i, face in enumerate(body.faces)}
    source = ROOT / "results/definicion-piezas/fabricabilidad-fusion.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    rows = []
    for index, corner, sign in [(2, 1, -1), (3, 2, 1)]:
        vertices = data["ciguenal"][index]["segmented_candidate"]["vertices_mm"]
        delta = [vertices[2][i] - vertices[1][i] for i in range(3)]
        length = math.sqrt(sum(x * x for x in delta))
        u = [sign * x / length for x in delta]
        assert abs(u[1]) < 1e-10
        perp = [u[2], 0, -u[0]]
        rays = []
        for k in range(17):
            theta = 2 * math.pi * (k - 1) / 16
            offset = [0, 0, 0] if k == 0 else [
                2.5 * (math.cos(theta) * perp[i] + math.sin(theta) * (i == 1))
                for i in range(3)
            ]
            start = [vertices[corner][i] + offset[i] + 300 * u[i] for i in range(3)]
            bb = body.boundingBox
            assert any(start[i] < bb.minPoint.asArray()[i] * 10 or
                       start[i] > bb.maxPoint.asArray()[i] * 10 for i in range(3))
            alternatives = []
            for tolerance in (1e-5, 1e-4):
                points = adsk.core.ObjectCollection.create()
                hits = component.findBRepUsingRay(
                    adsk.core.Point3D.create(*(x / 10 for x in start)),
                    adsk.core.Vector3D.create(*(-x for x in u)),
                    adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
                    tolerance, False, points,
                )
                found = []
                for i, face in enumerate(hits):
                    native = face.nativeObject if face.nativeObject else face
                    position = [x * 10 for x in points.item(i).asArray()]
                    distance = sum((position[j] - start[j]) * -u[j] for j in range(3))
                    if 0 <= distance <= 300:
                        found.append({"cara": ids[native.tempId], "distancia_mm": distance})
                found.sort(key=lambda hit: hit["distancia_mm"])
                assert found
                alternatives.append(found)
            rays.append({"rayo": k, "desplazamiento_mm": offset,
                         "impactos_por_tolerancia": alternatives})
        rows.append({"conjunto": index + 1, "esquina_mm": vertices[corner],
                     "direccion_hacia_exterior": u, "rayos": rays})
    paths = ["scripts/fusion_accesos_ciguenal.py", "scripts/fusion_interfaces_piezas.py",
             "results/definicion-piezas/ciguenal-fusion.json",
             "results/definicion-piezas/fabricabilidad-fusion.json"]
    result = {"documento": doc.name, "version": doc.dataFile.versionNumber,
              "cuerpo": body.name, "tolerancias_consulta_cm": [1e-5, 1e-4],
              "inicio_a_distancia_mm": 300, "radios_mm": [0, 2.5], "conjuntos": rows,
              "limite": "Rayos discretos sobre el sólido original con galerías curvas. No demuestran contención continua, ausencia de otras galerías tras sustituirlas, volumen de herramienta ni espacio o integridad de cierre.",
              "huellas_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}}
    output = ROOT / "results/definicion-piezas/accesos-ciguenal-fusion.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output}: {len(rows)} conjuntos; documento modificado={doc.isModified}")
