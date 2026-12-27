"""Verifica cobertura 143/143 de caras, ligamentos, barrido 2D de junta y requisitos completos de la tapa.

Ejecutar con: scripts/uv.ps1 run --locked python scripts/definicion_piezas/registrar_cobertura_requisitos_tapa.py
"""

import math

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepClass import BRepClass_FaceExplorer, BRepClass_FClassifier
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.ElSLib import ElSLib
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Pnt2d, gp_Trsf
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_ON, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

import almacen_datos as datos
from _comun import ROOT
from _comun import area_cara_mm2 as _area_mm2
from _comun import cargar_solido_step as _cargar_solido
from calcular_ciclo_tapa import calcular as calcular_ciclo_tapa
from util_tap01 import ANGULO_CUNA_DEG

ENTREGA_STEP = ROOT / "data/cad/CAD - Piezas/Tapa Culata.step"
PREFORMA_STEP = ROOT / "data/cad/estudio/preforma-tapa-culata-estudio.step"
DEST_COBERTURA = ROOT / "data/definicion-piezas/resultados/cobertura-caras-tapa.json"
DEST_REQUISITOS = (
    ROOT / "data/definicion-piezas/resultados/requisitos-completos-tapa.json"
)

NORMAL_A = np.array(
    [
        0.0,
        math.sin(math.radians(ANGULO_CUNA_DEG)),
        math.cos(math.radians(ANGULO_CUNA_DEG)),
    ]
)
NORMAL_C = np.array(
    [
        0.0,
        -math.cos(math.radians(ANGULO_CUNA_DEG)),
        math.sin(math.radians(ANGULO_CUNA_DEG)),
    ]
)


def distancia_segmento_2d(p, a, b):
    """Distancia euclídea en 2D entre punto p y segmento a-b."""
    px, py = p
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    denom = vx * vx + vy * vy
    if denom == 0.0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / denom))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def distancia_a_trayectoria(segmentos):
    """Función que da la distancia en 2D de un punto al segmento más cercano."""
    inicio = np.array([a for a, _ in segmentos])
    vector = np.array([b for _, b in segmentos]) - inicio
    norma2 = (vector * vector).sum(axis=1)
    norma2[norma2 == 0.0] = 1.0  # Un segmento sin longitud es su punto inicial.

    def distancia(p):
        d = p - inicio
        t = np.clip((d * vector).sum(axis=1) / norma2, 0.0, 1.0)
        resto = d - t[:, None] * vector
        cuadrado = (resto * resto).sum(axis=1)
        # NumPy solo descarta los segmentos lejanos: el valor lo da la fórmula escalar.
        cercanos = np.flatnonzero(cuadrado <= cuadrado.min() + 1e-6)
        return min(distancia_segmento_2d(p, *segmentos[i]) for i in cercanos)

    return distancia


def _caras_junta(forma_maquina):
    """Caras planas de junta en N·x = 82,141 mm, marco máquina."""
    exp = TopExp_Explorer(forma_maquina, TopAbs_FACE)
    idx = 0
    while exp.More():
        f = TopoDS.Face(exp.Current())
        surf = BRepAdaptor_Surface(f)
        if surf.GetType() == GeomAbs_Plane:
            d = surf.Plane().Axis().Direction()
            nz = -d.Z() if f.Orientation() == TopAbs_REVERSED else d.Z()
            z = surf.Plane().Location().Z()
            if abs(nz + 1.0) < 1e-4 and abs(z - 82.141179) < 0.05:
                yield idx, f
        idx += 1
        exp.Next()


def _medir_ligamentos_y_cobertura(entrega):
    """Mide ligamentos de los 7 taladros Ø10 y cobertura 2D sobre las 9 caras de junta."""
    trsf = gp_Trsf()
    trsf.SetRotation(
        gp_Ax1(gp_Pnt(0.0, 0.0, 0.0), gp_Dir(1.0, 0.0, 0.0)),
        math.radians(ANGULO_CUNA_DEG),
    )
    forma_m = BRepBuilderAPI_Transform(entrega, trsf, True).Shape()

    caras = []
    exp = TopExp_Explorer(forma_m, TopAbs_FACE)
    while exp.More():
        caras.append(TopoDS.Face(exp.Current()))
        exp.Next()

    taladro_caras = []
    bordes_exteriores = []
    junta = {idx for idx, _ in _caras_junta(forma_m)}
    for idx, f in enumerate(caras):
        if idx in junta:
            continue
        surf = BRepAdaptor_Surface(f)
        if surf.GetType() == GeomAbs_Plane:
            d = surf.Plane().Axis().Direction()
            n = np.array([d.X(), d.Y(), d.Z()])
            if f.Orientation() == TopAbs_REVERSED:
                n = -n
            if abs(abs(n[0]) - 1.0) < 1e-3 or abs(abs(n[1]) - 1.0) < 1e-3:
                bordes_exteriores.append(f)
        elif surf.GetType() == GeomAbs_Cylinder:
            cyl = surf.Cylinder()
            if abs(cyl.Radius() - 5.0) < 0.05:
                taladro_caras.append((idx, f, cyl))

    # Ligamentos mínimos desde cada pared cilíndrica Ø10 hasta cualquier cara exterior lateral/frontal
    ligamentos = []
    centros_2d = []
    for idx, f_cyl, cyl in taladro_caras:
        loc = cyl.Location()
        centros_2d.append((idx, float(loc.X()), float(loc.Y())))
        dmin = min(
            float(BRepExtrema_DistShapeShape(f_cyl, f_ext).Value())
            for f_ext in bordes_exteriores
        )
        ligamentos.append(
            {
                "cara": f"F{idx:03d}",
                "centro_maquina_mm": [
                    round(float(loc.X()), 3),
                    round(float(loc.Y()), 3),
                ],
                "diametro_entrega_mm": round(2.0 * float(cyl.Radius()), 3),
                "ligamento_minimo_borde_exterior_mm": round(dmin, 3),
            }
        )

    dist_entre_ejes = [
        math.hypot(x1 - x2, y1 - y2)
        for i, (_, x1, y1) in enumerate(centros_2d)
        for _, x2, y2 in centros_2d[i + 1 :]
    ]

    # Cobertura BRep 2D con malla de 1,0 mm de paso en coordenadas de máquina
    ciclo = calcular_ciclo_tapa()
    segs_fase1 = list(ciclo["lineas_planeado_xy_mm"])
    cx, cy = ciclo["centro_arco_xy_mm"]
    rc = ciclo["radio_arco_mm"]
    for a in range(360):
        t0, t1 = math.radians(a), math.radians(a + 1)
        segs_fase1.append(
            (
                (cx + rc * math.cos(t0), cy + rc * math.sin(t0)),
                (cx + rc * math.cos(t1), cy + rc * math.sin(t1)),
            )
        )
    segs_fase1.append((ciclo["entrada_arco_xy_mm"], (cx, cy - rc)))
    return {
        "ligamentos_taladros": ligamentos,
        "separacion_minima_entre_taladros_mm": round(min(dist_entre_ejes), 3),
        "cobertura_malla_1mm": cobertura_junta(
            forma_m,
            segs_fase1,
            ciclo["segmento_tras_traslado_xy_mm"],
            ciclo["radio_cobertura_mm"],
        ),
    }


def cobertura_junta(entrega_maquina, segs_fase1, residual, radio):
    """Muestrea a 1 mm las 9 caras de junta y mide su cobertura por la fresa.

    ``entrega_maquina`` es la entrega ya girada +8° sobre X.
    """
    junta_caras = [f for _, f in _caras_junta(entrega_maquina)]
    distancia_fase1 = distancia_a_trayectoria(segs_fase1)
    total_pts = 0
    cub_f1 = 0
    cub_tot = 0
    max_d_f1 = 0.0
    max_d_tot = 0.0
    for f_j in junta_caras:
        box = Bnd_Box()
        BRepBndLib.Add_s(f_j, box)
        mn, mx = box.CornerMin(), box.CornerMax()
        xs = np.arange(mn.X() + 0.5, mx.X(), 1.0)
        ys = np.arange(mn.Y() + 0.5, mx.Y(), 1.0)
        plano = BRepAdaptor_Surface(f_j).Plane()
        explorador = BRepClass_FaceExplorer(f_j)
        clasificador = BRepClass_FClassifier()
        for x in xs:
            for y in ys:
                uv = ElSLib.Parameters_s(plano, gp_Pnt(float(x), float(y), 82.141179))
                clasificador.Perform(explorador, gp_Pnt2d(*uv), 1e-3)
                if clasificador.State() in (TopAbs_IN, TopAbs_ON):
                    total_pts += 1
                    p = (float(x), float(y))
                    d1 = distancia_fase1(p)
                    d2 = min(d1, distancia_segmento_2d(p, *residual))
                    max_d_f1 = max(max_d_f1, d1)
                    max_d_tot = max(max_d_tot, d2)
                    if d1 <= radio:
                        cub_f1 += 1
                    if d2 <= radio:
                        cub_tot += 1

    return {
        "puntos_muestreados_9_caras": total_pts,
        "cobertura_previa_a_traslado_JI2_pct": round(100.0 * cub_f1 / total_pts, 3),
        "distancia_maxima_previa_mm": round(max_d_f1, 3),
        "cobertura_total_con_JI2_pct": round(100.0 * cub_tot / total_pts, 3),
        "distancia_maxima_total_mm": round(max_d_tot, 3),
        "radio_cobertura_fresa_mm": radio,
        "margen_radial_residual_mm": round(radio - max_d_tot, 3),
    }


def main():
    """Clasifica las 143 caras F000–F142, mide ligamentos/cobertura y guarda requisitos completos de la tapa."""
    entrega = _cargar_solido(ENTREGA_STEP)
    _cargar_solido(PREFORMA_STEP)

    (
        junta_9,
        taladros_7,
        apoyo_a_2,
        frentes_x,
        laterales_ym,
        bovedas_7,
        conductos_14,
        otras,
    ) = ([], [], [], [], [], [], [], [])
    areas_junta = 0.0
    areas_apoyo_a = 0.0
    exp = TopExp_Explorer(entrega, TopAbs_FACE)
    idx = 0
    while exp.More():
        f = TopoDS.Face(exp.Current())
        surf = BRepAdaptor_Surface(f)
        tipo = surf.GetType()
        if tipo == GeomAbs_Plane:
            d = surf.Plane().Axis().Direction()
            n = np.array([d.X(), d.Y(), d.Z()])
            if f.Orientation() == TopAbs_REVERSED:
                n = -n
            loc = surf.Plane().Location()
            nd = float(np.dot(NORMAL_A, [loc.X(), loc.Y(), loc.Z()]))
            if (
                abs(float(np.dot(n, -NORMAL_A)) - 1.0) < 1e-4
                and abs(nd - 82.141179) < 0.05
            ):
                junta_9.append(idx)
                areas_junta += _area_mm2(f)
            elif (
                abs(float(np.dot(n, NORMAL_A)) - 1.0) < 1e-4
                and abs(nd - 92.141179) < 0.05
            ):
                apoyo_a_2.append(idx)
                areas_apoyo_a += _area_mm2(f)
            elif abs(abs(n[0]) - 1.0) < 1e-3:
                frentes_x.append(idx)
            elif abs(abs(float(np.dot(n, NORMAL_C))) - 1.0) < 1e-3:
                laterales_ym.append(idx)
            else:
                otras.append(idx)
        elif tipo == GeomAbs_Cylinder:
            rad = surf.Cylinder().Radius()
            if abs(rad - 5.0) < 0.05:
                taladros_7.append(idx)
            elif abs(rad - 5.5) < 0.05:
                conductos_14.append(idx)
            elif rad > 70.0:
                bovedas_7.append(idx)
            else:
                otras.append(idx)
        else:
            otras.append(idx)
        idx += 1
        exp.Next()

    if otras or idx != 143:
        raise RuntimeError(f"Partición incompleta: total={idx}, otras={otras}")

    subzonas = [
        (
            "TAP-1",
            "Plano de junta con culata (2 largueros F005/F142 + 7 puentes coplanarios N·x=82,141 mm)",
            "Plane",
            "Mecanizada (TAP-01 planeado RA200 Ø114, -1,5 mm)",
            junta_9,
        ),
        (
            "TAP-2",
            "7 taladros pasantes de fijación Ø7 -> Ø10 H11 (L=10,0 mm acabado / 11,5 mm bruto)",
            "Cylinder",
            "Mecanizada (TAP-01 mandrinado CoroBore, +1,5 mm radial)",
            taladros_7,
        ),
        (
            "TAP-3",
            "2 bandas traseras de apoyo datum A (N·x=92,141 mm; alojan A1, A2, A3 y contrapunto)",
            "Plane",
            "Conservada HPDC (referencia primaria A)",
            apoyo_a_2,
        ),
        (
            "TAP-4",
            "73 caras frontales longitudinales (±X) y nervios (incluye datum B1/B2 en F001/F007 y XB en F031)",
            "Plane",
            "Conservada HPDC (incluye datum B)",
            frentes_x,
        ),
        (
            "TAP-5",
            "31 caras laterales transversales (±ym; incluye datum C en F138 y apriete OC en F086)",
            "Plane",
            "Conservada HPDC (incluye datum C)",
            laterales_ym,
        ),
        (
            "TAP-6",
            "7 bóvedas cilíndricas (1×Ø180 F004 + 6×Ø160) y 14 conductos cilíndricos Ø11 mm",
            "Cylinder",
            "Conservada HPDC (sin función de inyector/sensor atribuida en esta fase)",
            bovedas_7 + conductos_14,
        ),
    ]
    asignadas = [i for *_, lst in subzonas for i in lst]
    if len(asignadas) != 143 or set(asignadas) != set(range(143)):
        raise RuntimeError("La partición F000–F142 contiene duplicados u omisiones")

    mediciones = _medir_ligamentos_y_cobertura(entrega)
    por_trat = {
        "Mecanizada": len(junta_9) + len(taladros_7),
        "Conservada HPDC": 143 - (len(junta_9) + len(taladros_7)),
    }

    cobertura = {
        "alcance": "Partición exhaustiva 143/143 caras F000–F142 de Tapa Culata.step, ligamentos de taladros y cobertura 2D BRep de junta.",
        "fuente_entrega": ENTREGA_STEP.relative_to(ROOT).as_posix(),
        "fuente_entrega_sha256": datos.digest(ENTREGA_STEP),
        "total_caras": 143,
        "conteo_superficies": {"Plane": 115, "Cylinder": 28, "Otras": 0},
        "recuento_por_tratamiento": por_trat,
        "area_junta_entrega_mm2": round(areas_junta, 2),
        "area_caras_A_mm2": round(areas_apoyo_a, 2),
        "subzonas": [
            {
                "familia": fam,
                "subzona": desc,
                "tipo_geometrico": tipo,
                "tratamiento": trat,
                "num_caras": len(lst),
                "caras": [f"F{i:03d}" for i in lst],
            }
            for fam, desc, tipo, trat, lst in subzonas
        ],
        **mediciones,
    }
    datos.save(DEST_COBERTURA, cobertura, ensure_ascii=False, indent=2)

    requisitos = {
        "alcance": "Requisitos nominales completos de estudio de la tapa de culata a 20 °C con cuotas U; hipótesis de planificación, no plano OEM.",
        "fuente_cobertura": DEST_COBERTURA.relative_to(ROOT).as_posix(),
        "fuente_cobertura_sha256": datos.digest(DEST_COBERTURA),
        "referencias": {
            "A": "Plano posterior bruto de brida F139/F140 en N·x = 92,141 mm (3 contactos A1, A2, A3)",
            "B": "Plano frontal bruto extremo −X F001/F007 en x = −355,025 mm (2 contactos B1, B2)",
            "C": "Plano lateral bruto transversal F138 de normal (0; −cos8°; sen8°) (1 contacto C)",
        },
        "regla_control": "Intervalo [L; H]: aceptar si L+U <= medida <= H-U. Máximo T: aceptar si medida+U <= T.",
        "criterios": [
            {
                "id": "TAP_taladros_diametro",
                "caras": [f"F{i:03d}" for i in taladros_7],
                "designacion": "Ø10 H11 (UNE-EN ISO 286-2, tramo >6..10 mm: +0,090 / 0,000 mm)",
                "unidad": "mm",
                "tipo": "intervalo",
                "limites": [10.000, 10.090],
                "U": 0.005,
                "nota": "Corrige el error histórico +0,15/0 mm que correspondía a IT12/H12 manteniendo los calibres H11.",
            },
            {
                "id": "TAP_taladros_posicion",
                "caras": [f"F{i:03d}" for i in taladros_7],
                "unidad": "mm",
                "tipo": "max",
                "limite": 0.20,
                "U": 0.02,
                "nota": "Localización diametral respecto a A|B|C (ISO 1101 / ISO 5459); auditoría CMM cada 20 piezas.",
            },
            {
                "id": "TAP_junta_planitud",
                "caras": [f"F{i:03d}" for i in junta_9],
                "unidad": "mm",
                "tipo": "max",
                "limite": 0.05,
                "U": 0.005,
                "nota": "Planitud global común sobre las 9 caras coplanarias de junta (incluye transición sin escalón en huella JI1).",
            },
            {
                "id": "TAP_junta_posicion",
                "caras": [f"F{i:03d}" for i in junta_9],
                "unidad": "mm",
                "tipo": "intervalo",
                "limites": [-0.10, 0.10],
                "U": 0.02,
                "nota": "Cota de plano mecanizado N·x = 82,141 ± 0,10 mm respecto a referencia A (espesor de brida 10,00 ± 0,10 mm).",
            },
            {
                "id": "TAP_junta_Ra",
                "caras": [f"F{i:03d}" for i in junta_9],
                "unidad": "um",
                "tipo": "max",
                "limite": 1.6,
                "U": 0.2,
                "nota": "Rugosidad Ra máxima en plano de junta (ISO 21920-1/-2/-3:2023) para estanqueidad con junta elastomérica.",
            },
            {
                "id": "TAP_taladros_Ra",
                "caras": [f"F{i:03d}" for i in taladros_7],
                "unidad": "um",
                "tipo": "max",
                "limite": 3.2,
                "U": 0.3,
                "nota": "Rugosidad Ra máxima en paredes mandrinadas (sujeta a validación de BUE de plaquita 1125 en AC-46000).",
            },
            {
                "id": "TAP_aristas_rebaba",
                "caras": [
                    "14 bocas de taladros",
                    "4.399,73 mm contorno exterior de junta",
                ],
                "unidad": "mm",
                "tipo": "intervalo",
                "limites": [-0.20, 0.0],
                "U": 0.05,
                "nota": "UNE-EN ISO 13715:2019; bordes sin rebaba desprendible ni rayado en cara de junta.",
            },
            {
                "id": "TAP_limpieza_residuo",
                "unidad": "mg/pieza",
                "tipo": "max",
                "limite": 3.0,
                "U": 0.3,
                "particula_metalica_max_um": 100.0,
                "particula_no_metalica_max_um": 200.0,
                "U_tamano_um": 10.0,
                "nota": "ISO 16232:2018; auditoría gravimétrica/granulométrica cada 300 piezas.",
            },
            {
                "id": "TAP_conservadas_HPDC",
                "caras": [
                    f"F{i:03d}"
                    for i in apoyo_a_2
                    + frentes_x
                    + laterales_ym
                    + bovedas_7
                    + conductos_14
                ],
                "unidad": "mm",
                "tipo": "referencia_iso_8062_3",
                "nota": "127 caras conservadas HPDC bajo tolerancias generales UNE-EN ISO 8062-3:2023 (DCTG 9 = 3,6 mm en >400..630 mm, GCTG 3 = 0,9 mm planitud, pared DCTG 10 = 2,2 mm).",
            },
        ],
    }
    datos.save(DEST_REQUISITOS, requisitos, ensure_ascii=False, indent=2)
    print(f"Guardado {DEST_COBERTURA.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DEST_REQUISITOS.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
