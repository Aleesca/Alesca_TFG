"""Tesela las preformas y piezas acabadas y agrupa sus caras por la operación que las trabaja."""

import gzip
import json

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder
from OCP.GeomAbs import GeomAbs_Cone
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

import almacen_datos as datos
from _comun import ENTREGA_TAPA, ROOT, cargar_solido_step

RESULTADOS = ROOT / "data/definicion-piezas/resultados"
DESTINO = ROOT / "build/plantasim/recursos/piezas.bin.gz"
FORJA = ROOT / "data/cad/estudio/preforma-ciguenal.step"
GALERIAS_RECTAS = ROOT / "data/cad/estudio/ciguenal-galerias-rectas.step"
# Paso de cuantificación y arista máxima en mm; lo trabajado se parte para que avance de forma gradual.
PASO, ARISTA = 0.025, 9.0
# Punto de centrado de OP-15, forma A: diámetros de piloto y cono y profundidad en mm.
PILOTO, CONO, FONDO = 4.0, 8.5, 7.4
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
        (["OP-60"], [galeria(g, caras) for g in galerias["option_c_4straight_approved"]]),
        (["OP-110"], [(caras.pop(i), -X) for i in zonas["10 agujeros pasantes Ø10 de brida"]]),
    ]


def eje_cilindro(t, hacia):
    """Dirección perpendicular a las normales de un cilindro, con el sentido de ``hacia``."""
    normales = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    eje = np.linalg.svd(normales, full_matrices=False)[2][-1]
    return eje if eje @ hacia > 0 else -eje


def galeria(g, caras):
    """Pared del taladro recto, que se perfora desde la muñequilla, con su eje y un punto de él."""
    a, b = np.array(g["journal_mouth_mm"]), np.array(g["pin_mouth_mm"])
    eje = (b - a) / np.linalg.norm(b - a)
    suyas = [
        i for i, t in caras.items() if np.ptp(np.linalg.norm(np.cross(t - a, eje), axis=2)) < 0.1
    ]
    if len(suyas) != 1:
        raise ValueError(f"{g['id']}: {len(suyas)} caras en el eje del taladro")
    return caras.pop(suyas[0]), eje, a


def renumerar(nuevas, originales):
    """Da a cada cara conservada el identificador de la original con la misma envolvente."""

    def envolvente(t):
        return np.concatenate((t.min(axis=(0, 1)), t.max(axis=(0, 1))))

    cajas = {i: envolvente(t) for i, t in originales.items()}
    caras = {}
    for i, t in nuevas.items():
        caja = envolvente(t)
        cerca = min(cajas, key=lambda k: np.abs(cajas[k] - caja).max())
        nombre = cerca if np.abs(cajas[cerca] - caja).max() < 0.5 else f"nueva {i}"
        if nombre in caras:
            raise ValueError(f"Dos caras corresponden a {nombre}")
        caras[nombre] = t
    return caras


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


def rasgo(t, eje, en_eje=None):
    """Malla ordenada en el sentido de avance y su posición: centro, eje, radio y longitud."""
    puntos = t.reshape(-1, 3)
    centro = (puntos.min(axis=0) + puntos.max(axis=0)) / 2
    plano = eje is None
    if plano:
        normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(axis=0)
        eje = normal / np.linalg.norm(normal)
    if en_eje is not None:
        # Las bocas oblicuas desvían la envolvente del eje del taladro.
        cotas = (puntos - en_eje) @ eje
        centro = en_eje + eje * (cotas.min() + cotas.max()) / 2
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


def teselar(solido):
    BRepMesh_IncrementalMesh(solido, 0.2, False, 0.2, True)
    caras = {}
    explorador = TopExp_Explorer(solido, TopAbs_FACE)
    while explorador.More():
        caras[f"F{len(caras):03}"] = triangulos(TopoDS.Face(explorador.Current()))
        explorador.Next()
    return caras


def puntos_centrado(forja):
    """Útiles de los dos puntos de OP-15, que entran por los extremos sobre el eje de masas."""
    masas = GProp_GProps()
    BRepGProp.VolumeProperties_s(forja, masas)
    inercia, centro = masas.MatrixOfInertia(), np.array(masas.CentreOfMass().Coord())
    _, ejes = np.linalg.eigh([[inercia.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    # El eje longitudinal es el de menor inercia.
    eje = ejes[:, 0] * np.sign(ejes[0, 0])
    x = np.concatenate(list(teselar(forja).values()))[:, :, 0]
    cono = (CONO - PILOTO) / 2 * np.sqrt(3)
    utiles = []
    for extremo, hacia in ((x.min(), eje), (x.max(), -eje)):
        boca = centro + eje * (extremo - centro[0]) / eje[0]
        marco = gp_Ax2(gp_Pnt(*map(float, boca)), gp_Dir(*map(float, hacia)))
        utiles += [
            BRepPrimAPI_MakeCone(marco, CONO / 2, PILOTO / 2, cono).Shape(),
            BRepPrimAPI_MakeCylinder(marco, PILOTO / 2, FONDO).Shape(),
        ]
    return utiles


def restar(solido, utiles):
    for util in utiles:
        solido = BRepAlgoAPI_Cut(solido, util).Shape()
    return solido


def exportar(ruta, agrupar, zonas, total, sustituto=None):
    caras = teselar(cargar_solido_step(ruta))
    if len(caras) != total:
        raise ValueError(f"{ruta}: {len(caras)} caras y se esperaban {total}")
    if sustituto:
        caras = renumerar(teselar(sustituto), caras)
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

    centrado = puntos_centrado(cargar_solido_step(FORJA))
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
            restar(cargar_solido_step(GALERIAS_RECTAS), centrado),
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
        solido = cargar_solido_step(ruta)
        bruto = np.concatenate(list(teselar(solido).values()))
        ficha["entrada"] = len(bruto)
        if familia == "CIG":
            # Se añade la forja centrada, que sustituye a la de recepción al acabar OP-15.
            centrada = np.concatenate(list(teselar(restar(solido, centrado)).values()))
            ficha["centrada"] = len(centrada)
            bruto = np.concatenate((bruto, centrada))
        # Las dos mallas comparten el origen STEP para conservar la referencia de mecanizado.
        coordenadas = np.round((bruto - ficha["centro"]) / PASO)
        if np.abs(coordenadas).max() > np.iinfo(np.int16).max:
            raise ValueError(f"{ruta} fuera de escala")
        piezas[familia] = ficha, np.concatenate((final, coordenadas.astype("<i2")))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(DESTINO, "wb", compresslevel=6) as archivo:
        archivo.write(json.dumps({k: v[0] for k, v in piezas.items()}).encode() + b"\n")
        for _, vertices in piezas.values():
            archivo.write(vertices.tobytes())
    print({k: v[0]["triangulos"] for k, v in piezas.items()}, DESTINO.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
