"""Plantación ilustrativa del frente de oficinas y de los bordes de la parcela."""

import random

import carb
from pxr import Gf, UsdGeom, Vt

from .gemelo import RECURSOS
from .superficies import pintar

CARPETA = RECURSOS / "vegetacion"
EJEMPLARES = (
    ("tree_small_02", ""),
    ("wild_rooibos_bush", "_a"),
    ("grass_medium_01", "_large_a"),
    ("grass_medium_01", "_tall_a"),
    ("flower_gazania", "_h"),
)


def _planta(r, modelo, variedad):
    # Cada archivo de Poly Haven reúne ejemplares en fila y un único juego de materiales.
    # Al referenciar su raíz conservamos las vinculaciones de las hojas a las texturas.
    ruta = r.biblioteca.GetParentPath().AppendPath(f"Vivero/{variedad}")
    r.etapa.DefinePrim(ruta, "Xform").GetReferences().AddReference(
        (CARPETA / f"{modelo}_1k.usdc").as_posix()
    )
    for hijo in r.etapa.GetPrimAtPath(ruta).GetChildren():
        if hijo.GetName() == "_materials":
            pintar(r.etapa, hijo.GetPath(), CARPETA / "textures")
        elif hijo.GetName().removesuffix("_LOD0") != variedad:
            hijo.SetActive(False)
        elif hijo.HasAttribute("xformOp:translate"):
            hijo.GetAttribute("xformOp:translate").Set(Gf.Vec3d(0))
    return ruta


def plantar(r):
    if not all((CARPETA / f"{m}_1k.usdc").is_file() for m, _ in EJEMPLARES):
        carb.log_warn("Sin vegetación. Ejecuta visor/vegetacion.ps1 para preparar los modelos.")
        return
    vivero = r.biblioteca.GetParentPath().AppendChild("Vivero")
    UsdGeom.Imageable(UsdGeom.Scope.Define(r.etapa, vivero)).MakeInvisible()
    modelos = [_planta(r, modelo, modelo + sufijo) for modelo, sufijo in EJEMPLARES]
    azar = random.Random(174)
    z = r.geo["patio_z_m"]
    indices, posiciones, giros, escalas = [], [], [], []

    def poner(tipo, x, y, suelo, escala, alto=1):
        indices.append(tipo)
        posiciones.append((x, y, suelo))
        giros.append(azar.uniform(0, 360))
        escalas.append(Gf.Vec3f(escala, escala, escala * alto))

    # Vial hasta y=-6, plazas desde y=-10,5. Hay cortes frente a los pasos peatonales y a la entrada.
    centros = [*range(6, 59, 4), *range(66, 135, 4), *range(150, 172, 4), 184]
    centros = [x for x in centros if x not in (22, 42, 78, 98, 118, 158)]
    filas = [(x, -8.1, z) for x in centros]
    r.instancias("Jardineras", [r.modelo("Jardinera")], [0] * len(filas), filas, [0] * len(filas))
    for x, y, _ in filas:
        piso = z + 0.235
        if x in (6, 26, 46, 66, 86, 106, 126, 150, 162, 170, 184):
            poner(0, x, y, piso, azar.uniform(0.96, 1.14), 1.15)
        for i in range(7):
            poner(1, x - 1.56 + i * 0.52, y, piso, azar.uniform(1.05, 1.42))
        for lado in (-1, 1):
            for i in range(15):
                poner(
                    azar.choice((2, 2, 3, 4)),
                    x - 1.75 + i * 0.25,
                    y + lado * azar.uniform(0.32, 0.5),
                    piso,
                    azar.uniform(2, 2.7),
                )
    # El trazado de la parcela da el sitio de cada planta, fuera de los firmes y de los barridos.
    cierre = r.geo["cierre"]
    suelo = z - 0.04
    for x, y in cierre["arboles"]:
        poner(0, x, y, suelo, azar.uniform(1, 1.44))
        for _ in range(5):
            dx, dy = azar.uniform(-1.3, 1.3), azar.uniform(-1, 1)
            poner(1, x + dx, y + dy, suelo, azar.uniform(1.2, 2.1))
    for x, y in cierre["setos"]:
        poner(1, x, y, suelo, azar.uniform(2, 2.5), 1.15)
    for x, y in cierre["matas"]:
        poner(azar.choice((2, 2, 3)), x, y, suelo, azar.uniform(2, 3.4))
    jardin = r.instancias("Vegetacion", modelos, indices, posiciones, giros)
    jardin.CreateScalesAttr(Vt.Vec3fArray(escalas))
