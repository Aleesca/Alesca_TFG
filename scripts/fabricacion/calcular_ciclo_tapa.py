"""Trayectoria funcional de estudio; no programa NC ni simulación de conjunto."""

import math
from itertools import pairwise

import almacen_datos as datos
from _comun import ROOT

TOOLGUIDE = (
    ROOT
    / "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json"
)
# CoroMill 200 RA200-114R38-13M con 10 plaquitas redondas RCKT 13 04 00-WM H10F.
DC_MM, DCX_MM, PLAQUITAS = 114.3, 127.0, 10
AP_MM = 1.5
# Zapata Ø12 de JI1 y margen radial de 4 mm entre envolvente y zapata.
RADIO_ZAPATA_MM, MARGEN_ZAPATA_MM = 6.0, 4.0
# Ordenadas de las pasadas elegidas para cubrir la junta con el radio DC/2.
PASADAS_Y_MM = (-50.0, 0.0, 115.0)
# Cotas Z de la punta: plano rápido, inicio y fin del avance de mandrinado y junta acabada.
PLANO_RAPIDO, MANDRINADO_Z, PLANO_CORTE = 55.641, (80.141, 92.641), 82.141
RAPIDO_MM_MIN = 40000.0
# Último tramo de bajada de la fresa, a avance. Lo cubre la reserva dinámica del ciclo.
ENTRADA_AVANCE_MM = 2.0
DIAMETROS_MANDRINADO_MM = (8, 9.6, 10)


def distancia(a, b):
    """Mide la longitud recta entre dos puntos de trayectoria."""
    return math.dist(a, b)


def avance_mandrinado(d):
    """Avance en mm/min a 200 m/min y 0,05 mm/rev."""
    return (200000 / (math.pi * d)) * 0.05


def corte_planeado():
    """Condiciones de la fresa Ø114 con el espesor de viruta y la vc de ToolGuide para la R245."""
    toolguide = datos.load(TOOLGUIDE)["operaciones"][1]
    r245 = toolguide["primera_recomendacion"]
    tg = r245["condiciones_corte"]
    vc = math.pi * r245["diametro_corte_dc_mm"] * tg["n_rpm"] / 1000
    ic = DCX_MM - DC_MM
    dcap = DC_MM + math.sqrt(ic**2 - (ic - 2 * AP_MM) ** 2)
    adelgazamiento = math.sqrt(4 * AP_MM / ic - (2 * AP_MM / ic) ** 2)
    fz = tg["espesor_viruta_hex_mm"] / adelgazamiento
    n = vc * 1000 / (math.pi * dcap)
    vf = fz * PLAQUITAS * n
    # Misma relación ae/D y energía específica que la pantalla de ToolGuide.
    ae = tg["ae_mm"] / r245["diametro_corte_dc_mm"] * dcap
    q = ae * AP_MM * vf / 1000
    potencia = tg["potencia_corte_pc_kW"] * q / tg["tasa_arranque_Q_cm3_min"]
    par = potencia * 1000 / (2 * math.pi * n / 60)
    return {
        "fresa": "RA200-114R38-13M",
        "dc_mm": DC_MM,
        "dcx_mm": DCX_MM,
        "ic_mm": ic,
        "plaquitas": PLAQUITAS,
        "ap_mm": AP_MM,
        "dcap_mm": dcap,
        "vc_m_min": vc,
        "hex_mm": tg["espesor_viruta_hex_mm"],
        "fz_mm": fz,
        "n_rpm": n,
        "vf_mm_min": vf,
        "ae_mm": ae,
        "q_cm3_min": q,
        "potencia_kw": potencia,
        "par_nm": par,
        "fuerza_tangencial_n": par / (dcap / 2000),
    }


def calcular():
    """Presupuesta el ciclo de tapa a partir de trayectorias y maniobras supuestas."""
    corte = corte_planeado()
    # Coordenadas de ejes medidas en Fusion, proyectadas en el plano de junta.
    ejes = [
        (179.375391, -80.375874),
        (179.375391, 125.624126),
        (-83.524609, 125.624126),
        (-83.524609, -80.375874),
        (-320.024609, -92.375874),
        (-320.024609, 157.624126),
        (-365.024609, 157.624126),
    ]
    j1 = (-114.1, -50.969634)
    j2 = (-9.7, -45.314900)
    radio_cobertura = DC_MM / 2
    radio_exclusion = DCX_MM / 2 + RADIO_ZAPATA_MM + MARGEN_ZAPATA_MM
    # Entradas y salidas fuera del material, con las abscisas de la trayectoria anterior.
    x_inicio, x_fin = -455.024609, 271.875391
    lineas = []
    for y in PASADAS_Y_MM:
        if abs(y - j1[1]) < radio_exclusion:
            dx = math.sqrt(radio_exclusion**2 - (y - j1[1]) ** 2)
            lineas += [((x_inicio, y), (j1[0] - dx, y)), ((j1[0] + dx, y), (x_fin, y))]
        else:
            lineas.append(((x_inicio, y), (x_fin, y)))
    entrada_arco = (j1[0], -187.375874)
    sur_arco = (j1[0], j1[1] - radio_exclusion)
    separacion = distancia(j1, j2)
    ux, uy = (j2[0] - j1[0]) / separacion, (j2[1] - j1[1]) / separacion
    huella = (
        (j1[0] - 320 * uy, j1[1] + 320 * ux),
        (j1[0] + 320 * uy, j1[1] - 320 * ux),
    )
    largo_taladros = sum(distancia(a, b) for a, b in pairwise(ejes))
    largo_avance = (
        sum(distancia(a, b) for a, b in lineas)
        + 2 * math.pi * radio_exclusion
        + 2 * distancia(entrada_arco, sur_arco)
        + distancia(*huella)
    )
    # Cada recorrido parte y vuelve al punto de acceso/cambio P=(0,0,0).
    # Es una hipótesis funcional que se debe trasladar al sistema real de máquina.
    p = (0, 0, 0)
    rapido_taladros = 3 * largo_taladros + 21 * (24.5 + 37.0)
    for inicio, fin in ((ejes[0], ejes[-1]), (ejes[-1], ejes[0]), (ejes[0], ejes[-1])):
        rapido_taladros += distancia(p, (*inicio, PLANO_RAPIDO)) + distancia(
            (*fin, PLANO_RAPIDO), p
        )
    recorridos = lineas + [(entrada_arco, entrada_arco), huella]
    rapido_fresa = sum(
        distancia(p, (*a, PLANO_RAPIDO))
        + distancia((*b, PLANO_RAPIDO), p)
        + 2 * (PLANO_CORTE - PLANO_RAPIDO)
        for a, b in recorridos
    )
    bloques = {
        "manual_seis_intervenciones_originales": 180.0,
        "ajuste_a_9_6": 30.0,
        "cambio_a_fresa": 30.0,
        "retorno_barra_y_reglaje_a_8": 60.0,
        "verificacion_referencias_manual": 24.0,
        "mandrinado": sum(7 * 12.5 / avance_mandrinado(d) * 60 for d in DIAMETROS_MANDRINADO_MM),
        "avance_planeado": largo_avance / corte["vf_mm_min"] * 60,
        "rapidos_incluido_punto_acceso": (rapido_taladros + rapido_fresa) / RAPIDO_MM_MIN * 60,
        "reserva_aceleracion_y_husillo": 25.0,
    }
    return {
        "estado": "ciclo_preliminar_condicionado_a_envolventes_y_validacion",
        "bloques_s": bloques,
        "ciclo_s": sum(bloques.values()),
        "manual_s": sum(
            v
            for k, v in bloques.items()
            if k
            in (
                "manual_seis_intervenciones_originales",
                "ajuste_a_9_6",
                "cambio_a_fresa",
                "retorno_barra_y_reglaje_a_8",
                "verificacion_referencias_manual",
            )
        ),
        "ejes_xy_mm": ejes,
        "longitud_ruta_abierta_mm": largo_taladros,
        "corte_planeado": corte,
        "radio_cobertura_mm": radio_cobertura,
        "lineas_planeado_xy_mm": lineas,
        "centro_arco_xy_mm": j1,
        "radio_arco_mm": radio_exclusion,
        "entrada_arco_xy_mm": entrada_arco,
        "segmento_tras_traslado_xy_mm": huella,
        "longitud_avance_planeado_mm": largo_avance,
        "longitud_rapida_mm": rapido_taladros + rapido_fresa,
        "holgura_ideal_fresa_zapata_mm": radio_exclusion - DCX_MM / 2 - RADIO_ZAPATA_MM,
        "separacion_JI1_JI2_mm": separacion,
        "condiciones": [
            "Fresa RA200-114R38-13M de catálogo: cobertura a DC/2 y exclusión de JI1 con DCX/2, zapata R6 y margen 4 mm. El residual geométrico es el disco interior al arco y se barre tras el traslado.",
            "Tras traslado, segmento perpendicular a JI1-JI2; distancia mínima a JI2=104.553 mm. Entradas desde fuera de la caja material; no se propone penetración axial en metal.",
            "vc y espesor de viruta de la recomendación ToolGuide para la R245, sin valores Sandvik de inicio para RCKT 13 04 en ISO N. Sin modelo 3D de la fresa: no se han comprobado cuerpo, portafresa ni barrido continuo.",
            "JA2 se revisa a (160,-55) en el plano de junta para no exigir el estrecho frontal Ø18.6 del contacto anterior. Envolvente del cabezal supuesta Ø40, pendiente de contrastar con modelo real.",
            "Rápido 40 m/min, intervenciones de 30 s, verificación manual 24 s y reserva dinámica/husillo 25 s son hipótesis, no datos medidos.",
            "Punto de acceso/cambio hipotético P=(0,0,0); plano rápido z55.641; z de avance taladros 80.141 a92.641. Palpado manual incluido, no sonda en husillo sin presupuestar cambio.",
            "Cálculo con un solo cabezal y reglajes por pieza; no adopta la variante de cuatro conjuntos preajustados.",
        ],
    }


def calcular_arco_abierto(
    radio_exclusion_mm=80.0, extension_tras_ji1_mm=10.0, avance_residual_desde_y_mm=85.0
):
    """Recalcula el ciclo de tapa con semicircunferencia superior (0..180°) compatible con brazo lateral en JI1.

    Elimina la entrada por -Y y acorta la pasada residual perpendicular para dejar el cuerpo de JI1 fuera de la fresa.
    """
    base = calcular()
    corte = base["corte_planeado"]
    ejes = base["ejes_xy_mm"]
    j1 = tuple(base["centro_arco_xy_mm"])
    j2 = (-9.7, -45.314900)
    sep = distancia(j1, j2)
    ux, uy = (j2[0] - j1[0]) / sep, (j2[1] - j1[1]) / sep
    x_inicio, x_fin = -455.024609, 271.875391
    lineas = []
    for y in PASADAS_Y_MM:
        if abs(y - j1[1]) < radio_exclusion_mm:
            dx = math.sqrt(radio_exclusion_mm**2 - (y - j1[1]) ** 2)
            # Las dos entran desde fuera: el rápido de bajada no toca la reserva.
            lineas += [((x_inicio, y), (j1[0] - dx, y)), ((x_fin, y), (j1[0] + dx, y))]
        else:
            lineas.append(((x_inicio, y), (x_fin, y)))
    huella = (
        (j1[0] - avance_residual_desde_y_mm * uy, j1[1] + avance_residual_desde_y_mm * ux),
        (j1[0] + extension_tras_ji1_mm * uy, j1[1] - extension_tras_ji1_mm * ux),
    )
    largo_avance = (
        sum(distancia(a, b) for a, b in lineas) + math.pi * radio_exclusion_mm + distancia(*huella)
    )
    p = (0, 0, 0)
    largo_taladros = base["longitud_ruta_abierta_mm"]
    rapido_taladros = 3 * largo_taladros + 21 * (24.5 + 37.0)
    for inicio, fin in ((ejes[0], ejes[-1]), (ejes[-1], ejes[0]), (ejes[0], ejes[-1])):
        rapido_taladros += distancia(p, (*inicio, PLANO_RAPIDO)) + distancia(
            (*fin, PLANO_RAPIDO), p
        )
    arco_ini = (j1[0] + radio_exclusion_mm, j1[1])
    arco_fin = (j1[0] - radio_exclusion_mm, j1[1])
    recorridos = lineas + [(arco_ini, arco_fin), huella]
    rapido_fresa = sum(
        distancia(p, (*a, PLANO_RAPIDO))
        + distancia((*b, PLANO_RAPIDO), p)
        + 2 * (PLANO_CORTE - PLANO_RAPIDO)
        for a, b in recorridos
    )
    bloques = dict(base["bloques_s"])
    bloques["avance_planeado"] = largo_avance / corte["vf_mm_min"] * 60
    bloques["rapidos_incluido_punto_acceso"] = (rapido_taladros + rapido_fresa) / RAPIDO_MM_MIN * 60
    ciclo_e0 = sum(bloques.values())
    ciclo_e1 = round(ciclo_e0 - 180.0 + 48.0, 3)
    manual_e1 = round(base["manual_s"] - 180.0, 3)
    return {
        "estado": "trayectoria_arco_abierto_compatible_brazo_JI1",
        "radio_arco_mm": radio_exclusion_mm,
        "angulo_arco_deg": [0, 180],
        "extension_residual_tras_ji1_mm": extension_tras_ji1_mm,
        "ancho_maximo_brazo_JI1_teorico_mm": round(
            2 * (radio_exclusion_mm - DCX_MM / 2 - MARGEN_ZAPATA_MM), 2
        ),
        "lineas_planeado_xy_mm": lineas,
        "segmento_tras_traslado_xy_mm": huella,
        "longitud_avance_planeado_mm": round(largo_avance, 3),
        "longitud_rapida_mm": round(rapido_taladros + rapido_fresa, 3),
        "bloques_s": bloques,
        "ciclo_e0_s": round(ciclo_e0, 3),
        "ciclo_e1_s": ciclo_e1,
        "manual_e1_s": manual_e1,
    }


def recorrido_tap01():
    """Movimientos de cada fase desde P, como ``(x, y, z, avance)`` y, en el arco, su centro.

    El avance es nulo en rápido. La longitud total es la que presupuesta el ciclo.
    """
    base, arco = calcular(), calcular_arco_abierto()
    vf = base["corte_planeado"]["vf_mm_min"]
    p = (0.0, 0.0, 0.0, 0.0)

    def mandrinar(ejes, avance):
        z0, z1 = MANDRINADO_Z
        pasos = [((x, y, PLANO_RAPIDO, 0.0), (x, y, z0, 0.0), (x, y, z1, avance)) for x, y in ejes]
        return [m for (alto, *corte) in pasos for m in (alto, *corte, alto)] + [p]

    def planear(a, b, centro=()):
        return [
            (*a, PLANO_RAPIDO, 0.0),
            (*a, PLANO_CORTE - ENTRADA_AVANCE_MM, 0.0),
            (*a, PLANO_CORTE, vf),
            (*b, PLANO_CORTE, vf, *centro),
            (*b, PLANO_RAPIDO, 0.0),
            p,
        ]

    ejes = base["ejes_xy_mm"]
    fases = {
        f"mandrinado_{d:g}": mandrinar(orden, avance_mandrinado(d))
        for d, orden in zip(DIAMETROS_MANDRINADO_MM, (ejes, ejes[::-1], ejes), strict=True)
    }
    j1, radio = base["centro_arco_xy_mm"], arco["radio_arco_mm"]
    fases["planeado_con_JI1"] = [
        m for a, b in arco["lineas_planeado_xy_mm"] for m in planear(a, b)
    ] + planear((j1[0] + radio, j1[1]), (j1[0] - radio, j1[1]), j1)
    fases["planeado_residual_con_JI2"] = planear(*arco["segmento_tras_traslado_xy_mm"])
    return fases
