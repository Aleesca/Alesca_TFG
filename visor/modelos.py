"""Blender en segundo plano. Modela los equipos de logística, el edificio y el patio y los guarda en USD.

Son modelos propios del estudio, sin CAD de fabricante. Los camiones y los turismos se leen de ``modelos-locales``, fuera de Git. Cada equipo mira hacia +X, con Z hacia arriba y en metros;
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
RECURSOS = RAIZ / "build/plantasim/recursos"
SALIDA = RECURSOS / "logistica"
# El patio queda por debajo de la nave para que la caja del camión enrase con el muelle.
PATIO_Z = -1.3
ALTO_NAVE = 12.0
# Canto de las cerchas: la cubierta apoya encima y debajo quedan 10 m libres.
BAJO_CERCHA, SOBRE_CERCHA = 10.0, 11.85
PUERTA = (3.0, 3.3)
MURO = 0.2  # grueso de la fachada, hacia fuera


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
            (-0.96, 1.04),
            (-0.9, 1.0),
            (-0.88, 0.3),
            (-0.3, 0.3),
            (-0.28, 0.95),
            (0.02, 0.95),
            (0.02, 0.12),
        ],
        (-0.69, 0.69),
        0.05,
    )
    f.caja("plastico_negro", (-1.02, -0.98), (-0.5, 0.5), (0.3, 0.85), 0.02)
    for s in (-1, 1):
        # Los brazos abrazan el bastidor, que así viaja bajo y sale del primer nivel sin tocar el larguero.
        f.caja("pintura_carretilla", (0.0, 0.92), sorted((s * 0.53, s * 0.69)), (0.1, 0.32), 0.03)
        f.cilindro("neumatico", (0.78, s * 0.61, 0.15), 0.15, 0.12, lados=24, bisel=0.015)
        f.tubo("acero_oscuro", (-0.9, s * 0.56, 1.1), (-0.72, s * 0.56, 2.2), 0.035)
        f.tubo("acero_oscuro", (0.0, s * 0.56, 0.5), (-0.02, s * 0.56, 2.2), 0.035)
    for k in range(7):
        x = -0.74 + 0.12 * k
        f.caja("acero_oscuro", (x, x + 0.035), (-0.58, 0.58), (2.2, 2.235))
    for s in (-1, 1):
        f.caja("acero_oscuro", (-0.76, 0.02), sorted((s * 0.53, s * 0.6)), (2.18, 2.24), 0.01)
    # Se conduce de lado, con la espalda en un costado y las horquillas a la izquierda.
    f.caja("plastico_negro", (-0.78, -0.37), (0.16, 0.6), (0.3, 0.56), 0.03)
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
        f.caja("faro", (0.33, 0.39), sorted((s * 0.36, s * 0.48)), (1.95, 2.06), 0.012)
        f.caja("piloto_rojo", (-1.02, -0.99), sorted((s * 0.36, s * 0.5)), (0.72, 0.82), 0.008)
    for k in range(8):
        x = -0.58 + 0.12 * k
        f.caja("acero_oscuro", (x, x + 0.035), (-0.48, 0.48), (2.1, 2.13))
    f.caja("asiento", (-0.5, -0.05), (-0.25, 0.25), (0.98, 1.1), 0.04)
    f.caja("asiento", (-0.58, -0.45), (-0.25, 0.25), (1.08, 1.6), 0.05)
    f.tubo("plastico_negro", (0.45, 0, 0.75), (0.28, 0, 1.25), 0.025)

    # El volante es un aro con tres radios, para que las manos lo rodeen. Los tramos se solapan un poco.
    def aro(k):
        a = 2 * math.pi * k / 32
        return 0.26 - 0.16 * math.cos(a), 0.16 * math.sin(a), 1.28

    for k in range(32):
        f.tubo("plastico_negro", aro(k - 0.05), aro(k + 1.05), 0.014)
    for k in (8, 16, 24):
        f.tubo("plastico_negro", (0.26, 0, 1.262), aro(k), 0.009)
    f.cilindro("plastico_negro", (0.26, 0, 1.262), 0.04, 0.03, "z", 20, 0.006)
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
    for y in ((-0.605, -0.6), (0.6, 0.605)):
        f.caja("matricula", (-0.13, 0.13), y, (1.2, 1.34))
    f.objeto()


def piezas():
    """Las tres familias con la forma del STEP, aligeradas para repetirlas en todo el almacén."""
    datos = gzip.decompress((RECURSOS / "piezas.bin.gz").read_bytes())
    salto = datos.index(b"\n")
    byte = salto + 1
    for familia, m in json.loads(datos[:salto]).items():
        for nombre, cantidad, material in (
            ("Pieza", m["triangulos"], "pieza"),
            ("Preforma", m["entrada"], "piel"),
        ):
            t = np.frombuffer(datos, "<i2", cantidad * 9, byte).reshape(-1, 3)
            t = t * (m["paso"] / 1000)
            byte += cantidad * 18
            # El lado largo va a lo largo del bastidor y la pieza, centrada en planta, apoya en z = 0.
            t = np.stack((-t[:, 1], t[:, 0], t[:, 2] - t[:, 2].min()), axis=1)
            o = Forma(nombre + familia).malla(material, t).objeto()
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
    f.objeto()
    # Van por columna porque donde hay un pilar no se ponen.
    f = Forma("Travesanos")
    for n in range(1, niveles):
        z = n * nivel
        for x in (-0.265, 0.265):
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

        # Laterales del abrigo, faldones flexibles y marcas de aproximación.
        def lado(a, b, s=s):
            return sorted((s * a, s * b))

        f.caja("lona_negra", (-0.65, -MURO), lado(1.72, 1.86), (-0.35, 3.72))
        f.caja("aluminio", (-0.69, -0.65), lado(1.81, 1.87), (-0.35, 3.74))
        f.caja("goma", (-0.69, -0.66), lado(1.28, 1.81), (-0.34, 3.43))
        f.caja("matricula", (-0.697, -0.69), lado(1.5, 1.61), (0.18, 1.53))
        for y in (1.38, 1.62):
            f.tubo("matricula", (-0.73, s * y, 3.55), (-0.73, s * (y - 0.17), 3.38), 0.032)
        # El cajeado da relieve al tope sin adelantar la cara de atraque.
        f.caja("acero_oscuro", (-0.11, 0), lado(1.0, 1.34), (-0.64, -0.02))
        f.caja("goma", (-MURO - 0.01, -0.1), lado(1.04, 1.3), (-0.59, -0.05), 0.018)
        for z in (-0.48, -0.16):
            f.cilindro("acero_oscuro", (-0.21, s * 1.17, z), 0.026, 0.008, "x")
        f.tubo(
            "amarillo",
            (0.45, s * (ancho / 2 + 0.25), 0),
            (0.45, s * (ancho / 2 + 0.25), 1.1),
            0.057,
            20,
        )
        for z in (0.55, 0.88):
            f.cilindro("goma", (0.45, s * 1.75, z), 0.059, 0.12, "z")
        f.tubo("amarillo", (-4.8, s * 1.4, PATIO_Z + 0.2), (-2.2, s * 1.4, PATIO_Z + 0.2), 0.08)
        for pie, cima in ((-4.92, -4.8), (-2.08, -2.2)):
            f.tubo("amarillo", (pie, s * 1.4, PATIO_Z), (cima, s * 1.4, PATIO_Z + 0.2), 0.08)
            f.caja(
                "acero_oscuro", (pie - 0.08, pie + 0.08), lado(1.3, 1.5), (PATIO_Z, PATIO_Z + 0.025)
            )
    f.perfil(
        "aluminio", [(-0.74, 3.72), (-MURO, 3.81), (-MURO, 3.88), (-0.74, 3.79)], (-1.88, 1.88)
    )
    f.caja("lona_negra", (-0.73, -0.69), (-1.81, 1.81), (3.0, 3.72))
    f.caja("grafito", (-0.275, -MURO), (-2.16, -1.84), (1.58, 2.17), 0.02)
    for z in (2.0, 1.75):
        f.cilindro("goma", (-0.287, -2.0, z), 0.11, 0.03, "x")
        f.caja("grafito", (-0.43, -0.27), (-2.13, -1.87), (z + 0.106, z + 0.122))
    f.tubo("grafito", (-MURO, 0, 3.98), (-0.98, 0, 4.23), 0.038)
    f.caja("grafito", (-1.15, -0.89), (-0.34, 0.34), (4.11, 4.24), 0.018)
    f.caja("faro", (-1.12, -0.92), (-0.3, 0.3), (4.09, 4.11))
    f.caja("acero_oscuro", (-0.1, 0), (-1.0, 1.0), (-0.65, -0.04))
    f.caja("grafito", (-0.195, -0.1), (-0.99, 0.99), (-0.25, -0.04))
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
        h.caja("goma", (0.2, 0.29), (y - 0.3, y + 0.3), (1.72, 2.11), 0.04)
        h.caja("antepecho", (0.195, 0.295), (y - 0.26, y + 0.26), (1.76, 2.07), 0.032)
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
    s.cilindro("luz_roja", (-0.12 - MURO, -2.0, 2.0), 0.09, 0.05, "x", 24)
    s.objeto(raiz)
    s = Forma("SemaforoVerde")
    s.cilindro("luz_verde", (-0.12 - MURO, -2.0, 1.75), 0.09, 0.05, "x", 24)
    s.objeto(raiz)


def jardinera():
    """Módulo de cuatro metros. Las plantas se instancian sobre el sustrato en Kit."""
    f = Forma("Jardinera")
    f.caja("hormigon", (-2, 2), (-0.75, 0.75), (-0.05, 0.22), 0.025)
    f.caja("mantillo", (-1.91, 1.91), (-0.66, 0.66), (0.22, 0.24))
    f.objeto()


def cierre_parcela():
    """Paños de 2,5 m con su poste y machón de remate. Murete de 0,5 m y 2,5 m de altura total."""
    alto, medio = 2.5, 1.25

    def murete(nombre):
        f = Forma(nombre)
        f.caja("hormigon", (-medio, medio), (-0.12, 0.12), (-0.3, 0.47))
        f.caja("piedra", (-medio, medio), (-0.15, 0.15), (0.47, 0.52), 0.008)
        f.caja("antracita", (-medio - 0.03, -medio + 0.03), (-0.03, 0.03), (0.52, alto + 0.03))
        f.caja("antracita", (-medio - 0.07, -medio + 0.07), (-0.07, 0.07), (0.52, 0.53))
        return f

    # Verja de barrotes hacia la calle.
    f = murete("CierreFrente")
    for z in (0.62, alto - 0.05):
        f.caja("antracita", (-medio, medio), (-0.02, 0.02), (z - 0.02, z + 0.02))
    for k in range(1, 23):
        x = -medio + 2 * medio * k / 23
        f.caja("antracita", (x - 0.01, x + 0.01), (-0.01, 0.01), (0.56, alto))
    f.objeto()
    # Malla electrosoldada de varilla de 5 mm, paso de 200 × 55 mm y cuatro pliegues de 44 mm.
    f = murete("CierreLindero")
    pliegues = (0.66, 1.16, 1.76, 2.36)
    perfil = [(0, 0.55)]
    for z in pliegues:
        perfil += [(0, z - 0.05), (0.044, z), (0, z + 0.05)]
    perfil.append((0, alto))
    for k in range(1, 46):
        x = -medio + 2 * medio * k / 46
        for (ya, za), (yb, zb) in itertools.pairwise(perfil):
            f.tubo("antracita", (x, ya, za), (x, yb, zb), 0.0025, 4)
    for y, z in {*perfil, *((0, z) for z in (0.91, 1.46, 2.06))}:
        f.tubo("antracita", (-medio, y, z), (medio, y, z), 0.0025, 4)
    f.objeto()
    f = Forma("Machon")
    f.caja("hormigon", (-0.22, 0.22), (-0.22, 0.22), (-0.3, alto + 0.05), 0.012)
    f.caja("antracita", (-0.25, 0.25), (-0.25, 0.25), (alto + 0.05, alto + 0.11), 0.01)
    f.objeto()


def barrera(pluma):
    """Barrera automática. El origen es el pie del armario y la pluma cerrada apunta a +X."""
    raiz = grupo("Barrera")
    f = Forma("Cuerpo")
    f.caja("antracita", (-0.15, 0.15), (-0.15, 0.15), (0, 1.03), 0.02)
    f.caja("aluminio", (-0.16, 0.16), (-0.16, 0.16), (1.03, 1.07), 0.015)
    f.objeto(raiz)
    f = Forma("Pluma", (0, 0, 0.9))
    f.cilindro("aluminio", (0, 0.2, 0.9), 0.09, 0.1, "y", 24, 0.01)
    f.caja("matricula", (-0.35, pluma), (0.19, 0.25), (0.85, 0.95), 0.015)
    for k in range(6):
        x = 0.5 + 0.95 * k
        f.caja("rojo_senal", (x, x + 0.45), (0.186, 0.254), (0.846, 0.954), 0.015)
    f.objeto(raiz)


def porteria(cierre):
    """Isleta, garita, señales y portones de los accesos. Los portones se dibujan abiertos."""
    f = Forma("Porteria")
    z = PATIO_Z
    x0, y0, x1, y1 = cierre["isleta"]
    f.caja("hormigon", (x0, x1), (y0, y1), (z - 0.1, z + 0.15), 0.04)
    centro = (x0 + x1) / 2
    for y in (y0 + 0.45, y1 - 0.35):
        f.tubo("amarillo", (centro, y, z + 0.15), (centro, y, z + 1.15), 0.08, 20)
        f.cilindro("goma", (centro, y, z + 0.85), 0.082, 0.14, "z", 20)
    # Lector e interfono a dos alturas, para cabina de camión y para turismo.
    y = -99.5
    f.caja(
        "antracita",
        (centro - 0.12, centro + 0.12),
        (y - 0.16, y + 0.16),
        (z + 0.15, z + 2.25),
        0.02,
    )
    for lado in (-1, 1):
        for alto in (1.2, 2.0):
            cara = sorted((centro + lado * 0.118, centro + lado * 0.128))
            f.caja("aluminio", cara, (y - 0.11, y + 0.11), (z + alto - 0.16, z + alto + 0.16))
            f.caja(
                "luz_azul",
                [v + lado * 0.004 for v in cara],
                (y - 0.05, y + 0.05),
                (z + alto, z + alto + 0.08),
            )
    # STOP a cada sentido.
    for x, ys, cara in (
        (x1 - 0.25, -103.0, -1),
        (x0 + 0.25, cierre["barreras"]["Salida"][1] + 1.3, 1),
    ):
        f.tubo("acero_pulido", (x, ys, z + 0.15), (x, ys, z + 2.75), 0.03, 14)
        placa = [
            (
                x + 0.36 * math.cos(math.pi * (k + 0.5) / 4),
                z + 2.4 + 0.36 * math.sin(math.pi * (k + 0.5) / 4),
            )
            for k in range(8)
        ]
        f.perfil("rojo_senal", placa, sorted((ys + cara * 0.035, ys + cara * 0.05)))
        rotulo("STOP", (x, ys + cara * 0.055, z + 2.4), 0.24, 0 if cara < 0 else math.pi)
    # Garita de 4 × 2,4 m sobre su acera, con vidrio a los cuatro lados y marquesina hacia el carril.
    a, b, c, d = cierre["acera_garita"]
    f.caja("hormigon", (a, c), (b, d), (z - 0.1, z + 0.15), 0.04)
    a, b, c, d = cierre["garita"]
    piso, techo = z + 0.15, z + 2.83
    f.caja("panel_fachada", (a, c), (b, d), (piso, piso + 0.95), 0.015)
    f.caja("grafito", (a - 0.01, c + 0.01), (b - 0.01, d + 0.01), (piso, piso + 0.12))
    f.caja("vidrio_azul", (a + 0.05, c - 0.05), (b + 0.05, d - 0.05), (piso + 0.95, techo - 0.3))
    for x in (a, c - 0.09):
        for y in np.linspace(b, d - 0.09, 4):
            f.caja("antracita", (x, x + 0.09), (y, y + 0.09), (piso + 0.95, techo - 0.3))
    for y in (b, d - 0.09):
        f.caja(
            "antracita",
            ((a + c) / 2 - 0.045, (a + c) / 2 + 0.045),
            (y, y + 0.09),
            (piso + 0.95, techo - 0.3),
        )
    f.caja("antracita", (a - 0.02, c + 0.02), (b - 0.02, d + 0.02), (piso + 0.93, piso + 0.99))
    f.caja("antracita", (a - 0.55, c + 0.25), (b - 0.25, d + 0.25), (techo - 0.3, techo), 0.02)
    f.caja("luminaria", (a - 0.45, a - 0.35), (b + 0.3, d - 0.3), (techo - 0.312, techo - 0.3))
    # Puerta en la cara este, fuera del carril.
    f.caja("grafito", (c - 0.01, c + 0.03), (b + 0.45, b + 1.4), (piso + 0.02, piso + 2.1), 0.01)
    f.tubo("aluminio", (c + 0.06, b + 1.28, piso + 0.95), (c + 0.06, b + 1.28, piso + 1.2), 0.015)
    f.caja("grafito", (a + 0.35, c - 0.35), (b + 0.7, b + 1.2), (piso + 0.7, piso + 0.95))
    rotulo("CONTROL", ((a + c) / 2 - 0.15, b - 0.27, techo - 0.15), 0.2)
    for y in (cierre["acera_garita"][1] + 0.3, cierre["acera_garita"][3] - 0.3):
        f.tubo("amarillo", (a - 0.3, y, z + 0.15), (a - 0.3, y, z + 1.15), 0.08, 20)

    # Hojas correderas recogidas tras la verja, por el interior.
    def hoja(p, q):
        (ax, ay), (bx, by) = p, q
        largo = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / largo, (by - ay) / largo
        dentro = lambda s, h: (ax + ux * s - uy * 0.38, ay + uy * s + ux * 0.38, z + h)
        for h, radio in ((0.2, 0.08), (2.4, 0.045)):
            f.tubo("antracita", dentro(0, h), dentro(largo, h), radio, 8)
        n = round(largo / 0.115)
        for k in range(n + 1):
            f.tubo(
                "antracita",
                dentro(largo * k / n, 0.2),
                dentro(largo * k / n, 2.4),
                0.03 if k % 15 == 0 else 0.012,
                6,
            )

    def alargar(p, q, metros):
        """Tramo de verja que sigue al hueco, desde su extremo ``q``."""
        d = math.dist(p, q)
        return tuple(b + (b - a) / d * metros for a, b in zip(p, q, strict=True))

    camiones, turismos, peatones = (
        cierre["huecos"][k] for k in ("camiones", "turismos", "peatones")
    )
    oeste, este = camiones[0], camiones[-1]
    media = math.dist(oeste, este) / 2 + 0.3
    hoja(alargar(este, oeste, media), oeste)
    hoja(este, alargar(oeste, este, media))
    # La de turismos se recoge al oeste porque al este está la puerta peatonal.
    hoja(alargar(turismos[-1], turismos[0], 6.6), turismos[0])
    (ax, ay), (bx, by) = peatones[0], peatones[-1]
    f.caja("antracita", (ax + 0.24, ax + 0.3), (ay, ay + 0.8), (z + 0.1, z + 2.3), 0.01)
    f.caja("aluminio", (bx - 0.3, bx - 0.22), (by - 0.27, by - 0.22), (z + 1.1, z + 1.4), 0.01)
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
    f = Forma("Proyector")
    f.tubo("acero_oscuro", (0, 0, 0.05), (0.35, 0, 0.05), 0.03, 12)
    f.caja("aluminio", (0.3, 0.62), (-0.2, 0.2), (0.0, 0.08), 0.02)
    f.caja("luminaria", (0.33, 0.6), (-0.17, 0.17), (-0.012, 0.0))
    f.objeto()


def cercha(forma, desde, hasta, tramos):
    """Viga de celosía horizontal entre dos puntos de la planta."""
    z0, z1 = BAJO_CERCHA, SOBRE_CERCHA
    nudos = [
        [p + (q - p) * j / tramos for p, q in zip(desde, hasta, strict=True)]
        for j in range(tramos + 1)
    ]
    for z in (z0 + 0.075, z1 - 0.075):
        forma.tubo("estructura", (*desde, z), (*hasta, z), 0.08, 8)
    for j, (p, q) in enumerate(itertools.pairwise(nudos)):
        a, b = (z0 + 0.1, z1 - 0.1)[:: -1 if j % 2 else 1]
        forma.tubo("estructura", (*p, a), (*q, b), 0.045, 6)


# Acceso ilustrativo frente a recepción. La escalera se retranquea para dejar libre el vial.
OFICINAS = (150.5, 186.5)
ENTRADA = (175.0, 181.0)
FONDO = 4.0


def rotulo(texto, lugar, alto, giro=0):
    """Letras en relieve en la fachada sur o giradas hacia el patio oeste."""
    fuente = bpy.data.curves.new("Letras", "FONT")
    fuente.body, fuente.size = texto, alto
    fuente.align_x, fuente.align_y = "CENTER", "CENTER"
    fuente.extrude = 0.012
    fuente.space_character = 1.12
    objeto = bpy.data.objects.new("Rotulo", fuente)
    bpy.context.scene.collection.objects.link(objeto)
    objeto.location = lugar
    objeto.rotation_euler = (math.pi / 2, 0, giro)
    fuente.materials.append(
        bpy.data.materials.get("matricula") or bpy.data.materials.new("matricula")
    )
    bpy.context.view_layer.objects.active = objeto
    objeto.select_set(True)
    bpy.ops.object.convert(target="MESH")
    objeto.select_set(False)


def frente_oficinas(muros, largo):
    a, b = ENTRADA
    panel, perfil = "panel_fachada", "grafito"
    frente = (-MURO, 0)
    izq, der = OFICINAS
    muros.caja(panel, (0, izq), frente, (PATIO_Z, ALTO_NAVE))
    muros.caja(panel, (der, largo), frente, (PATIO_Z, ALTO_NAVE))
    # Muro cortina con antepechos opacos y lamas sobre los dos pisos de oficinas.
    for inicio, fin in ((izq, a - 2), (b + 2, der)):
        muros.caja("hormigon", (inicio, fin), frente, (PATIO_Z, 0.15))
        muros.caja("vidrio_azul", (inicio, fin), (-0.12, -0.09), (0.15, 3.3))
        muros.caja(perfil, (inicio, fin), (-0.32, 0), (0.1, 0.2))
        for x in np.linspace(inicio, fin, round((fin - inicio) / 1.85) + 1):
            muros.caja(perfil, (x - 0.04, x + 0.04), (-0.24, 0), (0.15, 3.3))
    for x in ((a - 2, a), (b, b + 2)):
        muros.caja("piedra", x, frente, (PATIO_Z, 3.3))
    for base in (3.3, 6.85):
        muros.caja("antepecho", (izq, der), frente, (base, base + 0.85))
        muros.caja("vidrio_azul", (izq, der), (-0.12, -0.09), (base + 0.85, base + 3.55))
        for z in (base + 0.85, base + 3.55):
            muros.caja(perfil, (izq, der), (-0.26, 0), (z - 0.06, z + 0.06))
    for i, x in enumerate(np.linspace(izq, der, 25)):
        muros.caja(perfil, (x - 0.04, x + 0.04), (-0.25, 0), (3.3, 10.5))
        if i % 2 == 0:
            muros.caja("lama", (x - 0.085, x + 0.085), (-0.92, -0.23), (3.63, 10.56), 0.015)
    muros.caja(panel, (izq, der), frente, (10.4, ALTO_NAVE))
    muros.caja("lama", (izq - 0.1, der + 0.1), (-0.95, 0), (10.5, 10.68))
    muros.caja(perfil, (izq - 0.1, der + 0.1), (-1.05, 0), (3.3, 3.65))
    # Pórtico con dintel, intradós y líneas de luz hasta la puerta.
    muros.caja(perfil, (a - 0.65, b + 0.65), (-2.15, -1.05), (3.3, 3.99))
    rotulo("ACCESO", ((a + b) / 2, -2.18, 3.64), 0.57)
    for x in (a + 0.6, b - 0.6):
        muros.caja("luminaria", (x, x + 0.08), (-1.85, FONDO - 0.15), (3.24, 3.29))
    for x, lado in ((a, 1), (b, -1)):
        muros.caja(perfil, (x - 0.12, x + 0.12), (-0.3, FONDO), (PATIO_Z, 3.6))
        eje = x + lado * 0.23
        muros.tubo("estructura", (eje, 0.1, PATIO_Z + 1.1), (eje, 2.4, 1.1), 0.045)
        for y, z in ((0.1, PATIO_Z + 1.1), (2.4, 1.1)):
            muros.tubo("estructura", (x, y, z), (eje, y, z), 0.035)
    muros.caja(perfil, (a - 0.5, b + 0.5), (-1.9, FONDO), (3.3, 3.65))
    muros.caja("luminaria", (a, b), (-1.85, -1.78), (3.27, 3.3))
    for i in range(8):
        muros.caja("hormigon", (a, b), (0.3 * i, 0.3 * (i + 1)), (PATIO_Z, PATIO_Z * (7 - i) / 8))
    muros.caja("hormigon", (a, b), (2.4, FONDO), (PATIO_Z, 0))
    # Dos hojas centrales, fijos laterales y tiradores.
    muros.caja("lucernario", (a, b), (FONDO - 0.06, FONDO), (0, 3.3))
    for x in (a + 1.6, a + 3, b - 1.6):
        muros.caja(perfil, (x - 0.05, x + 0.05), (FONDO - 0.12, FONDO), (0, 3.3))
    for z in (0.08, 2.5):
        muros.caja(perfil, (a, b), (FONDO - 0.12, FONDO), (z - 0.05, z + 0.05))
    for x in (a + 2.85, a + 3.15):
        muros.cilindro("estructura", (x, FONDO - 0.14, 1.2), 0.035, 0.8, "z")


def revestimiento(muros, largo, ancho, inicio, fin):
    """Despiece de chapa, zócalo y coronación comunes a los cuatro alzados."""

    def alzado(horizontal, borde, sentido, tramos):
        def banda(material, tramo, z, vuelo):
            espesor = sorted((borde, borde + sentido * vuelo))
            x, y = (tramo, espesor) if horizontal else (espesor, tramo)
            muros.caja(material, x, y, z)

        longitud = largo if horizontal else ancho
        banda("grafito", (-0.3, longitud + 0.3), (ALTO_NAVE - 0.38, ALTO_NAVE + 0.23), 0.1)
        banda("lama", (-0.31, longitud + 0.31), (ALTO_NAVE + 0.23, ALTO_NAVE + 0.29), 0.11)
        for a, b, base in tramos:
            if base == 0:
                banda("piedra", (a, b), (PATIO_Z, 0), 0.035)
                banda("grafito", (a, b), (0, 0.25), 0.055)
            # Paños y juntas verticales. Cada tercer módulo acentúa la sombra.
            for i, t in enumerate(np.linspace(a, b, round((b - a) / 3) + 1)):
                junta = (t - 0.018, t + 0.018)
                banda("junta", junta, (max(0.25, base), ALTO_NAVE - 0.38), 0.023)
                if i % 3 == 0:
                    banda("lama", (t + 0.02, t + 0.105), (max(0.25, base), ALTO_NAVE - 0.38), 0.14)
            for z in (3.3, 6.85, 10.4):
                if z >= base:
                    banda("junta", (a, b), (z - 0.014, z + 0.014), 0.026)

    alzado(True, -MURO, -1, [(0, OFICINAS[0], 0), (OFICINAS[1], largo, 0)])
    alzado(True, ancho + MURO, 1, [(0, largo, 0)])
    alzado(False, -MURO, -1, [(0, inicio, 0), (inicio, fin, 6.85), (fin, ancho, 0)])
    alzado(False, largo + MURO, 1, [(0, ancho, 0)])


def edificio(geo):
    largo, ancho = geo["nave_m"]
    puertas = geo["puertas"].values()
    g, z0, z1 = MURO, PATIO_Z, ALTO_NAVE
    muros = Forma("Fachadas")
    frente_oficinas(muros, largo)
    muros.caja("panel_fachada", (0, largo), (ancho, ancho + g), (z0, z1))
    muros.caja("panel_fachada", (largo, largo + g), (-g, ancho + g), (z0, z1))
    # Revestimiento continuo en la zona de atraque. Los rótulos siguen los ejes de la jornada.
    inicio, fin = min(puertas) - 4, max(puertas) + 4
    semiancho = PUERTA[0] / 2
    for tramo in ((-g, inicio), (fin, ancho + g)):
        muros.caja("panel_fachada", (-g, 0), tramo, (0, 4.45))
    muros.caja("panel_fachada", (-g, 0), (-g, ancho + g), (4.45, z1))
    muro, base = inicio, -g
    for nombre, eje in sorted(geo["puertas"].items(), key=lambda p: p[1]):
        muros.caja("antepecho", (-g, 0), (muro, eje - semiancho), (0, 4.45))
        muros.caja("antepecho", (-g, 0), (eje - semiancho, eje + semiancho), (PUERTA[1], 4.45))
        muros.caja("hormigon", (-g, 0), (base, eje - 1.35), (z0, 0))
        muros.caja("hormigon", (-0.06, 0), (eje - 1.35, eje + 1.35), (z0, 0))
        muro, base = eje + semiancho, eje + 1.35
        muros.caja("grafito", (-0.32, -g), (eje - 1.42, eje + 1.42), (4.65, 5.85))
        rotulo(nombre, (-0.345, eje, 5.25), 0.78, -math.pi / 2)
    muros.caja("antepecho", (-g, 0), (muro, fin), (0, 4.45))
    muros.caja("hormigon", (-g, 0), (base, ancho + g), (z0, 0))
    revestimiento(muros, largo, ancho, inicio, fin)
    muros.objeto()
    pilares = Forma("Pilares")
    a, b = (v / 2 for v in geo["pilares"]["seccion_m"])
    centros = geo["pilares"]["centros"]
    for x, y in centros.values():
        pilares.caja("estructura", (x - a, x + a), (y - b, y + b), (0, BAJO_CERCHA))
    pilares.objeto()
    cerchas = Forma("Cerchas")
    # Una cercha por pilar de fachada, de sur a norte. Las que no caen sobre pilares interiores apoyan en las jácenas.
    for x in sorted(c[0] for k, c in centros.items() if k.startswith("S/")):
        cercha(cerchas, (x, 0), (x, ancho), 48)
    for fila in range(1, 5):
        apoyos = sorted(c for k, c in centros.items() if k.endswith(f"/{fila}") and k[0].isdigit())
        extremos = [(0, apoyos[0][1]), *apoyos, (largo, apoyos[-1][1])]
        for desde, hasta in itertools.pairwise(extremos):
            cercha(cerchas, desde, hasta, 8)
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
    cierre = geo["cierre"]
    for material, capa, cota in (("pradera", "verde", 0.025), ("asfalto", "calle", 0.03)):
        for zona in cierre[capa]:
            suelo.plano(material, zona["contorno"], z - cota, zona["huecos"])
    suelo.objeto()
    firme = Forma("Firme")
    oy = -8
    firme.plano("hormigon_patio", plano["patio"][0][:-1], z)
    # Paseo a ras del patio, entre las plazas y el vial de la fachada sur.
    x0, y0, x1, y1 = cierre["paseo"]
    firme.plano("piedra", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z)
    exterior, interior = sorted(plano["pci"], key=lambda c: min(x for x, _ in c))
    firme.plano("asfalto", exterior, z - 0.01, [interior])
    firme.plano("asfalto", [(0, oy), (largo, oy), (largo, -60), (0, -60)], z - 0.005)
    # Accesos desde la calle y calzada alrededor de los barridos del plano.
    for material, capa, cota in (
        ("asfalto", "firme", 0.015),
        ("piedra", "senda", 0.01),
        ("piedra", "acera", 0.01),
        ("hormigon_patio", "vados", 0.01),
        ("hormigon_patio", "aparcamiento_calle", 0.02),
    ):
        for zona in cierre[capa]:
            firme.plano(material, zona["contorno"], z - cota, zona["huecos"])
    firme.objeto()
    zocalo = Forma("Zocalo")
    a, b = ENTRADA
    for x, y in (((0, a), 0), ((a, b), FONDO), ((b, largo), 0)):
        zocalo.caja("hormigon", x, (y, ancho), (z - 0.05, -0.32))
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
    for k in range(10):
        x = -35.3 + 1.0 * k
        marcas.banda("pintura_blanca", [(x, -8.2), (x, -11.2)], 0.5, alto)
    # Línea de detención ante cada barrera y eje discontinuo de la calle.
    x0, _, x1, _ = cierre["isleta"]
    entrada, salida = (cierre["barreras"][k][1] for k in ("Entrada", "Salida"))
    for a, b, y in ((x1 + 0.3, x1 + 5.6, entrada - 2.2), (x0 - 4.8, x0 - 0.3, salida + 2.2)):
        marcas.banda("pintura_blanca", [(a, y), (b, y)], 0.4, alto)
    marcas.banda("pintura_blanca", cierre["separador"], 0.15, alto)
    for trazo in cierre["trazos_calle"]:
        marcas.banda("pintura_blanca", trazo, 0.12, alto - 0.02)
    marcas.objeto()
    porteria(cierre)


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


def ruido(n, octavas, semilla):
    """Ruido entre 0 y 1 que se repite sin costura, de menor a mayor frecuencia."""
    azar = np.random.default_rng(semilla)
    k = np.minimum(np.arange(n), n - np.arange(n))
    radio = np.hypot(*np.meshgrid(k, k))
    fase = np.fft.fft2(azar.standard_normal((n, n)))
    suma = sum(
        peso * np.real(np.fft.ifft2(fase * np.exp(-((radio / f - 1) ** 2) * 4)))
        for f, peso in octavas
    )
    bajo, alto = np.percentile(suma, (0.5, 99.5))
    return np.clip((suma - bajo) / (alto - bajo), 0, 1)


def imagen(nombre, valores, color=True):
    n = len(valores)
    if valores.ndim == 2:
        valores = np.repeat(valores[..., None], 3, axis=2)
    pixeles = np.concatenate([valores, np.ones((n, n, 1))], axis=2).astype(np.float32)
    im = bpy.data.images.new(nombre, n, n)
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    im.pixels.foreach_set(pixeles.ravel())
    im.filepath_raw, im.file_format = str(SALIDA / "texturas" / f"{nombre}.png"), "PNG"
    im.save()


def relieve(altura, fuerza):
    """Mapa de normales de una superficie que se repite."""
    dx, dy = (np.roll(altura, 1, k) - np.roll(altura, -1, k) for k in (1, 0))
    normal = np.dstack((dx * fuerza, dy * fuerza, np.ones_like(altura)))
    return normal / np.linalg.norm(normal, axis=2, keepdims=True) / 2 + 0.5


def texturas():
    """Superficies procedurales que se repiten: color alrededor de su tono medio, rugosidad y relieve."""
    (SALIDA / "texturas").mkdir(parents=True, exist_ok=True)
    n = 1024
    manchas = ruido(n, ((3, 1), (9, 0.7), (30, 0.3)), 1)
    grano = ruido(n, ((120, 0.6), (260, 1)), 2)
    imagen("hormigon", 0.62 + 0.16 * manchas + 0.06 * grano)
    imagen("hormigon_rugoso", 0.55 + 0.3 * manchas + 0.1 * grano, color=False)
    imagen("asfalto", 0.36 + 0.1 * manchas + 0.3 * grano**2)
    imagen("asfalto_relieve", relieve(grano, 1.4), color=False)
    imagen("terreno", 0.42 + 0.3 * manchas[..., None] * [1, 0.9, 0.7] + 0.2 * grano[..., None])
    onda = np.tile(np.clip(np.sin(np.arange(n) * 2 * np.pi * 4 / n) * 2, -1, 1), (n, 1))
    imagen("chapa_relieve", relieve(onda, 12), color=False)
    imagen("pintura_relieve", relieve(ruido(n, ((60, 1), (140, 0.6)), 3), 0.25), color=False)


def vaciar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def main():
    geo = json.loads((RECURSOS / "logistica.json").read_text(encoding="utf-8"))
    plano = json.loads((RAIZ / "visor/patio.json").read_text(encoding="utf-8"))
    vaciar()
    texturas()
    retractil()
    contrapesada()
    bastidor("BastidorPreforma", "bastidor_preforma")
    bastidor("BastidorTerminado", "bastidor_terminado")
    piezas()
    estanteria()
    puerta_muelle()
    luminaria()
    jardinera()
    cierre_parcela()
    barrera(geo["cierre"]["pluma_m"])
    guardar("modelos.usdc")
    vaciar()
    edificio(geo)
    guardar("edificio.usdc")
    vaciar()
    patio(geo, plano)
    guardar("patio.usdc")


main()
