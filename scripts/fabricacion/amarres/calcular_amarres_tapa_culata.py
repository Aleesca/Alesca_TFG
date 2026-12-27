"""Equilibrio de precarga y huellas de la tapa de culata.

Comprueba en el STEP de entrada que el disco de cada zapata queda en su cara
y que la zapata de 20 mm no corta el sólido. Resuelve después las seis
reacciones de precarga. No aplica fuerza de corte, no abre Fusion y no
escribe el STEP.
"""

import math
from pathlib import Path

import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.GeomAbs import GeomAbs_Plane
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_ON, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import almacen_datos as _datos_sqlite
from calcular_amarres_estudio import separating_translations, wrench

RAIZ = Path(__file__).resolve().parents[3]
STEP = RAIZ / "data" / "cad" / "estudio" / "preforma-tapa-culata-estudio.step"
MEDIDO = RAIZ / "data" / "fabricacion" / "amarres-tapa-culata-medicion-2026-11-07.json"
SALIDA = RAIZ / "data" / "fabricacion" / "amarres-tapa-culata-2026-11-07.json"
VOLUMEN_ESPERADO_CM3 = 2102.6328871559917
LIMITE_MPA = 80.0
RADIO_HUELLA_MM = 6.0
# C y OC apoyan en el canto exterior del ala, que tras planear mide 10 mm.
RADIO_HUELLA_C_MM = 4.0
NORMAL_A = (0.0, math.sin(math.radians(8.0)), math.cos(math.radians(8.0)))
NORMAL_C = (0.0, -math.cos(math.radians(8.0)), math.sin(math.radians(8.0)))


def resta(a, b):
    """Resta dos vectores tridimensionales."""
    return tuple(x - y for x, y in zip(a, b, strict=False))


def suma(a, b):
    """Suma dos vectores tridimensionales."""
    return tuple(x + y for x, y in zip(a, b, strict=False))


def escala(a, k):
    """Multiplica un vector por un escalar."""
    return tuple(x * k for x in a)


def producto(a, b):
    """Calcula el producto escalar de dos vectores."""
    return sum(x * y for x, y in zip(a, b, strict=False))


def cruz(a, b):
    """Calcula el producto vectorial de dos vectores 3D."""
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def modulo(a):
    """Devuelve la norma euclídea de un vector."""
    return math.sqrt(producto(a, a))


def unitario(a):
    """Normaliza un vector no nulo."""
    return escala(a, 1.0 / modulo(a))


def cargar_solido():
    """Importa el único sólido del STEP de entrada, en milímetros."""
    lector = STEPControl_Reader()
    if lector.ReadFile(str(STEP)) != IFSelect_RetDone:
        raise RuntimeError("No se pudo leer el STEP de la preforma")
    lector.SetSystemLengthUnit(1.0)
    if not lector.TransferRoot(1):
        raise RuntimeError("No se pudo transferir el STEP de la preforma")
    forma = lector.Shape(1)
    explorador = TopExp_Explorer(forma, TopAbs_SOLID)
    solidos = []
    while explorador.More():
        solidos.append(TopoDS.Solid(explorador.Current()))
        explorador.Next()
    if len(solidos) != 1:
        raise RuntimeError(f"Se esperaba un sólido y hay {len(solidos)}")
    return solidos[0]


def caras_planas(solido):
    """Extrae las caras planas BRep del sólido y el recuento total de caras."""
    explorador = TopExp_Explorer(solido, TopAbs_FACE)
    caras = []
    recuento = 0
    while explorador.More():
        recuento += 1
        cara = TopoDS.Face(explorador.Current())
        if BRepAdaptor_Surface(cara).GetType() == GeomAbs_Plane:
            caras.append(cara)
        explorador.Next()
    return caras, recuento


def normal_exterior(cara):
    """Devuelve la normal exterior unitaria de una cara plana."""
    direccion = BRepAdaptor_Surface(cara).Plane().Axis().Direction()
    normal = (direccion.X(), direccion.Y(), direccion.Z())
    if cara.Orientation() == TopAbs_REVERSED:
        normal = escala(normal, -1.0)
    return normal


def en_cara(cara, punto):
    """Comprueba si un punto 3D pertenece a una cara BRep dentro de 0,05 mm."""
    estado = BRepClass_FaceClassifier(cara, gp_Pnt(*punto), 0.05).State()
    return estado in (TopAbs_IN, TopAbs_ON)


def puntos_disco(centro, normal, radio):
    """Genera ocho puntos perimetrales sobre el disco de una huella."""
    eje = (1.0, 0.0, 0.0) if abs(normal[0]) < 0.9 else (0.0, 1.0, 0.0)
    tangente = unitario(cruz(normal, eje))
    bitangente = cruz(normal, tangente)
    puntos = []
    for indice in range(8):
        angulo = indice * math.pi / 4.0
        puntos.append(
            suma(
                centro,
                suma(
                    escala(tangente, radio * math.cos(angulo)),
                    escala(bitangente, radio * math.sin(angulo)),
                ),
            )
        )
    return puntos


def distancia_eje(punto, origen, direccion):
    """Distancia mínima de un punto 3D a un eje definido por origen y dirección."""
    return modulo(cruz(resta(punto, origen), direccion)) / modulo(direccion)


def volumen_cm3(forma):
    """Calcula el volumen en cm3 de un sólido OpenCASCADE."""
    propiedades = GProp_GProps()
    BRepGProp.VolumeProperties_s(forma, propiedades, True, True, False)
    return propiedades.Mass() / 1000.0


def comprobar_huella(solido, caras, punto, ejes, radio=RADIO_HUELLA_MM):
    """Exige disco en una sola cara, zapata exterior y distancia a los ejes."""
    hallada = None
    for cara in caras:
        normal = normal_exterior(cara)
        origen = (
            BRepAdaptor_Surface(cara).Plane().Location().X(),
            BRepAdaptor_Surface(cara).Plane().Location().Y(),
            BRepAdaptor_Surface(cara).Plane().Location().Z(),
        )
        distancia = abs(producto(normal, resta(punto, origen)))
        if distancia <= 0.05 and en_cara(cara, punto):
            hallada = (cara, normal, distancia)
            break
    if hallada is None:
        raise RuntimeError(f"La huella no cae en una cara plana: {punto}")
    cara, normal, distancia = hallada
    if not all(
        en_cara(cara, candidato) for candidato in puntos_disco(punto, normal, radio)
    ):
        raise RuntimeError(f"El disco de radio {radio} mm no cabe en la cara: {punto}")
    distancias = [
        distancia_eje(punto, eje["punto_eje_mm"], eje["direccion_eje"]) for eje in ejes
    ]
    if min(distancias) <= 15.0:
        raise RuntimeError(f"La huella queda a 15 mm o menos de un eje Ø7: {punto}")
    eje = gp_Ax2(gp_Pnt(*punto), gp_Dir(*normal))
    cilindro = BRepPrimAPI_MakeCylinder(eje, radio, 20.0).Shape()
    comun = BRepAlgoAPI_Common(solido, cilindro)
    comun.Build()
    if not comun.IsDone():
        raise RuntimeError(f"No se pudo cortar la zapata: {punto}")
    volumen = volumen_cm3(comun.Shape())
    if volumen > 1e-6:
        raise RuntimeError(f"La zapata corta el sólido en {punto}: {volumen} cm3")
    return {
        "punto_mm": punto,
        "normal_exterior": normal,
        "distancia_al_plano_mm": distancia,
        "distancia_minima_ejes_mm": min(distancias),
        "volumen_zapata_cm3": volumen,
    }


def equilibrio(contactos, aprietes):
    """Reacciones positivas de precarga. El apriete empuja hacia el apoyo."""
    origen = np.mean([contacto["punto_mm"] for contacto in contactos], axis=0)
    matriz = np.column_stack(
        [
            wrench(contacto["punto_mm"], -np.array(contacto["normal_exterior"]), origen)
            for contacto in contactos
        ]
    )
    escalada = matriz.copy()
    escalada[3:] /= 500.0
    rango = int(np.linalg.matrix_rank(escalada, tol=1e-8))
    if rango != 6:
        raise RuntimeError(f"El rango de los apoyos es {rango}")
    inversa = np.linalg.inv(matriz)
    externo = sum(
        (
            wrench(
                apriete["punto_mm"],
                -np.array(apriete["normal_exterior"]) * apriete["fuerza_N"],
                origen,
            )
            for apriete in aprietes
        ),
        start=np.zeros(6),
    )
    reacciones = -inversa @ externo
    if float(np.min(reacciones)) <= 0.0:
        raise RuntimeError(f"Hay una reacción no positiva: {reacciones}")
    areas = [math.pi * contacto["radio_huella_mm"] ** 2 for contacto in contactos]
    presiones = reacciones / areas
    if float(np.max(presiones)) > LIMITE_MPA:
        raise RuntimeError(f"Una presión de apoyo supera {LIMITE_MPA} MPa")
    presion_apriete = max(
        apriete["fuerza_N"] / (math.pi * apriete["radio_huella_mm"] ** 2)
        for apriete in aprietes
    )
    if presion_apriete > LIMITE_MPA:
        raise RuntimeError(f"Una presión de apriete supera {LIMITE_MPA} MPa")
    normales = [contacto["normal_exterior"] for contacto in contactos]
    normales.extend(apriete["normal_exterior"] for apriete in aprietes)
    return {
        "rango": rango,
        "condicion": float(np.linalg.cond(escalada)),
        "reacciones_N": {
            contacto["nombre"]: float(reaccion)
            for contacto, reaccion in zip(contactos, reacciones, strict=True)
        },
        "presion_apoyo_MPa": {
            contacto["nombre"]: float(presion)
            for contacto, presion in zip(contactos, presiones, strict=True)
        },
        "presion_maxima_apriete_MPa": float(presion_apriete),
        "cierre_de_traslacion": not separating_translations(normales),
    }


def huella(nombre, punto, normal, fuerza, radio=RADIO_HUELLA_MM):
    """Construye el diccionario de un contacto o apriete."""
    return {
        "nombre": nombre,
        "punto_mm": [float(valor) for valor in punto],
        "normal_exterior": [float(valor) for valor in normal],
        "fuerza_N": fuerza,
        "radio_huella_mm": radio,
    }


def main():
    """Calcula las huellas y el equilibrio base del amarre de la tapa."""
    medido = _datos_sqlite.load(MEDIDO)
    ejes = medido["censo_ejes_cilindros_7mm"]["cilindros"]
    solido = cargar_solido()
    caras, recuento = caras_planas(solido)
    volumen = volumen_cm3(solido)
    desvio = abs(volumen - VOLUMEN_ESPERADO_CM3) / VOLUMEN_ESPERADO_CM3
    if recuento != 143 or desvio > 1e-6:
        raise RuntimeError(f"Identidad no válida: {recuento} caras, desvío {desvio}")
    apoyos = [
        huella("A1", (-349.0, 124.0, 75.61963976671032), NORMAL_A, None),
        huella("A2", (173.0, -53.0, 100.49536750903351), NORMAL_A, None),
        huella("A3", (-349.0, -81.0, 104.43051088070048), NORMAL_A, None),
        huella("B1", (-355.0246089479631, -16.0, 92.0), (-1.0, 0.0, 0.0), None),
        huella("B2", (-355.024609, 109.010522, 74.191877), (-1.0, 0.0, 0.0), None),
        huella(
            "C",
            (-60.0, -54.47294412087244, 96.52049941708253),
            NORMAL_C,
            None,
            RADIO_HUELLA_C_MM,
        ),
    ]
    junta = [
        (-349.0, 122.399509, 64.231557),
        (173.0, -54.600491, 89.107285),
        (-349.0, -82.600491, 93.042428),
    ]
    interior = []
    for pesos in ((0.15, 0.45, 0.4), (0.15, 0.65, 0.2)):
        interior.append(
            tuple(
                sum(peso * punto[eje] for peso, punto in zip(pesos, junta, strict=True))
                for eje in range(3)
            )
        )
    aprietes_taladros = [
        huella(f"JA{indice}", punto, escala(NORMAL_A, -1.0), 2500.0)
        for indice, punto in enumerate(junta, start=1)
    ]
    aprietes_taladros.extend(
        huella(
            f"XB{indice}",
            (191.875391052036, apoyo["punto_mm"][1], apoyo["punto_mm"][2]),
            (1.0, 0.0, 0.0),
            3000.0,
        )
        for indice, apoyo in enumerate(apoyos[3:5], start=1)
    )
    aprietes_taladros.append(
        huella(
            "OC",
            (-60.0, 123.77530825261019, 71.46934124427077),
            escala(NORMAL_C, -1.0),
            2000.0,
            RADIO_HUELLA_C_MM,
        )
    )
    comprobadas = [
        comprobar_huella(
            solido, caras, item["punto_mm"], ejes, item["radio_huella_mm"]
        )
        for item in [*apoyos, *aprietes_taladros]
    ]
    for punto in interior:
        comprobadas.append(comprobar_huella(solido, caras, punto, ejes))
    estados = {
        "taladros": equilibrio(apoyos, aprietes_taladros),
    }
    for indice, punto in enumerate(interior, start=1):
        apriete = huella("JI", punto, escala(NORMAL_A, -1.0), 7500.0)
        resto = [
            item for item in aprietes_taladros if not item["nombre"].startswith("JA")
        ]
        estados[f"junta_{indice}"] = equilibrio(apoyos, [apriete, *resto])
    if not all(estado["cierre_de_traslacion"] for estado in estados.values()):
        raise RuntimeError("Queda una traslación de separación")
    sin_apriete_de_junta = [
        item for item in aprietes_taladros if not item["nombre"].startswith("JA")
    ]
    normales_sin_junta = [item["normal_exterior"] for item in apoyos]
    normales_sin_junta.extend(item["normal_exterior"] for item in sin_apriete_de_junta)
    if not separating_translations(normales_sin_junta):
        raise RuntimeError("El modelo no debía cerrar la junta sin apriete de asiento")
    resultado = {
        "modelo": (
            "A=[n; r×n] con precargas alineadas con los apoyos. "
            "Sin fuerza de corte, sin peso y sin fricción. "
            "La zapata es un cilindro de 20 mm según la normal exterior, con el "
            "radio de su huella."
        ),
        "identidad": {
            "caras": recuento,
            "volumen_cm3": volumen,
            "desvio_relativo": desvio,
        },
        "limite_compresion_estudio_MPa": LIMITE_MPA,
        "huellas_comprobadas": len(comprobadas),
        "apoyos": apoyos,
        "aprietes_taladros": aprietes_taladros,
        "aprietes_junta_trasladados": [
            huella(f"JI{indice}", punto, escala(NORMAL_A, -1.0), 7500.0)
            for indice, punto in enumerate(interior, start=1)
        ],
        "estados": estados,
        "sin_apriete_de_junta": {"cierre_de_traslacion": False},
        "limite": (
            "Las precargas son las de estudio de la culata, no una medición del útil. "
            "80 MPa es el límite de compresión ya elegido para el aluminio de la culata. "
            "No es el Rp0,2 de la tabla A.1 de UNE-EN 1706. "
            "El cálculo no incluye corte ni acredita anclaje o elasticidad; la extensión "
            "con fuerza de corte, rozamiento, colisión axial de B1/B2, flexión OCCT y el "
            "rediseño estabilizado con contrapuntos CP1/CP2 se recogen en "
            "data/fabricacion/resultados/mecanica-tapa.json."
        ),
        "referencia_mecanica_y_revision": {
            "mecanica_ampliada": "data/fabricacion/resultados/mecanica-tapa.json",
            "revision_JA2_fuente": "data/fabricacion/amarres-tapa-culata-2026-11-07.json",
            "estado_base": "requiere_revision_estabilizada_por_colision_zapata_y_flexion_JI",
        },
    }
    _datos_sqlite.save(
        SALIDA, resultado, indent=2, ensure_ascii=False, encoding="utf-8", suffix="\n"
    )


if __name__ == "__main__":
    main()
