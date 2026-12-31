"""Construye en Fusion las revisiones propuestas de culata y tapa y las contrasta con su entrega.

Ejecutar en Fusion MCP como script (definir TFG_ROOT si el repositorio no está en
~/Projects/00_TFG). Trabaja en un documento nuevo que cierra sin guardar, escribe los STEP propuestos en
data/cad/estudio, los reimporta y emite un JSON que se registra con registrar_preformas.py.
Las preformas vigentes no se modifican.
"""

import hashlib
import json
import math
import os
from pathlib import Path

import adsk.core
import adsk.fusion

ROOT = Path(os.environ.get("TFG_ROOT") or Path.home() / "Projects" / "00_TFG")
CAD = "data/cad/"
CULATA = (
    CAD + "estudio/preforma-culata-juntas.step",
    CAD + "estudio/culata-radios-estudio.step",
    CAD + "estudio/preforma-culata-reservas-propuesta.step",
)
TAPA = (
    CAD + "estudio/preforma-tapa-culata-estudio.step",
    CAD + "CAD - Piezas/Tapa Culata.step",
    CAD + "estudio/preforma-tapa-culata-salidas-propuesta.step",
)
CIGUENAL = (CAD + "estudio/preforma-ciguenal-reservas-axiales.step", CAD + "Ciguenal.step")

# Culata, coordenadas de pieza en mm.
Z_CIERRES = 80.559146
RESERVA_PLANOS = 3.0
DIAMETRO_PRENUCLEO = 3.0
# Esquinas R6 bajo los apoyos de cierre, fuera de la reserva lateral.
ESQUINAS_Y, ESQUINAS_Z = (91.0, 99.0), (70.0, 77.0)
# Ancho Ø9 de los dos canales de distribución en su eje.
BOCAS_DISTRIBUCION_Y = ((31.182, 40.182), (-38.668, -29.668))
R_CAMARA = 44.0
CAMARAS_X = (-490.919, -376.919, -262.919, -148.919)

# Tapa: cotas `s` sobre la normal de la junta, inclinada 8° respecto a z.
SEN8, COS8 = math.sin(math.radians(8)), math.cos(math.radians(8))
S_JUNTA = 82.141
RESERVA_JUNTA = 1.5
ESPESOR_BRIDA = 11.5
DIAMETRO_PRENUCLEO_TAPA = 7.0
SALIDA_PASADOR = 1.5
DIAMETRO_CANAL = 11.0

# Secciones de control: familia, eje normal y cota.
SECCIONES = (
    ("culata", "x", -205.919),
    ("culata", "x", -262.919),
    ("culata", "y", 91.0),
    ("culata", "y", 73.445),
    ("tapa", "x", -83.525),
    ("ciguenal", "y", 0.0),
    ("ciguenal", "x", -556.0),
)

DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType


def punto(x, y, z):
    """Punto de Fusion (cm) a partir de cotas en mm."""
    return adsk.core.Point3D.create(x / 10, y / 10, z / 10)


def caja(x0, x1, y0, y1, z0, z1):
    """Sólido temporal prismático alineado con los ejes."""
    return adsk.fusion.TemporaryBRepManager.get().createBox(
        adsk.core.OrientedBoundingBox3D.create(
            punto((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
            adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0),
            (x1 - x0) / 10,
            (y1 - y0) / 10,
            (z1 - z0) / 10,
        )
    )


def operar(a, b, tipo):
    """Booleana sobre una copia de `a`."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    r = tbm.copy(a)
    if not tbm.booleanOperation(r, tbm.copy(b), tipo):
        raise RuntimeError("Booleana fallida")
    return r


def volumen(cuerpo):
    """Volumen en mm³."""
    return cuerpo.volume * 1000


def importar(root, ruta):
    """Importa un STEP y devuelve su único cuerpo."""
    app = adsk.core.Application.get()
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    opciones = app.importManager.createSTEPImportOptions(str(ROOT / ruta))
    app.importManager.importToTarget(opciones, occ.component)
    cuerpos = [
        b
        for c in [occ.component] + [o.component for o in occ.component.allOccurrences]
        for b in c.bRepBodies
    ]
    if len(cuerpos) != 1 or not cuerpos[0].isSolid or cuerpos[0].lumps.count != 1:
        raise RuntimeError(f"{ruta} no contiene un único sólido")
    return cuerpos[0]


def nuevo(root, cuerpo, nombre):
    """Componente nuevo con una copia editable del cuerpo."""
    comp = root.occurrences.addNewComponent(adsk.core.Matrix3D.create()).component
    comp.name = nombre
    comp.bRepBodies.add(adsk.fusion.TemporaryBRepManager.get().copy(cuerpo))
    return comp


def planas_z(cuerpo, z, sentido):
    """Caras planas horizontales a cota z cuya normal exterior mira a `sentido`."""
    caras = []
    for f in cuerpo.faces:
        if isinstance(f.geometry, adsk.core.Plane) and abs(f.pointOnFace.z * 10 - z) < 0.01:
            _, n = f.evaluator.getNormalAtPoint(f.pointOnFace)
            if n.z * sentido > 0.999999:
                caras.append(f)
    return caras


def prolongar(comp, caras, distancia):
    """Une al cuerpo la extrusión normal de las caras."""
    col = adsk.core.ObjectCollection.create()
    for f in caras:
        col.add(f)
    comp.features.extrudeFeatures.addSimple(
        col,
        adsk.core.ValueInput.createByReal(distancia / 10),
        adsk.fusion.FeatureOperations.JoinFeatureOperation,
    )
    if comp.bRepBodies.count != 1:
        raise RuntimeError("La reserva no se ha unido al cuerpo")


def proponer_culata(root, vigente, entrega):
    """Completa la reserva de los planos z, abre las bocas de distribución y maciza las guías."""
    c = vigente.boundingBox
    x0, x1 = c.minPoint.x * 10 - 5, c.maxPoint.x * 10 + 5
    q = vigente
    for y0, y1 in BOCAS_DISTRIBUCION_Y:
        q = operar(q, caja(x0, x1, y0, y1, Z_CIERRES, Z_CIERRES + RESERVA_PLANOS + 1), DIF)
    sobrante = operar(q, entrega, DIF)
    for s in (1, -1):
        y0, y1 = sorted((s * ESQUINAS_Y[0], s * ESQUINAS_Y[1]))
        q = operar(q, operar(sobrante, caja(x0, x1, y0, y1, *ESQUINAS_Z), INT), DIF)
    comp = nuevo(root, q, "PF-CUL propuesta")
    guias = [
        f
        for f in comp.bRepBodies[0].faces
        if isinstance(f.geometry, adsk.core.Cylinder)
        and abs(f.geometry.radius * 20 - DIAMETRO_PRENUCLEO) < 1e-3
    ]
    if len(guias) != 8:
        raise RuntimeError(f"Se esperaban 8 prenúcleos de guía y hay {len(guias)}")
    col = adsk.core.ObjectCollection.create()
    for f in guias:
        col.add(f)
    comp.features.deleteFaceFeatures.add(col)
    prolongar(comp, planas_z(comp.bRepBodies[0], Z_CIERRES, 1), RESERVA_PLANOS)
    prolongar(comp, planas_z(comp.bRepBodies[0], 0, -1), RESERVA_PLANOS)
    return comp


def exportar(comp, ruta):
    """Escribe el STEP del componente."""
    em = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct).exportManager
    if not em.execute(em.createSTEPExportOptions(str(ROOT / ruta), comp)):
        raise RuntimeError(f"No se ha exportado {ruta}")


def abrir_camaras(cuerpo):
    """Boca recta de cada cámara en la reserva inferior, sin contrasalida."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    r = R_CAMARA / 10
    for x in CAMARAS_X:
        boca = tbm.createCylinderOrCone(punto(x, 0, -RESERVA_PLANOS - 1), r, punto(x, 0, 0), r)
        cuerpo = operar(cuerpo, boca, DIF)
    return cuerpo


def en_junta(x, t, s):
    """Punto de pieza a partir de la abscisa en la junta `t` y la cota normal `s`."""
    return punto(x, t * COS8 + s * SEN8, -t * SEN8 + s * COS8)


def abscisa_junta(f):
    """Posición del eje de una cara cilíndrica a lo largo de la junta, en mm."""
    o = f.geometry.origin
    return (o.y * COS8 - o.z * SEN8) * 10


def proponer_tapa(root, vigente):
    """Conifica los siete prenúcleos y abre rectos los canales Ø11 en la reserva de junta."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    comp = nuevo(root, vigente, "PF-TAP propuesta")
    cilindros = [f for f in comp.bRepBodies[0].faces if isinstance(f.geometry, adsk.core.Cylinder)]
    agujeros, canales = (
        [f for f in cilindros if abs(f.geometry.radius * 20 - d) < 1e-3]
        for d in (DIAMETRO_PRENUCLEO_TAPA, DIAMETRO_CANAL)
    )
    if (len(agujeros), len(canales)) != (7, 14):
        raise RuntimeError(f"Taladros y canales inesperados: {len(agujeros)}, {len(canales)}")
    ejes = [(f.geometry.origin.x * 10, abscisa_junta(f)) for f in agujeros]
    bandas = [
        (f.boundingBox.minPoint.x * 10, f.boundingBox.maxPoint.x * 10, abscisa_junta(f))
        for f in canales
    ]
    col = adsk.core.ObjectCollection.create()
    for f in agujeros:
        col.add(f)
    comp.features.deleteFaceFeatures.add(col)
    q = comp.bRepBodies[0]
    s0 = S_JUNTA - RESERVA_JUNTA
    s1 = s0 + ESPESOR_BRIDA
    # Ø7 en la cara de brida, para no aumentar la primera pasada. El cono rebasa 1 mm cada cara.
    pendiente = math.tan(math.radians(SALIDA_PASADOR))
    r1 = DIAMETRO_PRENUCLEO_TAPA / 2 - pendiente
    r0 = r1 + (ESPESOR_BRIDA + 2) * pendiente
    for x, t in ejes:
        cono = tbm.createCylinderOrCone(
            en_junta(x, t, s0 - 1), r0 / 10, en_junta(x, t, s1 + 1), r1 / 10
        )
        q = operar(q, cono, DIF)
    for x0, x1, t in bandas:
        prisma = tbm.createBox(
            adsk.core.OrientedBoundingBox3D.create(
                en_junta((x0 + x1) / 2, t, (s0 - 1 + S_JUNTA) / 2),
                adsk.core.Vector3D.create(1, 0, 0),
                adsk.core.Vector3D.create(0, COS8, -SEN8),
                (x1 - x0) / 10,
                DIAMETRO_CANAL / 10,
                (RESERVA_JUNTA + 1) / 10,
            )
        )
        q = operar(q, prisma, DIF)
    return nuevo(root, q, "PF-TAP propuesta final")


def reserva_ausente(root, preforma, entrega, z, sentido):
    """Volumen de la reserva sobre los planos z de la entrega que la preforma no contiene."""
    comp = nuevo(root, entrega, "entrega")
    caras = planas_z(comp.bRepBodies[0], z, sentido)
    restos = []
    for f in caras:
        ext = comp.features.extrudeFeatures.addSimple(
            f,
            adsk.core.ValueInput.createByReal(RESERVA_PLANOS / 10),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
        )
        for lump in operar(ext.bodies[0], preforma, DIF).lumps:
            if volumen(lump) > 0.5:
                b = lump.boundingBox
                restos.append(
                    {
                        "volumen_mm3": round(volumen(lump), 1),
                        "y_mm": [round(b.minPoint.y * 10, 2), round(b.maxPoint.y * 10, 2)],
                    }
                )
    return {"caras": len(caras), "restos": restos}


def trazo(arista):
    """Puntos de la arista con flecha máxima de 0,05 mm."""
    _, a, b = arista.evaluator.getParameterExtents()
    return arista.evaluator.getStrokes(a, b, 0.005)[1]


def seccion(cuerpo, eje, cota):
    """Contorno de la sección plana, como polilíneas en mm sobre los otros dos ejes."""
    normal = adsk.core.Vector3D.create(*(float(e == eje) for e in "xyz"))
    origen = punto(*(cota if e == eje else 0.0 for e in "xyz"))
    corte = adsk.fusion.TemporaryBRepManager.get().planeIntersection(
        cuerpo, adsk.core.Plane.create(origen, normal)
    )
    lineas = []
    for arista in corte.edges:
        lineas.append(
            [[round(getattr(p, e) * 10, 2) for e in "xyz" if e != eje] for p in trazo(arista)]
        )
    return lineas


def paredes_sin_salida(preforma, entrega, direccion, particion):
    """Caras planas conservadas y paralelas a la apertura, y su distancia máxima a la partición."""
    d = adsk.core.Vector3D.create(*direccion)
    caras, distancia = 0, 0.0
    for f in preforma.faces:
        g = f.geometry
        if (
            isinstance(g, adsk.core.Plane)
            and abs(g.normal.dotProduct(d)) < 1e-4
            and entrega.pointContainment(f.pointOnFace)
            == adsk.fusion.PointContainment.PointOnPointContainment
        ):
            caras += 1
            for p in (p for arista in f.edges for p in trazo(arista)):
                distancia = max(distancia, abs(p.asVector().dotProduct(d) * 10 - particion))
    return {"caras_planas": caras, "distancia_maxima_mm": round(distancia, 2)}


def contrastar(preforma, entrega):
    """Volumen y contraste en los dos sentidos."""
    return {
        "volumen_mm3": round(volumen(preforma), 1),
        "entrega_fuera_de_preforma_mm3": round(volumen(operar(entrega, preforma, DIF)), 3),
        "preforma_fuera_de_entrega_mm3": round(volumen(operar(preforma, entrega, DIF)), 1),
    }


def evaluar():
    """Construye, exporta, reimporta y contrasta las tres familias."""
    app = adsk.core.Application.get()
    documento = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.DirectDesignType
    root = design.rootComponent
    cuerpos, familias = {}, {}
    for familia, rutas in (("culata", CULATA), ("tapa", TAPA), ("ciguenal", CIGUENAL)):
        c = {"vigente": importar(root, rutas[0]), "entrega": importar(root, rutas[1])}
        if familia == "culata":
            q = proponer_culata(root, c["vigente"], c["entrega"]).bRepBodies[0]
            exportar(nuevo(root, abrir_camaras(q), "PF-CUL propuesta final"), rutas[2])
        elif familia == "tapa":
            exportar(proponer_tapa(root, c["vigente"]), rutas[2])
        if len(rutas) == 3:
            c["propuesta"] = importar(root, rutas[2])
        cuerpos[familia] = c
        familias[familia] = {
            clave: {
                "step": ruta,
                "sha256": hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest(),
                **({} if clave == "entrega" else contrastar(c[clave], c["entrega"])),
            }
            for clave, ruta in zip(("vigente", "entrega", "propuesta"), rutas, strict=False)
        }
        if "propuesta" in c:
            familias[familia]["cambio_mm3"] = {
                "anadido": round(volumen(operar(c["propuesta"], c["vigente"], DIF)), 1),
                "retirado": round(volumen(operar(c["vigente"], c["propuesta"], DIF)), 1),
            }
    c = cuerpos["culata"]
    for estado in ("vigente", "propuesta"):
        familias["culata"][estado]["reserva_ausente"] = {
            "cierres": reserva_ausente(root, c[estado], c["entrega"], Z_CIERRES, 1),
            "plano_inferior": reserva_ausente(root, c[estado], c["entrega"], 0.0, -1),
        }
    for familia, direccion, particion in (
        ("tapa", (0, SEN8, COS8), S_JUNTA - RESERVA_JUNTA),
        ("ciguenal", (0, 1, 0), 0.0),
    ):
        familias[familia]["paredes_sin_salida"] = paredes_sin_salida(
            cuerpos[familia]["vigente"], cuerpos[familia]["entrega"], direccion, particion
        )
    secciones = [
        {
            "familia": familia,
            "eje": eje,
            "cota_mm": cota,
            "contornos": {k: seccion(v, eje, cota) for k, v in cuerpos[familia].items()},
        }
        for familia, eje, cota in SECCIONES
    ]
    familias["tapa"]["pasador"] = {
        "diametro_brida_mm": DIAMETRO_PRENUCLEO_TAPA,
        "espesor_mm": ESPESOR_BRIDA,
        "salida_grados": SALIDA_PASADOR,
    }
    documento.close(False)
    return {"familias": familias, "secciones": secciones}


def run(_context):
    """Emite el resultado que registra registrar_preformas.py."""
    print(json.dumps(evaluar(), ensure_ascii=False))
