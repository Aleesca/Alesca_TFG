"""Estima el CAPEX y amortización lineal (LIS) de maquinaria CNC general (Bloque 4.2a) y el censo eléctrico inicial (Bloque 3) para V300000."""

from fractions import Fraction
from itertools import combinations
from math import hypot, pi

import almacen_datos as datos
import distribucion_elegida

ROOT = datos.ROOT
ENCAJE_COMERCIAL = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DIMENSIONADO = ROOT / "data/fabricacion/resultados/dimensionado-plantilla.json"
DESTINO = ROOT / "data/costes/resultados/costes-maquinaria-cnc-v300000.json"
DESTINO_CENSO = ROOT / "data/costes/resultados/censo-electrico-v300000.json"

FECHA_CONSULTA = "2026-12-07"
DIAS_LABORABLES_ANO, TURNOS_DIA, HORAS_TURNO = 235, 3, 8.0

# Tarifas EUR vivas (HTTP 200, 2026-12-07), adoptadas como base neta B2B sin IVA por hipótesis de trabajo
PRECIO_HAAS_VF6_40_EUR = 143995.0
MODELO_VMC = "Haas VF-6/40 (comparable Nivel 3; ref. geom. Lagun L2000)"
PRECIO_HAAS_ST30L_EUR = 104995.0
PRECIO_HAAS_ST30L_USD_MTI = 119995.0
BCE_EUR_USD = {"2026-12-07": 1.0865, "2026-12-04": 1.0801}

# Ley 27/2014 (LIS) art. 12.1.a Maquinaria y RD 634/2015 (RIS) art. 4.2 multi-turno (24 h/d)
LIS_COEF_MAX = Fraction(12, 100)
LIS_COEF_MIN = Fraction(1, 18)
COEF_MULTITURNO = LIS_COEF_MIN + (LIS_COEF_MAX - LIS_COEF_MIN) * Fraction(
    TURNOS_DIA * int(HORAS_TURNO), 8
)

CAMPOS_ENERGIA_PENDIENTES = (
    "factor_carga",
    "factor_simultaneidad",
    "cos_phi",
    "horas_activas_ano",
    "consumo_kwh_ano",
    "tarifa_eur_kwh",
)


def _leer_entradas() -> dict:
    enc = datos.load(ENCAJE_COMERCIAL)
    rend = datos.load(RENDIMIENTO)
    dim = datos.load(DIMENSIONADO)
    elementos = distribucion_elegida.cargar(enc)["layout"]["elementos"]

    def _contar(cid: str) -> tuple[int, float]:
        sel = [el for el in elementos if el.get("canonical_id") == cid]
        return sum(int(el.get("unidades_subbloque") or 0) for el in sel), sum(
            float(el["superficie_m2"]) for el in sel
        )

    u_bruto, s_bruto = _contar("CUL-01-BRUTO")
    u_a, s_a = _contar("CUL-01-A")
    u_cierres, s_cierres = _contar("CUL-01-CIERRES")
    u_tap, s_tap = _contar("TAP-01")
    u_op20, s_op20 = _contar("OP-20")
    u_op20_res = int(enc["programa_comercial"]["plaza_reserva_op20_res"])
    u_vmc = u_bruto + u_a + u_cierres + u_tap

    return {
        "recuento_puestos": {
            "cul_01_bruto": u_bruto,
            "cul_01_a": u_a,
            "cul_01_cierres": u_cierres,
            "cul_01_total": u_bruto + u_a + u_cierres,
            "tap_01": u_tap,
            "op_20_1_activa": u_op20,
            "op_20_res_reserva": u_op20_res,
            "total_maquinas_compradas_4_2a": u_vmc + u_op20 + u_op20_res,
            "superficie_plaza_vmc_m2": round((s_bruto + s_a + s_cierres + s_tap) / u_vmc, 2),
            "superficie_plaza_op20_m2": round(s_op20, 2),
        },
        "programa": {
            "escenario": "V300000",
            "buenas_por_familia": int(rend["modelo_estadistico"]["buenas_por_familia"]),
            "apertura_h_anuales": float(dim["programa"]["apertura_h_anuales"]),
            "turnos_dia": TURNOS_DIA,
            "horas_por_turno": HORAS_TURNO,
            "dias_laborables_ano": DIAS_LABORABLES_ANO,
        },
    }


def _amort(capex: float, coef: Fraction) -> float:
    return round(float(Fraction(str(capex)) * coef), 2)


def _vmc_con_husillo_12000(r: dict) -> int:
    return r["cul_01_bruto"] + r["tap_01"]


def _calcular_complementos(e: dict, base: dict) -> dict:
    r = e["recuento_puestos"]
    cambio = BCE_EUR_USD["2026-12-07"]
    n_ejes = r["cul_01_a"] + r["cul_01_cierres"]
    n_husillo_12000 = _vmc_con_husillo_12000(r)

    # Caja y trayectoria de planificación de CUL-01.3, en coordenadas de pieza.
    lateral = datos.load(ROOT / "data/fabricacion/interfaces-laterales-culata.json")
    amarre, fresa = lateral["amarre_nominal"], lateral["fresado"]
    (x0, y0, z_min), (x1, y1, z_max) = amarre["envolvente_reservada_mm"]
    largo, ancho = x1 - x0, y1 - y0
    recorrido_x, recorrido_yz = 2000.0, 820.0
    x_salida, x_entrada = fresa["centros_x_mm"]
    altura, retirada = 292.10, amarre["parque_herramienta_distancia_eje_mm"]
    radio = hypot(ancho / 2, max(abs(z_min), abs(z_max)))
    # En el plano final, el cuello comienza justo detrás del cuerpo del plato.
    cara = fresa["cuello_y_abs_mm"][0] - fresa["cuerpo_longitud_mm"]
    vuelo = fresa["husillo_y_abs_mm"][0] - cara
    nariz_corte = altura + cara + vuelo
    nariz_retirada = altura + retirada + vuelo
    limites = {}
    for maquina, inferior, superior in (
        ("L2000", 200, 1020),
        ("VF-6/40", 102, 864),
        ("VF-6/50", 127, 889),
    ):
        limites[maquina] = {
            "nariz_mesa_mm": [inferior, superior],
            "carrera_z_mm": superior - inferior,
            "margen_inferior_corte_mm": round(nariz_corte - inferior, 2),
            "margen_superior_retirada_mm": round(superior - nariz_retirada, 2),
            "vuelo_maximo_sin_suplemento_mm": round(superior - altura - retirada, 2),
        }
    geometria = {
        "caja_util_pieza_mm": {"largo": largo, "ancho": ancho, "z_min": z_min, "z_max": z_max},
        "altura_eje_hrt450_mm": altura,
        "hipotesis_a_centrado_en_ancho_z_cero": {
            "radio_mm": round(radio, 2),
            "margen_mesa_mm": round(altura - radio, 2),
            "retirada_mm": retirada,
            "margen_frente_mm": round(retirada - radio, 2),
            "altura_frente_retirado_sobre_mesa_mm": altura + retirada,
        },
        "posicion_eje_a_en_pieza_mm": None,
        "radio_barrido_mm": None,
        "margen_mesa_sin_subplaca_mm": None,
        "trayectoria_corte_cul_01_3": {
            "x_entrada_pieza_mm": x_entrada,
            "x_salida_pieza_mm": x_salida,
            "longitud_corte_x_mm": abs(x_salida - x_entrada),
            "z_pieza_mm": fresa["centro_z_mm"],
            "indexado_grados": [90, -90],
        },
        "montaje_indexado": {
            "eje_yz_pieza_mm": [0, z_min],
            "separacion_y_entre_pasadas_mm": round(2 * (fresa["centro_z_mm"] - z_min), 2),
            "frente_corte_sobre_mesa_mm": altura + cara,
            "vuelo_funcional_mm": vuelo,
            "nariz_corte_sobre_mesa_mm": nariz_corte,
            "nariz_retirada_sobre_mesa_mm": nariz_retirada,
            "recorrido_z_utilizado_mm": round(nariz_retirada - nariz_corte, 2),
            "limites": limites,
        },
        "recorrido_y_lagun_mm": recorrido_yz,
        "recorrido_z_lagun_mm": recorrido_yz,
        "recorrido_x_lagun_mm": recorrido_x,
        "diferencia_x_caja_mm": recorrido_x - largo,
        "estado": "Montaje de estudio con la caja apoyada sobre A. Faltan cotas de fijaciones, divisor, herramienta comercial y maniobras de máquina.",
    }

    def intervalo(unidades: int, componentes: dict, excluido: str) -> dict:
        if not componentes:
            return {
                "unidades": unidades,
                "componentes": {},
                "capex_eur": None,
                "amortizacion_anual_eur": None,
                "exclusion": excluido,
            }
        minimo = unidades * sum(c["eur_unidad_min"] for c in componentes.values())
        maximo = unidades * sum(c["eur_unidad_max"] for c in componentes.values())
        return {
            "unidades": unidades,
            "componentes": componentes,
            "capex_eur": {"min": round(minimo, 2), "max": round(maximo, 2)},
            "amortizacion_anual_eur": {
                "min": _amort(minimo, LIS_COEF_MAX),
                "max": _amort(maximo, LIS_COEF_MAX),
            },
            "exclusion": excluido,
        }

    def usd(minimo: float, maximo: float) -> dict:
        return {"eur_unidad_min": minimo / cambio, "eur_unidad_max": maximo / cambio}

    contrapunto_usd = 1895
    puente_usd = 14800
    neto_puente = puente_usd - contrapunto_usd
    partidas = {
        "cuarto_eje": intervalo(
            n_ejes,
            {
                "accionamiento": usd(3195, 3195),
                "mesa_hrt450": usd(36895, 36895),
                "contrapunto": usd(contrapunto_usd, contrapunto_usd),
            },
            "37 unidades (19 CUL-01-A + 18 CUL-01-CIERRES). En CUL-01-A el puente sustituye al contrapunto mediante la partida puente_cul_a.",
        ),
        "puente_cul_a": intervalo(
            r["cul_01_a"],
            {
                "puente_neto": usd(neto_puente, neto_puente),
            },
            "19 puentes Stallion 12-48 incluidos en base para CUL-01-A (diferencia neta 14.800 − 1.895 USD al sustituir el contrapunto por el apoyo exterior del puente).",
        ),
        "pluma_carga_cul_a": {
            **intervalo(
                r["cul_01_a"],
                {
                    "pluma_columna_125kg_3m": {"eur_unidad_min": 6728.0, "eur_unidad_max": 7800.0},
                },
                "19 plumas de columna 270° con polipasto eléctrico de cadena 125 kg y alcance 2,9–3,0 m (Vetter/Jungheinrich 233134 a KaiserKraft/Vetter 543943 49, base Ø530 mm dentro de las plazas de 64 m² de CUL-01-A). Decisión preventiva bajo RD 487/1997 art. 3.1 para el marco de 19,8 kg; evaluación ergonómica detallada, implantación en cabina, anclaje a solera y alternativa de brazo neumático pendientes de oferta.",
            ),
            "fecha_consulta": "2026-12-27",
        },
        "configuracion_vmc": intervalo(
            n_husillo_12000,
            {
                "husillo_12000": usd(12000 * 0.85, 12000),
            },
            "La opción se aplica solo a CUL-01-BRUTO y TAP-01. Sin suplemento de Z: la VF-6/40 cubre la retirada de CUL-01.3 con el parque de 300 mm. Sinfín de serie en la base.",
        ),
        "op20": intervalo(
            r["op_20_1_activa"] + r["op_20_res_reserva"],
            {
                "srp2": usd(7495, 7495),
                "luneta_hidraulica": usd(17588.28, 17588.28),
                "extractor": usd(5295, 6295),
            },
            "Contrapunto de serie no se suma de nuevo.",
        ),
        "instalacion": intervalo(
            r["total_maquinas_compradas_4_2a"],
            {
                "montaje": {"eur_unidad_min": 1330, "eur_unidad_max": 2 * 1330},
                "puesta_en_marcha": {"eur_unidad_min": 0.5 * 1460, "eur_unidad_max": 1460},
            },
            "Sin transporte externo ni grúa de descarga.",
        ),
    }
    complementos = {
        k: round(sum(p["capex_eur"][k] for p in partidas.values() if p["capex_eur"] is not None), 2)
        for k in ("min", "max")
    }
    capex_base = base["total_bloque_4_2a"]["capex_eur"]
    tapa = datos.load(ROOT / "data/fabricacion/resultados/balance-tapa.json")[
        "mecanizado_preliminar"
    ]
    corte_tapa = tapa["corte_planeado"]
    masa_fresa, longitud_fresa, rpm_max_fresa = 2.95, 63.0, 14000
    masa_portafresa, vuelo_portafresa, d1 = 2.3, 60.0, 85.0
    masa_plaquitas = corte_tapa["plaquitas"] * 6.2 / 1000
    masa_con_plaquitas = masa_fresa + masa_portafresa + masa_plaquitas
    # En el arco se conserva la holgura de la fresa más la diferencia de radios.
    # Tras el traslado, la pasada por JI1 es perpendicular a JI1–JI2.
    holgura_ji1 = tapa["holgura_ideal_fresa_zapata_mm"] + (corte_tapa["dcx_mm"] - d1) / 2
    holgura_ji2 = holgura_ji1 + tapa["separacion_JI1_JI2_mm"] - tapa["radio_arco_mm"]
    # Ficha Lagun L2000: ATC con posiciones alternas.
    limite_masa, limite_longitud, limite_diametro = 8.0, 300.0, 150.0
    longitud_max, ancho_puente = 48 * 25.4, 12 * 25.4
    casos = datos.load(ROOT / "data/fabricacion/casos-comprobacion-amarres.json")["casos"]
    apoyo = next(c for c in casos if c["identificador"] == "CUL-APOYO-INFERIOR")
    puntos = [p["punto_mm"] for p in apoyo["comprobacion_geometrica"]["puntos"]]
    separacion = min(hypot(x - u, y - v) for (x, y, _), (u, v, _) in combinations(puntos, 2))
    borde_x = min(min(x - x0, x1 - x) for x, _, _ in puntos)
    borde_y = ancho_puente / 2 - max(abs(y) for _, y, _ in puntos)
    radio_base = min(borde_x, borde_y, separacion / 2)
    alto_apoyo = 20.0
    mediciones = datos.load(ROOT / "data/fabricacion/mediciones-cad-operaciones-fusion.json")
    cierres = mediciones["comprobacion_cierres_culata_2026_10_28"]["contactos"]
    superiores = [c["punto_mm"] for c in cierres]
    if sorted(p[:2] for p in superiores) != sorted(p[:2] for p in puntos):
        raise ValueError("Las bridas de CUL-A deben quedar sobre los tres apoyos")
    z_cierre = max(p[2] for p in superiores)
    cu = datos.load(ROOT / "data/fabricacion/estudio-fabricacion.json")["culata_util"]
    marco = cu["marco_superior"]
    placas_x = marco["placas_extremo_x_mm"]
    largueros_x = marco["largueros_x_mm"]
    radio_herramienta = (
        max(
            fresa[k]
            for k in (
                "diametro_mm",
                "cuello_diametro_mm",
                "porta_diametro_mm",
                "husillo_diametro_mm",
            )
        )
        / 2
    )
    axial = {
        "extremos_puente": [x0, x1],
        "bridas": [largueros_x[0] - x0, x1 - largueros_x[1]],
        "herramienta_en_pasada": [
            x_salida - radio_herramienta - x0,
            x1 - x_entrada - radio_herramienta,
        ],
        "alcance": "Distancias a los planos extremos del puente, sin incluir las placas de unión.",
    }
    geometria["montaje_indexado"]["margenes_axiales_x_mm"] = axial
    espesor_union = 2 * 25.4
    geometria["montaje_indexado"]["divisor_derecho"] = {
        "espesor_union_mm": espesor_union,
        "x_frente_plato_mm": x1 + espesor_union,
        "separacion_bridas_mm": axial["bridas"][1] + espesor_union,
        "separacion_herramienta_mm": axial["herramienta_en_pasada"][1] + espesor_union,
        "alcance": "HRT450 a la derecha, con cuerpo tras el frente del plato. No cubre el apoyo izquierdo ni accesorios.",
    }
    geometria["montaje_indexado"]["bridas_de_estudio"] = {
        "contactos_mm": superiores,
        "holgura_marco_sobre_cierre_mm": round(marco["z_inferior_mm"] - z_cierre, 3),
        "placa_extremo_bajo_cierre_mm": round(z_cierre - marco["placas_extremo_z_mm"][1], 3),
        "radio_giro_marco_mm": round(
            max(hypot(y, z - z_min) for y, z in marco["envolvente_giro_yz_mm"]), 2
        ),
        "separacion_x_placa_base_mm": round(
            min(max(a - x, x - b) for x, _, _ in puntos for a, b in placas_x) - radio_base, 3
        ),
        "alcance": "Envolvente del marco superior de estudio para las pasadas laterales, tras acabar los cierres.",
    }
    geometria["montaje_indexado"]["limite_bases_coaxiales"] = {
        "altura_mm": min(z for _, _, z in puntos) - alto_apoyo - z_min,
        "diametro_sin_margen_mm": round(2 * radio_base, 3),
        "margen_extremo_x_mm": round(borde_x - radio_base, 3),
        "margen_lateral_y_mm": round(borde_y - radio_base, 3),
        "separacion_libre_minima_mm": round(separacion - 2 * radio_base, 3),
        "alcance": "Envolventes iguales sobre el plano del puente, sin seleccionar bases ni fijaciones.",
    }
    cad = cu["propiedades_cad_fusion"]
    m_util_cad = cad["util_giratorio_sin_culata_ni_plato_kg"]
    ratio_al_acero = cad["densidad_aluminio_kg_m3"] / cad["densidad_acero_kg_m3"]
    m_cul_al = cad["culata_acero_cad_kg"] * ratio_al_acero
    m_ext_cad = m_util_cad + m_cul_al
    m_puente_700_cad = cad["masa_puente_700mm_cad_kg"]
    m_puente_stallion_48 = cad["masa_puente_stallion_48in_kg"]
    m_ext_stallion_48 = m_ext_cad - m_puente_700_cad + m_puente_stallion_48
    lim_masa_hrt450 = 385.6  # Haas HRT450 con apoyo exterior (850 lb)
    lim_par_hrt450 = 542.0  # Haas HRT450 par máximo (400 ft-lbf)
    lim_freno_hrt450 = 1830.0  # Haas HRT450 freno conservador (1350 ft-lbf)
    ya, za = cad["eje_a_yz_mm"]
    yu, zu = cad["util_giratorio_cdg_yz_mm"]
    yc, zc = cad["culata_cdg_yz_mm"]
    dy_cdg = (m_util_cad * (yu - ya) + m_cul_al * (yc - ya)) / m_ext_cad
    dz_cdg = (m_util_cad * (zu - za) + m_cul_al * (zc - za)) / m_ext_cad
    par_grav = m_ext_cad * 9.80665 * hypot(dy_cdg, dz_cdg) / 1000.0
    i_cul_al = cad["culata_Ixx_acero_eje_a_kg_m2"] * ratio_al_acero
    i_ext_cad = cad["util_giratorio_Ixx_eje_a_kg_m2"] + i_cul_al
    # Inercia adicional del puente comercial 48" (placa centrada sobre eje A de ancho 304,8 mm).
    i_ext_stallion_48 = i_ext_cad + (m_puente_stallion_48 - m_puente_700_cad) * (
        (ancho_puente / 1000.0) ** 2 / 12.0
    )
    alpha_idx = (cad["velocidad_max_hrt450_deg_s"] * pi / 180.0) / cad["rampa_indexado_s"]
    par_idx_cad = par_grav + i_ext_cad * alpha_idx
    par_idx_stallion_48 = par_grav + i_ext_stallion_48 * alpha_idx
    env_corte = cu["envolvente_corte_mm"]
    y_corte_max_m = max(abs(env_corte[0][1]), abs(env_corte[1][1])) / 1000.0
    pares_corte_fs2 = {}
    for fase_nombre in (
        "CUL cierres",
        "CUL primer lateral +Y",
        "CUL segundo lateral -Y",
        "CUL distribucion",
    ):
        reales_f = cu["bridas_reales"][fase_nombre]
        carga_f = {**cu, **(reales_f.get("carga") or {})}
        z_hi_m = (carga_f.get("z_mm", [env_corte[0][2], env_corte[1][2]])[1] - za) / 1000.0
        pares_corte_fs2[fase_nombre] = round(
            cu["FS_cargas"]
            * (
                carga_f["corte_tangencial_N"] * z_hi_m
                + carga_f["corte_normal_N"] * y_corte_max_m
                + carga_f["momento_adicional_Nm"]
            ),
            2,
        )
    par_corte_max = max(pares_corte_fs2.values())
    cumple_hrt450 = (
        m_ext_stallion_48 <= lim_masa_hrt450
        and par_idx_stallion_48 <= lim_par_hrt450
        and par_corte_max <= lim_freno_hrt450
    )
    geometria["montaje_indexado"]["verificacion_divisor_hrt450"] = {
        "masa_externa_modelo_700mm_kg": round(m_ext_cad, 2),
        "masa_externa_stallion_48in_completo_kg": round(m_ext_stallion_48, 2),
        "carga_max_con_apoyo_hrt450_kg": lim_masa_hrt450,
        "par_gravitatorio_max_Nm": round(par_grav, 2),
        "inercia_externa_modelo_700mm_kg_m2": round(i_ext_cad, 3),
        "inercia_externa_stallion_48in_kg_m2": round(i_ext_stallion_48, 3),
        "par_indexado_modelo_700mm_Nm": round(par_idx_cad, 2),
        "par_indexado_stallion_48in_Nm": round(par_idx_stallion_48, 2),
        "par_max_husillo_hrt450_Nm": lim_par_hrt450,
        "pares_corte_FS2_eje_A_por_fase_Nm": pares_corte_fs2,
        "par_corte_max_FS2_eje_A_Nm": par_corte_max,
        "par_freno_conservador_hrt450_Nm": lim_freno_hrt450,
        "cumple_masa_par_y_freno": bool(cumple_hrt450),
        "limite": "Cálculo derivado de propiedades CAD de Fusion (amarre-culata-laterales.f3d), puente Martin Stallion 12-48 (226,8 kg) y envolvente independiente FS=2 sobre eje A (Z=-60 mm). Haas no publica límite de inercia del HRT450 ni Martin/Hennig la carga máxima estructural del Stallion 12-48; ambos requieren confirmación de oferta HFO/fabricante.",
    }
    radio_montado = hypot(ancho / 2, z_max - z_min)
    n_puente_pendiente = r["cul_01_cierres"]
    puente = intervalo(
        n_puente_pendiente,
        {
            "puente_neto": usd(neto_puente, neto_puente),
        },
        "19 puentes de CUL-01-A ya incluidos en la base (partidas/puente_cul_a). Quedan como sensibilidad opcional los 18 de CUL-01-CIERRES si se estandarizasen frente a mesa basculante ±8°.",
    )
    placa = intervalo(
        r["cul_01_a"],
        {"base": usd(3000, 3425)},
        "Placa base opcional por montaje CUL-01-A si se requiere.",
    )
    puente.update(
        {
            "precio_usd_unidad": puente_usd,
            "longitud_maxima_mm": round(longitud_max, 1),
            "ancho_mm": round(ancho_puente, 1),
            "voladizo_lateral_caja_centrada_mm": round((ancho - ancho_puente) / 2, 1),
            "radio_caja_apoyada_en_eje_mm": round(radio_montado, 2),
            "diametro_libre_caja_mm": round(2 * radio_montado, 2),
            "margen_mesa_hrt310_mm": round(228.60 - radio_montado, 2),
            "margen_mesa_sin_placa_mm": round(altura - radio_montado, 2),
            "margen_frente_retirado_mm": round(retirada - radio_montado, 2),
            "placa_opcional": placa,
            "capex_conciliado_si_aplicable_eur": {
                k: round(
                    capex_base
                    + complementos[k]
                    + puente["capex_eur"][k]
                    + (placa["capex_eur"][k] if k == "max" else 0),
                    2,
                )
                for k in ("min", "max")
            },
        }
    )
    puente["amortizacion_conciliada_si_aplicable_eur_ano"] = {
        k: _amort(v, LIS_COEF_MAX) for k, v in puente["capex_conciliado_si_aplicable_eur"].items()
    }
    return {
        "fecha_consulta": "2026-12-12",
        "cribado_geometrico_cul_01_3": geometria,
        "cribado_atc_tap_01": {
            "fresa": "Sandvik " + corte_tapa["fresa"],
            "portafresa": "BIG-PLUS BBT40-FMB38.1-60",
            "diametro_d1_portafresa_mm": d1,
            "holgura_xy_d1_zapata_mm": {"JI1": holgura_ji1, "JI2": round(holgura_ji2, 3)},
            "diametro_dcx_mm": corte_tapa["dcx_mm"],
            "margen_diametral_posiciones_alternas_mm": limite_diametro
            - max(corte_tapa["dcx_mm"], d1),
            "longitud_mm": vuelo_portafresa + longitud_fresa,
            "margen_longitud_mm": limite_longitud - vuelo_portafresa - longitud_fresa,
            "masa_sin_plaquitas_kg": masa_fresa + masa_portafresa,
            "masa_plaquitas_kg": masa_plaquitas,
            "masa_con_plaquitas_kg": round(masa_con_plaquitas, 3),
            "margen_masa_con_plaquitas_kg": round(limite_masa - masa_con_plaquitas, 3),
            "rpm_planeado": round(corte_tapa["n_rpm"], 1),
            "rpm_maxima_fresa": rpm_max_fresa,
            "estado": "Cribado con BBT40 y plaquitas en posiciones alternas. Pendientes perno de retención, fijación de la fresa, zona del brazo y barrido CAM.",
        },
        "sensibilidad_puente_no_incluido": puente,
        "partidas": partidas,
        "complementos_capex_eur": complementos,
        "complementos_amortizacion_anual_eur": {
            k: _amort(v, LIS_COEF_MAX) for k, v in complementos.items()
        },
        "total_conciliado_capex_eur": {
            k: round(capex_base + v, 2) for k, v in complementos.items()
        },
        "total_conciliado_amortizacion_anual_eur": {
            k: _amort(capex_base + v, LIS_COEF_MAX) for k, v in complementos.items()
        },
    }


def _evaluar_flota(e: dict, coef: Fraction) -> dict:
    r, buenas = e["recuento_puestos"], e["programa"]["buenas_por_familia"]
    n_op20 = r["op_20_1_activa"] + r["op_20_res_reserva"]

    def _linea(nombre: str, modelo: str, uds: int, unit: float) -> dict:
        cap = round(uds * unit, 2)
        return {
            "nombre": nombre,
            "modelo_referencia": modelo,
            "unidades": uds,
            "unitario_eur": round(unit, 2),
            "capex_eur": cap,
            "amortizacion_anual_eur": _amort(cap, coef),
        }

    def _familia(nombre: str, lineas: list[dict], parcial: bool = False) -> dict:
        cap = round(sum(x["capex_eur"] for x in lineas), 2)
        amort = _amort(cap, coef)
        return {
            "familia": nombre,
            "unidades": sum(x["unidades"] for x in lineas),
            "capex_eur": cap,
            "amortizacion_anual_eur": amort,
            "coste_eur_pieza_buena": round(amort / buenas, 2),
            "alcance_parcial": parcial,
            "desglose": lineas,
        }

    fams = {
        "culata": _familia(
            "culata",
            [
                _linea("CUL-01-BRUTO", MODELO_VMC, r["cul_01_bruto"], PRECIO_HAAS_VF6_40_EUR),
                _linea("CUL-01-A", MODELO_VMC, r["cul_01_a"], PRECIO_HAAS_VF6_40_EUR),
                _linea("CUL-01-CIERRES", MODELO_VMC, r["cul_01_cierres"], PRECIO_HAAS_VF6_40_EUR),
            ],
        ),
        "tapa": _familia(
            "tapa", [_linea("TAP-01", MODELO_VMC, r["tap_01"], PRECIO_HAAS_VF6_40_EUR)]
        ),
        "ciguenal": _familia(
            "ciguenal",
            [_linea("OP-20", "Haas ST-30L", n_op20, PRECIO_HAAS_ST30L_EUR)],
            parcial=True,
        ),
    }

    return {
        "coeficiente_amortizacion": round(float(coef), 6),
        "coeficiente_exacto": f"{coef.numerator}/{coef.denominator}",
        "vida_util_equivalente_anos": round(1.0 / float(coef), 2),
        "familias": fams,
        "total_bloque_4_2a": {
            "unidades": sum(f["unidades"] for f in fams.values()),
            "capex_eur": round(sum(f["capex_eur"] for f in fams.values()), 2),
            "amortizacion_anual_eur": round(
                sum(f["amortizacion_anual_eur"] for f in fams.values()), 2
            ),
            "referencia_900000_piezas": "no_aplicable_alcance_parcial_ciguenal",
        },
    }


def calcular_modelo(e: dict) -> dict:
    base = _evaluar_flota(e, LIS_COEF_MAX)
    bt = base["total_bloque_4_2a"]
    espec_sens = {
        "1_periodo_maximo_lis_18_anos": {"coef": LIS_COEF_MIN},
        "2_multiturno_rd_634_2015_art_4_2": {"coef": COEF_MULTITURNO},
    }
    sensibilidades = {}
    for nombre, kwargs in espec_sens.items():
        res = _evaluar_flota(e, **kwargs)
        rt = res["total_bloque_4_2a"]
        sensibilidades[nombre] = {
            "resultados": res,
            "delta_capex_eur": round(rt["capex_eur"] - bt["capex_eur"], 2),
            "delta_amort_eur_ano": round(
                rt["amortizacion_anual_eur"] - bt["amortizacion_anual_eur"], 2
            ),
        }

    return {
        "alcance": "Bloque 4.2a: Maquinaria CNC general (V300000). Base orientativa para 52 máquinas nuevas, 51 en servicio y el torno de reserva OP-20-RES (0 % desc. flota), alcance parcial en cigüeñal (solo OP-20), tarifas EUR vivas adoptadas como base neta B2B sin IVA por hipótesis de trabajo; partidas de configuración sin tarifa pública registradas por separado para su estimación Nivel 3.",
        "fecha_consulta": FECHA_CONSULTA,
        "parametros_internos_nivel_1": e,
        "totales_base": base,
        "sensibilidades": sensibilidades,
        "complementos_4_2a": _calcular_complementos(e, base),
        "contraste_usd_haas_st30l_no_adoptado": {
            "precio_usd": PRECIO_HAAS_ST30L_USD_MTI,
            "eur_a_tipo_bce_2026_12_07": round(
                PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-07"], 2
            ),
            "eur_a_tipo_bce_2026_12_04": round(
                PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-04"], 2
            ),
        },
    }


def calcular_censo_electrico(e: dict) -> dict:
    r = e["recuento_puestos"]
    energia_nula = {k: None for k in CAMPOS_ENERGIA_PENDIENTES}
    aire_st30l = {"caudal_l_min": 113.0, "presion_bar": 6.9, "presion_min_bar": 5.5}

    def _fila_vmc(id_puesto: str, familia: str, uds: int, ejes: str) -> dict:
        return {
            "id_puesto": id_puesto,
            "bloque_coste": "4.2a",
            "familia": familia,
            "modelo_referencia": f"Lagun L2000 FANUC (VMC {ejes}; comparable económico Haas VF-6/40)",
            "unidades_base": uds,
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 18.5,
            "potencia_husillo_s6_kw": 26.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 36.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz (estándar trifásico industrial UE; hipótesis de trabajo)",
            "corriente_plena_carga_ref_oem": None,
            "aire_comprimido": None,
            **energia_nula,
        }

    def _fila_torno(id_puesto: str, uds_base: int, uds_res: int, incluir: bool) -> dict:
        return {
            "id_puesto": id_puesto,
            "bloque_coste": "4.2a",
            "familia": "ciguenal",
            "modelo_referencia": "Haas ST-30L"
            if incluir
            else "Haas ST-30L (plaza de reserva no sumable en base)",
            "unidades_base": uds_base,
            "unidades_reserva": uds_res,
            "incluir_en_suma_base": incluir,
            "potencia_husillo_s1_kw": None,
            "potencia_husillo_s6_kw": None,
            "potencia_husillo_max_kw": 22.4,
            "potencia_acometida_base_sin_opciones_kw": None,
            "potencia_acometida_kva": None,
            "tension_alimentacion": None,
            "corriente_plena_carga_ref_oem": "35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA)",
            "aire_comprimido": aire_st30l,
            **energia_nula,
        }

    equipos = [
        _fila_vmc("CUL-01-BRUTO", "culata", r["cul_01_bruto"], "3 ejes"),
        _fila_vmc("CUL-01-A", "culata", r["cul_01_a"], "3+1 ejes"),
        _fila_vmc("CUL-01-CIERRES", "culata", r["cul_01_cierres"], "3+1 ejes"),
        _fila_vmc("TAP-01", "tapa", r["tap_01"], "3 ejes"),
        _fila_torno("OP-20-1", r["op_20_1_activa"], 0, True),
        _fila_torno("OP-20-RES", 0, r["op_20_res_reserva"], False),
    ]

    activos = [eq for eq in equipos if eq["incluir_en_suma_base"]]
    n_vmc = r["cul_01_total"] + r["tap_01"]
    return {
        "alcance": "Censo eléctrico inicial para Bloque 3 (Energía) — cobertura parcial limitada al Bloque 4.2a; se completará en 4.3 y 4.2b.",
        "fecha_consulta": FECHA_CONSULTA,
        "equipos": equipos,
        "resumen_parcial_bloque_4_2a": {
            "unidades_base": sum(eq["unidades_base"] for eq in activos),
            "unidades_reserva_excluidas_de_suma": sum(
                eq["unidades_reserva"] for eq in equipos if not eq["incluir_en_suma_base"]
            ),
            "suma_potencia_husillo_s1_vmc_kw": round(
                sum(
                    eq["unidades_base"] * eq["potencia_husillo_s1_kw"]
                    for eq in activos
                    if eq["potencia_husillo_s1_kw"] is not None
                ),
                2,
            ),
            "suma_potencia_husillo_s6_vmc_kw": round(
                sum(
                    eq["unidades_base"] * eq["potencia_husillo_s6_kw"]
                    for eq in activos
                    if eq["potencia_husillo_s6_kw"] is not None
                ),
                2,
            ),
            "suma_potencia_husillo_max_torno_kw": round(
                sum(
                    eq["unidades_base"] * eq["potencia_husillo_max_kw"]
                    for eq in activos
                    if eq["potencia_husillo_max_kw"] is not None
                ),
                2,
            ),
            "suma_potencia_acometida_base_sin_opciones_kw": round(
                sum(
                    eq["unidades_base"] * eq["potencia_acometida_base_sin_opciones_kw"]
                    for eq in activos
                    if eq["potencia_acometida_base_sin_opciones_kw"] is not None
                ),
                2,
            ),
            "maquinas_acometida_kw_pendiente": sum(
                eq["unidades_base"]
                for eq in activos
                if eq["potencia_acometida_base_sin_opciones_kw"] is None
            ),
            "perifericos_pendientes_kw": {
                "tornos_op20_1": r["op_20_1_activa"],
                "transportadores_viruta_vmc": n_vmc,
                "opciones_husillo_12000_rpm": _vmc_con_husillo_12000(r),
                "accionamientos_4_eje": r["cul_01_a"] + r["cul_01_cierres"],
            },
            "aire_comprimido_conocido_l_min": round(
                sum(
                    eq["unidades_base"] * eq["aire_comprimido"]["caudal_l_min"]
                    for eq in activos
                    if eq["aire_comprimido"] is not None
                ),
                2,
            ),
            "maquinas_aire_comprimido_pendiente": sum(
                eq["unidades_base"] for eq in activos if eq["aire_comprimido"] is None
            ),
        },
    }


def main() -> None:
    entradas = _leer_entradas()
    fuentes = datos.load(ROOT / "data/costes/fuentes/referencias-maquinaria-cnc.json")
    modelo = calcular_modelo(entradas)
    modelo["fuentes"] = fuentes
    censo = calcular_censo_electrico(entradas)
    ids = {"LAGUN-L2000-FICHA", "HAAS-VF6-40-TECH", "HAAS-ST30L-TECH", "HAAS-ST30L-PREINSTALL"}
    censo["fuentes"] = [f for f in fuentes if f["id"] in ids]
    datos.save(DESTINO, modelo, ensure_ascii=False, indent=2)
    datos.save(DESTINO_CENSO, censo, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DESTINO_CENSO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
