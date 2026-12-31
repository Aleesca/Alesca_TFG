"""Prepara los personajes de la planta con Blender a partir de la biblioteca Microsoft Rocketbox (licencia MIT).

Descarga los modelos de un commit fijo, viste a cada uno según su equipo y guarda una sola escena USD con un esqueleto
reducido. La postura de cada instante la pone `personajes.py` en Omniverse.
"""

import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdSkel, Vt

RAIZ = Path(__file__).resolve().parents[1]
FUENTE = RAIZ / "build/plantasim/rocketbox"
SALIDA = RAIZ / "build/plantasim/recursos/personas"
COMMIT = "0943055db6ec570bcef9f2c8b41c9e5467c808f9"
ORIGEN = f"https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/{COMMIT}"
# Prefijo de las texturas de cada modelo y sus materiales, además de cuerpo y cabeza.
MODELOS = {
    "Construction_Male_02": ("m101", ["helmet"]),
    "Construction_Male_03": ("m102", ["helmet", "tools"]),
    "Construction_Male_05": ("m104", ["helmet"]),
    "Construction_Male_06": ("m105", ["helmet", "tools"]),
    "Construction_Male_07": ("m107", ["helmet"]),
    "Construction_Male_08": ("m108", ["helmet"]),
    "Construction_Female_01": ("f101", ["helmet"]),
    "Security_Female_01": ("f170", ["hat", "pistol"]),
    "Wood_Male_01": ("m110", []),
    "Business_Male_02": ("m008", ["opacity"]),
    "Business_Male_04": ("m015", []),
    "Business_Male_06": ("m025", []),
    "Business_Female_01": ("f014", ["opacity"]),
    "Business_Female_03": ("f016", ["opacity"]),
    "Business_Female_04": ("f020", ["opacity"]),
}
UNIFORMES = (
    "Construction_Male_02",
    "Construction_Male_03",
    "Construction_Male_05",
    "Construction_Male_06",
)
# Color de la ropa y de los guantes de cada equipo, y los modelos que la llevan.
ROPAS = {
    "mecanizado": ((0x1F, 0x30, 0x50), (0xDC, 0xD8, 0xCC), [*UNIFORMES, "Security_Female_01"]),
    "control": ((0xB9, 0xC1, 0xC6), (0xEE, 0xEC, 0xE6), [*UNIFORMES, "Security_Female_01"]),
    "proceso": ((0x66, 0x6E, 0x76), (0xC4, 0xB4, 0x90), [*UNIFORMES, "Security_Female_01"]),
    "laboratorio": ((0xEC, 0xEF, 0xF0), (0x3D, 0x7E, 0xB4), [*UNIFORMES, "Security_Female_01"]),
    "mantenimiento": ((0x1D, 0x57, 0x50), (0xC4, 0xB4, 0x90), [*UNIFORMES, "Security_Female_01"]),
    "logistica": (
        None,
        None,
        ["Construction_Male_07", "Construction_Male_08", "Construction_Female_01"],
    ),
    "oficina": (None, None, [m for m in MODELOS if m.startswith("Business")]),
}
GORRA = "Wood_Male_01"
VIGILANTE = "Security_Female_01"
HOLGURA_M = 0.004  # entre el pelo y la gorra
GORRA_CEDE = 1.12  # lo que se agranda como mucho la gorra
PASADAS = 8  # de suavizado de los pesos
BAJO_M = 0.05  # desde el tobillo, lo que tarda el pantalón en dejar de seguir al pie
CAPAS_M = 0.03  # hasta la prenda que tapa a otra
REMETE_M = 0.012  # lo que se mete la de debajo
BORDE_M = 0.03  # por debajo de la gorra, lo que tarda el pelo en recuperar su sitio
LADOS = ("L", "R")
DEDOS = [f"Finger{d}{f}" for d in range(5) for f in ("", 1, 2)]
TRONCO = ["Pelvis", "Spine", "Spine1", "Spine2", "Neck", "Head"]
MIEMBRO = ["Clavicle", "UpperArm", "Forearm", "Hand", *DEDOS, "Thigh", "Calf", "Foot", "Toe0"]
# El hombro y la muñeca reparten la torsión del brazo a lo largo de la manga.
REPARTE = {"UpperArm": ("UpperArmSwing", "Forearm"), "Forearm": ("ForearmTwist", "Hand")}
JUNTAS = TRONCO + [
    f"{lado} {j}" for lado in LADOS for j in [*MIEMBRO, "UpperArmSwing", "ForearmTwist"]
]


def descargar():
    rutas = ["LICENSE.md"]
    for modelo, (prefijo, mas) in MODELOS.items():
        base = f"Assets/Avatars/Professions/{modelo}"
        rutas.append(f"{base}/Export/{modelo}.fbx")
        for material in ["body", "head", *mas]:
            # El pelo suelto solo tiene color y las herramientas y la pistola no se usan.
            if material not in ("tools", "pistol"):
                tipos = ("color",) if material == "opacity" else ("color", "normal")
                rutas += [f"{base}/Textures/{prefijo}_{material}_{t}.tga" for t in tipos]

    def bajar(ruta):
        destino = FUENTE / Path(ruta).name
        if not destino.exists():
            with urllib.request.urlopen(f"{ORIGEN}/{ruta}", timeout=120) as r:
                parcial = destino.with_suffix(".parcial")
                parcial.write_bytes(r.read())
                parcial.replace(destino)

    FUENTE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as hilos:
        list(hilos.map(bajar, rutas))


def leer(nombre):
    imagen = bpy.data.images.load(str(FUENTE / f"{nombre}.tga"), check_existing=True)
    pixeles = np.empty(len(imagen.pixels), np.float32)
    imagen.pixels.foreach_get(pixeles)
    return pixeles.reshape(imagen.size[1], imagen.size[0], imagen.channels)


def guardar(nombre, pixeles):
    alto, ancho, canales = pixeles.shape
    imagen = bpy.data.images.new(nombre, ancho, alto, alpha=canales == 4)
    if canales == 3:
        pixeles = np.dstack([pixeles, np.ones((alto, ancho), np.float32)])
    imagen.pixels.foreach_set(pixeles.astype(np.float32).ravel())
    formato = "PNG" if canales == 4 else "JPEG"
    imagen.file_format = formato
    imagen.filepath_raw = str(SALIDA / f"texturas/{nombre}.{formato.lower()}")
    imagen.save(quality=93)
    bpy.data.images.remove(imagen)
    return f"./texturas/{nombre}.{formato.lower()}"


def difuminar(x, r):
    """Media de cada punto con los que tiene a menos de `r` píxeles en horizontal y en vertical."""
    for eje in (0, 1):
        suma = np.cumsum(
            np.pad(np.moveaxis(x, eje, 0), ((r + 1, r), (0, 0)), "edge"), 0, np.float64
        )
        x = np.moveaxis((suma[2 * r + 1 :] - suma[: -2 * r - 1]) / (2 * r + 1), 0, eje)
    return x


def tenir(rgb, mascara, color, contraste=0.8, liso=0):
    """Cambia el color de una zona y conserva sus luces, sombras y costuras. Con `liso`, solo el relieve fino."""
    luz = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    media = np.median(luz[mascara])
    if liso:
        media = difuminar(luz * mascara, liso) / np.maximum(difuminar(mascara * 1.0, liso), 1e-3)
    relieve = np.clip(luz / np.maximum(media, 1e-3), 0, 1.7) ** contraste
    rgb[mascara] = np.clip(relieve[..., None] * (np.array(color) / 255), 0, 1)[mascara]


def borrar(rgb, u0, u1, v0, v1):
    """Cubre un rótulo con la tela de sus bordes de arriba y de abajo."""
    n = len(rgb)
    a, b, c, d = (int(k * n) for k in (v0, v1, u0, u1))
    t = np.linspace(0, 1, b - a)[:, None, None]
    rgb[a:b, c:d] = (1 - t) * rgb[a - 1, c:d] + t * rgb[b, c:d]


def zona(malla, n, juntas):
    """Píxeles de la textura que cubren las caras movidas por esas juntas."""
    de = malla.pesos[:, [JUNTAS.index(j) for j in juntas]].sum(1)
    mascara = np.zeros((n, n), bool)
    for t in malla.uv[de[malla.caras].mean(1) > 0.5] * n:
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0)
        x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 2, n)
        y, x = np.mgrid[y0:y1, x0:x1] + 0.5
        lados = [
            (t[k - 2, 0] - t[k, 0]) * (y - t[k, 1]) - (t[k - 2, 1] - t[k, 1]) * (x - t[k, 0])
            for k in range(3)
        ]
        area = sum(lados)
        holgura = 1.5 * np.abs(t - np.roll(t, 1, 0)).max()
        mascara[y0:y1, x0:x1] |= np.all([v * np.sign(area) > -holgura for v in lados], 0)
    return mascara


def vestir(modelo, malla, ropa, guantes):
    """Textura del cuerpo con el color del equipo y las manos con guantes."""
    rgb = leer(MODELOS[modelo][0] + "_body_color")[..., :3].copy()
    r, g, b = (rgb[..., k] for k in range(3))
    manos = zona(malla, len(rgb), [f"{lado} {j}" for lado in LADOS for j in ("Hand", *DEDOS)])
    if modelo == VIGILANTE:
        borrar(rgb, 0.42, 0.58, 0.72, 0.78)
        borrar(rgb, 0.375, 0.435, 0.49, 0.535)
        # La tela es negra. Se aclara con poco contraste para que no se marquen sus brillos.
        tela, contraste = (
            (rgb.max(2) < 0.42) & (np.mgrid[: len(rgb), : len(rgb)][0] > 0.16 * len(rgb)),
            0.3,
        )
    else:
        # Con la tela se tiñe también la etiqueta roja de la marca.
        tela, contraste = ((b > 1.35 * r) & (b > 0.12)) | ((r > 2.2 * g) & (r > 0.25) & ~manos), 0.8
    tenir(rgb, tela, ropa, contraste)
    tenir(rgb, manos & ~tela, guantes, 0.45, liso=len(rgb) // 60)
    return rgb


def calar(cabeza, gorra, centro):
    """Ajusta la gorra al tamaño de la cabeza y mete debajo el pelo que aún sobresale."""
    arbol = BVHTree.FromPolygons(gorra.puntos.tolist(), gorra.caras.tolist())
    hacia = cabeza.puntos - centro
    d = np.linalg.norm(hacia, axis=1)
    hacia /= d[:, None]
    tope = np.array(
        [arbol.ray_cast(centro.tolist(), h)[3] or np.inf for h in hacia.tolist()], np.float32
    )
    escala = np.clip(np.quantile(((d + HOLGURA_M) / tope)[tope < np.inf], 0.9), 1, GORRA_CEDE)
    entra = np.maximum(d - (tope * escala - HOLGURA_M), 0)
    # El pelo del borde entra poco a poco. Así asoma liso por debajo y no en picos.
    dentro = np.flatnonzero(tope < np.inf)
    cerca = KDTree(len(dentro))
    for k, i in enumerate(dentro):
        cerca.insert(cabeza.puntos[i], k)
    cerca.balance()
    for i in np.flatnonzero(tope == np.inf):
        _, k, lejos = cerca.find(cabeza.puntos[i])
        entra[i] = entra[dentro[k]] * max(1 - lejos / BORDE_M, 0) ** 2
    pelo = Malla(
        cabeza.puntos - entra[:, None] * hacia,
        cabeza.normales,
        cabeza.caras,
        cabeza.uv,
        cabeza.pesos,
    )
    puesta = Malla(
        centro + escala * (gorra.puntos - centro),
        gorra.normales,
        gorra.caras,
        gorra.uv,
        gorra.pesos,
    )
    return pelo, puesta


class Malla:
    """Geometría de un material, con sus pesos en las juntas reducidas."""

    def __init__(self, puntos, normales, caras, uv, pesos):
        self.puntos, self.normales, self.caras, self.uv, self.pesos = (
            puntos,
            normales,
            caras,
            uv,
            pesos,
        )

    def solo(self, elegidas):
        caras = self.caras[elegidas]
        usados, nuevas = np.unique(caras, return_inverse=True)
        return Malla(
            self.puntos[usados],
            self.normales[usados],
            nuevas.reshape(-1, 3),
            self.uv[elegidas],
            self.pesos[usados],
        )


def suavizar(puntos, caras, pesos):
    """Reparte los pesos entre vecinos, para que codos, rodillas y cuellos se doblen en curva y no en pico."""
    # Los bordes de dos materiales repiten los vértices. Se tratan como uno para que no se separen.
    _, primero, uno = np.unique(puntos.round(5), axis=0, return_index=True, return_inverse=True)
    uno, n = uno.ravel(), len(primero)
    lados = np.unique(np.sort(uno[caras[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)], 1), axis=0)
    a, b = np.concatenate([lados, lados[:, ::-1]]).T
    w = pesos[primero].astype(float)
    # Los dedos y la cara se quedan como están. La cadera también: su pliegue va por debajo de la chaqueta y el chaleco.
    fijas = [JUNTAS.index(f"{lado} {j}") for lado in LADOS for j in DEDOS]
    fijas += [JUNTAS.index("Head"), JUNTAS.index("Pelvis")]
    libre = np.clip(1 - 2 * w[:, fijas].sum(1, keepdims=True), 0, 1)
    cuantos = np.maximum(np.bincount(a, minlength=n), 1)[:, None]
    for _ in range(PASADAS):
        media = np.stack([np.bincount(a, c[b], n) for c in w.T], 1) / cuantos
        w += 0.5 * libre * (media - w)
    return w[uno].astype(np.float32)


def remeter(puntos, normales, caras, pesos):
    """Mete hacia dentro el pantalón y la bota que quedan debajo de otra prenda y los mueve con ella.

    Así no la atraviesan al sentarse ni al levantar el talón.
    """
    arbol = BVHTree.FromPolygons(puntos.tolist(), caras.tolist())
    suyas = [JUNTAS.index("Pelvis")]
    suyas += [JUNTAS.index(f"{lado} {j}") for lado in LADOS for j in ("Thigh", "Calf", "Foot")]
    dentro, con = puntos.copy(), pesos.copy()
    for i in np.flatnonzero(pesos[:, suyas].sum(1) > 0.5):
        # Se empieza algo separado para no contar los bolsillos ni las costuras.
        _, normal, cara, _ = arbol.ray_cast(
            (puntos[i] + 0.004 * normales[i]).tolist(), normales[i].tolist(), CAPAS_M
        )
        # El forro mira al cuerpo, así que lo que tiene delante no lo tapa.
        if cara is not None and np.dot(normal, normales[i]) > 0.3:
            dentro[i] -= REMETE_M * normales[i]
            con[i] = pesos[caras[cara]].mean(0)
    return dentro, con


def importar(modelo):
    """Mallas por material y posición de cada junta, en metros con Z hacia arriba y mirando a -Y."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(FUENTE / f"{modelo}.fbx"))
    armadura = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    objeto = next(o for o in bpy.data.objects if o.type == "MESH")
    huesos = {b.name.removeprefix("Bip01 "): b for b in armadura.data.bones}
    en = {k: np.array(armadura.matrix_world @ b.head_local) for k, b in huesos.items()}

    def junta(nombre):
        # Los huesos de la cara siguen a la cabeza.
        b = huesos[nombre]
        while nombre not in JUNTAS:
            b = b.parent
            nombre = b.name.removeprefix("Bip01 ")
        return JUNTAS.index(nombre)

    # Una subdivisión redondea la silueta de cerca. Los pesos se interpolan con ella.
    for m in [m for m in objeto.modifiers]:
        objeto.modifiers.remove(m)
    suave = objeto.modifiers.new("suave", "SUBSURF")
    suave.levels = 1
    objeto.modifiers.new("triangulos", "TRIANGULATE")
    malla = objeto.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    n = len(malla.vertices)
    puntos = np.empty(3 * n, np.float32)
    malla.vertices.foreach_get("co", puntos)
    mundo = np.array(objeto.matrix_world)
    puntos = puntos.reshape(-1, 3) @ mundo[:3, :3].T + mundo[:3, 3]
    normales = np.empty(3 * n, np.float32)
    malla.vertices.foreach_get("normal", normales)
    normales = normales.reshape(-1, 3) @ mundo[:3, :3].T
    normales /= np.linalg.norm(normales, axis=1, keepdims=True) + 1e-12
    caras = np.empty(3 * len(malla.polygons), np.int32)
    malla.polygons.foreach_get("vertices", caras)
    uv = np.empty(2 * len(malla.loops), np.float32)
    malla.uv_layers[0].data.foreach_get("uv", uv)
    materiales = np.empty(len(malla.polygons), np.int32)
    malla.polygons.foreach_get("material_index", materiales)
    grupos = [junta(g.name.removeprefix("Bip01 ")) for g in objeto.vertex_groups]
    pesos = np.zeros((n, len(JUNTAS)), np.float32)
    for v in malla.vertices:
        for g in v.groups:
            pesos[v.index, grupos[g.group]] += g.weight
    pesos /= np.maximum(pesos.sum(1, keepdims=True), 1e-9)
    for lado in LADOS:
        # El bajo del pantalón viene pegado al pie. Por encima del tobillo sigue a la pierna.
        pie, pierna = (JUNTAS.index(f"{lado} {j}") for j in ("Foot", "Calf"))
        sube = np.clip((puntos[:, 2] - en[f"{lado} Foot"][2]) / BAJO_M + 0.2, 0, 1)
        pesos[:, pierna] += sube * pesos[:, pie]
        pesos[:, pie] *= 1 - sube
    puntos, pesos = remeter(puntos, normales, caras.reshape(-1, 3), pesos)
    pesos = suavizar(puntos, caras.reshape(-1, 3), pesos)
    for lado in LADOS:
        for de, (parte, hasta) in REPARTE.items():
            a, b = en[f"{lado} {de}"], en[f"{lado} {hasta}"]
            t = np.clip((puntos - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            k, p = JUNTAS.index(f"{lado} {de}"), JUNTAS.index(f"{lado} {parte}")
            pesos[:, p] = pesos[:, k] * ((1 - t) if de == "UpperArm" else t)
            pesos[:, k] -= pesos[:, p]
            en[f"{lado} {parte}"] = a
    entera = Malla(puntos, normales, caras.reshape(-1, 3), uv.reshape(-1, 3, 2), pesos)
    nombres = [m.name.split("_")[1].split(".")[0] for m in objeto.data.materials]
    return {m: entera.solo(materiales == i) for i, m in enumerate(nombres)}, en


def en_cabeza(puntos, caras):
    """Pieza rígida que va con la cabeza, con normales suaves."""
    puntos, caras = np.array(puntos, np.float32), np.array(caras, np.int32)
    a, b, c = (puntos[caras[:, k]] for k in range(3))
    por_cara = np.cross(b - a, c - a)
    normales = np.zeros_like(puntos)
    for k in range(3):
        np.add.at(normales, caras[:, k], por_cara)
    normales /= np.linalg.norm(normales, axis=1, keepdims=True) + 1e-12
    pesos = np.zeros((len(puntos), len(JUNTAS)), np.float32)
    pesos[:, JUNTAS.index("Head")] = 1
    return Malla(puntos, normales, caras, np.zeros((len(caras), 3, 2), np.float32), pesos)


def gafas(ojo):
    """Gafas de protección envolventes: lente curva transparente, barra superior y patillas."""
    ancho, alto, columnas, filas = 1.12, 0.043, 36, 8
    centro = np.array([0, ojo[1] + 0.055, ojo[2] - 0.001])

    def en(a, z, sobra=0.0):
        return centro + [(0.079 + sobra) * np.sin(a), -(0.096 + sobra) * np.cos(a), z]

    lente = []
    for f in range(filas + 1):
        for k in range(columnas + 1):
            a = ancho * (2 * k / columnas - 1)
            # El borde de abajo deja sitio a la nariz y sube hacia las sienes.
            bajo = -alto / 2 + 0.017 * np.exp(-((a / 0.17) ** 2)) + 0.012 * (a / ancho) ** 4
            alto_ = alto / 2 - 0.006 * (a / ancho) ** 4
            lente.append(en(a, bajo + (alto_ - bajo) * f / filas))
    red = [
        t
        for f in range(filas)
        for k in range(columnas)
        for p in [f * (columnas + 1) + k]
        for t in ((p, p + 1, p + columnas + 1), (p + 1, p + columnas + 2, p + columnas + 1))
    ]
    puntos, caras = [], []

    def varilla(camino, r, alto_r):
        base = len(puntos)
        for i, p in enumerate(camino):
            t = np.subtract(camino[min(i + 1, len(camino) - 1)], camino[max(i - 1, 0)])
            lado = np.cross(t, [0, 0, 1])
            lado /= np.linalg.norm(lado)
            for k in range(8):
                g = 2 * np.pi * k / 8
                puntos.append(p + r * np.cos(g) * lado + np.array([0, 0, alto_r * np.sin(g)]))
        for i in range(len(camino) - 1):
            for k in range(8):
                p, q = base + 8 * i + k, base + 8 * i + (k + 1) % 8
                caras.extend([(p, q, p + 8), (q, q + 8, p + 8)])

    varilla(
        [
            en(ancho * (2 * k / 36 - 1), alto / 2 - 0.006 * (2 * k / 36 - 1) ** 4, 0.0005)
            for k in range(37)
        ],
        0.0016,
        0.0022,
    )
    for s in (-1, 1):
        a = en(s * ancho, 0.013, 0.0005)
        varilla(
            [
                a,
                a + [s * 0.003, 0.03, 0.001],
                a + [s * 0.004, 0.075, 0],
                a + [s * 0.002, 0.1, -0.014],
            ],
            0.0014,
            0.0032,
        )
    return en_cabeza(lente, red), en_cabeza(puntos, caras)


def ejes(en):
    """Orientación de cada junta en reposo: X a la izquierda, Y del final del hueso a su principio y Z al frente.

    Son los ejes de las partes de `personas.mts`, así que la pose de una junta es la matriz de su parte. En la mano,
    X sale por el dorso a la izquierda y por la palma a la derecha, y Z va del meñique al índice.
    """
    unidad = lambda v: v / np.linalg.norm(v)  # noqa: E731

    def base(y, z):
        y = unidad(y)
        z = unidad(z - (z @ y) * y)
        return np.array([np.cross(y, z), y, z])

    ARRIBA, FRENTE = np.array([0, 0, 1.0]), np.array([0, -1.0, 0])
    giros = dict.fromkeys(JUNTAS, base(ARRIBA, FRENTE))
    for lado in LADOS:
        p = {j: en[f"{lado} {j}"] for j in MIEMBRO}
        hombro, codo, muneca = p["UpperArm"], p["Forearm"], p["Hand"]
        # El codo se dobla en el plano que ya forma en reposo.
        plano = np.cross(muneca - hombro, codo - (hombro + muneca) / 2)
        for juntas, y in (
            (("UpperArm", "UpperArmSwing"), hombro - codo),
            (("Forearm", "ForearmTwist"), codo - muneca),
        ):
            giros |= {f"{lado} {j}": base(y, np.cross(plano, y)) for j in juntas}
        mano = base(muneca - p["Finger2"], p["Finger1"] - p["Finger4"])
        giros |= {f"{lado} {j}": mano for j in ("Hand", *DEDOS)}
        giros[f"{lado} Thigh"] = base(p["Thigh"] - p["Calf"], FRENTE)
        giros[f"{lado} Calf"] = base(p["Calf"] - p["Foot"], FRENTE)
        giros |= {f"{lado} {j}": base(ARRIBA, p["Toe0"] - p["Foot"]) for j in ("Foot", "Toe0")}
    return giros


class Escena:
    def __init__(self):
        SALIDA.joinpath("texturas").mkdir(parents=True, exist_ok=True)
        archivo = SALIDA / "personas.usdc"
        archivo.unlink(missing_ok=True)
        self.etapa = Usd.Stage.CreateNew(str(archivo))
        UsdGeom.SetStageUpAxis(self.etapa, "Z")
        UsdGeom.SetStageMetersPerUnit(self.etapa, 1)
        self.etapa.SetDefaultPrim(UsdGeom.Xform.Define(self.etapa, "/Personas").GetPrim())
        self.materiales = {}

    def material(self, nombre, **entradas):
        if nombre not in self.materiales:
            m = UsdShade.Material.Define(self.etapa, f"/Personas/Materiales/{nombre}")
            s = UsdShade.Shader.Define(self.etapa, m.GetPath().AppendChild("Shader"))
            s.SetSourceAsset("OmniPBR.mdl", "mdl")
            s.SetSourceAssetSubIdentifier("OmniPBR", "mdl")
            for k, valor in entradas.items():
                tipo = {str: "Asset", bool: "Bool", float: "Float", tuple: "Color3f"}[type(valor)]
                entrada = s.CreateInput(k, getattr(Sdf.ValueTypeNames, tipo))
                entrada.Set(valor)
                if k == "normalmap_texture":
                    # Son direcciones. Leídas como color, inclinan la luz de toda la tela y marcan las costuras.
                    entrada.GetAttr().SetColorSpace("raw")
            m.CreateSurfaceOutput("mdl").ConnectToSource(
                s.CreateOutput("out", Sdf.ValueTypeNames.Token)
            )
            self.materiales[nombre] = m
        return self.materiales[nombre]

    def persona(self, nombre, partes, en):
        ruta = Sdf.Path("/Personas").AppendChild(nombre)
        UsdSkel.Root.Define(self.etapa, ruta)
        esqueleto = UsdSkel.Skeleton.Define(self.etapa, ruta.AppendChild("Esqueleto"))
        # Todas las juntas cuelgan de la raíz, así que su pose local es ya la del personaje.
        esqueleto.CreateJointsAttr([j.replace(" ", "_") for j in JUNTAS])
        giros = ejes(en)
        reposo = Vt.Matrix4dArray(
            [
                Gf.Matrix4d(Gf.Matrix3d(*giros[j].ravel().tolist()), Gf.Vec3d(*en[j].tolist()))
                for j in JUNTAS
            ]
        )
        esqueleto.CreateBindTransformsAttr(reposo)
        esqueleto.CreateRestTransformsAttr(reposo)
        # La pose de cada instante se escribe aquí. Con cada junta suelta es la del personaje.
        pose = UsdSkel.Animation.Define(self.etapa, esqueleto.GetPath().AppendChild("Pose"))
        pose.CreateJointsAttr(esqueleto.GetJointsAttr().Get())
        pose.SetTransforms(reposo)
        UsdSkel.BindingAPI.Apply(esqueleto.GetPrim()).CreateAnimationSourceRel().SetTargets(
            [pose.GetPath()]
        )
        for parte, (m, material) in partes.items():
            malla = UsdGeom.Mesh.Define(self.etapa, ruta.AppendChild(parte))
            malla.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(m.puntos.astype(np.float32)))
            malla.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(m.normales.astype(np.float32)))
            malla.SetNormalsInterpolation("vertex")
            malla.CreateFaceVertexIndicesAttr(
                Vt.IntArray.FromNumpy(m.caras.ravel().astype(np.int32))
            )
            malla.CreateFaceVertexCountsAttr(Vt.IntArray(len(m.caras), 3))
            malla.CreateSubdivisionSchemeAttr("none")
            malla.CreateDoubleSidedAttr(True)
            malla.CreateExtentAttr(
                Vt.Vec3fArray(
                    [Gf.Vec3f(*map(float, f(m.puntos, axis=0))) for f in (np.min, np.max)]
                )
            )
            st = UsdGeom.PrimvarsAPI(malla).CreatePrimvar(
                "st", Sdf.ValueTypeNames.TexCoord2fArray, "faceVarying"
            )
            st.Set(Vt.Vec2fArray.FromNumpy(m.uv.reshape(-1, 2).astype(np.float32)))
            union = UsdSkel.BindingAPI.Apply(malla.GetPrim())
            union.CreateSkinningMethodAttr(UsdSkel.Tokens.dualQuaternion)
            union.CreateSkeletonRel().SetTargets([esqueleto.GetPath()])
            union.CreateGeomBindTransformAttr(Gf.Matrix4d(1))
            juntas = np.argsort(-m.pesos, axis=1)[:, :4]
            pesos = np.take_along_axis(m.pesos, juntas, 1)
            pesos /= pesos.sum(1, keepdims=True)
            union.CreateJointIndicesPrimvar(False, 4).Set(
                Vt.IntArray.FromNumpy(juntas.ravel().astype(np.int32))
            )
            union.CreateJointWeightsPrimvar(False, 4).Set(
                Vt.FloatArray.FromNumpy(pesos.ravel().astype(np.float32))
            )
            UsdShade.MaterialBindingAPI.Apply(malla.GetPrim()).Bind(material)


def principal():
    descargar()
    escena = Escena()
    modelos = {m: importar(m) for m in MODELOS}
    cabeza = modelos[GORRA][0]["head"]
    # La gorra va en la misma malla que la cabeza y se reconoce por su sitio en la textura.
    u, v = cabeza.uv.mean(1).T
    es_gorra = ((v > 0.76) & ((u < 0.34) | (u > 0.65))) | ((v < 0.3) & (u > 0.19))
    gorra = cabeza.solo(es_gorra)

    @cache
    def textura(nombre, tipo):
        return guardar(f"{nombre}_{tipo}", leer(f"{nombre}_{tipo}")[..., :3])

    def acabado(nombre, rugosidad, sufijo="", pixeles=None):
        return escena.material(
            nombre + sufijo,
            diffuse_texture=textura(nombre, "color")
            if pixeles is None
            else guardar(nombre + sufijo, pixeles),
            normalmap_texture=textura(nombre, "normal"),
            reflection_roughness_constant=rugosidad,
            specular_level=0.3,
        )

    lente = escena.material(
        "lente",
        diffuse_color_constant=(0.9, 0.95, 1.0),
        enable_opacity=True,
        opacity_constant=0.12,
        reflection_roughness_constant=0.05,
    )
    montura = escena.material(
        "montura", diffuse_color_constant=(0.02, 0.022, 0.025), reflection_roughness_constant=0.35
    )
    for ropa, (tela, guantes, quienes) in ROPAS.items():
        for modelo in quienes:
            prefijo, _ = MODELOS[modelo]
            mallas, en = modelos[modelo]
            cuerpo = f"{prefijo}_body"
            pixeles = vestir(modelo, mallas["body"], tela, guantes) if tela else None
            vestido = acabado(cuerpo, 0.82, f"_{ropa}" if tela else "", pixeles)
            cuerpo_ = mallas["body"]
            if modelo == VIGILANTE:
                # Sin la funda de la pistola, que ocupa su propio trozo de textura.
                u, v = cuerpo_.uv.mean(1).T
                cuerpo_ = cuerpo_.solo(~((v < 0.16) & (u > 0.38) & (u < 0.62)))
            partes = {
                "Cuerpo": (cuerpo_, vestido),
                "Cabeza": (mallas["head"], acabado(f"{prefijo}_head", 0.55)),
            }
            if ropa == "oficina":
                if "opacity" in mallas:
                    n = f"{prefijo}_opacity"
                    partes["Pelo"] = (
                        mallas["opacity"],
                        escena.material(
                            n,
                            diffuse_texture=guardar(f"{n}_color", leer(f"{n}_color")),
                            opacity_texture=f"./texturas/{n}_color.png",
                            enable_opacity=True,
                            enable_opacity_texture=True,
                            opacity_threshold=0.35,
                            reflection_roughness_constant=0.6,
                        ),
                    )
            else:
                # Quien mide lleva la ropa clara y la gorra azul.
                tono = tela if ropa != "control" else (0x35, 0x50, 0x6F)
                if ropa == "logistica":
                    partes["Casco"] = (mallas["helmet"], acabado(f"{prefijo}_helmet", 0.35))
                elif "hat" in mallas:
                    color = leer(f"{prefijo}_hat_color")[..., :3].copy()
                    borrar(color, 0.525, 0.675, 0.165, 0.25)
                    tenir(color, np.ones(color.shape[:2], bool), tono, 0.3)
                    partes["Gorra"] = (
                        mallas["hat"],
                        acabado(f"{prefijo}_hat", 0.8, f"_{ropa}", color),
                    )
                else:
                    pelo, puesta = calar(mallas["head"], gorra, en["Head"] + (0, -0.02, 0.09))
                    partes["Cabeza"] = (pelo, partes["Cabeza"][1])
                    partes["Gorra"] = (
                        puesta,
                        escena.material(
                            f"gorra_{ropa}",
                            diffuse_texture=textura("m110_head", "color"),
                            normalmap_texture=textura("m110_head", "normal"),
                            albedo_desaturation=1.0,
                            diffuse_tint=tuple(float(2.2 * (v / 255) ** 2.2) for v in tono),
                            reflection_roughness_constant=0.85,
                        ),
                    )
                cristal, aro = gafas(en["LEye"])
                partes |= {"Lente": (cristal, lente), "Montura": (aro, montura)}
            escena.persona(f"{ropa}_{prefijo}", partes, en)
    escena.etapa.GetRootLayer().Save()
    (SALIDA / "LICENCIA-ROCKETBOX.md").write_bytes((FUENTE / "LICENSE.md").read_bytes())


if __name__ == "__main__":
    principal()
