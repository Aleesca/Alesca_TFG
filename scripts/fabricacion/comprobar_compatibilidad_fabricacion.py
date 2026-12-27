"""Comprobaciones digitales de cierre de compatibilidad de fabricación (V300000).

Son envolventes geométricas y márgenes de tiempo de estudio. No sustituyen
CAM, útiles constructivos ni ensayos.

Ejecutar con: scripts/uv.ps1 run --locked --group geometria python scripts/fabricacion/comprobar_compatibilidad_fabricacion.py
"""

import math
from itertools import pairwise

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakeWire,
    BRepBuilderAPI_Transform,
)
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import (
    BRepPrimAPI_MakeBox,
    BRepPrimAPI_MakeCylinder,
    BRepPrimAPI_MakeRevol,
)
from OCP.GC import GC_MakeArcOfCircle
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound

import almacen_datos as datos
from _comun import ROOT, cargar_solido_step
from calcular_ciclo_tapa import MARGEN_ZAPATA_MM, calcular_arco_abierto
from calcular_ciclo_tapa import calcular as calcular_ciclo_tapa
from registrar_cobertura_requisitos_tapa import (
    cobertura_junta,
    distancia_a_trayectoria,
    distancia_segmento_2d,
)

DEST = ROOT / "data/fabricacion/resultados/cierre-compatibilidad-fabricacion.json"
PREFORMA_TAPA = ROOT / "data/cad/estudio/preforma-tapa-culata-estudio.step"
ENTREGA_TAPA = ROOT / "data/cad/CAD - Piezas/Tapa Culata.step"
CULATA = ROOT / "data/cad/estudio/culata-radios-estudio.step"
MONTAJE_CULATA = ROOT / "data/cad/estudio/cul-01-3-indexado.f3d"
CIGUENAL = ROOT / "data/cad/Ciguenal.step"
PREFORMA_CIGUENAL = ROOT / "data/cad/estudio/preforma-ciguenal-reservas-axiales.step"
BALANCE_TAPA = ROOT / "data/fabricacion/resultados/balance-tapa.json"
CIERRE_CAPACIDAD = ROOT / "data/fabricacion/resultados/cierre-capacidad.json"
MECANICA_TAPA = ROOT / "data/fabricacion/resultados/mecanica-tapa.json"
AMARRE_TAPA = ROOT / "data/fabricacion/amarres-tapa-culata-2026-11-07.json"
GALERIAS = (
    ROOT / "data/definicion-piezas/resultados/concesion-galerias-ciguenal-fusion.json"
)
INTERFACES = ROOT / "data/fabricacion/interfaces-laterales-culata.json"

# A. Intervenciones de estudio de la ruta de tapa.
INTERVENCION_MANUAL_S = 30.0
ACTUADOR_SOLAPADO_S = 10.0
# B. Envolventes de herramienta (mm). Cabezal y vuelo medidos en tapa-mandrinado.stp.
BARRA_RADIO, BARRA_VUELO = 5.0, 31.0  # CXS-06-08 regulada hasta Ø10.
CABEZAL_RADIO, CABEZAL_LARGO = 16.0, 55.0
FRESA_LARGO = 63.0
ARBOL_RADIO, ARBOL_LARGO = 42.5, 60.0  # BBT40-FMB38.1-60, envolvente supuesta.
PUNTA_MANDRINO_Z = (55.641, 92.641)
# C. Montaje CUL-A a A=0, cotas de pieza contrastadas en el F3D de Fusion (mm).
ESTUDIO = ROOT / "data/fabricacion/estudio-fabricacion.json"
CONTACTOS_XY = ((-550.0, -80.0), (-80.0, -80.0), (-350.0, 80.0))
CONTACTO_RADIO, CONTACTO_Z = 6.0, 80.559
BOLA_RADIO, MANGO_HASTA, PINZA_RADIO, PINZA_HASTA = 2.5, 35.0, 6.0, 70.0
# D. Equilibrado.
ARCO_RADIO = 80.0
DENSIDAD_ACERO_G_MM3 = 7.8e-3
LIGAMENTO_MIN = 8.0
DIAMETROS_CORRECCION = (8.0, 10.0, 12.0)
FASES_DEG = (15.0, 30.0)  # desfases respecto al centro del arco que se comprueban.
# E. Recinto de la cabina DJ-CC767 (X, Y, Z).
CABINA = (700.0, 600.0, 700.0)
# F. Muela CBN y broca de OP-60.
MUELA_RADIO, ACUERDO_MUELA = 250.0, 1.5
APOYOS = {
    "F174": (-638.0, -566.0, 0.0, 32.0),
    "F155": (-486.0, -452.0, 0.0, 32.0),
    "F139": (-372.0, -338.0, 0.0, 32.0),
    "F111": (-258.0, -224.0, 0.0, 32.0),
    "F095": (-144.0, -78.0, 0.0, 32.0),
    "F163": (-546.5, -505.5, 44.0, 30.0),
    "F147": (-432.5, -391.5, -44.0, 30.0),
    "F125": (-318.5, -277.5, -44.0, 30.0),
    "F103": (-204.5, -163.5, 44.0, 30.0),
}
SOBREMEDIDA_SEMI = 0.4
BROCA_RADIO, BROCA_UTIL, PORTA_RADIO, PORTA_LARGO = 2.5, 140.0, 8.0, 60.0  # ≥ 138 mm útiles (28×D) para superar 137,628 mm en CIG-5-1
BROCA_UTIL_ANTECEDENTE_INTERFERENTE = 135.0
SALIDA_BROCA = 3.0  # Salida vigente en calcular_ruta_ciguenal.py (+3,0 mm).


def cilindro(origen, eje, radio, largo):
    """Cilindro BRep definido por el centro de una base, su eje, radio y largo."""
    ax = gp_Ax2(gp_Pnt(*map(float, origen)), gp_Dir(*map(float, eje)))
    return BRepPrimAPI_MakeCylinder(ax, float(radio), float(largo)).Shape()


def caja(minimo, maximo):
    """Caja BRep alineada con los ejes."""
    return BRepPrimAPI_MakeBox(
        gp_Pnt(*map(float, minimo)), gp_Pnt(*map(float, maximo))
    ).Shape()


def distancia(a, b):
    """Distancia mínima entre dos formas; cero si se tocan o solapan."""
    medida = BRepExtrema_DistShapeShape(a, b)
    if not medida.IsDone():
        raise RuntimeError("No se pudo medir la distancia")
    return float(medida.Value())


def volumen(forma):
    """Volumen BRep en mm³."""
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(forma, props)
    return float(props.Mass())


def comun(a, b):
    """Volumen común de dos sólidos en mm³."""
    op = BRepAlgoAPI_Common(a, b)
    op.Build()
    if not op.IsDone():
        raise RuntimeError("Falló una intersección booleana")
    return volumen(op.Shape())


def caras(forma):
    """Caras BRep en el orden de exploración."""
    exp = TopExp_Explorer(forma, TopAbs_FACE)
    salida = []
    while exp.More():
        salida.append(TopoDS.Face(exp.Current()))
        exp.Next()
    return salida


def caja_envolvente(forma):
    """Límites (xmin, ymin, zmin, xmax, ymax, zmax) ajustados."""
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(forma, b, False, False)
    mn, mx = b.CornerMin(), b.CornerMax()
    return (mn.X(), mn.Y(), mn.Z(), mx.X(), mx.Y(), mx.Z())


def a_maquina(punto):
    """Gira un punto CAD +8° sobre X, marco máquina de la tapa."""
    c, s = math.cos(math.radians(8)), math.sin(math.radians(8))
    return (punto[0], punto[1] * c - punto[2] * s, punto[1] * s + punto[2] * c)


# ---------------------------------------------------------------- A. Tiempo
def margen_tiempo(ocupacion_s, manual_s, cap_maquina_s, cap_persona_s, centros):
    """Holguras antes de sumar un centro o un operario a TAP-01.

    Las capacidades son segundos disponibles por entrada y unidad.
    """
    personas = math.ceil(manual_s / cap_persona_s)
    return {
        "centros": centros,
        "holgura_antes_de_otro_centro_s": centros * cap_maquina_s - ocupacion_s,
        "holgura_antes_de_un_centro_mas_del_siguiente_s": (centros + 1) * cap_maquina_s
        - ocupacion_s,
        "operarios": personas,
        "holgura_manual_antes_de_otro_operario_s": personas * cap_persona_s - manual_s,
    }


def comprobar_ciclo():
    """A: coste de CP1/CP2 y JI1+JI2 sobre el ciclo activo E1 y la trayectoria arco abierto R=80 mm."""
    balance = datos.load(BALANCE_TAPA)
    cierre = datos.load(CIERRE_CAPACIDAD)
    escenarios = {e["escenario"]: e for e in balance["comparativa_escenarios_TAP_01"]}
    e1, e2 = escenarios[1], escenarios[2]
    entradas = balance["escenarios"][0]["entradas_anuales"]
    entradas_cierre = int(cierre["balance_anual"]["por_familia"]["CIG"]["requerido"]["p_U"]["entradas"])
    occ_arco_abierto = balance["mecanizado_arco_abierto_R80"]["ciclo_e1_s"] + (
        balance["preparacion_centro_s_campana"] / balance["campana_preparacion_piezas_hipotesis"]
    )
    horas = balance["horas_nominales_base"]
    disponible = horas * 3600 / entradas
    cap_maquina = disponible * balance["disponibilidad_tecnica_maquina_vdi3423"]
    cap_persona = disponible * balance["fraccion_tiempo_manual_utilizable_hipotesis"]
    disponible_cierre = horas * 3600 / entradas_cierre
    cap_maquina_cierre = disponible_cierre * balance["disponibilidad_tecnica_maquina_vdi3423"]
    cap_persona_cierre = disponible_cierre * balance["fraccion_tiempo_manual_utilizable_hipotesis"]
    base = margen_tiempo(
        e1["ocupacion_s"],
        e1["manual_s"],
        cap_maquina,
        cap_persona,
        e1["centros_condicionados"],
    )
    modos = []
    for modo, maquina_s, manual_s in (
        ("cp_autoblocantes_integrados_en_carga", 0.0, 0.0),
        ("cp_por_actuador_solapado", ACTUADOR_SOLAPADO_S, 0.0),
        ("cp_una_intervencion_manual", INTERVENCION_MANUAL_S, INTERVENCION_MANUAL_S),
        (
            "cp_dos_intervenciones_manuales",
            2 * INTERVENCION_MANUAL_S,
            2 * INTERVENCION_MANUAL_S,
        ),
    ):
        occ = e1["ocupacion_s"] + maquina_s
        occ_arco = round(occ_arco_abierto + maquina_s, 3)
        man_tot = e1["manual_s"] + manual_s
        modos.append(
            {
                "modo": modo,
                "adicion_maquina_s": maquina_s,
                "adicion_manual_s": manual_s,
                "ocupacion_s": occ,
                "centros_E1": math.ceil(occ / cap_maquina),
                "operarios_TAP_01": math.ceil(man_tot / cap_persona),
                "ocupacion_arco_abierto_R80_s": occ_arco,
                "centros_E1_arco_abierto_R80": math.ceil(occ_arco / cap_maquina),
                "centros_E1_cadencia_cierre": math.ceil(occ / cap_maquina_cierre),
                "centros_E1_arco_abierto_cadencia_cierre": math.ceil(occ_arco / cap_maquina_cierre),
                "operarios_TAP_01_cadencia_cierre": math.ceil(man_tot / cap_persona_cierre),
                "centros_E2_mas_adicion": math.ceil(
                    (e2["ocupacion_s"] + maquina_s) / cap_maquina
                ),
            }
        )
    return {
        "ciclo_activo_s": e1["ciclo_s"],
        "ocupacion_activa_s": e1["ocupacion_s"],
        "ciclo_arco_abierto_R80_s": balance["mecanizado_arco_abierto_R80"]["ciclo_e1_s"],
        "ocupacion_arco_abierto_R80_s": round(occ_arco_abierto, 3),
        "capacidad_por_centro_s": cap_maquina,
        "capacidad_por_centro_cierre_s": cap_maquina_cierre,
        "techo_cinco_centros_s": 5 * cap_maquina,
        "techo_cinco_centros_cierre_s": 5 * cap_maquina_cierre,
        "margen_E1": base,
        "holgura_E1_arco_abierto_R80_cinco_centros_s": round(5 * cap_maquina - occ_arco_abierto, 3),
        "holgura_E2_cuatro_centros_s": 4 * cap_maquina - e2["ocupacion_s"],
        "holgura_E2_cinco_centros_s": 5 * cap_maquina - e2["ocupacion_s"],
        "modos": modos,
        "condicion": "Relevos JA-JI1 y JI1-JI2 en dos maniobras de 30 s ya presupuestadas y CP1/CP2 en la secuencia hidráulica de la carga.",
    }


# ---------------------------------------------------------------- B. Tapa 3D
def distancia_brazo(centro, grados, segmentos, alcance=600.0):
    """Distancia mínima del eje de un brazo recto a las trayectorias del eje de fresa."""
    t = math.radians(grados)
    fin = (centro[0] + alcance * math.cos(t), centro[1] + alcance * math.sin(t))
    return min(_distancia_segmentos_2d((centro, fin), s) for s in segmentos)


def corredores_libres(centro, segmentos, holgura):
    """Ángulos (grados) por los que un brazo recto sale sin cruzar el barrido."""
    return [
        g for g in range(360) if distancia_brazo(centro, g, segmentos) >= holgura - 0.01
    ]


def _distancia_segmentos_2d(s, t):
    """Distancia entre dos segmentos del plano; cero si se cruzan."""

    def lado(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    if lado(*s, t[0]) * lado(*s, t[1]) < 0 and lado(*t, s[0]) * lado(*t, s[1]) < 0:
        return 0.0
    return min(
        distancia_segmento_2d(s[0], *t),
        distancia_segmento_2d(s[1], *t),
        distancia_segmento_2d(t[0], *s),
        distancia_segmento_2d(t[1], *s),
    )


def _arco(centro, radio, desde, hasta):
    """Arco como segmentos de un grado."""
    pts = [
        (
            centro[0] + radio * math.cos(math.radians(a)),
            centro[1] + radio * math.sin(math.radians(a)),
        )
        for a in range(desde, hasta + 1)
    ]
    return list(pairwise(pts))


def comprobar_tapa():
    """B: envolventes de mandrino, fresa y brazos sobre el amarre estabilizado."""
    balance = datos.load(BALANCE_TAPA)
    mecanica = datos.load(MECANICA_TAPA)
    amarre = datos.load(AMARRE_TAPA)
    ciclo = calcular_ciclo_tapa()
    agujeros = ciclo["ejes_xy_mm"]
    j1 = tuple(ciclo["centro_arco_xy_mm"])

    trans = gp_Trsf()
    trans.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), math.radians(8))
    preforma = BRepBuilderAPI_Transform(
        cargar_solido_step(PREFORMA_TAPA), trans, True
    ).Shape()

    # Zapatas como cilindros desde el contacto hacia fuera de la pieza.
    zapatas = {}
    for z in mecanica["flexion_y_rediseno_estabilizado"]["revision_estabilizada"][
        "zapatas_revisadas_occt"
    ]:
        nombre = z["nombre"].split("_")[0]
        largo = 20.0 if nombre.startswith("CP") else 30.0
        zapatas[nombre] = (
            z["punto_maquina_mm"],
            z["normal_maquina"],
            z["radio_zapata_mm"],
            largo,
        )
    aprietes = {a["nombre"]: a for a in amarre["aprietes_taladros"]}
    aprietes["JA2"] = {
        **aprietes["JA2"],
        "punto_mm": balance["revision_JA2"]["punto_world_mm"],
    }
    for a in amarre["aprietes_junta_trasladados"]:
        aprietes[a["nombre"]] = a
    for nombre in ("JA1", "JA2", "JA3", "JI1", "JI2", "OC"):
        a = aprietes[nombre]
        zapatas[nombre] = (
            a_maquina(a["punto_mm"]),
            a_maquina(a["normal_exterior"]),
            a["radio_huella_mm"],
            20.0,
        )
    c = next(a for a in amarre["apoyos"] if a["nombre"] == "C")
    zapatas["C"] = (
        a_maquina(c["punto_mm"]),
        a_maquina(c["normal_exterior"]),
        c["radio_huella_mm"],
        20.0,
    )
    solidos = {n: cilindro(p, v, r, largo) for n, (p, v, r, largo) in zapatas.items()}

    activos = [n for n in solidos if not n.startswith("JI")]
    z0, z1 = PUNTA_MANDRINO_Z
    mandrino = []
    for x, y in agujeros:
        barra = cilindro(
            (x, y, z0 - BARRA_VUELO), (0, 0, 1), BARRA_RADIO, z1 - z0 + BARRA_VUELO
        )
        cabeza = cilindro(
            (x, y, z0 - BARRA_VUELO - CABEZAL_LARGO),
            (0, 0, 1),
            CABEZAL_RADIO,
            z1 - z0 + CABEZAL_LARGO,
        )
        mandrino.append((barra, cabeza))
    holguras_mandrinado = {}
    for n in activos:
        holguras_mandrinado[n] = {
            "barra_mm": min(distancia(b, solidos[n]) for b, _ in mandrino),
            "cabezal_mm": min(distancia(h, solidos[n]) for _, h in mandrino),
        }
    cp_ejes = {
        n: min(math.dist(zapatas[n][0][:2], h) for h in agujeros)
        for n in ("CP1", "CP2")
    }
    cabezal_preforma = min(distancia(h, preforma) for _, h in mandrino)

    # Fases de planeado: segmentos a avance y zapatas presentes en cada una.
    centro, radio = ciclo["centro_arco_xy_mm"], ciclo["radio_arco_mm"]
    lineas = [tuple(map(tuple, s)) for s in ciclo["lineas_planeado_xy_mm"]]
    entrada = (tuple(ciclo["entrada_arco_xy_mm"]), (centro[0], centro[1] - radio))
    fase1 = lineas + _arco(centro, radio, 0, 360) + [entrada]
    residual = [tuple(map(tuple, ciclo["segmento_tras_traslado_xy_mm"]))]
    r_fresa = ciclo["corte_planeado"]["dcx_mm"] / 2
    z_corte = 82.141

    def holgura_planeado(nombre, segmentos):
        p, v, r, largo = zapatas[nombre]
        z_min = min(p[2], p[2] + v[2] * largo) - (r if abs(v[2]) < 0.5 else 0.0)
        if z_min > z_corte:
            return z_min - z_corte, "axial"
        d = distancia_a_trayectoria(segmentos)(p[:2])
        return d - r_fresa - r, "radial"

    planeado = {}
    for fase, junta, segmentos in (
        ("antes_traslado", "JI1", fase1),
        ("tras_traslado", "JI2", residual),
    ):
        planeado[fase] = {
            n: dict(
                zip(
                    ("holgura_mm", "direccion"),
                    holgura_planeado(n, segmentos),
                    strict=True,
                )
            )
            for n in [n for n in activos if not n.startswith("JA")] + [junta]
        }

    # Corredor de brazo desde cada apriete de junta. Un brazo de ancho nulo ya
    # exige separar su eje un radio de fresa de cualquier trayectoria.
    j2 = tuple(a_maquina(aprietes["JI2"]["punto_mm"])[:2])

    def ancho_maximo(distancia_eje):
        return 2 * (distancia_eje - r_fresa - MARGEN_ZAPATA_MM)

    # Variante mínima: semicircunferencia abierta hacia -Y y sin entrada por ese lado.
    variante1 = lineas + _arco(centro, radio, 0, 180)
    entrega = BRepBuilderAPI_Transform(
        cargar_solido_step(ENTREGA_TAPA), trans, True
    ).Shape()
    cobertura = cobertura_junta(
        entrega, variante1, residual[0], ciclo["radio_cobertura_mm"]
    )
    largo_quitado = math.pi * radio + math.dist(*entrada)

    # Variante reforzada R=80,0 mm (brazo 24x20 mm bajo 7.500 N) + residual acortada 10 mm tras JI1.
    arco_r80 = calcular_arco_abierto(80.0, 10.0)
    segs_r80 = [tuple(map(tuple, s)) for s in arco_r80["lineas_planeado_xy_mm"]] + _arco(
        centro, 80.0, 0, 180
    )
    res_r80 = tuple(map(tuple, arco_r80["segmento_tras_traslado_xy_mm"]))
    cobertura_r80 = cobertura_junta(
        entrega, segs_r80, res_r80, ciclo["radio_cobertura_mm"]
    )
    holgura_ji2_res_r80 = distancia_segmento_2d(j2, *res_r80) - r_fresa - zapatas["JI2"][2]
    y_cuerpo_ji1_r80 = res_r80[1][1] - r_fresa - MARGEN_ZAPATA_MM
    retirada_ji1_r80 = (j1[1] + zapatas["JI1"][2]) - y_cuerpo_ji1_r80

    return {
        "mandrinado": {
            "holguras_por_zapata_mm": holguras_mandrinado,
            "minima_mm": min(min(v.values()) for v in holguras_mandrinado.values()),
            "distancia_eje_taladro_CP_mm": cp_ejes,
            "holgura_barra_zapata_CP_mm": {
                n: v - BARRA_RADIO - zapatas[n][2] for n, v in cp_ejes.items()
            },
            "holgura_cabezal_preforma_mm": cabezal_preforma,
            "holgura_plano_rapido_zapatas_JA_JI_mm": min(
                min(p[2] + v[2] * largo, p[2])
                for p, v, r, largo in (
                    zapatas[n] for n in ("JA1", "JA2", "JA3", "JI1", "JI2")
                )
            )
            - z0,
        },
        "planeado": {
            "herramienta": {
                "dcx_mm": 2 * r_fresa,
                "largo_fresa_mm": FRESA_LARGO,
                "arbol_radio_mm": ARBOL_RADIO,
                "arbol_largo_mm": ARBOL_LARGO,
                "cara_trasera_arbol_z_mm": z_corte - FRESA_LARGO - ARBOL_LARGO,
            },
            "preforma_z_min_mm": caja_envolvente(preforma)[2],
            "holguras_mm": planeado,
        },
        "acceso_brazo_JI": {
            "margen_mm": MARGEN_ZAPATA_MM,
            "direcciones_JI1_sin_cruzar_barrido_vigente": len(
                corredores_libres(j1, fase1, r_fresa)
            ),
            "direcciones_JI2_con_brazo_12mm": len(
                corredores_libres(j2, residual, r_fresa + MARGEN_ZAPATA_MM + 6)
            ),
            "JI1_incompatible_con_brazo_lateral": not corredores_libres(
                j1, fase1, r_fresa
            ),
            "variante_arco_abierto": {
                "descripcion": "Semicircunferencia superior (0..180°) sin la entrada por -Y; el brazo de JI1 sale hacia -Y (270°), JI2 entra hacia +X y el tramo residual existente completa la banda tras soltar JI1.",
                "ancho_maximo_brazo_JI1_mm": ancho_maximo(
                    distancia_brazo(j1, 270, variante1)
                ),
                "ancho_maximo_brazo_JI2_mm": ancho_maximo(
                    distancia_brazo(j2, 0, residual)
                ),
                "cobertura_junta_pct": cobertura["cobertura_total_con_JI2_pct"],
                "distancia_maxima_mm": cobertura["distancia_maxima_total_mm"],
                "recorrido_a_avance_ahorrado_mm": largo_quitado,
                "tiempo_ahorrado_s": largo_quitado
                / ciclo["corte_planeado"]["vf_mm_min"]
                * 60,
            },
            "variante_arco_abierto_R80_estabilizada": {
                "descripcion": "Semicircunferencia superior (0..180°) con R=80,0 mm (brazo 24x20 mm para 7.500 N) y pasada residual acortada (95 mm, hasta 10 mm tras JI1).",
                "radio_exclusion_mm": 80.0,
                "ancho_maximo_brazo_JI1_mm": ancho_maximo(
                    distancia_brazo(j1, 270, segs_r80)
                ),
                "holgura_radial_residual_JI2_mm": holgura_ji2_res_r80,
                "y_max_cuerpo_actuador_JI1_mm": y_cuerpo_ji1_r80,
                "recorrido_retirada_min_JI1_mm": retirada_ji1_r80,
                "cobertura_junta_pct": cobertura_r80["cobertura_total_con_JI2_pct"],
                "distancia_maxima_mm": cobertura_r80["distancia_maxima_total_mm"],
                "ciclo_E1_recalculado_s": arco_r80["ciclo_e1_s"],
            },
        },
    }


# ---------------------------------------------------------------- C. CUL-01.4
def comprobar_culata():
    """C: herramienta de CUL-01.4 frente al montaje CUL-A sin desmontar."""
    culata = cargar_solido_step(CULATA)
    porta = datos.load(INTERFACES)["fresado"]
    zonas = []
    for cara in caras(culata):
        s = BRepAdaptor_Surface(cara)
        if s.GetType() != GeomAbs_Cylinder or abs(s.Cylinder().Radius() - 5.5) > 0.01:
            continue
        eje = s.Cylinder().Axis()
        loc, d = eje.Location(), eje.Direction()
        if abs(abs(d.X()) - 1) > 1e-6 or abs(loc.Z() - 80.559) > 0.01:
            continue
        b = caja_envolvente(cara)
        zonas.append((b[0], b[3], loc.Y(), loc.Z()))
    if len(zonas) != 14:
        raise ValueError(f"Se esperaban 14 caras CUL-4 y hay {len(zonas)}")

    fijos = {}
    marco = datos.load(ESTUDIO)["culata_util"]["marco_superior"]
    z0 = marco["z_inferior_mm"]
    z1 = z0 + marco["larguero_alto_mm"]
    x0, x1 = marco["largueros_x_mm"]
    y0 = marco["eje_y_mm"] - marco["larguero_ancho_mm"] / 2
    y1 = marco["eje_y_mm"] + marco["larguero_ancho_mm"] / 2
    fijos["larguero_topes"] = caja((x0, -y1, z0), (x1, -y0, z1))
    fijos["larguero_empujes"] = caja((x0, y0, z0), (x1, y1, z1))
    ancho, (zb, zt) = (
        marco["placas_extremo_semiancho_mm"],
        marco["placas_extremo_z_mm"],
    )
    for i, (xa, xb) in enumerate(marco["placas_extremo_x_mm"], 1):
        # La ventana central de la placa se cuenta como maciza.
        fijos[f"placa_extremo_{i}"] = caja((xa, -ancho, zb), (xb, ancho, zt))
        fijos[f"testero_{i}"] = caja((xa, -y0, zt), (xb, y0, z1))
    cilindro_z = max(z for _, z in marco["envolvente_giro_yz_mm"])
    for i, (x, y) in enumerate(CONTACTOS_XY, 1):
        fijos[f"contacto_{i}"] = cilindro(
            (x, y, CONTACTO_Z), (0, 0, 1), CONTACTO_RADIO, z0 - CONTACTO_Z
        )
        fijos[f"cilindro_{i}"] = cilindro(
            (x, y, z0),
            (0, 0, 1),
            marco["taladro_cilindro_diametro_mm"] / 2,
            cilindro_z - z0,
        )

    # Barrido de cada cara: centro de bola en y_eje±3 y z_eje−3..z_eje.
    a = 5.5 - BOLA_RADIO
    porta_r = porta["porta_diametro_mm"] / 2
    husillo_r = porta["husillo_diametro_mm"] / 2
    largo_porta = porta["porta_y_abs_mm"][1] - porta["porta_y_abs_mm"][0]
    tramos = (
        ("mango_D5", BOLA_RADIO, 0.0, MANGO_HASTA),
        ("pinza_D12", PINZA_RADIO, MANGO_HASTA, PINZA_HASTA),
        ("porta_D50", porta_r, PINZA_HASTA, PINZA_HASTA + largo_porta),
        (
            "husillo_D120",
            husillo_r,
            PINZA_HASTA + largo_porta,
            PINZA_HASTA + largo_porta + 140.0,
        ),
    )
    minimos, sobre_pieza = {}, {}
    for nombre, r, h0, h1 in tramos:
        d_min = math.inf
        v_max = 0.0
        for x0, x1, yc, zc in zonas:
            barrido = caja(
                (x0 - r, yc - a - r, zc - a + h0), (x1 + r, yc + a + r, zc + h1)
            )
            d_min = min(d_min, *(distancia(barrido, f) for f in fijos.values()))
            if h0 >= MANGO_HASTA:
                v_max = max(v_max, comun(barrido, culata))
        minimos[nombre] = d_min
        if h0 >= MANGO_HASTA:
            sobre_pieza[nombre] = v_max
    return {
        "caras_CUL_4": len(zonas),
        "x_min_max_mm": [min(z[0] for z in zonas), max(z[1] for z in zonas)],
        "ejes_y_mm": sorted({round(z[2], 3) for z in zonas}),
        "holgura_minima_a_amarre_por_tramo_mm": minimos,
        "solape_maximo_con_culata_mm3": sobre_pieza,
        "comparte_amarre_sin_desmontar": min(minimos.values()) > 0
        and max(sobre_pieza.values()) < 1e-3,
        "adicion_tiempo_s": 0.0,
    }


# ---------------------------------------------------------------- D. Equilibrado
def desequilibrio_gmm(diametro, profundidad, radio=ARCO_RADIO):
    """Desequilibrio que retira un taladro radial desde el arco, en g·mm."""
    area = math.pi * diametro**2 / 4
    return DENSIDAD_ACERO_G_MM3 * area * (radio * profundidad - profundidad**2 / 2)


def _conductos():
    """Cuatro galerías rectas aprobadas como cilindros Ø5."""
    salida = []
    for g in datos.load(GALERIAS)["option_c_4straight_approved"]:
        p, j = np.array(g["pin_mouth_mm"]), np.array(g["journal_mouth_mm"])
        largo = float(np.linalg.norm(j - p))
        salida.append((g["id"], cilindro(p, (j - p) / largo, BROCA_RADIO, largo)))
    return salida


def comprobar_equilibrado():
    """D: profundidad y capacidad de los taladros radiales en los ocho arcos."""
    pieza = cargar_solido_step(CIGUENAL)
    todas = caras(pieza)
    arcos = []
    for i, cara in enumerate(todas):
        s = BRepAdaptor_Surface(cara)
        if (
            s.GetType() == GeomAbs_Cylinder
            and abs(s.Cylinder().Radius() - ARCO_RADIO) < 0.01
        ):
            b = caja_envolvente(cara)
            arcos.append(
                (i, b[0], b[3], 90 if b[2] > 0 else -90, max(abs(b[1]), abs(b[4])))
            )
    if len(arcos) != 8:
        raise ValueError(f"Se esperaban 8 arcos Ø160 y hay {len(arcos)}")
    conductos = _conductos()

    def taladro(xc, fi, d, h, holgura=0.0):
        t = math.radians(fi)
        radial = np.array([0.0, math.cos(t), math.sin(t)])
        r0 = math.sqrt(ARCO_RADIO**2 - (d / 2) ** 2) - 0.02
        inicio = radial * r0 + np.array([xc, 0.0, 0.0])
        largo = h - (ARCO_RADIO - r0) + holgura
        return cilindro(inicio, -radial, d / 2, largo)

    def cumple(xc, fi, d, h, otras):
        t = taladro(xc, fi, d, h)
        if comun(t, pieza) < 0.999 * volumen(t):
            return False
        if min(distancia(t, c) for _, c in conductos) < LIGAMENTO_MIN:
            return False
        return otras is None or distancia(t, otras) >= LIGAMENTO_MIN

    def profundidad_maxima(xc, fi, d, otras, tope=ARCO_RADIO):
        # Más profundidad solo reduce los ligamentos: basta bisecar.
        bajo, alto = 1.0, tope
        if not cumple(xc, fi, d, bajo, otras):
            return 0.0
        while alto - bajo > 0.25:
            medio = (bajo + alto) / 2
            if cumple(xc, fi, d, medio, otras):
                bajo = medio
            else:
                alto = medio
        return math.floor(bajo * 2) / 2

    filas = []
    for indice, x0, x1, centro, semi_y in arcos:
        xc = (x0 + x1) / 2
        ancho = x1 - x0
        # Caras no laterales y distintas del arco taladrado.
        builder, compuesto = BRep_Builder(), TopoDS_Compound()
        builder.MakeCompound(compuesto)
        for k, cara in enumerate(todas):
            if k == indice:
                continue
            b = caja_envolvente(cara)
            if b[3] - b[0] < 0.01 and (abs(b[0] - x0) < 0.01 or abs(b[0] - x1) < 0.01):
                continue
            builder.Add(compuesto, cara)
        fila = {
            "arco": f"F{indice:03d}",
            "x_mm": [x0, x1],
            "centro_angular_deg": centro,
            "pared_lateral_mm": {
                f"D{d:.0f}": (ancho - d) / 2 for d in DIAMETROS_CORRECCION
            },
            "taladros": {},
        }
        for d in DIAMETROS_CORRECCION:
            fi_max = math.degrees(
                math.asin(semi_y / math.hypot(ARCO_RADIO, d / 2))
                - math.atan2(d / 2, ARCO_RADIO)
            )
            h_gal = profundidad_maxima(xc, centro, d, None)
            h_todo = profundidad_maxima(xc, centro, d, compuesto, h_gal)
            t = taladro(xc, centro, d, h_todo)
            fila["taladros"][f"D{d:.0f}"] = {
                "profundidad_max_ligamento_CIG5_mm": h_gal,
                "profundidad_max_ligamento_CIG5_y_otras_caras_mm": h_todo,
                "ligamento_CIG5_en_ese_limite_mm": min(
                    distancia(t, c) for _, c in conductos
                ),
                "desequilibrio_max_g_mm": desequilibrio_gmm(d, h_todo),
                "angulo_max_desde_centro_del_arco_deg": fi_max,
            }
        # Fuera del centro del arco se comprueba el diámetro mayor, el más restrictivo.
        d = DIAMETROS_CORRECCION[-1]
        fila["taladros"][f"D{d:.0f}"]["profundidad_max_fuera_de_centro_mm"] = {
            f"{fase:.0f}": min(
                profundidad_maxima(xc, centro + signo * fase, d, compuesto)
                for signo in (-1.0, 1.0)
            )
            for fase in FASES_DEG
        }
        filas.append(fila)
    clave = f"D{DIAMETROS_CORRECCION[-1]:.0f}"
    ventana = {
        "0": min(
            f["taladros"][clave]["profundidad_max_ligamento_CIG5_y_otras_caras_mm"]
            for f in filas
        )
    } | {
        f"{fase:.0f}": min(
            f["taladros"][clave]["profundidad_max_fuera_de_centro_mm"][f"{fase:.0f}"]
            for f in filas
        )
        for fase in FASES_DEG
    }
    capacidad = {
        fase: desequilibrio_gmm(DIAMETROS_CORRECCION[-1], h)
        for fase, h in ventana.items()
    }
    return {
        "criterio": "Cilindro radial de fondo plano desde el arco; profundidad hasta el extremo de punta. Ligamento >=8 mm a las galerías CIG-5 y, para la ventana adoptada, a toda cara distinta del arco y de las dos laterales.",
        "densidad_g_mm3": DENSIDAD_ACERO_G_MM3,
        "arcos": filas,
        "profundidad_comun_D12_por_desfase_mm": ventana,
        "desequilibrio_un_taladro_D12_por_desfase_g_mm": capacidad,
        "desequilibrio_un_taladro_D8_por_mm_de_profundidad_inicial_g_mm": desequilibrio_gmm(
            8.0, 1.0
        ),
    }


# ---------------------------------------------------------------- E. Cabina
def puntos_malla(forma, flecha=0.1):
    """Vértices de la teselación de un sólido."""
    BRepMesh_IncrementalMesh(forma, flecha, False, 0.3, True)
    puntos = []
    for cara in caras(forma):
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(cara, loc)
        tr = loc.Transformation()
        for i in range(1, tri.NbNodes() + 1):
            p = tri.Node(i).Transformed(tr)
            puntos.append((p.X(), p.Y(), p.Z()))
    return np.unique(np.round(np.array(puntos), 3), axis=0)


def encaje_en_recinto(puntos, recinto, plano):
    """Mejor holgura por cara girando en XY o XZ y sobre el eje X de la pieza."""
    eje = {"XY": 1, "XZ": 2}[plano]
    mejor = None
    centrados = puntos - (puntos.max(axis=0) + puntos.min(axis=0)) / 2
    for giro in range(0, 180, 3):
        g = math.radians(giro)
        base = centrados @ np.array(
            [[1, 0, 0], [0, math.cos(g), math.sin(g)], [0, -math.sin(g), math.cos(g)]]
        )
        for paso in range(181):
            angulo = paso / 2
            a = math.radians(angulo)
            giro_plano = base.copy()
            giro_plano[:, 0] = base[:, 0] * math.cos(a) - base[:, eje] * math.sin(a)
            giro_plano[:, eje] = base[:, 0] * math.sin(a) + base[:, eje] * math.cos(a)
            ext = giro_plano.max(axis=0) - giro_plano.min(axis=0)
            holgura = float(min((np.array(recinto) - ext) / 2))
            if mejor is None or holgura > mejor["holgura_por_cara_mm"]:
                mejor = {
                    "plano": plano,
                    "angulo_deg": angulo,
                    "giro_sobre_eje_pieza_deg": giro,
                    "extension_mm": [float(v) for v in ext],
                    "holgura_por_cara_mm": holgura,
                }
    return mejor


def comprobar_cabina():
    """E: Ciguenal.step dentro del recinto nominal de la DJ-CC767."""
    puntos = puntos_malla(cargar_solido_step(CIGUENAL))
    largo = float(np.ptp(puntos[:, 0]))
    orientaciones = {p: encaje_en_recinto(puntos, CABINA, p) for p in ("XY", "XZ")}
    return {
        "recinto_mm": list(CABINA),
        "longitud_pieza_mm": largo,
        "exceso_en_recto_mm": largo - CABINA[0],
        "orientaciones": orientaciones,
        "holgura_por_cara_mejor_mm": max(
            o["holgura_por_cara_mm"] for o in orientaciones.values()
        ),
        "dictamen": "La pieza sola cabe girada. El comparable de 4.2b queda condicionado a que cuna, apoyos y boquillas quepan en esa holgura o a una cámara de mayor dimensión útil.",
    }


# ---------------------------------------------------------------- F. Muela y broca
def perfil_muela(x0, x1, zc, radio):
    """Barrido anular de una muela con acuerdo R1,5 sobre un muñón o muñequilla."""
    a, ro, re = ACUERDO_MUELA, radio, MUELA_RADIO
    k = math.sqrt(0.5)

    def p(x, r):
        return gp_Pnt(x, 0.0, zc + r)

    bordes = [
        BRepBuilderAPI_MakeEdge(
            GC_MakeArcOfCircle(
                p(x0, ro + a), p(x0 + a - a * k, ro + a - a * k), p(x0 + a, ro)
            ).Value()
        ).Edge(),
        BRepBuilderAPI_MakeEdge(p(x0 + a, ro), p(x1 - a, ro)).Edge(),
        BRepBuilderAPI_MakeEdge(
            GC_MakeArcOfCircle(
                p(x1 - a, ro), p(x1 - a + a * k, ro + a - a * k), p(x1, ro + a)
            ).Value()
        ).Edge(),
        BRepBuilderAPI_MakeEdge(p(x1, ro + a), p(x1, re)).Edge(),
        BRepBuilderAPI_MakeEdge(p(x1, re), p(x0, re)).Edge(),
        BRepBuilderAPI_MakeEdge(p(x0, re), p(x0, ro + a)).Edge(),
    ]
    hilo = BRepBuilderAPI_MakeWire()
    for borde in bordes:
        hilo.Add(borde)
    cara = BRepBuilderAPI_MakeFace(hilo.Wire()).Face()
    return BRepPrimAPI_MakeRevol(
        cara, gp_Ax1(gp_Pnt(0, 0, zc), gp_Dir(1, 0, 0))
    ).Shape()


def comprobar_rectificado_y_broca():
    """F: muela en nueve muñones y porta de la broca larga de OP-60."""
    pieza = cargar_solido_step(CIGUENAL)
    muela = {
        cara: comun(pieza, perfil_muela(x0, x1, zc, r + 0.001))
        for cara, (x0, x1, zc, r) in APOYOS.items()
    }
    semi = cargar_solido_step(PREFORMA_CIGUENAL)
    for x0, x1, zc, r in APOYOS.values():
        anillo = BRepAlgoAPI_Cut(
            cilindro((x0, 0, zc), (1, 0, 0), 35.4, x1 - x0),
            cilindro((x0, 0, zc), (1, 0, 0), r + SOBREMEDIDA_SEMI, x1 - x0),
        ).Shape()
        semi = BRepAlgoAPI_Cut(semi, anillo).Shape()

    agujeros = {}
    for g in datos.load(GALERIAS)["option_c_4straight_approved"]:
        boca = np.array(g["pin_mouth_mm"])
        u = boca - np.array(g["journal_mouth_mm"])
        u /= np.linalg.norm(u)
        largo = g["length_through_semi_mm"]

        def porta(t0, t1, boca=boca, u=u):
            return cilindro(boca + u * t0, u, PORTA_RADIO, t1 - t0)

        # El porta se acerca a la boca a medida que la broca avanza hasta salir.
        t_final = BROCA_UTIL - largo - SALIDA_BROCA
        barrido = porta(t_final, BROCA_UTIL + PORTA_LARGO)
        libre, choca = 40.0, 0.0
        while libre - choca > 0.05:
            medio = (libre + choca) / 2
            if comun(porta(medio, medio + PORTA_LARGO), semi) > 1e-3:
                choca = medio
            else:
                libre = medio
        tras_porta = BRepBuilderAPI_MakeEdge(
            gp_Pnt(*map(float, boca + u * (t_final + PORTA_LARGO))),
            gp_Pnt(*map(float, boca + u * (BROCA_UTIL + PORTA_LARGO))),
        ).Edge()
        agujeros[g["id"]] = {
            "angulo_entrada_deg": g["entry_angle_from_normal_deg"],
            "longitud_entre_bocas_mm": largo,
            "porta_en_profundidad_final_desde_boca_mm": t_final,
            "solape_porta_barrido_mm3": comun(barrido, semi),
            "separacion_minima_porta_boca_mm": libre,
            "longitud_util_minima_broca_mm": largo + SALIDA_BROCA + libre,
            "radio_libre_detras_del_porta_mm": distancia(tras_porta, semi),
        }
    return {
        "muela": {
            "diametro_mm": 2 * MUELA_RADIO,
            "acuerdo_mm": ACUERDO_MUELA,
            "solape_por_munon_mm3": muela,
            "libre_en_los_nueve": max(muela.values()) < 1.0,
        },
        "broca_OP60": {
            "longitud_util_estudio_mm": BROCA_UTIL,
            "longitud_util_antecedente_interferente_mm": BROCA_UTIL_ANTECEDENTE_INTERFERENTE,
            "porta_diametro_mm": 2 * PORTA_RADIO,
            "agujeros": agujeros,
            "longitud_util_minima_mm": max(
                a["longitud_util_minima_broca_mm"] for a in agujeros.values()
            ),
            "margen_sobre_umbral_mm": BROCA_UTIL
            - max(a["longitud_util_minima_broca_mm"] for a in agujeros.values()),
            "sin_choque_adicional": all(
                a["solape_porta_barrido_mm3"] < 1e-3 for a in agujeros.values()
            ),
        },
    }


# ---------------------------------------------------------------- Salida
def calcular():
    """Reúne las seis comprobaciones con las huellas de sus entradas físicas."""
    return {
        "alcance": "Envolventes geométricas y márgenes de estudio; no son CAM, diseño de útil ni ensayo.",
        "entradas_cad_sha256": {
            p.relative_to(ROOT).as_posix(): datos.digest(p)
            for p in (
                PREFORMA_TAPA,
                ENTREGA_TAPA,
                CULATA,
                MONTAJE_CULATA,
                CIGUENAL,
                PREFORMA_CIGUENAL,
            )
        },
        "A_ciclo_TAP_01": comprobar_ciclo(),
        "B_tapa_envolventes": comprobar_tapa(),
        "C_culata_CUL_01_4": comprobar_culata(),
        "D_equilibrado_OP_130": comprobar_equilibrado(),
        "E_cabina_SUP_03": comprobar_cabina(),
        "F_muela_y_broca": comprobar_rectificado_y_broca(),
    }


def main():
    """Calcula y guarda el resultado canónico."""
    datos.save(DEST, calcular(), ensure_ascii=False, indent=2)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
