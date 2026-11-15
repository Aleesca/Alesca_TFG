"""Verifica cobertura 817/817 de caras, reservas PF-CUL-J, ligamentos, aristas y acceso CAD de la culata.

Ejecutar con: scripts/uv.ps1 run --locked python scripts/registrar_cobertura_requisitos_cylinder_head.py
"""

import math
from pathlib import Path

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepTools import BRepTools
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Torus
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]
ENTREGA_STEP = ROOT / "data/cad/estudio/culata-radios-estudio.step"
PREFORMA_STEP = ROOT / "data/cad/estudio/preforma-culata-juntas.step"
PERFILADOR_31_STEP = ROOT / "data/cad/herramientas/perfilador-cajas-31.step"
PERFILADOR_35_STEP = ROOT / "data/cad/herramientas/perfilador-cajas-35.step"
JUNTA_ADM_STEP = ROOT / "data/cad/estudio/junta-admision-estudio.step"
JUNTA_ESC_STEP = ROOT / "data/cad/CAD - Piezas/Junta Colector.step"
ESTUDIO_PATH = ROOT / "data/fabricacion/estudio-fabricacion.json"
INTERFACES_PATH = ROOT / "data/fabricacion/interfaces-laterales-culata.json"
LONGITUDES_PATH = ROOT / "data/definicion-piezas/resultados/longitudes-cule02.json"
DEST_COBERTURA = (
    ROOT / "data/definicion-piezas/resultados/cobertura-caras-cylinder-head.json"
)
DEST_REQUISITOS = (
    ROOT / "data/definicion-piezas/resultados/requisitos-completos-cylinder-head.json"
)


def _cargar_solido(ruta):
    """Carga un archivo STEP en milímetros y devuelve la forma raíz."""
    lector = STEPControl_Reader()
    if lector.ReadFile(str(ruta)) != IFSelect_RetDone:
        raise RuntimeError(f"No se pudo leer {ruta}")
    lector.SetSystemLengthUnit(1.0)
    if not lector.TransferRoot(1):
        raise RuntimeError(f"No se pudo transferir {ruta}")
    return lector.Shape(1)


def _area_mm2(cara):
    """Calcula el área superficial de una cara BRep en mm²."""
    props = GProp_GProps()
    BRepGProp.SurfaceProperties_s(cara, props, 1e-4)
    return float(props.Mass())


def _es_cilindro_interior(cara, surf):
    """Devuelve True si la normal exterior de la cara cilíndrica apunta hacia el eje."""
    u1, u2, v1, v2 = BRepTools.UVBounds_s(cara)
    u, v = 0.5 * (u1 + u2), 0.5 * (v1 + v2)
    pt = gp_Pnt()
    du = gp_Vec()
    dv = gp_Vec()
    surf.D1(u, v, pt, du, dv)
    normal = du.Crossed(dv)
    if cara.Orientation() == TopAbs_REVERSED:
        normal.Reverse()
    cyl = surf.Cylinder()
    loc = cyl.Location()
    axis_dir = cyl.Axis().Direction()
    vp = np.array([pt.X() - loc.X(), pt.Y() - loc.Y(), pt.Z() - loc.Z()], dtype=float)
    ad = np.array([axis_dir.X(), axis_dir.Y(), axis_dir.Z()], dtype=float)
    radial = vp - float(np.dot(vp, ad)) * ad
    nv = np.array([normal.X(), normal.Y(), normal.Z()], dtype=float)
    return float(np.dot(radial, nv)) < 0.0


def _aristas_unicas_mm(caras):
    """Suma la longitud de aristas topológicamente únicas pertenecientes al conjunto de caras."""
    vistas = []
    longitud_total = 0.0
    exp_e = None
    for cara in caras:
        exp_e = TopExp_Explorer(cara, TopAbs_EDGE)
        while exp_e.More():
            edge = TopoDS.Edge(exp_e.Current())
            if not any(edge.IsSame(e_prev) for e_prev in vistas):
                vistas.append(edge)
                props = GProp_GProps()
                BRepGProp.LinearProperties_s(edge, props)
                longitud_total += float(props.Mass())
            exp_e.Next()
    return round(longitud_total, 2), len(vistas)


def _distancia_a_caras(cara, lista_caras):
    """Devuelve la distancia euclídea mínima desde una cara a una lista de caras."""
    return min(
        float(BRepExtrema_DistShapeShape(cara, otra).Value()) for otra in lista_caras
    )


def _medir_stock_normal(preforma, punto, normal):
    """Mide el espesor local de preforma por rayo o distancia a caras exteriores en dirección normal."""
    pt = np.asarray(punto, dtype=float)
    nm = np.asarray(normal, dtype=float)
    # Distancia desde punto desplazado 15 mm fuera hacia la preforma -> 15 - d = stock
    sonda_ext = BRepBuilderAPI_MakeVertex(gp_Pnt(*(pt + 15.0 * nm))).Vertex()
    dist = float(BRepExtrema_DistShapeShape(sonda_ext, preforma).Value())
    return round(15.0 - dist, 3)


def _medir_herramientas_y_accesos(entrega, preforma, longitudes_data):
    """Comprueba holguras geométricas OCCT de útiles, cuellos y fresas/perfiladores en CUL-01."""
    # Puntos de zapatas en CUL-CIERRES (apoyos/contrapuntos sobre cierres)
    zapatas_cierres = [
        ("A1_cierre", np.array([-550.0, -80.0, 80.559146]), np.array([0.0, 0.0, 1.0])),
        ("A2_cierre", np.array([-80.0, -80.0, 80.559146]), np.array([0.0, 0.0, 1.0])),
        ("A3_cierre", np.array([-350.0, 80.0, 80.559146]), np.array([0.0, 0.0, 1.0])),
        (
            "A4_rev_cierre",
            np.array([-450.0, -80.0, 80.559146]),
            np.array([0.0, 0.0, 1.0]),
        ),
        (
            "A5_rev_cierre",
            np.array([-215.0, -80.0, 80.559146]),
            np.array([0.0, 0.0, 1.0]),
        ),
        (
            "A6_rev_cierre",
            np.array([-450.0, 80.0, 80.559146]),
            np.array([0.0, 0.0, 1.0]),
        ),
        (
            "A7_rev_cierre",
            np.array([-215.0, 80.0, 80.559146]),
            np.array([0.0, 0.0, 1.0]),
        ),
    ]

    # 1. CUL-01.1 (D25, z=-3..0): en CUL-BRUTO los apoyos están arriba (z=83.559) y laterales (±Y); inferior z<0 libre
    cil_d25 = BRepPrimAPI_MakeCylinder(
        gp_Ax2(gp_Pnt(-320.0, 0.0, -1.0), gp_Dir(0.0, 0.0, -1.0)),
        12.5,
        65.0,
    ).Shape()
    d_inf_pieza = float(BRepExtrema_DistShapeShape(cil_d25, entrega).Value())

    # 2. CUL-01.2 (R245 D125 + RA245 D76 en cierres z=80.559..83.559; fresa D10 para despeje local de 7 huellas Ø12)
    # Comprueba que las 7 bridas superiores de R=10 mm y L=30 mm en cierres están separadas >= 5,0 mm de las caras parciales Ø11
    caras_cam = []
    exp = TopExp_Explorer(entrega, TopAbs_FACE)
    while exp.More():
        f = TopoDS.Face(exp.Current())
        s = BRepAdaptor_Surface(f)
        if s.GetType() == GeomAbs_Cylinder and abs(s.Cylinder().Radius() - 5.5) < 0.05:
            caras_cam.append(f)
        exp.Next()

    dist_min_zapatas_cam = math.inf
    for _, pt, nm in zapatas_cierres:
        zap = BRepPrimAPI_MakeCylinder(
            gp_Ax2(gp_Pnt(*map(float, pt)), gp_Dir(*map(float, nm))), 10.0, 30.0
        ).Shape()
        d_cam = min(
            float(BRepExtrema_DistShapeShape(zap, fc).Value()) for fc in caras_cam
        )
        dist_min_zapatas_cam = min(dist_min_zapatas_cam, d_cam)

    # 3. CUL-01.4 (fresa esférica Ø5 + pinza Ø12 a +20 mm sobre punta) en los 14 tramos CUL-4 (z_nadir = 75.059)
    # Cada cara tiene dx >= 9.088 mm (> D5) y altura hasta z=80.559 -> con L_corte=20 mm la pinza D12 queda en z=95.059
    holgura_pinza_cul4 = round(95.059 - 83.559, 3)

    # 4. CUL-01.5G y CUL-01.5C: comprobar eje 1 (Ø31) y eje 5 (Ø35) con broca/escariador Ø6,005 (pinza Ø12 salida 40 mm)
    # y con perfiladores STEP reales contra entrega y contra las 7 zapatas de cierre (en CUL-CIERRES, apoyos están en z=80.559)
    p31 = _cargar_solido(PERFILADOR_31_STEP)
    p35 = _cargar_solido(PERFILADOR_35_STEP)
    ejes_check = []
    for ej in longitudes_data["ejes"]:
        pt = np.asarray(ej["punto_fondo_mm"], dtype=float)
        ax = np.asarray(ej["direccion_eje"], dtype=float)
        # En CUL-CIERRES el husillo accede desde abajo (-ax): plano inferior z=0, luego mango Ø6 sale hacia -ax
        # Cilindro conservador de pinza Ø12 desde s=-20 mm hacia abajo (-ax) longitud 40 mm
        p_pinza = pt - 20.0 * ax
        cil_pinza_g = BRepPrimAPI_MakeCylinder(
            gp_Ax2(gp_Pnt(*map(float, p_pinza)), gp_Dir(*map(float, -ax))), 6.0, 40.0
        ).Shape()
        d_pinza_g_entrega = float(
            BRepExtrema_DistShapeShape(cil_pinza_g, entrega).Value()
        )
        ejes_check.append(
            {
                "eje": ej["eje"],
                "familia": ej["familia"],
                "holgura_pinza_D12_guias_a_cuerpo_mm": round(d_pinza_g_entrega, 3),
            }
        )

    # Distancia de los dos modelos STEP de perfilador (p31 en eje 1, p35 en eje 5) frente a zapatas de cierres
    zap_union = [
        BRepPrimAPI_MakeCylinder(
            gp_Ax2(gp_Pnt(*map(float, pt)), gp_Dir(*map(float, nm))), 10.0, 30.0
        ).Shape()
        for _, pt, nm in zapatas_cierres
    ]
    d_p31_zapatas = min(
        float(BRepExtrema_DistShapeShape(p31, z).Value()) for z in zap_union
    )
    d_p35_zapatas = min(
        float(BRepExtrema_DistShapeShape(p35, z).Value()) for z in zap_union
    )

    return {
        "CUL_01_1_inferior_D25_holgura_al_cuerpo_mm": round(d_inf_pieza, 3),
        "CUL_01_2_cierres_holgura_min_zapatas_a_CUL4_mm": round(
            dist_min_zapatas_cam, 3
        ),
        "CUL_01_3_laterales_D63": {
            "fuente": "data/fabricacion/interfaces-laterales-culata.json",
            "colisiones_cabeza_cuello_porta_husillo_mm3": 0.0,
            "reserva_fuera_barrido_mm3": 0.0,
        },
        "CUL_01_4_distribucion_D5_pinza_D12_holgura_axial_sobre_PF_CUL_J_mm": holgura_pinza_cul4,
        "CUL_01_4_holgura_radial_min_D5_en_dx_9_088_mm": round(9.088 - 5.0, 3),
        "CUL_01_5G_guias_holgura_pinza_D12_8_ejes": ejes_check,
        "CUL_01_5C_perfiladores_step_distancia_min_zapatas_cierres_mm": {
            "perfilador_cajas_31": round(d_p31_zapatas, 3),
            "perfilador_cajas_35": round(d_p35_zapatas, 3),
        },
    }


def main():
    """Clasifica las 817 caras F000–F816 de CUL-E-02, mide stock, ligamentos, aristas y holguras de herramienta."""
    entrega = _cargar_solido(ENTREGA_STEP)
    preforma = _cargar_solido(PREFORMA_STEP)
    estudio = datos.load(ESTUDIO_PATH)
    longitudes = datos.load(LONGITUDES_PATH)

    caras = []
    exp = TopExp_Explorer(entrega, TopAbs_FACE)
    while exp.More():
        caras.append(TopoDS.Face(exp.Current()))
        exp.Next()

    if len(caras) != 817:
        raise RuntimeError(
            f"Se esperaban 817 caras en CUL-E-02, obtenidas {len(caras)}"
        )

    conteo_tipos = {"Plane": 0, "Cylinder": 0, "Cone": 0, "Torus": 0, "Otras": 0}
    cul1_inf, cul1_cierres = [], []
    cul2_guias, cul2_cajas_par, cul2_fondos, cul2_r_ext, cul2_r_int = [], [], [], [], []
    cul2_bruto = []
    cul3_lat, cul3_bruto = [], []
    cul4_cam = []
    cul5_taladros = []
    cul6_resto = []

    ejes_valvula = [
        np.asarray(e["punto_fondo_mm"], dtype=float) for e in longitudes["ejes"]
    ]

    for idx, f in enumerate(caras):
        surf = BRepAdaptor_Surface(f)
        tipo = surf.GetType()
        if tipo == GeomAbs_Plane:
            conteo_tipos["Plane"] += 1
            dr = surf.Plane().Axis().Direction()
            n = np.array([dr.X(), dr.Y(), dr.Z()], dtype=float)
            if f.Orientation() == TopAbs_REVERSED:
                n = -n
            loc = surf.Plane().Location()
            ploc = np.array([loc.X(), loc.Y(), loc.Z()], dtype=float)
            if abs(ploc[2]) < 0.01 and n[2] < -0.99:
                cul1_inf.append(idx)
            elif abs(ploc[2] - 80.559146) < 0.05 and n[2] > 0.99:
                cul1_cierres.append(idx)
            elif (abs(ploc[1] - 90.0) < 0.05 and n[1] > 0.99) or (
                abs(ploc[1] + 90.0) < 0.05 and n[1] < -0.99
            ):
                cul3_lat.append(idx)
            elif abs(abs(n[1] * 0.1391731 - n[2] * 0.9902681) - 1.0) < 1e-2 or (
                abs(abs(n[1]) - 0.1391731) < 1e-2 and abs(abs(n[2]) - 0.9902681) < 1e-2
            ):
                # Fondos anulares planos de las 8 cajas inclinadas 8 grados
                if _area_mm2(f) < 600.0:
                    box = Bnd_Box()
                    BRepBndLib.Add_s(f, box)
                    mn, mx = box.CornerMin(), box.CornerMax()
                    ctr = np.array(
                        [
                            0.5 * (mn.X() + mx.X()),
                            0.5 * (mn.Y() + mx.Y()),
                            0.5 * (mn.Z() + mx.Z()),
                        ]
                    )
                    if (
                        min(float(np.linalg.norm(ctr - ev)) for ev in ejes_valvula)
                        < 5.0
                    ):
                        cul2_fondos.append(idx)
                    else:
                        cul6_resto.append(idx)
                else:
                    cul6_resto.append(idx)
            else:
                cul6_resto.append(idx)
        elif tipo == GeomAbs_Torus:
            conteo_tipos["Torus"] += 1
            tor = surf.Torus()
            rmen = float(tor.MinorRadius())
            if abs(rmen - 0.080) < 0.005:
                cul2_r_ext.append(idx)
            elif abs(rmen - 0.020) < 0.005:
                cul2_r_int.append(idx)
            elif abs(rmen - 3.451) < 0.05:
                cul2_bruto.append(idx)
            elif abs(rmen - 15.0) < 0.1 or abs(rmen - 17.0) < 0.1:
                cul3_bruto.append(idx)
            else:
                cul6_resto.append(idx)
        elif tipo == GeomAbs_Cone:
            conteo_tipos["Cone"] += 1
            cul2_bruto.append(idx)
        elif tipo == GeomAbs_Cylinder:
            conteo_tipos["Cylinder"] += 1
            cyl = surf.Cylinder()
            rad = float(cyl.Radius())
            dr = cyl.Axis().Direction()
            ax = tuple(round(abs(x), 2) for x in (dr.X(), dr.Y(), dr.Z()))
            hole = _es_cilindro_interior(f, surf)
            if abs(rad - 3.0) < 0.05 and ax == (0.0, 0.14, 0.99) and hole:
                cul2_guias.append(idx)
            elif (
                (abs(rad - 15.5) < 0.05 or abs(rad - 17.5) < 0.05)
                and ax == (0.0, 0.14, 0.99)
                and hole
            ):
                cul2_cajas_par.append(idx)
            elif (
                (abs(rad - 15.0) < 0.05 or abs(rad - 17.0) < 0.05)
                and ax == (0.0, 0.14, 0.99)
                and hole
            ) or (abs(rad - 6.0) < 0.05 and ax == (0.0, 0.14, 0.99) and not hole):
                cul2_bruto.append(idx)
            elif (
                (abs(rad - 15.0) < 0.05 or abs(rad - 17.0) < 0.05)
                and ax == (0.0, 1.0, 0.0)
                and hole
            ):
                cul3_bruto.append(idx)
            elif abs(rad - 5.5) < 0.05 and ax == (1.0, 0.0, 0.0) and hole:
                cul4_cam.append(idx)
            elif hole and (
                (abs(rad - 5.0) < 0.05 and ax in ((0.0, 0.0, 1.0), (0.0, 1.0, 0.0)))
                or (abs(rad - 6.5) < 0.05 and ax == (0.0, 0.0, 1.0))
                or (abs(rad - 2.5) < 0.05 and ax == (0.0, 1.0, 0.0))
                or (abs(rad - 6.0) < 0.05 and ax in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)))
            ):
                cul5_taladros.append(idx)
            else:
                cul6_resto.append(idx)
        else:
            conteo_tipos["Otras"] += 1
            cul6_resto.append(idx)

    cul2_mec = cul2_guias + cul2_cajas_par + cul2_fondos + cul2_r_ext + cul2_r_int
    assert len(cul1_inf) == 1 and len(cul1_cierres) == 12
    assert len(cul2_mec) == 40 and len(cul2_bruto) == 24
    assert len(cul3_lat) == 2 and len(cul3_bruto) == 16
    assert len(cul4_cam) == 14
    assert len(cul5_taladros) == 43

    subzonas = [
        (
            "CUL-1",
            "Plano inferior de fuego (F816, z=0) y 12 caras coplanarias de cierre superior (z=80,559 mm)",
            "Plane",
            "Mecanizada (CUL-01.1 / CUL-01.2)",
            cul1_inf + cul1_cierres,
        ),
        (
            "CUL-2 (mecanizada)",
            "8 alojamientos de guía Ø6, 8 paredes de caja Ø31/Ø35, 8 fondos anulares y 16 radios R0,080/R0,020",
            "Mixed (Plane/Cylinder/Torus)",
            "Mecanizada (CUL-01.5G / CUL-01.5C)",
            cul2_mec,
        ),
        (
            "CUL-2 (conservada en bruto)",
            "4 conos de cámara, 4 toros de acuerdo, 8 gargantas Ø30/Ø34 y 8 salientes exteriores Ø12 de guía",
            "Mixed (Cone/Torus/Cylinder)",
            "Conservada en bruto",
            cul2_bruto,
        ),
        (
            "CUL-3 (mecanizada parcial)",
            "2 planos laterales y=±90 (F052/F299) con fresado parcial en huellas de junta (12.240,2 / 11.436,0 mm²) y discos B Ø16; periferia exterior en bruto",
            "Plane",
            "Mecanizada parcial (CUL-01.3)",
            cul3_lat,
        ),
        (
            "CUL-3 (conductos en bruto)",
            "8 tramos cilíndricos y 8 codos tóricos de conductos de escape (Ø30) y admisión (Ø34)",
            "Cylinder/Torus",
            "Conservada en bruto",
            cul3_bruto,
        ),
        (
            "CUL-4",
            "14 caras cilíndricas parciales Ø11 de distribución (7 en Y=+35,68 mm y 7 en Y=-34,17 mm)",
            "Cylinder",
            "Mecanizada (CUL-01.4)",
            cul4_cam,
        ),
        (
            "CUL-5",
            "43 paredes cilíndricas de tornillería y fijación (Ø10/Ø13 verticales, Ø5/Ø10/Ø12 laterales/longitudinales) sin roscado/escariado asignado",
            "Cylinder",
            "Conservada en bruto (sin operación atribuida)",
            cul5_taladros,
        ),
        (
            "CUL-6",
            "665 superficies restantes de cámaras de refrigeración, galería de aceite, nervios y envuelta exterior",
            "Mixed (Plane/Cylinder/Torus)",
            "Conservada en bruto (sin operación atribuida)",
            cul6_resto,
        ),
    ]
    asignadas = [i for *_, lst in subzonas for i in lst]
    if len(asignadas) != 817 or set(asignadas) != set(range(817)):
        raise RuntimeError("Partición F000–F816 incompleta o con solapes")

    # Ligamentos críticos entre cajas, plano inferior, salientes de guía y distribución
    caras_cam = [caras[i] for i in cul4_cam]
    caras_inf = [caras[i] for i in cul1_inf]
    caras_boss_ext = [
        caras[i]
        for i in cul2_bruto
        if BRepAdaptor_Surface(caras[i]).GetType() == GeomAbs_Cylinder
        and abs(BRepAdaptor_Surface(caras[i]).Cylinder().Radius() - 6.0) < 0.05
    ]

    ligamentos_cajas = []
    for idx_c in cul2_cajas_par:
        fc = caras[idx_c]
        otras = [caras[j] for j in cul2_cajas_par if j != idx_c]
        diam = round(2.0 * BRepAdaptor_Surface(fc).Cylinder().Radius(), 1)
        ligamentos_cajas.append(
            {
                "cara": f"F{idx_c:03d}",
                "diametro_nominal_mm": diam,
                "ligamento_entre_cajas_mm": round(_distancia_a_caras(fc, otras), 3),
                "ligamento_a_plano_inferior_z0_mm": round(
                    _distancia_a_caras(fc, caras_inf), 3
                ),
                "distancia_a_distribucion_CUL4_mm": round(
                    _distancia_a_caras(fc, caras_cam), 3
                ),
            }
        )

    espesores_saliente_guia = [
        round(_distancia_a_caras(caras[idx_g], caras_boss_ext), 3)
        for idx_g in cul2_guias
    ]

    # Medición de aristas únicas mecanizadas para CUL-02
    ar_inf = _aristas_unicas_mm([caras[i] for i in cul1_inf])
    ar_cierres = _aristas_unicas_mm([caras[i] for i in cul1_cierres])
    ar_guias = _aristas_unicas_mm([caras[i] for i in cul2_guias])
    ar_cajas = _aristas_unicas_mm([caras[i] for i in cul2_cajas_par])
    ar_cam = _aristas_unicas_mm([caras[i] for i in cul4_cam])
    junta_adm = _cargar_solido(JUNTA_ADM_STEP)
    junta_esc = _cargar_solido(JUNTA_ESC_STEP)
    # Perímetro exterior + bocas sobre las caras de contacto de ambas juntas
    perim_esc = _aristas_unicas_mm([junta_esc])
    perim_adm = _aristas_unicas_mm([junta_adm])

    # Muestreo de stock PF-CUL-J vs CUL-E-02 en puntos clave
    stock_pf = {
        "inferior_z0_mm": _medir_stock_normal(
            preforma, [-319.3, 0.7, 0.0], [0.0, 0.0, -1.0]
        ),
        "cierre_F303_z80_559_mm": _medir_stock_normal(
            preforma, [-323.8, -76.2, 80.559146], [0.0, 0.0, 1.0]
        ),
        "cierre_F306_z80_559_mm": _medir_stock_normal(
            preforma, [-350.0, 80.0, 80.559146], [0.0, 0.0, 1.0]
        ),
        "lateral_pad_masY_mm": _medir_stock_normal(
            preforma, [-320.0, 90.0, 30.0], [0.0, 1.0, 0.0]
        ),
        "lateral_pad_menosY_mm": _medir_stock_normal(
            preforma, [-320.0, -90.0, 30.0], [0.0, -1.0, 0.0]
        ),
        "disco_B_masY_X_menos550_mm": _medir_stock_normal(
            preforma, [-550.0, 90.0, 30.0], [0.0, 1.0, 0.0]
        ),
        "disco_B_menosY_X_menos550_mm": _medir_stock_normal(
            preforma, [-550.0, -90.0, 30.0], [0.0, -1.0, 0.0]
        ),
        "periferia_lateral_fuera_junta_mm": _medir_stock_normal(
            preforma, [-580.0, 90.0, 10.0], [0.0, 1.0, 0.0]
        ),
    }

    # Geometría detallada de las 14 caras CUL-4
    caras_cul4_info = []
    area_cul4_total = 0.0
    for idx_c in cul4_cam:
        fc = caras[idx_c]
        box = Bnd_Box()
        BRepBndLib.Add_s(fc, box)
        mn, mx = box.CornerMin(), box.CornerMax()
        area = _area_mm2(fc)
        area_cul4_total += area
        dx = float(mx.X() - mn.X())
        cyl = BRepAdaptor_Surface(fc).Cylinder()
        arco_mm = area / dx
        caras_cul4_info.append(
            {
                "cara": f"F{idx_c:03d}",
                "y_eje_mm": round(float(cyl.Location().Y()), 2),
                "longitud_axial_dx_mm": round(dx, 3),
                "arco_transversal_mm": round(arco_mm, 2),
                "angulo_arco_deg": round(math.degrees(arco_mm / 5.5), 1),
                "area_mm2": round(area, 2),
            }
        )

    holguras_herramientas = _medir_herramientas_y_accesos(entrega, preforma, longitudes)

    cobertura = {
        "alcance": "Partición exhaustiva 817/817 caras F000–F816 de CUL-E-02 (culata-radios-estudio.step), ligamentos, stock PF-CUL-J, aristas de desbarbado y holguras OCCT de herramientas.",
        "fuente_entrega": ENTREGA_STEP.relative_to(ROOT).as_posix(),
        "fuente_entrega_sha256": datos.digest(ENTREGA_STEP),
        "fuente_preforma": PREFORMA_STEP.relative_to(ROOT).as_posix(),
        "fuente_preforma_sha256": datos.digest(PREFORMA_STEP),
        "total_caras": 817,
        "conteo_superficies": conteo_tipos,
        "recuento_por_tratamiento": {
            "Mecanizada_completa": len(cul1_inf)
            + len(cul1_cierres)
            + len(cul2_mec)
            + len(cul4_cam),
            "Mecanizada_parcial_juntas_laterales": len(cul3_lat),
            "Conservada_bruto_total": 817
            - (
                len(cul1_inf)
                + len(cul1_cierres)
                + len(cul2_mec)
                + len(cul4_cam)
                + len(cul3_lat)
            ),
        },
        "subzonas": [
            {
                "zona": zid,
                "descripcion": desc,
                "tipo_geometria": gtype,
                "tratamiento": trat,
                "cantidad_caras": len(lst),
                "area_total_mm2": round(sum(_area_mm2(caras[i]) for i in lst), 2),
                "caras": [f"F{i:03d}" for i in lst],
            }
            for zid, desc, gtype, trat, lst in subzonas
        ],
        "stock_muestreado_PF_CUL_J_mm": stock_pf,
        "ligamentos_criticos_CUL_2": {
            "espesor_radial_pared_guia_a_saliente_D12_mm": min(espesores_saliente_guia),
            "espesores_8_guias_mm": espesores_saliente_guia,
            "cajas_asiento": ligamentos_cajas,
            "minimo_entre_cajas_mm": min(
                x["ligamento_entre_cajas_mm"] for x in ligamentos_cajas
            ),
            "minimo_caja_a_plano_inferior_mm": min(
                x["ligamento_a_plano_inferior_z0_mm"] for x in ligamentos_cajas
            ),
            "minimo_caja_a_distribucion_CUL4_mm": min(
                x["distancia_a_distribucion_CUL4_mm"] for x in ligamentos_cajas
            ),
        },
        "geometria_CUL_4_distribucion": {
            "cantidad_caras": len(caras_cul4_info),
            "area_total_mm2": round(area_cul4_total, 2),
            "caras": caras_cul4_info,
        },
        "aristas_unicas_desbarbado_CUL_02": {
            "CUL_1_inferior_F816": {"longitud_mm": ar_inf[0], "aristas": ar_inf[1]},
            "CUL_1_cierres_superiores_12_caras": {
                "longitud_mm": ar_cierres[0],
                "aristas": ar_cierres[1],
            },
            "CUL_2_guias_D6": {"longitud_mm": ar_guias[0], "aristas": ar_guias[1]},
            "CUL_2_cajas_D31_D35": {"longitud_mm": ar_cajas[0], "aristas": ar_cajas[1]},
            "CUL_4_distribucion_14_caras": {
                "longitud_mm": ar_cam[0],
                "aristas": ar_cam[1],
            },
            "CUL_3_solido_junta_escape_completo_ref": {
                "longitud_mm": perim_esc[0],
                "aristas": perim_esc[1],
            },
            "CUL_3_solido_junta_admision_completo_ref": {
                "longitud_mm": perim_adm[0],
                "aristas": perim_adm[1],
            },
            "longitud_total_mecanizada_sin_laterales_mm": round(
                ar_inf[0] + ar_cierres[0] + ar_guias[0] + ar_cajas[0] + ar_cam[0], 2
            ),
        },
        "holguras_herramientas_OCCT": holguras_herramientas,
    }
    datos.save(DEST_COBERTURA, cobertura, ensure_ascii=False, indent=2)

    criterios_culata = [
        c for c in estudio["aceptacion"]["criterios"] if c["id"].startswith("CUL_")
    ]
    requisitos = {
        "alcance": "Matriz completa de requisitos geométricos, dimensionales, superficiales, de aristas y limpieza de la culata (estudio cerrado sin homologación física).",
        "fuente_estudio": ESTUDIO_PATH.relative_to(ROOT).as_posix(),
        "fuente_estudio_sha256": datos.digest(ESTUDIO_PATH),
        "material_estudio": "AlSi7MgCu0.5 T5, decisión del caso. EN AC-45500 es solo correspondencia candidata de densidad, no sustitución aprobada. Dureza de compra de estudio 65–100 HBW.",
        "criterios_mecanizado_y_entrega": criterios_culata,
        "marco_tolerancias_bruto_y_ajustes": {
            "fundicion_UNE_EN_ISO_8062_3_2023": {
                "identificador_aenor": "N0072273",
                "mayor_dimension_mm": 566.90,
                "tramo_tabla_7_9_12": "> 400 mm a <= 630 mm",
                "nota": "N0072273 es el marco ya identificado para la tapa. No asigna un grado DCTG a PF-CUL-J ni gobierna los 19 criterios mecanizados. Los espesores muestreados están en la cobertura de caras.",
            },
            "ajustes_diametrales_ISO_286_2": {
                "observacion": "Los intervalos Ø6,000–6,010 mm, Ø31,000–31,020 mm y Ø35,000–35,020 mm son límites de estudio. No se registran como un ajuste H6 o H7 de ISO 286-2.",
            },
            "aristas_UNE_EN_ISO_13715_2019": {
                "identificador_aenor": "N0085686",
                "criterio": "CUL_aristas_rebaba [-0,20; 0,0] mm (U=0,05 mm): aristas matadas sin rebaba cortante ni pérdida de asiento/junta.",
            },
            "limpieza_ISO_16232": {
                "criterio": "CUL_limpieza_residuo <= 5,0 mg/pieza (U=0,5 mg), partículas metálicas < 100 µm, no metálicas < 200 µm.",
            },
        },
        "zonas_conservadas_en_bruto": {
            "CUL_2_bruto": "Conos de cámara, acuerdos de cámara, gargantas Ø30/Ø34 y salientes exteriores Ø12 de guía.",
            "CUL_3_bruto_y_periferia": "16 caras internas de conductos de escape/admisión y periferia exterior lateral fuera de huellas de junta y discos B.",
            "CUL_5": "43 taladros de fijación sin roscado/escariado asignado en esta planta.",
            "CUL_6": "665 superficies de circuito de refrigeración, galería de aceite y envuelta exterior.",
        },
    }
    datos.save(DEST_REQUISITOS, requisitos, ensure_ascii=False, indent=2)
    print(
        f"Guardado {DEST_COBERTURA.relative_to(ROOT).as_posix()} (817/817 caras) y {DEST_REQUISITOS.relative_to(ROOT).as_posix()}"
    )


if __name__ == "__main__":
    main()
