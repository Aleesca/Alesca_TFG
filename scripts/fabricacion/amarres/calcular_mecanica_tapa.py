"""Calcula fuerzas de corte, equilibrios, holguras B/XB, flecha OCCT y revisión estabilizada de la tapa.

Ejecutar con: scripts/uv.ps1 run --locked python scripts/fabricacion/amarres/calcular_mecanica_tapa.py
"""

import math

import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepClass import BRepClass_FaceClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pln, gp_Pnt, gp_Trsf
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_ON, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import almacen_datos as datos
from _comun import ENTREGA_TAPA, PREFORMA_TAPA, cargar_solido_step
from calcular_amarres_estudio import wrench
from util_tap01 import ANGULO_CUNA_DEG
from util_tap01 import brazos as brazos_util

ROOT = datos.ROOT
AMARRE_PATH = ROOT / "data/fabricacion/amarres-tapa-culata-2026-11-07.json"
ESTUDIO_PATH = ROOT / "data/fabricacion/estudio-fabricacion.json"
TOOLGUIDE_PATH = (
    ROOT
    / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json"
)
DEST = ROOT / "data/fabricacion/resultados/mecanica-tapa.json"

CS = math.cos(math.radians(ANGULO_CUNA_DEG))
SN = math.sin(math.radians(ANGULO_CUNA_DEG))
AREA_D12_MM2 = math.pi * 6.0**2


def _to_m_pt(p):
    """Transforma un punto CAD (mm) a coordenadas máquina (+8° alrededor de X)."""
    return np.array([p[0], p[1] * CS - p[2] * SN, p[1] * SN + p[2] * CS], dtype=float)


def _to_m_vec(v):
    """Transforma un vector CAD a coordenadas máquina (+8° alrededor de X)."""
    return np.array([v[0], v[1] * CS - v[2] * SN, v[1] * SN + v[2] * CS], dtype=float)


def _to_cad_pt(pm):
    """Transforma un punto en coordenadas máquina (-8° alrededor de X) a coordenadas CAD."""
    return [
        float(pm[0]),
        float(pm[1] * CS + pm[2] * SN),
        float(-pm[1] * SN + pm[2] * CS),
    ]


def _cargar_solido_maquina(ruta):
    """Carga un archivo STEP en mm y lo rota +8° alrededor de X al marco máquina."""
    tr = gp_Trsf()
    tr.SetRotation(
        gp_Ax1(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(1.0, 0.0, 0.0)),
        math.radians(ANGULO_CUNA_DEG),
    )
    return BRepBuilderAPI_Transform(cargar_solido_step(ruta), tr, True).Shape()


def _vol_cm3(forma):
    """Calcula el volumen BRep de una forma en cm³."""
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(forma, props, True, True, False)
    return float(props.Mass()) / 1000.0


def _fuerza_kienzle(ap_mm, fn_mm, kappa_deg, kc1, mc=0.25):
    """Calcula espesor de viruta hm, kc y fuerza tangencial Fc según modelo Kienzle."""
    hm = fn_mm * math.sin(math.radians(kappa_deg))
    kc = kc1 * (hm ** (-mc))
    fc = kc * ap_mm * fn_mm
    return {"hm_mm": round(hm, 4), "kc_N_mm2": round(kc, 1), "Fc_N": round(fc, 2)}


def _resolver_6gdl(apoyos_m, aprietes_m, punto_ext=None, fuerza_ext=None):
    """Resuelve las 6 reacciones unilaterales sin fricción (mu = 0)."""
    origen = np.mean([a["pm"] for a in apoyos_m], axis=0)
    matriz = np.column_stack([wrench(a["pm"], -a["nm"], origen) for a in apoyos_m])
    externo = sum(
        (wrench(c["pm"], -c["nm"] * c["fuerza_N"], origen) for c in aprietes_m),
        start=np.zeros(6),
    )
    if punto_ext is not None and fuerza_ext is not None:
        externo += wrench(
            np.asarray(punto_ext, dtype=float),
            np.asarray(fuerza_ext, dtype=float),
            origen,
        )
    reacciones = np.linalg.solve(matriz, -externo)
    return {a["nombre"]: round(float(r), 2) for a, r in zip(apoyos_m, reacciones, strict=True)}


def _normal_cara_plana(cara):
    """Devuelve la normal exterior unitaria de una cara plana BRep."""
    surf = BRepAdaptor_Surface(cara)
    d = surf.Plane().Axis().Direction()
    n = np.array([d.X(), d.Y(), d.Z()], dtype=float)
    if cara.Orientation() == TopAbs_REVERSED:
        n = -n
    return n


def _verificar_zapata_y_fresa(
    preforma_m,
    faces_pref,
    holes_pref,
    nombre,
    pm,
    nm,
    r_disco=6.0,
    r_zapata=10.0,
    l_zapata=30.0,
):
    """Comprueba contención de huella, no intrusión en preforma y holgura frente al cilindro de fresa R86,445 mm."""
    cara_ok = None
    for idx, f in faces_pref:
        s = BRepAdaptor_Surface(f)
        if s.GetType() != GeomAbs_Plane:
            continue
        n = _normal_cara_plana(f)
        if float(np.dot(n, nm)) < 0.999:
            continue
        loc = s.Plane().Location()
        dist = abs(float(np.dot(n, pm - np.array([loc.X(), loc.Y(), loc.Z()]))))
        if dist <= 0.05 and BRepClass_FaceClassifier(f, gp_Pnt(*map(float, pm)), 0.05).State() in (
            TopAbs_IN,
            TopAbs_ON,
        ):
            cara_ok = (idx, f)
            break
    if cara_ok is None:
        raise RuntimeError(f"La huella {nombre} no cae en cara plana válida: {pm}")
    idx_cara, f_obj = cara_ok
    eje = np.array([1.0, 0.0, 0.0]) if abs(nm[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    t1 = np.cross(nm, eje)
    t1 /= np.linalg.norm(t1)
    t2 = np.cross(nm, t1)
    for k in range(16):
        ang = k * math.pi / 8.0
        pt_b = pm + r_disco * (math.cos(ang) * t1 + math.sin(ang) * t2)
        st = BRepClass_FaceClassifier(f_obj, gp_Pnt(*map(float, pt_b)), 0.05).State()
        if st not in (TopAbs_IN, TopAbs_ON):
            raise RuntimeError(
                f"El disco Ø{2 * r_disco} mm de {nombre} sobresale de F{idx_cara:03d}"
            )

    zapata = BRepPrimAPI_MakeCylinder(
        gp_Ax2(gp_Pnt(*map(float, pm)), gp_Dir(*map(float, nm))), r_zapata, l_zapata
    ).Shape()
    com_pref = BRepAlgoAPI_Common(preforma_m, zapata)
    com_pref.Build()
    vol_pref = _vol_cm3(com_pref.Shape())

    # Cilindro envolvente del corte R245 (R_plaquitas = 86,445 mm) desde plano de corte zm = 82,141 mm hacia husillo (-Z)
    fresa_cyl = BRepPrimAPI_MakeCylinder(
        gp_Ax2(gp_Pnt(float(pm[0]), -59.605783, 82.141), gp_Dir(0.0, 0.0, -1.0)),
        86.445,
        22.141,
    ).Shape()
    com_fresa = BRepAlgoAPI_Common(zapata, fresa_cyl)
    com_fresa.Build()
    vol_fresa = _vol_cm3(com_fresa.Shape())

    d_hole = min(math.hypot(pm[0] - h[0], pm[1] - h[1]) for h in holes_pref)
    z_min_zapata = float(pm[2] - r_zapata)
    return {
        "nombre": nombre,
        "cara_preforma_idx": idx_cara,
        "punto_maquina_mm": [round(float(v), 3) for v in pm],
        "punto_cad_mm": [round(float(v), 3) for v in _to_cad_pt(pm)],
        "normal_maquina": [round(float(v), 4) for v in nm],
        "radio_huella_mm": r_disco,
        "radio_zapata_mm": r_zapata,
        "vol_interseccion_preforma_cm3": round(vol_pref, 6),
        "vol_interseccion_cilindro_fresa_cm3": round(vol_fresa, 6),
        "holgura_axial_al_plano_corte_82_141_mm": round(z_min_zapata - 82.141, 3),
        "distancia_minima_eje_taladro_mm": round(d_hole, 3),
    }


def _integrar_viga_occt(preforma_m, e_mpa, x_a3=-349.0, x_a2=173.0, x_cp=-83.52):
    """Calcula perfil OCCT de inercia I_bend_Z(x) y flecha Euler-Bernoulli con y sin contrapunto."""
    xs = np.linspace(x_a3, x_a2, 53)
    inercia_z = []
    areas = []
    for x in xs:
        pln = gp_Pln(gp_Pnt(float(x), 0.0, 0.0), gp_Dir(1.0, 0.0, 0.0))
        cara_sec = BRepBuilderAPI_MakeFace(pln, -500.0, 500.0, -500.0, 500.0).Face()
        sec = BRepAlgoAPI_Common(preforma_m, cara_sec)
        sec.Build()
        props = GProp_GProps()
        BRepGProp.SurfaceProperties_s(sec.Shape(), props)
        areas.append(float(props.Mass()))
        inercia_z.append(float(props.MatrixOfInertia().Value(2, 2)))

    i_min = min(inercia_z)
    i_mean = float(np.mean(inercia_z))
    l_vano = x_a2 - x_a3

    def _m_unit(x_val, x_load):
        a = x_load - x_a3
        b = x_a2 - x_load
        return (b / l_vano) * (x_val - x_a3) if x_val <= x_load else (a / l_vano) * (x_a2 - x_val)

    def _evaluar_carga(nombre_caso, x_load, fuerza_n):
        a = x_load - x_a3
        b = x_a2 - x_load
        delta_uni_mm = fuerza_n * (a**2) * (b**2) / (3.0 * e_mpa * i_min * l_vano)
        m_load = [_m_unit(xv, x_load) for xv in xs]
        m_cp = [_m_unit(xv, x_cp) for xv in xs]

        delta_var_mm = fuerza_n * float(
            np.trapezoid(
                [(m * m) / (e_mpa * iv) for m, iv in zip(m_load, inercia_z, strict=True)],
                xs,
            )
        )

        d_cf_uni = (fuerza_n / (e_mpa * i_min)) * float(
            np.trapezoid(
                [ml * mc for ml, mc in zip(m_load, m_cp, strict=True)],
                xs,
            )
        )
        d_cc_uni = (1.0 / (e_mpa * i_min)) * float(np.trapezoid([mc * mc for mc in m_cp], xs))
        r_cp_uni = d_cf_uni / d_cc_uni
        delta_cp_uni_mm = delta_uni_mm - r_cp_uni * (d_cf_uni / fuerza_n)

        d_cf_var = fuerza_n * float(
            np.trapezoid(
                [
                    ml * mc / (e_mpa * iv)
                    for ml, mc, iv in zip(m_load, m_cp, inercia_z, strict=True)
                ],
                xs,
            )
        )
        d_cc_var = float(
            np.trapezoid(
                [mc * mc / (e_mpa * iv) for mc, iv in zip(m_cp, inercia_z, strict=True)],
                xs,
            )
        )
        r_cp_var = d_cf_var / d_cc_var
        delta_cp_var_mm = delta_var_mm - r_cp_var * (d_cf_var / fuerza_n)

        max_span_cp_var_mm = 0.0
        for xq in xs:
            m_q = [_m_unit(xv, float(xq)) for xv in xs]
            wq = float(
                np.trapezoid(
                    [
                        (fuerza_n * ml - r_cp_var * mc) * mq / (e_mpa * iv)
                        for ml, mc, mq, iv in zip(m_load, m_cp, m_q, inercia_z, strict=True)
                    ],
                    xs,
                )
            )
            max_span_cp_var_mm = max(max_span_cp_var_mm, abs(wq))

        return {
            "caso": nombre_caso,
            "x_carga_mm": x_load,
            "fuerza_N": fuerza_n,
            "sin_contrapunto_Imin_um": round(delta_uni_mm * 1000.0, 2),
            "sin_contrapunto_EI_variable_um": round(delta_var_mm * 1000.0, 2),
            "con_contrapunto_reaccion_N_uni": round(r_cp_uni, 1),
            "con_contrapunto_reaccion_N_var": round(r_cp_var, 1),
            "con_contrapunto_flecha_en_carga_uni_um": round(delta_cp_uni_mm * 1000.0, 2),
            "con_contrapunto_flecha_en_carga_var_um": round(delta_cp_var_mm * 1000.0, 2),
            "con_contrapunto_flecha_max_vano_var_um": round(max_span_cp_var_mm * 1000.0, 2),
        }

    return {
        "vano_A3_A2_mm": l_vano,
        "secciones_occt_evaluadas": len(xs),
        "area_secciones_min_max_mm2": [round(min(areas), 1), round(max(areas), 1)],
        "I_bend_Z_min_mm4": round(i_min, 1),
        "I_bend_Z_media_mm4": round(i_mean, 1),
        "x_contrapunto_mm": x_cp,
        "casos": [
            _evaluar_carga("JI1", -114.1, 7500.0),
            _evaluar_carga("JI2", -9.7, 7500.0),
        ],
    }


def _voladizo(fuerza_n, l_mm, b_mm, h_mm, e_mpa=210_000.0, rp02_mpa=650.0):
    """Brazo rectangular en voladizo: momento, tensiones, flecha y factor."""
    momento_nmm = fuerza_n * l_mm
    sigma = momento_nmm / (b_mm * h_mm**2 / 6.0)
    tau = 1.5 * fuerza_n / (b_mm * h_mm)
    sigma_vm = math.hypot(sigma, math.sqrt(3.0) * tau)
    return {
        "momento_flector_Nm": round(momento_nmm / 1000.0, 2),
        "tension_flexion_MPa": round(sigma, 2),
        "tension_cortante_max_MPa": round(tau, 2),
        "tension_von_mises_MPa": round(sigma_vm, 2),
        "flecha_extremo_mm": round(fuerza_n * l_mm**3 / (3.0 * e_mpa * b_mm * h_mm**3 / 12.0), 3),
        "factor_seguridad_42CrMo4_650MPa": round(rp02_mpa / sigma_vm, 2),
    }


def _evaluar_brazos_util():
    """Los cinco brazos retráctiles del útil comprobado en 3D, con su fuerza nominal."""
    return [
        {
            "apriete": nombre,
            "fuerza_N": b["fuerza_n"],
            "seccion_brazo_mm": [b["ancho_mm"], b["espesor_mm"]],
            "voladizo_L_mm": round(b["voladizo_mm"], 2),
            "recorrido_retirada_min_mm": round(b["recorrido_minimo_mm"], 2),
        }
        | _voladizo(b["fuerza_n"], b["voladizo_mm"], b["ancho_mm"], b["espesor_mm"])
        for nombre, b in brazos_util().items()
    ]


def _evaluar_brazo_lateral_ji1(
    y_ji1_m=-50.969634,
    y_min_preforma_m=-102.375874,
    r_zapata_mm=6.0,
    r_fresa_dcx_mm=63.5,
    margen_mm=4.0,
    fuerza_n=7500.0,
):
    """Evalúa resistencia a flexión/cortante y flecha del brazo lateral de JI1 bajo 7.500 N.

    El cuerpo del actuador debe quedar detrás de la envolvente de la fresa en la pasada residual.
    """
    env_fresa = r_fresa_dcx_mm + margen_mm  # 67,5 mm desde el extremo de la pasada residual
    casos = []
    for nombre, r_excl, b_mm, h_mm, ext_residual_mm in (
        ("arco_abierto_73_5_b11_9_h20", 73.5, 11.9, 20.0, 0.0),
        ("arco_abierto_80_0_b24_h20_en_JI1", 80.0, 24.0, 20.0, 0.0),
        ("arco_abierto_80_0_b24_h20_ext10", 80.0, 24.0, 20.0, 10.0),
        ("arco_abierto_80_0_b24_h25_ext10_rapido_bajo", 80.0, 24.0, 25.0, 10.0),
    ):
        y_cuerpo_max = (y_ji1_m - ext_residual_mm) - env_fresa
        l_voladizo = y_ji1_m - y_cuerpo_max  # desde eje JI1 hasta cara del cuerpo del amarre
        retirada_min = (y_ji1_m + r_zapata_mm) - y_cuerpo_max
        ancho_max_geom = 2.0 * (r_excl - r_fresa_dcx_mm - margen_mm)
        casos.append(
            {
                "configuracion": nombre,
                "radio_exclusion_mm": r_excl,
                "ancho_maximo_geometrico_mm": round(ancho_max_geom, 2),
                "seccion_brazo_mm": [b_mm, h_mm],
                "extension_pasada_residual_tras_JI1_mm": ext_residual_mm,
                "y_max_cuerpo_actuador_mm": round(y_cuerpo_max, 3),
                "distancia_cuerpo_a_borde_preforma_mm": round(y_min_preforma_m - y_cuerpo_max, 3),
                "voladizo_L_mm": round(l_voladizo, 2),
                "recorrido_retirada_min_mm": round(retirada_min, 2),
                "compatible_plano_rapido_55_641_mm": h_mm <= 20.0,
            }
            | _voladizo(fuerza_n, l_voladizo, b_mm, h_mm)
        )
    return {
        "alcance": "Viga rectangular en voladizo de acero (E=210 GPa, Rp0,2=650 MPa de estudio para 42CrMo4 +QT) bajo 7.500 N en JI1.",
        "cierre_digital": "El brazo 24x20 mm con arco abierto R=80,0 mm (y cuerpo detrás de y<=-118,5..-128,5 mm) queda dentro de la envolvente axial de zapata (holgura 5,0 mm al plano rápido 55,641 mm) con SF=1,78..2,04 (2,77 con h=25 mm y plano rápido rebajado).",
        "hipotesis_util_constructivo": "Quedan para ingeniería constructiva del útil el cuerpo hidráulico/mecánico de retirada lineal >=73,5..83,5 mm, el enclavamiento secuencial JI2 antes de JI1, la rótula de la zapata Ø12, la fatiga del brazo y la simulación CAM continua con portafresa real.",
        "casos": casos,
    }


def main():
    """Ejecuta todos los cálculos mecánicos de estudio de la tapa de culata y los guarda en SQLite."""
    preforma_m = _cargar_solido_maquina(PREFORMA_TAPA)
    _cargar_solido_maquina(ENTREGA_TAPA)
    estudio = datos.load(ESTUDIO_PATH)
    amarre = datos.load(AMARRE_PATH)
    toolguide = datos.load(TOOLGUIDE_PATH)

    e_alu = float(estudio["materiales_hipotesis"]["aluminio"]["E_MPa"])

    # 1. Fuerzas de corte e inercia/flecha de barra CXS
    r245_tg = toolguide["operaciones"][1]["primera_recomendacion"]["condiciones_corte"]
    mc_r245 = float(r245_tg["par_corte_mc_Nm"])
    pc_r245 = float(r245_tg["potencia_corte_pc_kW"])
    fc_r245_tg = round(mc_r245 / 0.080, 2)

    pasadas_mandrinado = []
    for pid, d_fin, ap in [("P1", 8.0, 0.50), ("P2", 9.6, 0.80), ("P3", 10.0, 0.20)]:
        k700 = _fuerza_kienzle(ap, 0.05, 90.0, 700.0, 0.25)
        k800 = _fuerza_kienzle(ap, 0.05, 90.0, 800.0, 0.25)
        fp_max = 0.5 * k800["Fc_N"]
        i_bar = math.pi * (6.0**4) / 64.0
        # Vuelo L = 30 mm (CXS-06-06/08 030TC05 carburo integral E=580 GPa vs acero 210 GPa)
        delta_carb_fp = fp_max * (30.0**3) / (3.0 * 580_000.0 * i_bar)
        delta_carb_res = math.hypot(k800["Fc_N"], fp_max) * (30.0**3) / (3.0 * 580_000.0 * i_bar)
        delta_acero_fp = fp_max * (30.0**3) / (3.0 * 210_000.0 * i_bar)
        pasadas_mandrinado.append(
            {
                "pasada": pid,
                "diametro_objetivo_mm": d_fin,
                "ap_mm": ap,
                "fn_mm_rev": 0.05,
                "kienzle_kc1_700": k700,
                "kienzle_kc1_800": k800,
                "Fp_conservadora_0_5_Fc_max_N": round(fp_max, 2),
                "flecha_barra_L30_D6_carburo_580GPa_Fp_um": round(delta_carb_fp * 1000.0, 2),
                "flecha_barra_L30_D6_carburo_580GPa_resultante_um": round(
                    delta_carb_res * 1000.0, 2
                ),
                "flecha_barra_L30_D6_acero_210GPa_Fp_um": round(delta_acero_fp * 1000.0, 2),
            }
        )

    corte = {
        "hipotesis": "Grupo ISO N1.3.C.AG (AC-46000) sin fuerza medida en taller; Kienzle mc=0,25 con banda kc1=700..800 N/mm2 y lectura directa de pantalla ToolGuide para R245.",
        "planeado_R245": {
            "potencia_toolguide_kW": pc_r245,
            "par_toolguide_Nm": mc_r245,
            "Fc_tangencial_toolguide_N": fc_r245_tg,
            "hm_mm": float(r245_tg["espesor_viruta_hex_mm"]),
            "kienzle_kc1_700": _fuerza_kienzle(1.5, 0.2415, 45.0, 700.0, 0.25),
            "kienzle_kc1_800": _fuerza_kienzle(1.5, 0.2415, 45.0, 800.0, 0.25),
        },
        "mandrinado_CXS": pasadas_mandrinado,
    }

    # 2. Preparar apoyos y aprietes en coordenadas máquina (base revisada con JA2)
    apoyos = amarre["apoyos"]
    aprietes_tal = [dict(a) for a in amarre["aprietes_taladros"]]
    next(a for a in aprietes_tal if a["nombre"] == "JA2")["punto_mm"] = [
        160.0,
        -43.24166081343789,
        87.51090529048092,
    ]

    def _m_items(lst):
        return [
            {
                **it,
                "pm": _to_m_pt(it["punto_mm"]),
                "nm": _to_m_vec(it["normal_exterior"]),
            }
            for it in lst
        ]

    apoyos_m = _m_items(apoyos)
    aprietes_tal_m = _m_items(aprietes_tal)
    ji_m = _m_items(amarre["aprietes_junta_trasladados"])
    sin_ja_m = [a for a in aprietes_tal_m if not a["nombre"].startswith("JA")]

    # Equilibrio bajo mandrinado P2 (Fc=67,67 N, Ff=20,30 N) y planeado R245 (Fc=1116,25 N) con mu=0
    r_mandrinado_peor = min(
        min(_resolver_6gdl(apoyos_m, aprietes_tal_m, [179.375, -80.376, 82.141], fvec).values())
        for fvec in (
            [67.67, 0.0, 20.3],
            [-67.67, 0.0, 20.3],
            [0.0, 67.67, 20.3],
            [0.0, -67.67, 20.3],
        )
    )

    r_fresado_neg_y = _resolver_6gdl(
        apoyos_m,
        [ji_m[0], *sin_ja_m],
        [-435.0, 115.61, 82.141],
        [0.0, -fc_r245_tg, 0.0],
    )
    r_fresado_pos_y = _resolver_6gdl(
        apoyos_m, [ji_m[0], *sin_ja_m], [-435.0, -59.61, 82.141], [0.0, fc_r245_tg, 0.0]
    )

    despegue_b = min(r[b] for r in (r_fresado_neg_y, r_fresado_pos_y) for b in ("B1", "B2"))
    fc_txt = f"{fc_r245_tg:,.2f}".translate(str.maketrans(",.", ".,"))
    despegue_txt = f"{despegue_b:.1f}".replace(".", ",").replace("-", "−")

    # Salida de 1,5° (nota general BDG/VDD) en paredes laterales conservadas (B, XB, C, OC):
    # la pared engrosa hacia la junta (-Z_m), inclinando la normal exterior +1,5° hacia +Z_m;
    # se comprueba también el signo opuesto (-1,5°) por sensibilidad.
    salida_1_5_deg = {}
    for etiqueta, ang_deg in (
        ("engrosa_hacia_junta_pos1_5deg", 1.5),
        ("signo_opuesto_neg1_5deg", -1.5),
    ):
        ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        inclinar = lambda v, c=ca, s=sa: np.array([c * v[0], c * v[1], c * v[2] + s], dtype=float)
        ap_inc = [
            {**a, "nm": inclinar(a["nm"]) if a["nombre"] in ("B1", "B2", "C") else a["nm"]}
            for a in apoyos_m
        ]
        apr_tal_inc = [
            {
                **c,
                "nm": inclinar(c["nm"]) if c["nombre"] in ("XB1", "XB2", "OC") else c["nm"],
            }
            for c in aprietes_tal_m
        ]
        sin_ja_inc = [c for c in apr_tal_inc if not c["nombre"].startswith("JA")]
        r_tal = _resolver_6gdl(ap_inc, apr_tal_inc)
        r_junta_1 = _resolver_6gdl(ap_inc, [ji_m[0], *sin_ja_inc])
        r_junta_2 = _resolver_6gdl(ap_inc, [ji_m[1], *sin_ja_inc])
        r_mand_corte = min(
            min(_resolver_6gdl(ap_inc, apr_tal_inc, [179.375, -80.376, 82.141], fvec).values())
            for fvec in (
                [67.67, 0.0, 20.3],
                [-67.67, 0.0, 20.3],
                [0.0, 67.67, 20.3],
                [0.0, -67.67, 20.3],
            )
        )
        r_plan_neg_y = _resolver_6gdl(
            ap_inc, [ji_m[0], *sin_ja_inc], [-435.0, 115.61, 82.141], [0.0, -fc_r245_tg, 0.0]
        )
        r_plan_pos_y = _resolver_6gdl(
            ap_inc, [ji_m[0], *sin_ja_inc], [-435.0, -59.61, 82.141], [0.0, fc_r245_tg, 0.0]
        )
        salida_1_5_deg[etiqueta] = {
            "precarga_mandrinado_min_N": round(min(r_tal.values()), 2),
            "precarga_mandrinado_reacciones_N": r_tal,
            "precarga_junta_JI1_min_N": round(min(r_junta_1.values()), 2),
            "precarga_junta_JI2_min_N": round(min(r_junta_2.values()), 2),
            "mandrinado_P2_con_corte_min_N": round(r_mand_corte, 2),
            "planeado_sin_friccion_R245_min_N": round(
                min(min(r_plan_neg_y.values()), min(r_plan_pos_y.values())), 2
            ),
            "todos_apoyos_positivos_en_precarga_y_mandrinado": (
                min(r_tal.values()) > 0.0
                and min(r_junta_1.values()) > 0.0
                and min(r_junta_2.values()) > 0.0
                and r_mand_corte > 0.0
            ),
            "nota": "En planeado sin rozamiento (mu = 0), B1/B2 despegan de forma equivalente a las caras rectas y el cierre sigue dependiendo de la fricción de Coulomb.",
        }

    # Fricción de Coulomb en par Z (A + JI = 15.000 N) y global (ABC + aprietes = 31.000 N incluyendo ambos lados B/XB, C/OC, A/JI)
    normal_z_total = 2.0 * 7500.0
    normal_global_caras = 2.0 * (7500.0 + 6000.0 + 2000.0)
    friccion = {
        "fuerza_tangencial_corte_R245_N": fc_r245_tg,
        "normal_par_Z_A_mas_JI_N": normal_z_total,
        "normal_total_todas_caras_N": normal_global_caras,
        "capacidad_friccion_Z_mu_015_N": round(0.15 * normal_z_total, 1),
        "SF_friccion_Z_mu_015": round((0.15 * normal_z_total) / fc_r245_tg, 2),
        "capacidad_friccion_Z_mu_025_N": round(0.25 * normal_z_total, 1),
        "SF_friccion_Z_mu_025": round((0.25 * normal_z_total) / fc_r245_tg, 2),
        "nota": f"Sin rozamiento (mu = 0), un corte tangencial de {fc_txt} N en ±Y a x = −435 mm descarga B1 o B2 hasta {despegue_txt} N; con fricción seca/húmeda mu = 0,15..0,25 sobre los 15.000 N del par Z se dispone de SF = 2,02..3,36, además de requerirse secuencia solapada (JI1+JI2 o auxiliar) para no perder A durante el traslado.",
    }

    # 3. Verificación geométrica OCCT de zapatas base vs revisión estabilizada
    faces_pref = []
    exp = TopExp_Explorer(preforma_m, TopAbs_FACE)
    while exp.More():
        faces_pref.append((len(faces_pref), TopoDS.Face(exp.Current())))
        exp.Next()

    holes_pref = []
    for _, f in faces_pref:
        s = BRepAdaptor_Surface(f)
        if s.GetType() == GeomAbs_Cylinder and abs(s.Cylinder().Radius() - 3.5) < 0.1:
            loc = s.Cylinder().Location()
            holes_pref.append((float(loc.X()), float(loc.Y())))

    zapatas_base = [
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B1_base_D12",
            np.array([-355.024609, -28.648214, 88.877893]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            6.0,
            20.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B1_base_D20",
            np.array([-355.024609, -28.648214, 88.877893]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B2_base_D12",
            np.array([-355.024609, 97.623819, 88.641179]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            6.0,
            20.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B2_base_D20",
            np.array([-355.024609, 97.623819, 88.641179]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
    ]

    zapatas_rev = [
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B1_rev",
            np.array([-355.024609, -28.648214, 104.0]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "XB1_rev",
            np.array([191.875391, -28.648214, 104.0]),
            np.array([1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "B2_rev",
            np.array([-355.024609, 80.0, 102.0]),
            np.array([-1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "XB2_rev",
            np.array([191.875391, 80.0, 102.0]),
            np.array([1.0, 0.0, 0.0]),
            6.0,
            10.0,
            30.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "CP1_F139",
            np.array([-83.52, -67.25, 92.141179]),
            np.array([0.0, 0.0, 1.0]),
            6.0,
            6.0,
            20.0,
        ),
        _verificar_zapata_y_fresa(
            preforma_m,
            faces_pref,
            holes_pref,
            "CP2_F140",
            np.array([-83.52, 112.50, 92.141179]),
            np.array([0.0, 0.0, 1.0]),
            6.0,
            6.0,
            20.0,
        ),
    ]

    # 4. Flexión elástica OCCT y contrapuntos en F139/F140
    flexion = _integrar_viga_occt(preforma_m, e_alu)
    r_cp_max = max(c["con_contrapunto_reaccion_N_var"] for c in flexion["casos"])
    presion_cp_1_apoyo = round(r_cp_max / AREA_D12_MM2, 2)
    presion_cp_2_apoyos = round((r_cp_max / 2.0) / AREA_D12_MM2, 2)

    payload = {
        "alcance": "Estudio mecánico sin medición experimental de la tapa de culata: fuerzas de corte (N1.3.C.AG/ToolGuide), equilibrio 6-GDL con y sin fricción, holguras reales de zapatas B/XB y flexión elástica OCCT con rediseño estabilizado.",
        "corte_y_barra": corte,
        "equilibrio_base_auditado": {
            "precarga_mandrinado_min_N": round(
                min(_resolver_6gdl(apoyos_m, aprietes_tal_m).values()), 2
            ),
            "mandrinado_P2_con_corte_min_reaccion_N": round(r_mandrinado_peor, 2),
            "planeado_sin_friccion_Fc_negY_x_m435_reacciones_N": r_fresado_neg_y,
            "planeado_sin_friccion_Fc_posY_x_m435_reacciones_N": r_fresado_pos_y,
            "despegue_mu_0_identificado": f"B1 o B2 ({despegue_txt} N) bajo Fc={fc_txt} N en ±Y a x=-435 mm sin rozamiento; además sin_apriete_de_junta libera A si JI1 se suelta antes de cerrar JI2 o un auxiliar.",
            "friccion_coulomb": friccion,
            "salida_caras_conservadas_1_5_deg": salida_1_5_deg,
            "zapatas_base_occt": zapatas_base,
        },
        "flexion_y_rediseno_estabilizado": {
            "modelo_elasticidad": "Secciones transversales OCCT de preforma-tapa-culata-estudio.step (53 planos X=-349..173 mm) con E=70.000 MPa (estudio-fabricacion.json); viga continua Euler-Bernoulli.",
            "flexion_occt": flexion,
            "revision_estabilizada": {
                "descripcion": "Desplazamiento axial de B1/XB1 a zm=104,0 mm (ym=-28,648) y B2/XB2 a ym=80,0, zm=102,0 mm con holgura >=9,859 mm incluso para zapata D20x30 mm, más dos contrapuntos autoblocantes Ø12 mm (CP1 en F139 y CP2 en F140 a xm=-83,52 mm) antes de cerrar JI1/JI2.",
                "zapatas_revisadas_occt": zapatas_rev,
                "presion_contacto_contrapunto_D12_1_apoyo_MPa": presion_cp_1_apoyo,
                "presion_contacto_contrapunto_D12_2_apoyos_MPa": presion_cp_2_apoyos,
                "limite_compresion_estudio_MPa": 80.0,
                "cota_planitud_global_mm": 0.050,
            },
        },
        "brazo_lateral_JI1": _evaluar_brazo_lateral_ji1(),
        "brazos_util_3d": _evaluar_brazos_util(),
    }
    datos.save(DEST, payload)
    print(f"Guardado {DEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
