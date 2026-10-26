"""Comprueba adyacencias de culata mediante el MCP de Fusion, sin editar CAD.

Ejecutar con readOnly=true. Fxxx se comprueba contra la medición de referencia;
el resultado describe la topología existente, no un alojamiento fabricable.
"""

import hashlib
import importlib.util
import json
from pathlib import Path

import adsk.core

ROOT = Path("G:/Mi unidad/00_Mecanica/00_TFG")


def run(_context: str):
    module_path = ROOT / "scripts/fusion_interfaces_piezas.py"
    spec = importlib.util.spec_from_file_location("interfaces_piezas", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    doc, _, body = module.checked_body(
        adsk.core.Application.get(), "Culata v2", "Culata",
        "results/definicion-piezas/culata-fusion.json",
    )
    ids = {face.tempId: index for index, face in enumerate(body.faces)}

    def neighbors(index):
        face = body.faces.item(index)
        indices = sorted({ids[n.tempId] for edge in face.edges for n in edge.faces
                          if n.tempId != face.tempId})
        return [{"cara": f"F{i:03d}",
                 "tipo": body.faces.item(i).geometry.objectType.split("::")[-1]}
                for i in indices]

    rows = []
    for guide in range(693, 701):
        torus = [n for n in neighbors(guide) if n["tipo"] == "Torus"]
        assert len(torus) == 1
        transition = int(torus[0]["cara"][1:])
        cylinders = [n for n in neighbors(transition)
                     if n["tipo"] == "Cylinder" and n["cara"] != f"F{guide:03d}"]
        assert len(cylinders) == 2
        lateral = [n for n in cylinders if int(n["cara"][1:]) in range(279, 283)
                   or int(n["cara"][1:]) in range(494, 498)]
        assert len(lateral) == 1
        seat = next(n for n in cylinders if n != lateral[0])
        seat_neighbors = neighbors(int(seat["cara"][1:]))
        assert sorted(n["tipo"] for n in seat_neighbors) == ["Cone", "Torus"]
        rows.append({"pared_vastago": f"F{guide:03d}",
                     "transicion": f"F{transition:03d}",
                     "boca_lateral": lateral[0]["cara"],
                     "pared_coaxial_camara": seat["cara"],
                     "adyacentes_pared_camara": seat_neighbors})
    distribution = []
    for i, face in enumerate(body.faces):
        geometry = face.geometry
        if (geometry.objectType == adsk.core.Cylinder.classType()
                and abs(geometry.radius * 20 - 11) < 0.001
                and abs(abs(geometry.axis.x) - 1) < 1e-5):
            distribution.append({"cara": f"F{i:03d}",
                                 "origen_eje_mm": [x * 10 for x in geometry.origin.asArray()],
                                 "envolvente_mm": [[x * 10 for x in p.asArray()] for p in
                                                    (face.boundingBox.minPoint, face.boundingBox.maxPoint)],
                                 "adyacentes": neighbors(i)})
    paths = ["scripts/fusion_entrega_culata.py", "scripts/fusion_interfaces_piezas.py",
             "results/definicion-piezas/culata-fusion.json"]
    result = {"documento": doc.name, "version": doc.dataFile.versionNumber,
              "cuerpo": body.name, "filas": rows,
              "cilindros_distribucion_diametro_11_mm": distribution,
              "limite": "Adyacencia por aristas de la revisión original; no demuestra apoyo de asiento, continuidad hidráulica, mecanizado ni aceptación.",
              "huellas_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}}
    output = ROOT / "results/definicion-piezas/entrega-culata-fusion.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{output}: {len(rows)} ejes de válvula y {len(distribution)} caras de distribución; documento modificado={doc.isModified}")
