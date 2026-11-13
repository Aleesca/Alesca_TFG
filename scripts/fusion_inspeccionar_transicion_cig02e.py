"""Evidencia nominal CIG-02E; ejecutar por MCP Fusion, sin tocar documentos ajenos.

Importa los tres STEP a documentos temporales, lee geometría y los cierra.
No construye una trayectoria CAM ni modifica los archivos de entrada.
"""

import hashlib
import json
import math
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(r"G:\Mi unidad\00_Mecanica\00_TFG")
BASE = "data/cad/estudio/"
LOCAL = BASE + "estados-ciguenal-propuesta-A/reserva-local/"
FILES = {
    "objetivo": (
        BASE + "ciguenal-estudio.step",
        "ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44",
    ),
    "h4": (
        LOCAL + "H4-tras-M3.step",
        "b17782e0e0e65d44019a2bb3aea6b33b17246fc28510e2d43b7f79e1202e45a5",
    ),
    "conjunto": (
        LOCAL + "SDJCR-DCMT08-conjunto-detallado.stp",
        "38e6a961baf0dcfb7540234e0e74287682859bfd222483da7945e5f56515bf50",
    ),
}


def xyz(point):
    return [v * 10 for v in point.asArray()]


def run(_context: str):
    app = adsk.core.Application.get()
    original = app.activeDocument
    report = {
        "fusion_version": app.version,
        "unidades": "mm; volumen mm3",
        "archivos": {},
    }
    manager = adsk.fusion.TemporaryBRepManager.get()
    for name, (relative, expected) in FILES.items():
        path = ROOT / relative
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if sha != expected:
            raise ValueError("Huella distinta: " + relative)
        doc = app.importManager.importToNewDocument(
            app.importManager.createSTEPImportOptions(str(path))
        )
        if doc is None:
            raise RuntimeError("Importación fallida: " + relative)
        try:
            design = adsk.fusion.Design.cast(app.activeProduct)
            root = design.rootComponent
            row = {
                "archivo": relative,
                "sha256": sha,
                "cuerpos": [],
                "transformaciones": [],
            }
            bodies = list(root.bRepBodies)
            for occ in root.allOccurrences:
                row["transformaciones"].append(
                    {
                        "componente": occ.component.name,
                        "matriz_cm": occ.transform2.asArray(),
                    }
                )
                for source in occ.component.bRepBodies:
                    body = manager.copy(source)
                    if not manager.transform(body, occ.transform2):
                        raise RuntimeError("Transformación fallida")
                    bodies.append(body)
            for body in bodies:
                item = {
                    "caras": body.faces.count,
                    "volumen_mm3": body.volume * 1000,
                    "caja_mm": [
                        xyz(body.boundingBox.minPoint),
                        xyz(body.boundingBox.maxPoint),
                    ],
                }
                if name != "conjunto":
                    selected = []
                    for i, face in enumerate(body.faces):
                        box, geom = face.boundingBox, face.geometry
                        lo, hi = box.minPoint.x * 10, box.maxPoint.x * 10
                        planar = geom.objectType == adsk.core.Plane.classType()
                        axial = planar and abs(abs(geom.normal.x) - 1) < 1e-7
                        cylinder = geom.objectType == adsk.core.Cylinder.classType()
                        if (
                            (lo >= -81 and hi <= -74)
                            or (
                                cylinder
                                and any(
                                    abs(geom.radius * 10 - r) < 1e-6
                                    for r in (16, 17, 32.3)
                                )
                            )
                            or (
                                axial
                                and any(
                                    abs(lo - x) < 1e-5
                                    for x in (-658.7, -656.7, -640, 70, 73)
                                )
                            )
                        ):
                            entry = {
                                "indice_local": i,
                                "tipo": geom.objectType,
                                "caja_mm": [xyz(box.minPoint), xyz(box.maxPoint)],
                            }
                            if geom.objectType == adsk.core.Cylinder.classType():
                                entry["radio_mm"] = geom.radius * 10
                                entry["bucles"] = [
                                    {
                                        "exterior": loop.isOuter,
                                        "x_mm": [
                                            [
                                                e.boundingBox.minPoint.x * 10,
                                                e.boundingBox.maxPoint.x * 10,
                                            ]
                                            for e in loop.edges
                                        ],
                                    }
                                    for loop in face.loops
                                ]
                            if geom.objectType == adsk.core.Cone.classType():
                                entry.update(
                                    {
                                        "radio_mm": geom.radius * 10,
                                        "semiangulo_rad": geom.halfAngle,
                                        "origen_mm": xyz(geom.origin),
                                        "eje": geom.axis.asArray(),
                                    }
                                )
                            selected.append(entry)
                    item["caras_locales_y_referencias"] = selected
                else:
                    arcs = []
                    for i, edge in enumerate(body.edges):
                        geom = edge.geometry
                        if (
                            geom.objectType != adsk.core.Arc3D.classType()
                            or abs(geom.radius * 10 - 0.79375) > 1e-6
                        ):
                            continue
                        ok, start, end = edge.evaluator.getParameterExtents()
                        if not ok:
                            raise RuntimeError("Extremos de arco indeterminados")
                        points = []
                        for t in (start, (start + end) / 2, end):
                            ok, p = edge.evaluator.getPointAtParameter(t)
                            if not ok:
                                raise RuntimeError("Evaluación de arco fallida")
                            points.append(xyz(p))
                        arcs.append(
                            {
                                "indice_local": i,
                                "radio_mm": geom.radius * 10,
                                "centro_mm": xyz(geom.center),
                                "normal": geom.normal.asArray(),
                                "longitud_mm": edge.length * 10,
                                "puntos_inicio_medio_fin_mm": points,
                                "angulos_xz_grados": [
                                    math.degrees(
                                        math.atan2(
                                            p[2] - geom.center.z * 10,
                                            p[0] - geom.center.x * 10,
                                        )
                                    )
                                    for p in points
                                ],
                            }
                        )
                    item["arcos_R079375"] = arcs
                row["cuerpos"].append(item)
            report["archivos"][name] = row
        finally:
            if not doc.close(False):
                raise RuntimeError("No se cerró el documento temporal")
    original.activate()
    report["limites"] = (
        "Importaciones frescas nominales. Índices locales; sin U ni garantía de identidad BRep por firma parcial. Arcos candidatos: la geometría no identifica por sí sola un filo cortante. Sin barrido, amarre real ni aceptación axial."
    )
    print(json.dumps(report, ensure_ascii=False))
