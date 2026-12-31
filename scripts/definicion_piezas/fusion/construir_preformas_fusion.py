"""Construye en Fusion las preformas de culata, tapa y cigüeñal y las contrasta con su entrega.

Ejecutar en Fusion MCP como script (definir TFG_ROOT si el repositorio no está en
~/Projects/00_TFG). Trabaja en un documento nuevo que cierra sin guardar, escribe los STEP en
data/cad/estudio, los reimporta y emite un JSON que se registra con registrar_preformas.py.
Cada una parte de la preforma anterior, que no se modifica.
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
    CAD + "estudio/preforma-culata.step",
)
TAPA = (
    CAD + "estudio/preforma-tapa-culata-estudio.step",
    CAD + "CAD - Piezas/Tapa Culata.step",
    CAD + "estudio/preforma-tapa-culata.step",
)
CIGUENAL = (
    CAD + "estudio/preforma-ciguenal-reservas-axiales.step",
    CAD + "Ciguenal.step",
    CAD + "estudio/preforma-ciguenal.step",
)
ESTADOS = ("anterior", "entrega", "adoptada")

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
DIAMETRO_BRIDA = 7.4
SALIDA_PASADOR = 1.5
DIAMETRO_CANAL = 11.0

# Cigüeñal: partición en Y = 0, salida de los brazos y reserva axial de hombros. Cada hombro es
# (x de entrega, normal, z del eje, radio interior, radio exterior); interior 0 es disco completo.
SALIDA_BRAZOS = 1.0
RESERVA_AXIAL = 1.5
HOMBROS = (
    *((x, n, 0.0, 0.0, 35.5) for x, n in ((-144, 1), (-224, -1), (-258, 1), (-338, -1))),
    *((x, n, 0.0, 0.0, 35.5) for x, n in ((-372, 1), (-452, -1), (-486, 1), (-566, -1))),
    (-638, 1, 0.0, 0.0, 35.5),
    *((x, n, 44.0, 0.0, 35.5) for x, n in ((-163.5, -1), (-204.5, 1), (-505.5, -1), (-546.5, 1))),
    *((x, n, -44.0, 0.0, 35.5) for x, n in ((-277.5, -1), (-318.5, 1), (-391.5, -1), (-432.5, 1))),
    (-640, 1, 0.0, 37.0, 78.0),
    (-76, 1, 0.0, 0.0, 30.0),
)

# Secciones de control: familia, eje normal y cota.
SECCIONES = (
    ("culata", "x", -205.919),
    ("culata", "x", -262.919),
    ("culata", "y", 91.0),
    ("culata", "y", 73.445),
    ("tapa", "x", -83.525),
    ("ciguenal", "y", 0.0),
    ("ciguenal", "z", -30.0),
)

DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
UNI = adsk.fusion.BooleanTypes.UnionBooleanType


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


def construir_culata(root, anterior, entrega):
    """Completa la reserva de los planos z, abre las bocas de distribución y maciza las guías."""
    c = anterior.boundingBox
    x0, x1 = c.minPoint.x * 10 - 5, c.maxPoint.x * 10 + 5
    q = anterior
    for y0, y1 in BOCAS_DISTRIBUCION_Y:
        q = operar(q, caja(x0, x1, y0, y1, Z_CIERRES, Z_CIERRES + RESERVA_PLANOS + 1), DIF)
    sobrante = operar(q, entrega, DIF)
    for s in (1, -1):
        y0, y1 = sorted((s * ESQUINAS_Y[0], s * ESQUINAS_Y[1]))
        q = operar(q, operar(sobrante, caja(x0, x1, y0, y1, *ESQUINAS_Z), INT), DIF)
    comp = nuevo(root, q, "PF-CUL provisional")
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


def construir_tapa(root, anterior):
    """Conifica los siete prenúcleos y abre rectos los canales Ø11 en la reserva de junta."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    comp = nuevo(root, anterior, "PF-TAP provisional")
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
    # El diámetro se fija en la cara de brida, donde más corta la primera pasada. El cono rebasa 1 mm
    # cada cara.
    pendiente = math.tan(math.radians(SALIDA_PASADOR))
    r1 = DIAMETRO_BRIDA / 2 - pendiente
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
    return nuevo(root, q, "PF-TAP")


def caras_brazo(entrega):
    """Caras planas de los brazos, paralelas a la apertura de la estampa."""
    x = adsk.core.Vector3D.create(1, 0, 0)
    return [
        f
        for f in entrega.faces
        if isinstance(f.geometry, adsk.core.Plane)
        and abs(f.geometry.normal.dotProduct(x)) > 0.999999
        and f.area * 100 > 5000
        and -565 < f.pointOnFace.x * 10 < -145
    ]


def cuna_salida(entrega, cara, fondo):
    """Material que añade la salida a una cara de brazo: máximo en Y = 0 y nulo en |Y| = fondo."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    _, n = cara.evaluator.getNormalAtPoint(cara.pointOnFace)
    x0 = cara.pointOnFace.x * 10
    x1 = x0 + n.x * fondo * math.tan(math.radians(SALIDA_BRAZOS))
    # La entrega desplazada ocupa la capa con el contorno completo del brazo, sin hueco en el collar.
    desplazada = tbm.copy(entrega)
    traslado = adsk.core.Matrix3D.create()
    traslado.translation = adsk.core.Vector3D.create((x1 - x0) / 10, 0, 0)
    tbm.transform(desplazada, traslado)
    placa = operar(desplazada, caja(min(x0, x1), max(x0, x1), -100, 100, -100, 100), INT)
    # Dos caras inclinadas de salida: se retira lo que queda por fuera de cada una.
    for s in (1, -1):
        a = math.radians(SALIDA_BRAZOS)
        largo = adsk.core.Vector3D.create(-n.x * math.sin(a), s * math.cos(a), 0)
        fuera = adsk.core.Vector3D.create(n.x * math.cos(a), s * math.sin(a), 0)
        centro = [x0 + fuera.x * 10, s * fondo + fuera.y * 10, 0.0]
        prisma = tbm.createBox(
            adsk.core.OrientedBoundingBox3D.create(punto(*centro), largo, fuera, 40.0, 2.0, 40.0)
        )
        placa = operar(placa, prisma, DIF)
    return placa


def construir_ciguenal(root, anterior, entrega):
    """Da salida a los brazos y completa la reserva axial de los hombros."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    caras = caras_brazo(entrega)
    if len(caras) != 16:
        raise RuntimeError(f"Se esperaban 16 caras de brazo y hay {len(caras)}")
    fondo = max(abs(p.y) * 10 for f in caras for arista in f.edges for p in trazo(arista))
    q = anterior
    for f in caras:
        q = operar(q, cuna_salida(entrega, f, fondo), UNI)
    for x, n, z, r0, r1 in HOMBROS:
        a, b = punto(x - n * 0.1, 0, z), punto(x + n * RESERVA_AXIAL, 0, z)
        anillo = tbm.createCylinderOrCone(a, r1 / 10, b, r1 / 10)
        if r0:
            anillo = operar(anillo, tbm.createCylinderOrCone(a, r0 / 10, b, r0 / 10), DIF)
        q = operar(q, anillo, UNI)
    return nuevo(root, q, "PF-CIG"), round(fondo, 2)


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


def propiedades(cuerpo):
    """Volumen, centro de gravedad y caja envolvente."""
    cg = cuerpo.getPhysicalProperties(
        adsk.fusion.CalculationAccuracy.VeryHighCalculationAccuracy
    ).centerOfMass
    c = cuerpo.boundingBox
    return {
        "volumen_mm3": round(volumen(cuerpo), 1),
        "cg_mm": [round(v * 10, 3) for v in cg.asArray()],
        "caja_mm": [[round(v * 10, 3) for v in p.asArray()] for p in (c.minPoint, c.maxPoint)],
    }


def contrastar(preforma, entrega):
    """Diferencia con la entrega en los dos sentidos."""
    return {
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
        c = {"anterior": importar(root, rutas[0]), "entrega": importar(root, rutas[1])}
        if familia == "culata":
            q = construir_culata(root, c["anterior"], c["entrega"]).bRepBodies[0]
            exportar(nuevo(root, abrir_camaras(q), "PF-CUL"), rutas[2])
        elif familia == "tapa":
            exportar(construir_tapa(root, c["anterior"]), rutas[2])
        else:
            comp, fondo = construir_ciguenal(root, c["anterior"], c["entrega"])
            exportar(comp, rutas[2])
        c["adoptada"] = importar(root, rutas[2])
        cuerpos[familia] = c
        familias[familia] = {
            clave: {
                "step": ruta,
                "sha256": hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest(),
                **propiedades(c[clave]),
                **({} if clave == "entrega" else contrastar(c[clave], c["entrega"])),
            }
            for clave, ruta in zip(ESTADOS, rutas, strict=True)
        }
        familias[familia]["cambio_mm3"] = {
            "anadido": round(volumen(operar(c["adoptada"], c["anterior"], DIF)), 1),
            "retirado": round(volumen(operar(c["anterior"], c["adoptada"], DIF)), 1),
        }
    c = cuerpos["culata"]
    for estado in ("anterior", "adoptada"):
        familias["culata"][estado]["reserva_ausente"] = {
            "cierres": reserva_ausente(root, c[estado], c["entrega"], Z_CIERRES, 1),
            "plano_inferior": reserva_ausente(root, c[estado], c["entrega"], 0.0, -1),
        }
    familias["ciguenal"]["salida_brazos"] = {
        "salida_grados": SALIDA_BRAZOS,
        "distancia_maxima_a_particion_mm": fondo,
        "reserva_axial_hombros_mm": RESERVA_AXIAL,
    }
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
        "diametro_brida_mm": DIAMETRO_BRIDA,
        "espesor_mm": ESPESOR_BRIDA,
        "salida_grados": SALIDA_PASADOR,
    }
    documento.close(False)
    return {"familias": familias, "secciones": secciones}


def run(_context):
    """Emite el resultado que registra registrar_preformas.py."""
    print(json.dumps(evaluar(), ensure_ascii=False))
