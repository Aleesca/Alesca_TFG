"""Mallado de culata dentro de Mechanical, sin resolver ni asignar propiedades.

Ejecutar con PyMechanical (IronPython). Requiere una sesion nueva: no borra
un proyecto abierto. La malla solo se exporta si contiene tetraedros tet10.
El resultado conserva unidades y huellas; su calidad se verifica despues.
"""

# ruff: noqa: F821, UP010
from __future__ import unicode_literals

import gzip
import hashlib
import json
import os
import time


def mallar_culata(
    step, salida, h_mm=10.0, minimo_mm=0.5, independiente=False, archivo_script=None
):
    if not archivo_script:
        raise RuntimeError(
            "Indique el archivo del script ejecutado para registrar su huella"
        )
    with open(archivo_script, "rb") as source:
        script_fingerprint = hashlib.sha256(source.read()).hexdigest()
    bodies = [
        b
        for a in ExtAPI.DataModel.GeoData.Assemblies
        for p in a.Parts
        for b in p.Bodies
    ]
    if bodies:
        raise RuntimeError("Se requiere una sesion nueva, sin geometria importada")
    with open(step, "rb") as source:
        fingerprint = hashlib.sha256(source.read()).hexdigest()
    started = time.time()
    geometry = Model.GeometryImportGroup.AddGeometryImport()
    preferences = Ansys.ACT.Mechanical.Utilities.GeometryImportPreferences()
    preferences.ProcessNamedSelections = True
    geometry.Import(
        step,
        Ansys.Mechanical.DataModel.Enums.GeometryImportPreference.Format.Automatic,
        preferences,
    )
    bodies = [
        b
        for a in ExtAPI.DataModel.GeoData.Assemblies
        for p in a.Parts
        for b in p.Bodies
    ]
    if len(bodies) != 1:
        raise RuntimeError("Se esperaba un solo cuerpo")
    Model.AddStaticStructuralAnalysis()
    selection = ExtAPI.SelectionManager.CreateSelectionInfo(
        SelectionTypeEnum.GeometryEntities
    )
    selection.Ids = [bodies[0].Id]
    method = Model.Mesh.AddAutomaticMethod()
    method.Location = selection
    method.Method = MethodType.AllTriAllTet
    method.Algorithm = (
        MeshMethodAlgorithm.PatchIndependent
        if independiente
        else MeshMethodAlgorithm.PatchConforming
    )
    if independiente:
        method.MeshBasedDefeaturing = False
        method.MinimumSizeLimit = Quantity(str(minimo_mm) + " [mm]")
        method.MaximumElementSize = Quantity(str(h_mm) + " [mm]")
        method.CurvatureNormalAngle = Quantity("30 [deg]")
    Model.Mesh.ElementSize = Quantity(str(h_mm) + " [mm]")
    Model.Mesh.ElementOrder = ElementOrder.Quadratic
    directory = os.path.dirname(salida)
    if not os.path.isdir(directory):
        os.makedirs(directory)
    summary_path = salida[:-8] + ".resumen.json"
    initial = {
        "estado": "mallado_en_curso_sin_resultado",
        "geometria": step,
        "sha256_geometria": fingerprint,
        "sha256_script": script_fingerprint,
        "caras_importadas": len(bodies[0].Faces),
        "algoritmo": "PatchIndependent" if independiente else "PatchConforming",
        "h_mm": h_mm,
        "minimo_independiente_mm": minimo_mm if independiente else None,
        "eliminacion_detalles": bool(method.MeshBasedDefeaturing),
    }
    with open(summary_path, "wb") as target:
        target.write(json.dumps(initial).encode("utf-8"))
    Model.Mesh.GenerateMesh()
    mesh = ExtAPI.DataModel.MeshDataByName("Global")
    nodes = []
    tetrahedra = []
    triangles = []
    types = {}
    for node_id in mesh.NodeIds:
        node = mesh.NodeById(node_id)
        nodes.append([int(node_id), node.X, node.Y, node.Z])
    for element_id in mesh.ElementIds:
        element = mesh.ElementById(element_id)
        key = str(element.Type)
        types[key] = types.get(key, 0) + 1
        connectivity = list(element.NodeIds)
        if len(connectivity) == 10 and "Tet" in key:
            tetrahedra.append(connectivity)
        elif len(connectivity) == 6 and "Tri" in key:
            triangles.append(connectivity)
    report = {
        "estado": "malla_exportada_sin_resolver" if tetrahedra else "malla_fallida",
        "programa": str(ExtAPI.DataModel.Project.ProductVersion),
        "unidad": str(mesh.Unit),
        "solido": step,
        "sha256_step": fingerprint,
        "sha256_geometria": fingerprint,
        "sha256_script": script_fingerprint,
        "caras_importadas": len(bodies[0].Faces),
        "h_mm": h_mm,
        "minimo_independiente_mm": minimo_mm if independiente else None,
        "algoritmo": "PatchIndependent" if independiente else "PatchConforming",
        "tipos": types,
        "num_nodos": len(nodes),
        "num_tetraedros": len(tetrahedra),
        "tiempo_s": time.time() - started,
        "eliminacion_detalles": bool(method.MeshBasedDefeaturing),
        "mensajes": [
            {"texto": str(m.DisplayString), "severidad": str(m.Severity)}
            for m in ExtAPI.Application.Messages
        ],
        "nodos": nodes if tetrahedra else [],
        "tet10": tetrahedra,
        "tri6": triangles if tetrahedra else [],
        "limite": "Solo mallado. Sin cargas, materiales asignados ni deformacion calculada.",
    }
    with gzip.open(salida, "wb") as target:
        target.write(json.dumps(report).encode("utf-8"))
    summary = {k: v for k, v in report.items() if k not in ("nodos", "tet10", "tri6")}
    with open(summary_path, "wb") as target:
        target.write(json.dumps(summary).encode("utf-8"))
    if not tetrahedra:
        raise RuntimeError("Mechanical no produjo tetraedros: " + str(types))
    return {"archivo": salida, "tetraedros": len(tetrahedra), "nodos": len(nodes)}
