"""Tesela las preformas y piezas acabadas y agrupa sus caras por la operación que las trabaja."""

import gzip
import json

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.GeomAbs import GeomAbs_Cone
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

import almacen_datos as datos
from _comun import ENTREGA_TAPA, ROOT, cargar_solido_step

RESULTADOS = ROOT / "data/definicion-piezas/resultados"
DESTINO = ROOT / "build/plantasim/recursos/piezas.bin.gz"
# Paso de cuantificación y arista máxima en mm; lo trabajado se parte para que avance de forma gradual.
PASO, ARISTA = 0.025, 9.0
PISTAS_OP20 = ("F174", "F139", "F095")
X, Z = np.eye(3)[[0, 2]]


def grupos_culata(zonas, caras):
    """Cada rasgo es la malla de una pasada y el eje por el que entra la herramienta."""

    def planos(ids):
        return [(caras.pop(i), None) for i in ids]

    inferior, *cierres = zonas["CUL-1"]
    huecos = zonas["CUL-2 (mecanizada)"]
    guias = {i: caras.pop(i) for i in huecos[:8]}
    centros = {i: g.mean(axis=(0, 1)) for i, g in guias.items()}
    ejes = {i: eje_cilindro(g, -Z) for i, g in guias.items()}
    cajas = {i: [] for i in guias}
    for t in (caras.pop(i) for i in huecos[8:]):
        # La caja comparte eje con su guía: se asigna por distancia a esa recta.
        cerca = min(
            guias,
            key=lambda i: np.linalg.norm(np.cross(t.mean(axis=(0, 1)) - centros[i], ejes[i])),
        )
        cajas[cerca].append(t)
    return [
        (["CUL-01.1"], planos([inferior])),
        (["CUL-01.2"], planos(cierres)),
        (["CUL-01.3"], planos(zonas["CUL-3 (mecanizada parcial)"])),
        (["CUL-01.4"], [(caras.pop(i), Z) for i in zonas["CUL-4"]]),
        (["CUL-01.5G"], [(guias[i], ejes[i]) for i in guias]),
        (["CUL-01.5C"], [(np.concatenate(cajas[i]), ejes[i]) for i in guias]),
    ]


def grupos_ciguenal(zonas, caras):
    def giros(ids):
        return [(caras.pop(i), X) for i in ids]

    apoyos = zonas["5 apoyos principales"]
    contorno = zonas["9 hombros planos anulares de apoyos"] + zonas["9 acuerdos R1,5 de apoyos"]
    lados = (
        zonas["8 hombros planos anulares de muñequillas"] + zonas["8 acuerdos R1,5 de muñequillas"]
    )
    extremos = (
        zonas["Brida caras F002/F170 y cilindro exterior F003"]
        + zonas["Nariz F000/F069/F068 y cono F067"]
    )
    galerias = datos.load(RESULTADOS / "concesion-galerias-ciguenal-fusion.json")
    return [
        (["OP-20", "OP-70", "OP-90"], giros(PISTAS_OP20)),
        (["OP-30", "OP-70", "OP-90"], giros([c for c in apoyos if c not in PISTAS_OP20])),
        (["OP-30", "OP-90"], giros(contorno)),
        (["OP-40", "OP-70", "OP-90"], giros(zonas["4 muñequillas"])),
        (["OP-40", "OP-90"], giros(lados)),
        (["OP-50", "OP-100"], giros(extremos)),
        # El STEP conserva las galerías originales; la ruta taladra las cuatro rectas aprobadas.
        (
            ["OP-60"],
            [
                taladro(np.array(g["journal_mouth_mm"]), np.array(g["pin_mouth_mm"]), 2.5)
                for g in galerias["option_c_4straight_approved"]
            ],
        ),
        (["OP-110"], [(caras.pop(i), -X) for i in zonas["10 agujeros pasantes Ø10 de brida"]]),
    ]


def eje_cilindro(t, hacia):
    """Dirección perpendicular a las normales de un cilindro, con el sentido de ``hacia``."""
    normales = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    eje = np.linalg.svd(normales, full_matrices=False)[2][-1]
    return eje if eje @ hacia > 0 else -eje


def taladro(a, b, radio, lados=16):
    """Pared de un taladro recto de ``a`` a ``b``, que se perfora desde ``b``."""
    eje = (b - a) / np.linalg.norm(b - a)
    u = np.cross(eje, [0.0, 1.0, 0.0])
    u /= np.linalg.norm(u)
    angulo = np.linspace(0, 2 * np.pi, lados + 1)[:, None]
    borde = radio * (np.cos(angulo) * u + np.sin(angulo) * np.cross(eje, u))
    p, q = a + borde[:-1], a + borde[1:]
    largo = b - a
    return np.concatenate(
        (np.stack((p, q, q + largo), 1), np.stack((p, q + largo, p + largo), 1))
    ), eje


def triangulos(cara):
    """Vértices orientados hacia fuera, de forma (n, 3, 3)."""
    lugar = TopLoc_Location()
    malla = BRep_Tool.Triangulation_s(cara, lugar)
    if malla is None:
        # OCCT deja sin malla tres pasos cónicos de TAP en la costura angular.
        c = BRepAdaptor_Surface(cara)
        u0, u1 = c.FirstUParameter(), c.LastUParameter()
        if c.GetType() != GeomAbs_Cone or not np.isclose(u1 - u0, 2 * np.pi):
            raise ValueError("Cara STEP sin teselar")
        a, b = (
            np.array([c.Value(u, v).Coord() for u in np.linspace(u0, u1, 65)])
            for v in (c.FirstVParameter(), c.LastVParameter())
        )
        t = np.concatenate(
            (np.stack((a[:-1], a[1:], b[1:]), 1), np.stack((a[:-1], b[1:], b[:-1]), 1))
        )
        return t[:, ::-1] if cara.Orientation() == TopAbs_REVERSED else t
    giro = lugar.Transformation()
    nodos = np.array(
        [
            (p.X(), p.Y(), p.Z())
            for p in (malla.Node(i).Transformed(giro) for i in range(1, malla.NbNodes() + 1))
        ]
    )
    indices = np.array([malla.Triangle(i).Get() for i in range(1, malla.NbTriangles() + 1)]) - 1
    if cara.Orientation() == TopAbs_REVERSED:
        indices = indices[:, ::-1]
    return nodos[indices]


def partir(t):
    """Divide por la arista más larga hasta que ninguna supera ``ARISTA``."""
    hechos = []
    while len(t):
        largo = np.linalg.norm(t - np.roll(t, -1, axis=1), axis=2)
        mayor = largo.argmax(axis=1)
        grande = largo.max(axis=1) > ARISTA
        hechos.append(t[~grande])
        t, mayor = t[grande], mayor[grande]
        orden = (mayor[:, None] + np.arange(3)) % 3
        a, b, c = np.moveaxis(t[np.arange(len(t))[:, None], orden], 1, 0)
        medio = (a + b) / 2
        t = np.concatenate((np.stack((a, medio, c), 1), np.stack((medio, b, c), 1)))
    return np.concatenate(hechos)


def rasgo(t, eje):
    """Malla ordenada en el sentido de avance y su posición: centro, eje, radio y longitud."""
    puntos = t.reshape(-1, 3)
    centro = (puntos.min(axis=0) + puntos.max(axis=0)) / 2
    plano = eje is None
    if plano:
        normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(axis=0)
        eje = normal / np.linalg.norm(normal)
    axial = (puntos - centro) @ eje
    radial = np.linalg.norm(puntos - centro - axial[:, None] * eje, axis=1)
    # Las caras planas se recorren hacia -X, como las pasadas de CUL-01.3; el resto, por su eje.
    t = partir(t)
    avance = t.mean(axis=1) @ (X if plano else eje)
    return t[np.argsort(-avance, kind="stable")], {
        "triangulos": len(t),
        "centro": centro.round(3).tolist(),
        "eje": eje.round(5).tolist(),
        "radio": round(float(radial.max()), 3),
        "largo": round(float(np.ptp(axial)), 3),
        "plano": plano,
    }


def teselar(ruta):
    solido = cargar_solido_step(ruta)
    BRepMesh_IncrementalMesh(solido, 0.2, False, 0.2, True)
    caras = {}
    explorador = TopExp_Explorer(solido, TopAbs_FACE)
    while explorador.More():
        caras[f"F{len(caras):03}"] = triangulos(TopoDS.Face(explorador.Current()))
        explorador.Next()
    return caras


def exportar(ruta, agrupar, zonas, total):
    caras = teselar(ruta)
    if len(caras) != total:
        raise ValueError(f"{ruta}: {len(caras)} caras y se esperaban {total}")
    grupos = [
        (ops, sorted((rasgo(*r) for r in rasgos), key=lambda r: -r[1]["centro"][0]))
        for ops, rasgos in agrupar(zonas, caras)
    ]
    base = np.concatenate(list(caras.values()))
    vertices = np.concatenate([base, *(t for _, rasgos in grupos for t, _ in rasgos)])
    centro = (vertices.min(axis=(0, 1)) + vertices.max(axis=(0, 1))) / 2
    return {
        "paso": PASO,
        "centro": centro.round(3).tolist(),
        "triangulos": len(vertices),
        "base": len(base),
        "grupos": [{"ops": ops, "rasgos": [r for _, r in rasgos]} for ops, rasgos in grupos],
    }, np.round((vertices - centro) / PASO).astype("<i2")


def main():
    culata, ciguenal, tapa = (
        datos.load(RESULTADOS / f"cobertura-caras-{n}.json")
        for n in ("cylinder-head", "ciguenal", "tapa")
    )

    def grupos_tapa(zonas, caras):
        return [
            (["TAP-01"], [(caras.pop(i), None) for i in zonas["TAP-1"]]),
            (["TAP-01"], [(t, eje_cilindro(t, -Z)) for t in map(caras.pop, zonas["TAP-2"])]),
        ]

    piezas = {
        "CUL": exportar(
            ROOT / culata["fuente_entrega"],
            grupos_culata,
            {z["zona"]: z["caras"] for z in culata["subzonas"]},
            culata["total_caras"],
        ),
        "CIG": exportar(
            ROOT / "data/cad/Ciguenal.step",
            grupos_ciguenal,
            {z["subzona"]: z["caras"] for z in ciguenal["subzonas"]},
            ciguenal["total_caras"],
        ),
        "TAP": exportar(
            ENTREGA_TAPA,
            grupos_tapa,
            {z["familia"]: z["caras"] for z in tapa["subzonas"]},
            tapa["total_caras"],
        ),
    }
    brida = datos.load(ROOT / "data/fabricacion/resultados/taladrado-brida-ciguenal.json")
    piezas["CIG"][0]["broca"] = {
        "punta": brida["longitud_punta_ideal_mm"],
        "recorrido": brida["recorrido_por_agujero_mm"],
    }
    for familia, nombre in (("CUL", "culata"), ("TAP", "tapa-culata"), ("CIG", "ciguenal")):
        ficha, final = piezas[familia]
        ruta = ROOT / f"data/cad/estudio/preforma-{nombre}.step"
        bruto = np.concatenate(list(teselar(ruta).values()))
        # Las dos mallas comparten el origen STEP para conservar la referencia de mecanizado.
        coordenadas = np.round((bruto - ficha["centro"]) / PASO)
        if np.abs(coordenadas).max() > np.iinfo(np.int16).max:
            raise ValueError(f"{ruta} fuera de escala")
        ficha["entrada"] = len(bruto)
        piezas[familia] = ficha, np.concatenate((final, coordenadas.astype("<i2")))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(DESTINO, "wb", compresslevel=6) as archivo:
        archivo.write(json.dumps({k: v[0] for k, v in piezas.items()}).encode() + b"\n")
        for _, vertices in piezas.values():
            archivo.write(vertices.tobytes())
    print({k: v[0]["triangulos"] for k, v in piezas.items()}, DESTINO.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
