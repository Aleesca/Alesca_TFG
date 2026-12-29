"""Blender en segundo plano. Modela los equipos de logística, el edificio y el patio y los guarda en USD.

Son modelos propios del estudio, sin CAD de fabricante. Cada equipo mira hacia +X, con Z hacia arriba y en metros;
al exportar, Y queda hacia arriba. Las partes que se mueven son objetos con el origen en su eje. El nombre del
material dice a la aplicación qué acabado le toca.
"""

import gzip
import itertools
import json
import math
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parents[1]
RECURSOS = RAIZ / "build/u45/recursos"
SALIDA = RECURSOS / "logistica"
# El patio queda por debajo de la nave para que la caja del camión enrase con el muelle.
PATIO_Z = -1.1
CAJA_Z = 1.15
ALTO_NAVE = 11.0
PUERTA = (3.0, 3.3)


class Forma:
    """Malla que se va completando con volúmenes sencillos, cada uno con su material."""

    def __init__(self, nombre, origen=(0, 0, 0)):
        self.nombre, self.origen = nombre, Vector(origen)
        self.bm, self.materiales = bmesh.new(), []

    def _acabar(self, geometria, material, bisel, segmentos=2):
        caras = [g for g in geometria if isinstance(g, bmesh.types.BMFace)]
        if material not in self.materiales:
            self.materiales.append(material)
        indice = self.materiales.index(material)
        for c in caras:
            c.material_index = indice
        if bisel:
            aristas = {a for c in caras for a in c.edges if a.calc_face_angle(0) > 0.5}
            nuevas = bmesh.ops.bevel(
                self.bm,
                geom=list(aristas),
                offset=bisel,
                segments=segmentos,
                affect="EDGES",
                profile=0.5,
                clamp_overlap=True,
            )["faces"]
            for c in nuevas:
                c.material_index = indice

    def caja(self, material, x, y, z, bisel=0.0):
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        m = Matrix.LocRotScale(
            Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)),
            None,
            Vector((x1 - x0, y1 - y0, z1 - z0)),
        )
        v = bmesh.ops.create_cube(self.bm, size=1, matrix=m)["verts"]
        self._acabar({c for p in v for c in p.link_faces}, material, bisel)
        return self

    def cilindro(self, material, centro, radio, largo, eje="y", lados=32, bisel=0.0):
        giro = {
            "x": Matrix.Rotation(math.pi / 2, 4, "Y"),
            "y": Matrix.Rotation(math.pi / 2, 4, "X"),
        }
        m = Matrix.Translation(centro) @ giro.get(eje, Matrix())
        v = bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            segments=lados,
            radius1=radio,
            radius2=radio,
            depth=largo,
            matrix=m,
        )["verts"]
        self._acabar({c for p in v for c in p.link_faces}, material, bisel)
        return self

    def tubo(self, material, a, b, radio, lados=10):
        a, b = Vector(a), Vector(b)
        m = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
        v = bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            segments=lados,
            radius1=radio,
            radius2=radio,
            depth=(b - a).length,
            matrix=m,
        )["verts"]
        self._acabar({c for p in v for c in p.link_faces}, material, 0)
        return self

    def perfil(self, material, puntos, y, bisel=0.0):
        """Contorno lateral ``(x, z)`` extruido entre dos cotas de ``y``."""
        base = [self.bm.verts.new((px, y[0], pz)) for px, pz in puntos]
        cara = self.bm.faces.new(base)
        extra = bmesh.ops.extrude_face_region(self.bm, geom=[cara])["geom"]
        bmesh.ops.translate(
            self.bm,
            vec=(0, y[1] - y[0], 0),
            verts=[g for g in extra if isinstance(g, bmesh.types.BMVert)],
        )
        caras = {c for p in base for c in p.link_faces} | {
            g for g in extra if isinstance(g, bmesh.types.BMFace)
        }
        bmesh.ops.recalc_face_normals(self.bm, faces=list(caras))
        self._acabar(caras, material, bisel)
        return self

    def plano(self, material, contorno, z, huecos=()):
        """Superficie horizontal de un contorno cerrado, con sus huecos."""
        from mathutils.geometry import tessellate_polygon

        anillos = [[Vector((*p, 0)) for p in c] for c in (contorno, *huecos)]
        v = [self.bm.verts.new((p.x, p.y, z)) for c in anillos for p in c]
        caras = []
        for t in tessellate_polygon(anillos):
            if len(set(t)) == 3:
                caras.append(self.bm.faces.new([v[i] for i in t]))
        for c in caras:
            c.normal_update()
            if c.normal.z < 0:
                c.normal_flip()
        self._acabar(caras, material, 0)
        return self

    def banda(self, material, puntos, ancho, z, cerrada=False):
        """Línea pintada en el suelo, del ancho indicado."""
        tramos = list(
            zip(puntos, [*puntos[1:], puntos[0]] if cerrada else puntos[1:], strict=False)
        )
        for (x0, y0), (x1, y1) in tramos:
            d = math.hypot(x1 - x0, y1 - y0)
            if d < 1e-6:
                continue
            ux, uy = (x1 - x0) / d * ancho / 2, (y1 - y0) / d * ancho / 2
            esquinas = [
                (x0 - ux + uy, y0 - uy - ux),
                (x1 + ux + uy, y1 + uy - ux),
                (x1 + ux - uy, y1 + uy + ux),
                (x0 - ux - uy, y0 - uy + ux),
            ]
            cara = self.bm.faces.new([self.bm.verts.new((*p, z)) for p in esquinas])
            self._acabar([cara], material, 0)
        return self

    def malla(self, material, triangulos, m=None):
        """Triángulos sueltos, con los vértices repetidos ya unidos."""
        puntos, indices = np.unique(triangulos.reshape(-1, 3).round(5), axis=0, return_inverse=True)
        v = [self.bm.verts.new((m or Matrix()) @ Vector(p)) for p in puntos.tolist()]
        caras = []
        for t in indices.reshape(-1, 3).tolist():
            if len(set(t)) == 3:
                try:
                    caras.append(self.bm.faces.new([v[i] for i in t]))
                except ValueError:  # cara repetida
                    continue
        self._acabar(caras, material, 0)
        return self

    def objeto(self, padre=None):
        malla = bpy.data.meshes.new(self.nombre)
        bmesh.ops.translate(self.bm, vec=-self.origen, verts=self.bm.verts)
        self.bm.to_mesh(malla)
        self.bm.free()
        for nombre in self.materiales:
            malla.materials.append(bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre))
        malla.shade_smooth()
        malla.set_sharp_from_angle(angle=math.radians(32))
        o = bpy.data.objects.new(self.nombre, malla)
        bpy.context.scene.collection.objects.link(o)
        o.location = self.origen
        o.parent = padre
        return o


def grupo(nombre):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def rueda(nombre, centro, radio, ancho, padre, llanta=0.56):
    x, y, z = centro
    f = Forma(nombre, centro)
    f.cilindro("neumatico", centro, radio, ancho, lados=40, bisel=min(0.05, ancho / 5))
    for s in (-1, 1):
        f.cilindro(
            "aluminio",
            (x, y + s * (ancho / 2 - 0.01), z),
            radio * llanta,
            0.05,
            lados=32,
            bisel=0.012,
        )
        f.cilindro(
            "acero_oscuro",
            (x, y + s * (ancho / 2 + 0.01), z),
            radio * 0.2,
            0.08,
            lados=16,
            bisel=0.01,
        )
        for k in range(8):
            a = k * math.pi / 4
            c = (
                x + radio * 0.36 * math.cos(a),
                y + s * (ancho / 2 + 0.018),
                z + radio * 0.36 * math.sin(a),
            )
            f.cilindro("acero_oscuro", c, radio * 0.05, 0.02, lados=8)
    return f.objeto(padre)


def tractora():
    raiz = grupo("Tractora")
    f = Forma("Cuerpo")
    for s in (-1, 1):
        f.caja("acero_oscuro", (-0.8, 4.3), (s * 0.42 - 0.04, s * 0.42 + 0.04), (0.74, 1.0), 0.01)
    f.caja("acero_oscuro", (-0.8, -0.7), (-0.5, 0.5), (0.7, 1.0), 0.01)
    f.caja("acero_oscuro", (1.6, 2.5), (-0.4, 0.4), (0.7, 0.95), 0.02)
    # Cabina.
    cabina = [
        *(
            (2.56, 1.0),
            (2.56, 3.55),
            (2.72, 3.76),
            (4.25, 3.8),
            (4.52, 3.62),
            (4.79, 2.05),
            (4.83, 1.0),
        ),
    ]
    f.perfil("pintura_camion", cabina, (-1.22, 1.22), 0.07)
    f.perfil(
        "pintura_camion",
        [(2.62, 3.74), (2.62, 3.98), (2.95, 3.98), (4.0, 3.78)],
        (-1.08, 1.08),
        0.05,
    )
    f.perfil(
        "vidrio_oscuro",
        [(4.535, 3.42), (4.757, 2.12), (4.79, 2.12), (4.57, 3.42)],
        (-1.09, 1.09),
        0.012,
    )
    f.perfil(
        "plastico_negro",
        [(4.50, 3.62), (4.44, 3.5), (4.82, 3.42), (4.8, 3.47)],
        (-1.05, 1.05),
        0.01,
    )
    for s in (-1, 1):
        y = sorted((s * 1.21, s * 1.232))
        f.perfil("vidrio_oscuro", [(3.5, 2.2), (3.5, 3.2), (4.45, 3.2), (4.63, 2.2)], y, 0.006)
        f.caja("plastico_negro", (3.36, 3.37), (y[0], y[1]), (1.1, 3.35))
        f.caja("plastico_negro", (3.46, 3.62), sorted((s * 1.23, s * 1.255)), (1.98, 2.03), 0.006)
        # Escalones, aleta y parachoques.
        f.caja("plastico_negro", (2.6, 3.0), sorted((s * 0.85, s * 1.23)), (0.34, 1.02), 0.03)
        f.caja("acero_oscuro", (2.66, 2.94), sorted((s * 1.2, s * 1.245)), (0.62, 0.66), 0.005)
        for k in range(9):
            a0, a1 = (math.pi * (0.02 + 0.107 * j) for j in (k, k + 1))
            p = [
                (3.6 + r * math.cos(a), 0.5 + r * math.sin(a))
                for r, a in ((0.6, a0), (0.6, a1), (0.66, a1), (0.66, a0))
            ]
            f.perfil("plastico_negro", p, sorted((s * 0.88, s * 1.24)))
        f.caja("faro", (4.76, 4.862), sorted((s * 0.72, s * 1.16)), (0.72, 0.9), 0.02)
        f.caja("intermitente", (4.70, 4.85), sorted((s * 1.17, s * 1.235)), (0.72, 0.9), 0.015)
        f.caja("plastico_negro", (4.42, 4.6), sorted((s * 1.27, s * 1.47)), (2.25, 3.05), 0.04)
        f.caja("vidrio_oscuro", (4.41, 4.42), sorted((s * 1.29, s * 1.45)), (2.3, 3.0))
        f.tubo("plastico_negro", (4.5, s * 1.2, 3.0), (4.52, s * 1.36, 2.95), 0.02)
        f.caja("piloto_rojo", (-0.83, -0.79), sorted((s * 0.62, s * 0.98)), (0.78, 0.9), 0.01)
        f.caja("plastico_negro", (-0.62, 0.62), sorted((s * 0.62, s * 1.25)), (1.04, 1.07), 0.012)
        f.cilindro("aluminio", (1.75, s * 0.88, 0.66), 0.33, 1.1, "x", 40, 0.04)
        f.caja("acero_oscuro", (1.3, 1.34), sorted((s * 0.5, s * 1.23)), (0.3, 1.0))
    f.caja("plastico_negro", (4.42, 4.86), (-1.245, 1.245), (0.36, 0.98), 0.05)
    f.caja("pintura_camion", (4.80, 4.865), (-0.7, 0.7), (0.62, 0.95), 0.02)
    for k in range(6):
        f.caja(
            "plastico_negro", (4.79, 4.85), (-0.85, 0.85), (1.12 + 0.13 * k, 1.21 + 0.13 * k), 0.012
        )
    f.caja("matricula", (4.862, 4.872), (-0.26, 0.26), (0.44, 0.55))
    f.cilindro("acero_oscuro", (0.375, 0, 1.06), 0.46, 0.08, "z", 40, 0.015)
    f.tubo("acero_oscuro", (2.5, -0.5, 1.2), (2.5, -0.5, 3.6), 0.07)
    f.objeto(raiz)
    for nombre, x, y, ancho in (("RuedaI", 3.6, 1.04, 0.32), ("RuedaD", 3.6, -1.04, 0.32)):
        rueda(nombre, (x, y, 0.5), 0.5, ancho, raiz)
    eje = Forma("EjeMotriz", (0, 0, 0.5))
    eje.cilindro("acero_oscuro", (0, 0, 0.5), 0.09, 1.9)
    for s in (-1, 1):
        for d in (0.76, 1.1):
            eje.cilindro("neumatico", (0, s * d, 0.5), 0.5, 0.29, lados=40, bisel=0.05)
        eje.cilindro("aluminio", (0, s * 1.2, 0.5), 0.27, 0.05, bisel=0.012)
        eje.cilindro("acero_oscuro", (0, s * 1.21, 0.5), 0.13, 0.1, lados=20, bisel=0.012)
    eje.objeto(raiz)


def semirremolque():
    raiz = grupo("Semirremolque")
    f = Forma("Cuerpo")
    x0, x1, s_z = -12.0, 1.7, CAJA_Z
    f.caja("madera", (x0, x1 - 0.04), (-1.24, 1.24), (s_z - 0.04, s_z))
    f.caja("acero_oscuro", (x0, x1), (-1.27, 1.27), (s_z - 0.16, s_z - 0.041))
    for s in (-1, 1):
        f.caja("lona", (x0 + 0.06, x1 - 0.06), sorted((s * 1.245, s * 1.272)), (s_z - 0.06, 3.92))
        f.caja("lona_marca", (x0 + 1.6, x1 - 1.2), sorted((s * 1.272, s * 1.275)), (2.5, 2.95))
        f.caja("aluminio", (x0, x1), sorted((s * 1.2, s * 1.275)), (3.88, 3.98), 0.012)
        f.caja("aluminio", (x0, x1), sorted((s * 1.24, s * 1.275)), (s_z - 0.16, s_z - 0.02), 0.008)
        for k in range(12):
            x = x0 + 0.7 + k * 1.1
            f.caja(
                "plastico_negro", (x, x + 0.05), sorted((s * 1.272, s * 1.276)), (s_z - 0.1, 3.9)
            )
        f.caja("acero_oscuro", (-11.8, 1.2), (s * 0.5 - 0.06, s * 0.5 + 0.06), (0.72, s_z - 0.16))
        f.caja("acero_oscuro", (-2.35, -2.2), (s * 0.78 - 0.06, s * 0.78 + 0.06), (0.3, 1.0), 0.01)
        f.caja(
            "acero_oscuro", (-2.4, -2.15), (s * 0.78 - 0.13, s * 0.78 + 0.13), (0.27, 0.31), 0.01
        )
        for z in (0.5, 0.78):
            f.caja("aluminio", (-5.6, -2.7), sorted((s * 1.2, s * 1.235)), (z, z + 0.1), 0.01)
        f.caja(
            "piloto_rojo", (x0 - 0.02, x0 + 0.03), sorted((s * 0.78, s * 1.2)), (0.82, 0.94), 0.01
        )
        f.caja(
            "intermitente", (x0 - 0.02, x0 + 0.03), sorted((s * 0.62, s * 0.76)), (0.82, 0.94), 0.01
        )
        f.caja("aluminio", (x0, x0 + 0.1), sorted((s * 1.17, s * 1.275)), (s_z, 3.98), 0.01)
    f.caja("aluminio", (x1 - 0.05, x1), (-1.275, 1.275), (s_z - 0.16, 3.98), 0.02)
    f.caja("lona", (x0, x1), (-1.25, 1.25), (3.96, 4.0))
    f.caja("aluminio", (x0, x0 + 0.1), (-1.275, 1.275), (3.84, 3.98), 0.01)
    f.caja("aluminio", (x0 + 0.05, x0 + 0.15), (-1.2, 1.2), (0.45, 0.57), 0.02)
    f.caja("matricula", (x0 - 0.012, x0), (-0.26, 0.26), (0.98, 1.09))
    f.cilindro("acero_oscuro", (0, 0, 0.96), 0.045, 0.12, "z")
    f.objeto(raiz)
    for n, d in enumerate((6.39, 7.7, 9.01), 1):
        e = Forma(f"Eje{n}", (-d, 0, 0.5))
        e.cilindro("acero_oscuro", (-d, 0, 0.5), 0.08, 2.0)
        for s in (-1, 1):
            e.cilindro("neumatico", (-d, s * 1.05, 0.5), 0.5, 0.39, lados=40, bisel=0.06)
            e.cilindro("aluminio", (-d, s * 1.23, 0.5), 0.28, 0.05, bisel=0.012)
            e.cilindro("acero_oscuro", (-d, s * 1.24, 0.5), 0.11, 0.08, lados=16, bisel=0.01)
        e.objeto(raiz)
    for nombre, s in (("PuertaI", 1), ("PuertaD", -1)):
        p = Forma(nombre, (x0, s * 1.275, 0))
        p.caja("lona", (x0 - 0.045, x0), sorted((s * 0.004, s * 1.27)), (s_z - 0.02, 3.94), 0.008)
        for y in (0.3, 0.75):
            p.tubo("aluminio", (x0 - 0.07, s * y, s_z), (x0 - 0.07, s * y, 3.9), 0.017)
        for z in (1.5, 2.2, 2.9, 3.6):
            p.caja(
                "acero_oscuro",
                (x0 - 0.06, x0 - 0.01),
                sorted((s * 1.14, s * 1.27)),
                (z, z + 0.06),
                0.005,
            )
        p.objeto(raiz)


def horquillas(f, x, largo, separacion, z=0.0):
    for s in (-1, 1):
        y = sorted((s * separacion - 0.06, s * separacion + 0.06))
        f.perfil(
            "acero_pulido",
            [
                (x, z),
                (x + largo, z + 0.012),
                (x + largo, z + 0.02),
                (x + 0.05, z + 0.045),
                (x, z + 0.045),
            ],
            y,
        )
        f.caja("acero_oscuro", (x - 0.045, x), y, (z, z + 0.62), 0.006)


def mastil(f, material, x, medio, ancho, z0, z1, travesanos):
    for s in (-1, 1):
        f.caja(
            material,
            (x - 0.05, x + 0.05),
            sorted((s * medio, s * (medio - ancho))),
            (z0, z1),
            0.005,
        )
    for z in travesanos:
        f.caja(material, (x - 0.04, x), (-medio, medio), (z, z + 0.08), 0.005)


def retractil():
    """Retráctil de mástil triple. ``Mastil`` avanza en X; ``Tramo2``, ``Tramo3`` y ``Horquillas`` suben."""
    raiz = grupo("Retractil")
    f = Forma("Cuerpo")
    f.perfil(
        "pintura_carretilla",
        [
            (-1.0, 0.12),
            (-1.0, 1.0),
            (-0.92, 1.12),
            (-0.38, 1.12),
            (-0.3, 0.55),
            (0.02, 0.5),
            (0.02, 0.12),
        ],
        (-0.63, 0.63),
        0.05,
    )
    f.caja("plastico_negro", (-1.02, -0.98), (-0.5, 0.5), (0.3, 0.85), 0.02)
    for s in (-1, 1):
        f.caja("pintura_carretilla", (0.0, 0.92), sorted((s * 0.47, s * 0.63)), (0.1, 0.32), 0.03)
        f.cilindro("neumatico", (0.78, s * 0.55, 0.15), 0.15, 0.12, lados=24, bisel=0.015)
        f.tubo("acero_oscuro", (-0.9, s * 0.56, 1.1), (-0.72, s * 0.56, 2.2), 0.035)
        f.tubo("acero_oscuro", (0.0, s * 0.56, 0.5), (-0.02, s * 0.56, 2.2), 0.035)
    for k in range(7):
        x = -0.74 + 0.12 * k
        f.caja("acero_oscuro", (x, x + 0.035), (-0.58, 0.58), (2.2, 2.235))
    for s in (-1, 1):
        f.caja("acero_oscuro", (-0.76, 0.02), sorted((s * 0.53, s * 0.6)), (2.18, 2.24), 0.01)
    f.caja("asiento", (-0.8, -0.35), (0.12, 0.58), (0.55, 0.68), 0.04)
    f.caja("asiento", (-0.8, -0.35), (0.5, 0.62), (0.68, 1.35), 0.04)
    f.caja("plastico_negro", (-0.3, -0.06), (-0.5, 0.5), (0.95, 1.05), 0.03)
    f.cilindro("plastico_negro", (-0.18, -0.2, 1.1), 0.14, 0.03, "z", 24, 0.008)
    f.cilindro("luz_azul", (-0.3, 0, 2.3), 0.05, 0.08, "z", 16, 0.01)
    f.cilindro("neumatico", (-0.72, 0, 0.17), 0.17, 0.14, lados=24, bisel=0.015)
    f.objeto(raiz)
    m = Forma("Mastil", (0.18, 0, 0))
    mastil(m, "acero_oscuro", 0.18, 0.42, 0.09, 0.12, 3.2, (0.2, 1.6, 3.1))
    m.objeto(raiz)
    m = Forma("Tramo2", (0.2, 0, 0))
    mastil(m, "acero_oscuro", 0.2, 0.35, 0.08, 0.14, 3.16, (0.3, 3.06))
    m.objeto(raiz)
    m = Forma("Tramo3", (0.22, 0, 0))
    mastil(m, "acero_oscuro", 0.22, 0.28, 0.07, 0.16, 3.12, (0.4, 3.02))
    for s in (-1, 1):
        m.tubo("acero_pulido", (0.18, s * 0.15, 0.2), (0.18, s * 0.15, 3.0), 0.022)
    m.objeto(raiz)
    h = Forma("Horquillas", (0.3, 0, 0))
    h.caja("acero_oscuro", (0.26, 0.31), (-0.42, 0.42), (0.02, 0.12), 0.006)
    h.caja("acero_oscuro", (0.26, 0.31), (-0.42, 0.42), (0.42, 0.52), 0.006)
    for k in range(6):
        y = -0.4 + 0.16 * k
        h.tubo("acero_oscuro", (0.285, y, 0.5), (0.285, y, 1.25), 0.012)
    h.caja("acero_oscuro", (0.27, 0.3), (-0.42, 0.42), (1.23, 1.27), 0.005)
    horquillas(h, 0.35, 1.15, 0.25)
    h.objeto(raiz)


def contrapesada():
    raiz = grupo("Contrapesada")
    f = Forma("Cuerpo")
    f.perfil(
        "pintura_carretilla",
        [
            (-1.0, 0.18),
            (-1.02, 0.85),
            (-0.85, 1.02),
            (-0.35, 1.05),
            (-0.25, 0.62),
            (0.45, 0.55),
            (0.55, 0.75),
            (0.68, 0.75),
            (0.68, 0.18),
        ],
        (-0.55, 0.55),
        0.06,
    )
    f.caja("plastico_negro", (-0.2, 0.42), (-0.52, 0.52), (0.54, 0.58), 0.01)
    for s in (-1, 1):
        f.tubo("acero_oscuro", (0.62, s * 0.5, 0.75), (0.32, s * 0.5, 2.1), 0.035)
        f.tubo("acero_oscuro", (-0.75, s * 0.5, 1.0), (-0.6, s * 0.5, 2.1), 0.035)
        f.caja("acero_oscuro", (-0.62, 0.34), sorted((s * 0.46, s * 0.54)), (2.08, 2.14), 0.012)
        f.caja("faro", (0.5, 0.56), sorted((s * 0.36, s * 0.48)), (1.95, 2.06), 0.012)
        f.caja("piloto_rojo", (-1.02, -0.99), sorted((s * 0.36, s * 0.5)), (0.72, 0.82), 0.008)
    for k in range(8):
        x = -0.58 + 0.12 * k
        f.caja("acero_oscuro", (x, x + 0.035), (-0.48, 0.48), (2.1, 2.13))
    f.caja("asiento", (-0.5, -0.05), (-0.25, 0.25), (0.98, 1.1), 0.04)
    f.caja("asiento", (-0.58, -0.45), (-0.25, 0.25), (1.08, 1.6), 0.05)
    f.tubo("plastico_negro", (0.45, 0, 0.75), (0.28, 0, 1.25), 0.025)
    f.cilindro("plastico_negro", (0.26, 0, 1.28), 0.17, 0.03, "z", 28, 0.008)
    f.cilindro("luz_azul", (-0.5, 0, 2.18), 0.05, 0.08, "z", 16, 0.01)
    f.objeto(raiz)
    for nombre, x, radio, medio in (("RuedasD", 0.42, 0.23, 0.46), ("RuedasT", -0.68, 0.2, 0.44)):
        r = Forma(nombre, (x, 0, radio))
        for s in (-1, 1):
            r.cilindro("neumatico", (x, s * medio, radio), radio, 0.17, lados=28, bisel=0.025)
            r.cilindro("acero_oscuro", (x, s * (medio + 0.08), radio), radio * 0.5, 0.03, lados=20)
        r.objeto(raiz)
    m = Forma("Mastil", (0.82, 0, 0))
    mastil(m, "acero_oscuro", 0.82, 0.38, 0.09, 0.1, 2.15, (0.18, 1.1, 2.05))
    m.objeto(raiz)
    m = Forma("Tramo2", (0.85, 0, 0))
    mastil(m, "acero_oscuro", 0.85, 0.31, 0.08, 0.12, 2.12, (0.3, 2.02))
    m.objeto(raiz)
    h = Forma("Horquillas", (0.93, 0, 0))
    for z in (0.02, 0.42):
        h.caja("acero_oscuro", (0.89, 0.94), (-0.46, 0.46), (z, z + 0.1), 0.006)
    for k in range(6):
        y = -0.44 + 0.176 * k
        h.tubo("acero_oscuro", (0.91, y, 0.5), (0.91, y, 1.2), 0.012)
    h.caja("acero_oscuro", (0.895, 0.925), (-0.46, 0.46), (1.18, 1.22), 0.005)
    horquillas(h, 0.985, 1.15, 0.25)
    h.objeto(raiz)


# Alturas de las tres bandejas del bastidor y alto útil de cada una.
BANDEJAS = (0.2, 0.6, 1.0)
TRIANGULOS_PIEZA = 1500


def bastidor(nombre, material):
    """Bastidor retornable de 1,0 × 1,2 m con tres bandejas. El origen queda en el centro de su base."""
    f = Forma(nombre)
    for x in (-0.47, 0.47):
        for y in (-0.57, 0.57):
            f.caja(material, (x - 0.03, x + 0.03), (y - 0.03, y + 0.03), (0.0, 1.42), 0.005)
        f.caja(material, (x - 0.025, x + 0.025), (-0.57, 0.57), (0.12, 0.18))
        f.caja(material, (x - 0.02, x + 0.02), (-0.57, 0.57), (1.38, 1.42))
    for y in (-0.57, 0.57):
        f.caja(material, (-0.47, 0.47), (y - 0.025, y + 0.025), (0.12, 0.18))
        f.caja(material, (-0.47, 0.47), (y - 0.02, y + 0.02), (1.38, 1.42))
    for z in BANDEJAS:
        f.caja("plastico_negro", (-0.45, 0.45), (-0.55, 0.55), (z - 0.03, z - 0.01))
        for y in (-0.57, 0.57):
            f.caja(material, (-0.47, 0.47), (y - 0.015, y + 0.015), (z - 0.04, z))
    f.caja("matricula", (-0.13, 0.13), (-0.605, -0.6), (1.2, 1.34))
    f.objeto()


def piezas():
    """Las tres familias con la forma del STEP, aligeradas para repetirlas en todo el almacén."""
    datos = gzip.decompress((RECURSOS / "piezas.bin.gz").read_bytes())
    salto = datos.index(b"\n")
    byte = salto + 1
    for familia, m in json.loads(datos[:salto]).items():
        t = np.frombuffer(datos, "<i2", m["base"] * 9, byte).reshape(-1, 3) * (m["paso"] / 1000)
        byte += m["triangulos"] * 18
        # El lado largo va a lo largo del bastidor y la pieza apoya en z = 0.
        t = np.stack((-t[:, 1], t[:, 0], t[:, 2] - t[:, 2].min()), axis=1)
        o = Forma("Pieza" + familia).malla("pieza", t).objeto()
        reductor = o.modifiers.new("Aligerar", "DECIMATE")
        reductor.ratio = min(1, TRIANGULOS_PIEZA / len(o.data.polygons))


def estanteria():
    """Tramo de dos columnas y cinco niveles, y el montante que cierra cada fila."""
    paso, nivel, niveles, coronacion = 1.1, 1.8, 5, 8.7

    def montante(f, x):
        for y in (-0.5, 0.5):
            f.caja(
                "estanteria_azul", (x - 0.045, x + 0.045), (y - 0.035, y + 0.035), (0, coronacion)
            )
            f.caja("acero_oscuro", (x - 0.07, x + 0.07), (y - 0.06, y + 0.06), (0, 0.01))
        for k in range(8):
            z = 0.3 + k * 1.05
            a, b = (-0.46, 0.46) if k % 2 else (0.46, -0.46)
            f.tubo("estanteria_azul", (x, a, z), (x, b, z + 0.95), 0.014, 6)

    f = Forma("Tramo")
    montante(f, 0)
    for n in range(1, niveles):
        z = n * nivel
        for y in (-0.52, 0.52):
            f.caja(
                "larguero", (0.045, 2 * paso - 0.045), (y - 0.025, y + 0.025), (z - 0.13, z - 0.005)
            )
        for c in range(4):
            x = 0.3 + c * 0.53
            f.caja("acero_pulido", (x - 0.02, x + 0.02), (-0.5, 0.5), (z - 0.03, z))
    f.objeto()
    f = Forma("Cierre")
    montante(f, 0)
    f.objeto()
    f = Forma("Proteccion")
    f.caja("amarillo", (-0.1, -0.02), (-0.62, 0.62), (0.02, 0.4), 0.02)
    f.objeto()


def puerta_muelle():
    """Puerta con su abrigo y su rampa. El origen es el eje de la puerta en la fachada, con +X hacia dentro."""
    ancho, alto = PUERTA
    raiz = grupo("Puerta")
    f = Forma("Marco")
    for s in (-1, 1):
        f.caja(
            "acero_oscuro",
            (0.2, 0.3),
            sorted((s * ancho / 2, s * (ancho / 2 + 0.1))),
            (0, 2 * alto - 0.1),
            0.01,
        )
        f.caja("lona_negra", (-0.62, 0), sorted((s * 1.28, s * 1.85)), (-0.35, 3.45), 0.06)
        f.caja("amarillo", (-0.64, -0.62), sorted((s * 1.5, s * 1.58)), (0.1, 2.9))
        f.caja("goma", (-0.14, 0), sorted((s * 0.75, s * 1.0)), (-0.55, -0.05), 0.02)
        f.tubo(
            "amarillo",
            (0.45, s * (ancho / 2 + 0.25), 0),
            (0.45, s * (ancho / 2 + 0.25), 1.1),
            0.057,
            20,
        )
        f.tubo("amarillo", (-5.0, s * 1.4, PATIO_Z + 0.2), (-2.0, s * 1.4, PATIO_Z + 0.2), 0.08, 20)
        f.tubo("amarillo", (-5.0, s * 1.4, PATIO_Z), (-5.0, s * 1.4, PATIO_Z + 0.2), 0.08, 16)
    f.caja("lona_negra", (-0.62, 0), (-1.85, 1.85), (3.0, 3.75), 0.06)
    f.caja("faro", (-0.2, -0.05), (1.95, 2.1), (3.1, 3.25), 0.01)
    f.objeto(raiz)
    h = Forma("Hoja", (0.25, 0, 0))
    for k in range(6):
        z = alto / 6 * k
        h.caja(
            "panel_puerta",
            (0.22, 0.27),
            (-ancho / 2, ancho / 2),
            (z + 0.004, z + alto / 6 - 0.004),
            0.008,
        )
    for y in (-0.8, 0, 0.8):
        h.caja("vidrio_oscuro", (0.215, 0.275), (y - 0.25, y + 0.25), (1.75, 2.08), 0.01)
    h.objeto(raiz)
    r = Forma("Rampa", (2.5, 0, 0))
    r.caja("chapa_lagrimada", (0.0, 2.5), (-1.0, 1.0), (-0.1, 0.006), 0.004)
    for s in (-1, 1):
        r.caja("amarillo", (0.02, 2.48), sorted((s * 0.93, s * 0.99)), (0.006, 0.009))
    r.objeto(raiz)
    r = Forma("Labio", (0, 0, 0))
    r.caja("chapa_lagrimada", (-0.4, 0.0), (-0.95, 0.95), (-0.02, 0.0), 0.003)
    r.objeto(raiz)
    s = Forma("SemaforoRojo")
    s.cilindro("luz_roja", (-0.08, -2.0, 2.0), 0.09, 0.05, "x", 24)
    s.objeto(raiz)
    s = Forma("SemaforoVerde")
    s.cilindro("luz_verde", (-0.08, -2.0, 1.75), 0.09, 0.05, "x", 24)
    s.objeto(raiz)


def coches():
    """Dos carrocerías sencillas. El color lo pone la aplicación por instancia."""
    perfiles = {
        "Turismo": [
            (-2.1, 0.35),
            (-2.12, 0.85),
            (-1.95, 1.0),
            (-1.45, 1.05),
            (-0.75, 1.44),
            (0.35, 1.46),
            (1.05, 1.02),
            (1.9, 0.9),
            (2.1, 0.7),
            (2.12, 0.35),
        ],
        "Familiar": [
            (-2.2, 0.38),
            (-2.22, 0.95),
            (-2.1, 1.12),
            (-1.85, 1.56),
            (0.25, 1.64),
            (0.95, 1.12),
            (1.95, 1.0),
            (2.15, 0.75),
            (2.18, 0.38),
        ],
    }
    vidrios = {
        "Turismo": [(-1.38, 1.07), (-0.74, 1.40), (0.32, 1.42), (0.93, 1.05)],
        "Familiar": [(-1.95, 1.16), (-1.74, 1.51), (0.22, 1.59), (0.83, 1.15)],
    }
    for nombre, contorno in perfiles.items():
        f = Forma(nombre)
        f.perfil("pintura_coche", contorno, (-0.88, 0.88), 0.09)
        f.perfil("vidrio_oscuro", vidrios[nombre], (-0.885, 0.885), 0.02)
        largo = contorno[-1][0]
        f.caja("vidrio_oscuro", (0.42, 0.44), (-0.7, 0.7), (1.1, 1.38))
        for s in (-1, 1):
            f.caja(
                "faro", (largo - 0.14, largo - 0.02), sorted((s * 0.5, s * 0.8)), (0.68, 0.8), 0.02
            )
            f.caja(
                "piloto_rojo",
                (-largo - 0.02, -largo + 0.1),
                sorted((s * 0.55, s * 0.83)),
                (0.8, 0.92),
                0.02,
            )
            for x in (-1.3, 1.32):
                f.cilindro("neumatico", (x, s * 0.8, 0.32), 0.32, 0.2, lados=28, bisel=0.03)
                f.cilindro("aluminio", (x, s * 0.9, 0.32), 0.2, 0.03, lados=20, bisel=0.008)
        f.objeto()


def luminaria():
    f = Forma("Campana")
    f.cilindro("aluminio", (0, 0, 0.1), 0.2, 0.14, "z", 28, 0.03)
    f.cilindro("luminaria", (0, 0, 0.02), 0.19, 0.02, "z", 28)
    f.tubo("acero_oscuro", (0, 0, 0.17), (0, 0, 0.8), 0.008)
    f.objeto()
    f = Forma("Farola")
    f.tubo("acero_pulido", (0, 0, 0), (0, 0, 8.0), 0.07, 16)
    f.tubo("acero_pulido", (0, 0, 7.95), (1.4, 0, 8.15), 0.04, 12)
    f.caja("aluminio", (1.1, 1.75), (-0.14, 0.14), (8.12, 8.2), 0.02)
    f.caja("luminaria", (1.15, 1.7), (-0.11, 0.11), (8.105, 8.12))
    f.objeto()


def edificio(geo):
    largo, ancho = geo["nave_m"]
    puertas = geo["puertas"].values()
    g, z0, z1 = 0.2, PATIO_Z, ALTO_NAVE
    muros = Forma("Fachadas")
    muros.caja("panel_fachada", (0, largo), (-g, 0), (z0, z1))
    muros.caja("panel_fachada", (0, largo), (ancho, ancho + g), (z0, z1))
    muros.caja("panel_fachada", (largo, largo + g), (-g, ancho + g), (z0, z1))
    y = -g
    for eje in sorted(puertas):
        muros.caja("panel_fachada", (-g, 0), (y, eje - PUERTA[0] / 2), (0, PUERTA[1]))
        y = eje + PUERTA[0] / 2
    muros.caja("panel_fachada", (-g, 0), (y, ancho + g), (0, PUERTA[1]))
    muros.caja("panel_fachada", (-g, 0), (-g, ancho + g), (PUERTA[1], z1))
    muros.caja("hormigon", (-g, 0), (-g, ancho + g), (z0, 0))
    muros.caja("franja_fachada", (-g - 0.02, -g), (-g, ancho + g), (8.6, 9.6))
    muros.caja("franja_fachada", (0, largo), (-g - 0.02, -g), (8.6, 9.6))
    muros.objeto()
    pilares = Forma("Pilares")
    for k in range(17):
        x = 0.25 + k * (largo - 0.5) / 16
        for y in (0.25, ancho - 0.25):
            pilares.caja("estructura", (x - 0.15, x + 0.15), (y - 0.2, y + 0.2), (0, 10.0))
    pilares.objeto()
    cerchas = Forma("Cerchas")
    for k in range(17):
        x = 0.25 + k * (largo - 0.5) / 16
        for z in (10.0, 10.85):
            cerchas.caja("estructura", (x - 0.08, x + 0.08), (0, ancho), (z, z + 0.15))
        n = 48
        for j in range(n):
            a, b = (10.1, 10.9) if j % 2 else (10.9, 10.1)
            cerchas.tubo("estructura", (x, ancho * j / n, a), (x, ancho * (j + 1) / n, b), 0.045, 6)
    cerchas.objeto()
    # La cubierta alterna chapa y lucernarios. Va aparte para poder ocultarla.
    cubierta = Forma("Cubierta")
    lucernarios = Forma("Lucernarios")
    vano = ancho / 10
    for k in range(10):
        y = k * vano
        cubierta.caja(
            "chapa_cubierta",
            (-g, largo + g),
            (y - (g if k == 0 else 0), y + vano - 1.6),
            (z1, z1 + 0.12),
        )
        lucernarios.caja(
            "lucernario", (6, largo - 6), (y + vano - 1.6, y + vano), (z1 + 0.02, z1 + 0.06)
        )
        for x in ((-g, 6), (largo - 6, largo + g)):
            cubierta.caja("chapa_cubierta", x, (y + vano - 1.6, y + vano), (z1, z1 + 0.12))
    cubierta.objeto()
    lucernarios.objeto()


def patio(geo, plano):
    z = PATIO_Z
    suelo = Forma("Terreno")
    x0, y0, x1, y1 = -420, -420, 500, 460
    suelo.plano("terreno", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - 0.06)
    suelo.plano("grava", plano["parcela"][0], z - 0.04)
    largo, ancho = geo["nave_m"]
    suelo.objeto()
    firme = Forma("Firme")
    ox, oy = -58, -8
    firme.plano("hormigon_patio", [(ox, 0), (0, 0), (0, ancho), (ox, ancho)], z)
    exterior, interior = sorted(plano["pci"], key=lambda c: min(x for x, _ in c))
    firme.plano("asfalto", exterior, z - 0.01, [interior])
    firme.plano("asfalto", [(0, oy), (largo, oy), (largo, -60), (0, -60)], z - 0.005)
    # Calzada de acceso y salida, alrededor de los barridos del plano.
    for contorno in geo["calzada"]:
        firme.plano("asfalto", contorno["contorno"], z - 0.015, contorno["huecos"])
    firme.objeto()
    zocalo = Forma("Zocalo")
    zocalo.caja("hormigon", (0, largo), (-0.02, ancho), (z - 0.05, -0.32))
    zocalo.objeto()
    marcas = Forma("Marcas")
    alto = z + 0.004
    for plaza in plano["esperas"]:
        marcas.banda("pintura_blanca", plaza, 0.12, alto, cerrada=True)
    for eje in geo["puertas"].values():
        for s in (-1, 1):
            marcas.banda(
                "pintura_amarilla", [(-18, eje + s * 1.6), (-1, eje + s * 1.6)], 0.12, alto
            )
    for x, y, ancho_plaza, _ in geo["aparcamiento"]:
        m, f = ancho_plaza / 2, 2.5
        marcas.banda("pintura_blanca", [(x - m, y - f), (x - m, y + f)], 0.1, alto)
        marcas.banda("pintura_blanca", [(x + m, y - f), (x + m, y + f)], 0.1, alto)
    for k in range(6):
        x = -34 + 1.0 * k
        marcas.banda("pintura_blanca", [(x, -8.2), (x, -11.2)], 0.5, alto)
    marcas.objeto()
    vallas = Forma("Cierre")
    contorno = plano["parcela"][0]
    for (ax, ay), (bx, by) in itertools.pairwise(contorno):
        # Queda abierto el tramo de la calle por el que entran y salen los camiones.
        d = math.hypot(bx - ax, by - ay)
        n = max(1, round(d / 3))
        for k in range(n):
            p, q = ((ax + (bx - ax) * j / n, ay + (by - ay) * j / n) for j in (k, k + 1))
            if 40 < (p[0] + q[0]) / 2 < 66 and p[1] < -100:
                continue
            vallas.tubo("acero_pulido", (*p, z), (*p, z + 2.0), 0.025, 6)
            for h in (0.1, 1.05, 1.95):
                vallas.tubo("acero_pulido", (*p, z + h), (*q, z + h), 0.012, 5)
    vallas.objeto()


def guardar(nombre):
    SALIDA.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.usd_export(
        filepath=str(SALIDA / nombre),
        export_materials=True,
        generate_preview_surface=False,
        export_uvmaps=False,
        export_normals=True,
        triangulate_meshes=True,
        convert_orientation=True,
        export_global_forward_selection="NEGATIVE_Z",
        export_global_up_selection="Y",
        convert_scene_units="METERS",
        root_prim_path="/" + nombre.split(".")[0].capitalize(),
        evaluation_mode="RENDER",
        export_custom_properties=False,
    )


def vaciar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def main():
    geo = json.loads((RECURSOS / "logistica.json").read_text(encoding="utf-8"))
    plano = json.loads((RAIZ / "visor/patio.json").read_text(encoding="utf-8"))
    vaciar()
    tractora()
    semirremolque()
    retractil()
    contrapesada()
    bastidor("BastidorPreforma", "bastidor_preforma")
    bastidor("BastidorTerminado", "bastidor_terminado")
    piezas()
    estanteria()
    puerta_muelle()
    coches()
    luminaria()
    guardar("modelos.usdc")
    vaciar()
    edificio(geo)
    guardar("edificio.usdc")
    vaciar()
    patio(geo, plano)
    guardar("patio.usdc")


main()
