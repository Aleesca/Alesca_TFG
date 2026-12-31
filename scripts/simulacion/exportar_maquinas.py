"""Pasa a GLB los STEP de máquinas y amarres exportados desde Fusion.

Cada componente queda en un nodo con su nombre. Las cotas están en pasos de 0,25 mm con el eje Z
hacia arriba, como en Fusion, y el nodo raíz las lleva a metros con el eje Y hacia arriba. Después,
``visor/aligerar.mjs`` simplifica las mallas y guarda los GLB comprimidos.
"""

import argparse
import json
import struct
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.collections import Sequence_TDF_Label
from OCP.gp import gp_Trsf
from OCP.Interface import Interface_Static
from OCP.Quantity import Quantity_ColorRGBA
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_ColorType, XCAFDoc_DocumentTool

from _comun import ROOT

DESTINO = ROOT / "build/maquinas"
FICHAS = ROOT / "visor/maquinas.json"
PASO_MM = 0.25
FLECHA_MM, ANGULO_RAD = 1.0, 0.6
GRIS = (0.6, 0.6, 0.6, 1.0)
# El STEP pierde la opacidad de los cristales. Con ella se ve trabajar la máquina cerrada.
VIDRIO = 0.25
# El STEP de Haas trae Y hacia arriba y el origen en el husillo. Los demás modelos y el plano
# parten de la esquina delantera izquierda, a ras de suelo.
COLOCACION_MM = {"haas-st-30l": ((1, 0, 0, 1350), (0, 0, -1, 559), (0, 1, 0, 1027))}


def explorar(forma, tipo):
    explorador = TopExp_Explorer(forma, tipo)
    while explorador.More():
        yield explorador.Current()
        explorador.Next()


def etiquetas(llenar):
    lista = Sequence_TDF_Label()
    llenar(lista)
    return [lista.Value(i) for i in range(1, lista.Length() + 1)]


def nombre(etiqueta):
    # Buscar un atributo ausente cierra el proceso.
    if etiqueta.IsNull() or not etiqueta.IsAttribute(TDataStd_Name.GetID_s()):
        return ""
    atributo = TDataStd_Name()
    etiqueta.FindAttribute(TDataStd_Name.GetID_s(), atributo)
    return atributo.Get().ToExtString().rsplit(":", 1)[0]


def malla_cara(cara):
    """Vértices, normales y triángulos orientados hacia fuera, en milímetros."""
    lugar = TopLoc_Location()
    malla = BRep_Tool.Triangulation_s(cara, lugar)
    if malla is None:
        return None
    malla.ComputeNormals()
    giro = lugar.Transformation()
    n = range(1, malla.NbNodes() + 1)
    puntos = [malla.Node(i).Transformed(giro) for i in n]
    normales = [malla.Normal(i).Transformed(giro) for i in n]
    indices = np.array([malla.Triangle(i).Get() for i in range(1, malla.NbTriangles() + 1)]) - 1
    puntos = np.array([(p.X(), p.Y(), p.Z()) for p in puntos])
    normales = np.array([(p.X(), p.Y(), p.Z()) for p in normales])
    if cara.Orientation() == TopAbs_REVERSED:
        return puntos, -normales, indices[:, ::-1]
    return puntos, normales, indices


def componentes(ruta, separar, vidrios=()):
    """Caras teseladas con su color, por componente de primer nivel y grupo de cuerpos separado."""
    lector = STEPCAFControl_Reader()
    Interface_Static.SetIVal_s("read.stepcaf.subshapes.name", 1)
    lector.SetNameMode(True)
    lector.SetColorMode(True)
    lector.ReadFile(str(ruta))
    documento = TDocStd_Document(TCollection_ExtendedString("maquina"))
    lector.Transfer(documento)
    formas = XCAFDoc_DocumentTool.ShapeTool_s(documento.Main())
    colores = XCAFDoc_DocumentTool.ColorTool_s(documento.Main())

    def color(forma, heredado):
        valor = Quantity_ColorRGBA()
        for tipo in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
            if colores.GetColor(forma, tipo, valor):
                c = valor.GetRGB()
                return c.Red(), c.Green(), c.Blue(), valor.Alpha()
        return heredado

    def caras(etiqueta, lugar, heredado):
        original = TDF_Label()
        if formas.GetReferredShape_s(etiqueta, original):
            lugar = lugar.Multiplied(formas.GetLocation_s(etiqueta))
            etiqueta = original
        if formas.IsAssembly_s(etiqueta):
            for hija in etiquetas(lambda s: formas.GetComponents_s(etiqueta, s, False)):
                yield from caras(hija, lugar, heredado)
            return
        forma = formas.GetShape_s(etiqueta)
        heredado = color(forma, heredado)
        cuerpos = list(explorar(forma, TopAbs_SOLID)) or [forma]
        for cuerpo in cuerpos:
            BRepMesh_IncrementalMesh(cuerpo, FLECHA_MM, False, ANGULO_RAD, True)
            tono = color(cuerpo, heredado)
            propia = TDF_Label()
            cuerpo_es = nombre(propia) if formas.FindSubShape(etiqueta, cuerpo, propia) else ""
            vidrio = cuerpo_es in vidrios or (
                "vidrio" in cuerpo_es.lower() and "marco" not in cuerpo_es.lower()
            )
            for cara in explorar(cuerpo, TopAbs_FACE):
                malla = malla_cara(TopoDS.Face(cara.Moved(lugar)))
                if malla:
                    suyo = color(cara, tono)
                    yield cuerpo_es, ((*suyo[:3], VIDRIO) if vidrio else suyo, malla)

    lugar = TopLoc_Location()
    if ruta.stem in COLOCACION_MM:
        giro = gp_Trsf()
        giro.SetValues(*(v for fila in COLOCACION_MM[ruta.stem] for v in fila))
        lugar = TopLoc_Location(giro)
    raiz = etiquetas(formas.GetFreeShapes)[0]
    for hija in etiquetas(lambda s: formas.GetComponents_s(raiz, s, False)):
        componente = nombre(hija)
        grupos = {}
        for cuerpo, cara in caras(hija, lugar, GRIS):
            grupo = next(
                (g for g, p in separar.get(componente, {}).items() if cuerpo.startswith(tuple(p))),
                None,
            )
            grupos.setdefault(f"{componente} / {grupo}" if grupo else componente, []).append(cara)
        yield from grupos.items()


class Glb:
    """Escritor mínimo de glTF 2.0 con cotas, normales y colores enteros."""

    def __init__(self):
        self.binario = bytearray()
        self.vistas, self.accesos, self.mallas, self.nodos = [], [], [], []

    def acceso(self, datos, tipo, destino, **extra):
        codigo = {"i1": 5120, "u1": 5121, "i2": 5122, "u2": 5123, "u4": 5125}[datos.dtype.str[1:]]
        # glTF exige que cada vértice empiece en múltiplo de cuatro bytes.
        ancho = datos.itemsize * (datos.shape[1] if datos.ndim > 1 else 1)
        relleno = -ancho % 4 if datos.ndim > 1 else 0
        if relleno:
            datos_b = datos.view("u1").reshape(len(datos), -1)
            cuerpo = np.pad(datos_b, ((0, 0), (0, relleno))).tobytes()
        else:
            cuerpo = datos.tobytes()
        vista = {
            "buffer": 0,
            "byteOffset": len(self.binario),
            "byteLength": len(cuerpo),
            "target": destino,
        }
        if datos.ndim > 1:
            vista["byteStride"] = ancho + relleno
        self.vistas.append(vista)
        self.binario += cuerpo + bytes(-len(cuerpo) % 4)
        self.accesos.append(
            {
                "bufferView": len(self.vistas) - 1,
                "componentType": codigo,
                "count": len(datos),
                "type": tipo,
                **extra,
            }
        )
        return len(self.accesos) - 1

    def primitiva(self, mallas, transparente):
        puntos, normales, tonos, indices, base = [], [], [], [], 0
        for tono, (p, n, i) in mallas:
            puntos.append(np.round(p / PASO_MM))
            normales.append(np.round(n * 127))
            tonos.append(np.tile(np.round(np.array(tono) * 255), (len(p), 1)))
            indices.append(i + base)
            base += len(p)
        puntos = np.concatenate(puntos)
        if np.abs(puntos).max() > 32767:
            raise ValueError("La máquina no cabe en la cuantificación elegida")
        # Los nodos iguales de caras vecinas y las piezas repetidas se funden sin perder aristas.
        juntos = np.column_stack((puntos, np.concatenate(normales), np.concatenate(tonos)))
        unicos, inverso = np.unique(juntos.astype("<i4"), axis=0, return_inverse=True)
        indices = inverso.reshape(-1)[np.concatenate(indices)]
        distintos = (
            (indices[:, 0] != indices[:, 1])
            & (indices[:, 1] != indices[:, 2])
            & (indices[:, 2] != indices[:, 0])
        )
        indices = indices[distintos]
        puntos = unicos[:, :3].astype("<i2")
        tipo = "<u2" if len(unicos) < 65535 else "<u4"
        # Sin copia contigua, la vista por bytes del relleno no es válida.
        return {
            "attributes": {
                "POSITION": self.acceso(
                    np.ascontiguousarray(puntos),
                    "VEC3",
                    34962,
                    min=puntos.min(axis=0).tolist(),
                    max=puntos.max(axis=0).tolist(),
                ),
                "NORMAL": self.acceso(
                    np.ascontiguousarray(unicos[:, 3:6].astype("|i1")),
                    "VEC3",
                    34962,
                    normalized=True,
                ),
                "COLOR_0": self.acceso(
                    np.ascontiguousarray(unicos[:, 6:].astype("|u1")),
                    "VEC4",
                    34962,
                    normalized=True,
                ),
            },
            "indices": self.acceso(indices.reshape(-1).astype(tipo), "SCALAR", 34963),
            "material": int(transparente),
        }

    def componente(self, nombre, caras):
        opacas = [c for c in caras if c[0][3] >= 0.99]
        claras = [c for c in caras if c[0][3] < 0.99]
        primitivas = [self.primitiva(g, t) for g, t in ((opacas, False), (claras, True)) if g]
        self.mallas.append({"primitives": primitivas})
        self.nodos.append({"name": nombre, "mesh": len(self.mallas) - 1})

    def bytes(self):
        material = {"pbrMetallicRoughness": {"metallicFactor": 0.1, "roughnessFactor": 0.55}}
        k = PASO_MM / 1000
        contenido = {
            "asset": {"version": "2.0", "generator": "exportar_maquinas.py"},
            "extensionsUsed": ["KHR_mesh_quantization"],
            "extensionsRequired": ["KHR_mesh_quantization"],
            "scene": 0,
            "scenes": [{"nodes": [len(self.nodos)]}],
            "nodes": [
                *self.nodos,
                {
                    "name": "maquina",
                    "matrix": [k, 0, 0, 0, 0, 0, -k, 0, 0, k, 0, 0, 0, 0, 0, 1],
                    "children": list(range(len(self.nodos))),
                },
            ],
            "meshes": self.mallas,
            "materials": [
                {"name": "opaco", **material},
                {"name": "transparente", "alphaMode": "BLEND", **material},
            ],
            "accessors": self.accesos,
            "bufferViews": self.vistas,
            "buffers": [{"byteLength": len(self.binario)}],
        }
        texto = json.dumps(contenido, ensure_ascii=False, separators=(",", ":")).encode()
        texto += b" " * (-len(texto) % 4)
        return b"".join(
            (
                struct.pack("<4sII", b"glTF", 2, 28 + len(texto) + len(self.binario)),
                struct.pack("<I4s", len(texto), b"JSON"),
                texto,
                struct.pack("<I4s", len(self.binario), b"BIN\0"),
                self.binario,
            )
        )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", nargs="+", type=Path)
    fichas = json.loads(FICHAS.read_text(encoding="utf-8"))
    for ruta in cli.parse_args().step:
        glb = Glb()
        triangulos = 0
        ficha = fichas[ruta.stem]
        ocultar = ficha.get("ocultar", [])
        for pieza, caras in componentes(ruta, ficha.get("separar", {}), ficha.get("vidrio", ())):
            if pieza in ocultar:
                continue
            glb.componente(pieza, caras)
            triangulos += sum(len(m[2]) for _, m in caras)
        DESTINO.mkdir(parents=True, exist_ok=True)
        salida = DESTINO / f"{ruta.stem}.glb"
        salida.write_bytes(glb.bytes())
        print(
            ruta.stem,
            len(glb.nodos),
            "componentes",
            triangulos,
            "triángulos",
            salida.stat().st_size,
        )


if __name__ == "__main__":
    main()
