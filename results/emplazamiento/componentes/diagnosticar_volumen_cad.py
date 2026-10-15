"""Diagnóstico reproducible de volumen; conserva STEP y resultados históricos.

Ejecutar desde la raíz con scripts/uv.ps1 run --locked --extra cad python
results/emplazamiento/2026-10-15-continuacion/diagnosticar_volumen_cad.py
La estabilidad numérica no constituye una cota rigurosa del error geométrico.
"""

import argparse
import hashlib
import importlib.metadata
import json
from collections import Counter
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepCheck import BRepCheck_Analyzer, BRepCheck_Shell
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.collections import Sequence_TDF_Label
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SHELL, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
HISTORICAL = ROOT / 'results/emplazamiento/2026-10-13-recogida-continuacion'
PARTS = [('Ciguenal.step', 'Ciguenal v1', 'ciguenal-geometria.json'),
         ('Culata.step', 'Culata', 'culata-geometria.json')]
RESOLUTIONS = [(0.4, 0.15), (0.15, 0.10), (0.05, 0.05)]
EDGE_QUANTIZATION_MM = 1e-5


def sha(data):
    return hashlib.sha256(data).hexdigest()


def shapes(shape, kind):
    explorer = TopExp_Explorer(shape, kind)
    while explorer.More():
        yield explorer.Current()
        explorer.Next()


def read_body(path, product):
    reader = STEPCAFControl_Reader()
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise ValueError('No se pudo leer el STEP')
    reader.ChangeReader().SetSystemLengthUnit(1.0)
    if not reader.Transfer(doc):
        raise ValueError('No se pudo transferir el STEP')
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    labels = Sequence_TDF_Label()
    tool.GetShapes(labels)
    chosen = []
    for index in range(1, labels.Length() + 1):
        label = labels.Value(index)
        attribute = TDataStd_Name()
        if (label.FindAttribute(TDataStd_Name.GetID_s(), attribute)
                and attribute.Get().ToExtString() == product):
            chosen.append(label)
    if len(chosen) != 1 or tool.IsAssembly_s(chosen[0]):
        raise ValueError('La selección no identifica un cuerpo único')
    result = XCAFDoc_ShapeTool.GetShape_s(chosen[0])
    if len(list(shapes(result, TopAbs_SOLID))) != 1:
        raise ValueError('Se requiere exactamente un sólido')
    return result


def tetra_mesh(shape, deflection, angle):
    # Sólo se añaden triangulaciones al objeto temporal en memoria.
    BRepTools.Clean_s(shape)
    mesh = BRepMesh_IncrementalMesh(shape, deflection, False, angle, False)
    tetra_volume = 0.0
    total_triangles = 0
    degenerate_triangles = 0
    absent_faces = []
    boundary_edges = Counter()
    boundary_signs = Counter()
    face_count = 0
    for face_count, raw_face in enumerate(shapes(shape, TopAbs_FACE), 1):
        face = TopoDS.Face(raw_face)
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is None or tri.NbTriangles() == 0:
            absent_faces.append(face_count)
            continue
        nodes = np.array([tri.Node(i).Coord() for i in range(1, tri.NbNodes() + 1)])
        transform = loc.Transformation()
        matrix = np.array([[transform.Value(i, j) for j in range(1, 4)]
                           for i in range(1, 4)])
        translation = np.array([transform.Value(i, 4) for i in range(1, 4)])
        nodes = nodes @ matrix.T + translation
        triangles = np.array([tri.Triangle(i).Get()
                              for i in range(1, tri.NbTriangles() + 1)], dtype=np.int64) - 1
        if face.Orientation() == TopAbs_REVERSED:
            triangles = triangles[:, [0, 2, 1]]
        a, b, c = (nodes[triangles[:, i]] for i in range(3))
        tetra_volume += float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6.0)
        degenerate_triangles += int(np.count_nonzero(
            np.linalg.norm(np.cross(b-a, c-a), axis=1) <= 1e-16))
        total_triangles += len(triangles)
        # Se auditan los bordes de cada cara; las aristas interiores se cancelan.
        oriented = np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]],
                                   triangles[:, [2, 0]]])
        unordered = np.sort(oriented, axis=1)
        _, first, counts = np.unique(unordered, axis=0, return_index=True, return_counts=True)
        for edge in oriented[first[counts == 1]]:
            p, q = (tuple(np.rint(nodes[v] / EDGE_QUANTIZATION_MM).astype(np.int64))
                    for v in edge)
            if p == q:
                continue
            key = tuple(sorted((p, q)))
            boundary_edges[key] += 1
            boundary_signs[key] += 1 if (p, q) == key else -1
    open_edges = sum(count == 1 for count in boundary_edges.values())
    nonmanifold = sum(count > 2 for count in boundary_edges.values())
    inconsistent = sum(boundary_edges[key] == 2 and sign != 0
                       for key, sign in boundary_signs.items())
    complete = not absent_faces
    closed_audit = complete and open_edges == nonmanifold == inconsistent == 0
    return {
        'deflexion_lineal_mm': deflection, 'deflexion_angular_rad': angle,
        'deflexion_relativa': False, 'paralelo': False, 'mallador_is_done': mesh.IsDone(),
        'caras_totales': face_count, 'caras_sin_triangulos': absent_faces,
        'numero_caras_sin_triangulos': len(absent_faces),
        'triangulos_disponibles': total_triangles,
        'triangulos_degenerados': degenerate_triangles,
        'numero_triangulos_ausentes': None if absent_faces else 0,
        'limite_recuento_ausentes': 'No se conoce cuántos triángulos requerirían las caras sin malla.',
        'malla_cubre_todas_caras': complete,
        'auditoria_bordes_cuantizacion_mm': EDGE_QUANTIZATION_MM,
        'bordes_abiertos': open_edges, 'bordes_no_manifold': nonmanifold,
        'bordes_orientacion_incoherente': inconsistent,
        'malla_cerrada_y_orientada_segun_auditoria': closed_audit,
        'suma_tetraedros_firmados_mm3': tetra_volume,
        'volumen_malla_completa_mm3': tetra_volume if complete else None,
        'sin_fallback_a_superficies': True,
        'limite': 'La cuantización de vértices es una auditoría numérica, no prueba topológica rigurosa. La suma de una malla incompleta depende del origen y no es volumen del cuerpo.',
    }


def diagnose(filename, product, historical_filename):
    path = ROOT / 'data/cad' / filename
    original = path.read_bytes()
    historical_path = HISTORICAL / historical_filename
    historical = json.loads(historical_path.read_text(encoding='utf-8'))
    old_hash = historical['trazabilidad']['sha256_entrada']
    shape = read_body(path, product)
    standard = BRepCheck_Analyzer(shape)
    exact = BRepCheck_Analyzer(shape, True, False, True)
    shell_checks = []
    for shell in shapes(shape, TopAbs_SHELL):
        check = BRepCheck_Shell(TopoDS.Shell(shell))
        shell_checks.append({'cierre': str(check.Closed()),
                             'orientacion': str(check.Orientation())})
    classifier = BRepClass3d_SolidClassifier(shape)
    classifier.PerformInfinitePoint(1e-7)
    integrations = []
    for eps in [1e-4, 1e-6, 1e-8]:
        props = GProp_GProps()
        error = BRepGProp.VolumeProperties_s(shape, props, Eps=eps,
                                            OnlyClosed=True, SkipShared=True)
        integrations.append({'eps_solicitado': eps, 'only_closed': True,
                             'skip_shared': True, 'volumen_mm3': props.Mass(),
                             'error_relativo_estimado_integrador': error})
    reference = integrations[-1]['volumen_mm3']
    for row in integrations:
        row['diferencia_relativa_frente_eps_menor'] = row['volumen_mm3'] / reference - 1
    meshes = [tetra_mesh(shape, d, a) for d, a in RESOLUTIONS]
    for row in meshes:
        row['diferencia_relativa_vs_analitico'] = (
            row['volumen_malla_completa_mm3'] / reference - 1
            if row['malla_cubre_todas_caras'] else None)
    if path.read_bytes() != original:
        raise RuntimeError('La entrada ha cambiado durante el diagnóstico')
    return {
        'producto': product, 'unidad_longitud': 'mm', 'unidad_volumen': 'mm3',
        'fuente': {'ruta': path.relative_to(ROOT).as_posix(), 'sha256_fisico': sha(original),
                   'sha256_crlf_a_lf': sha(original.replace(b'\r\n', b'\n')),
                   'sha256_historico': old_hash,
                   'equivalencia_historica_solo_crlf_a_lf': sha(original.replace(b'\r\n', b'\n')) == old_hash,
                   'crlf': original.count(b'\r\n'),
                   'resultado_historico': historical_path.relative_to(ROOT).as_posix(),
                   'sha256_resultado_historico': sha(historical_path.read_bytes())},
        'numero_solidos': len(list(shapes(shape, TopAbs_SOLID))),
        'validez_estandar': standard.IsValid(), 'validez_exacta': exact.IsValid(),
        'caras_fallan_exacta': sum(not exact.IsValid(face) for face in shapes(shape, TopAbs_FACE)),
        'shells': shell_checks, 'clasificacion_punto_infinito': str(classifier.State()),
        'tolerancia_clasificacion_mm': 1e-7,
        'integracion_analitica_adaptativa': integrations, 'triangulaciones': meshes,
        'masa_kg': None, 'volumen_para_contrato_original': None,
        'limite': 'Diagnóstico de estabilidad numérica. No certifica tolerancias, función industrial, preforma ni masa. La convergencia no es una cota rigurosa del error geométrico; la densidad es una hipótesis separada.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, default=HERE / 'volumen-cad-diagnostico.json')
    args = parser.parse_args()
    if args.salida.exists():
        raise FileExistsError('Se conserva el resultado existente; elija otra salida')
    report = {'metodo': 'Integración adaptativa BRepGProp y suma explícita de tetraedros orientados de todas las caras trianguladas, sin fallback geométrico.',
              'version_ocp': importlib.metadata.version('cadquery-ocp-novtk'),
              'version_numpy': np.__version__, 'sha256_codigo': sha(Path(__file__).read_bytes()),
              'sha256_uv_lock_fisico': sha((ROOT / 'uv.lock').read_bytes()),
              'resultados': [diagnose(*part) for part in PARTS]}
    args.salida.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for row in report['resultados']:
        print(json.dumps({'producto': row['producto'],
                          'validez_estandar': row['validez_estandar'],
                          'validez_exacta': row['validez_exacta'],
                          'mallas': [{key: mesh[key] for key in (
                              'deflexion_lineal_mm', 'deflexion_angular_rad',
                              'numero_caras_sin_triangulos', 'triangulos_disponibles',
                              'bordes_abiertos', 'bordes_no_manifold',
                              'bordes_orientacion_incoherente', 'diferencia_relativa_vs_analitico')}
                                    for mesh in row['triangulaciones']]}, ensure_ascii=False))


if __name__ == '__main__':
    main()
