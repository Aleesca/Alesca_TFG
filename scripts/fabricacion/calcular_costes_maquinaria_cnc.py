"""Estima el CAPEX y amortización lineal (LIS) de maquinaria CNC general (Bloque 4.2a) y el censo eléctrico inicial (Bloque 3) para V300000."""

from fractions import Fraction
from math import hypot
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
ENCAJE_COMERCIAL = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DIMENSIONADO = ROOT / "data/fabricacion/resultados/dimensionado-plantilla.json"
DESTINO = ROOT / "data/costes/resultados/costes-maquinaria-cnc-v300000.json"
DESTINO_CENSO = ROOT / "data/costes/resultados/censo-electrico-v300000.json"

FECHA_CONSULTA = "2026-12-07"
DIAS_LABORABLES_ANO, TURNOS_DIA, HORAS_TURNO = 235, 3, 8.0

# Tarifas EUR vivas (HTTP 200, 2026-12-07), adoptadas como base neta B2B sin IVA por hipótesis de trabajo
PRECIO_HAAS_VF6_40_EUR = 143995.0
PRECIO_HAAS_ST30L_EUR = 104995.0
PRECIO_CORMAK_MILL1470_DE_EUR = 71192.44
PRECIO_CORMAK_MILL1470_NL_EUR = 71192.56
PRECIO_CORMAK_MILL1780_DE_EUR = 88692.44
PRECIO_HAAS_ST30L_USD_MTI = 119995.0
BCE_EUR_USD = {"2026-12-07": 1.0865, "2026-12-04": 1.0801}

# Ley 27/2014 (LIS) art. 12.1.a Maquinaria y RD 634/2015 (RIS) art. 4.2 multi-turno (24 h/d)
LIS_COEF_MAX = Fraction(12, 100)
LIS_COEF_MIN = Fraction(1, 18)
COEF_MULTITURNO = LIS_COEF_MIN + (LIS_COEF_MAX - LIS_COEF_MIN) * Fraction(TURNOS_DIA * int(HORAS_TURNO), 8)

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
    elementos = enc["layouts"]["U-45"]["layout"]["elementos"]

    def _contar(cid: str) -> tuple[int, float]:
        sel = [el for el in elementos if el.get("canonical_id") == cid]
        return sum(int(el.get("unidades_subbloque") or 0) for el in sel), sum(float(el["superficie_m2"]) for el in sel)

    u_bruto, s_bruto = _contar("CUL-01-BRUTO")
    u_a, s_a = _contar("CUL-01-A")
    u_cierres, s_cierres = _contar("CUL-01-CIERRES")
    u_tap, s_tap = _contar("TAP-01")
    u_op20, s_op20 = _contar("OP-20")
    u_op20_res = int(enc["programa_comercial"]["plaza_reserva_op20_res"])
    u_vmc = u_bruto + u_a + u_cierres + u_tap

    return {
        "recuento_u45": {
            "cul_01_bruto": u_bruto,
            "cul_01_a": u_a,
            "cul_01_cierres": u_cierres,
            "cul_01_total": u_bruto + u_a + u_cierres,
            "tap_01": u_tap,
            "op_20_1_activa": u_op20,
            "op_20_res_reserva": u_op20_res,
            "total_maquinas_activas_4_2a": u_vmc + u_op20,
            "superficie_plaza_vmc_u45_m2": round((s_bruto + s_a + s_cierres + s_tap) / u_vmc, 2),
            "superficie_plaza_op20_u45_m2": round(s_op20, 2),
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


def _calcular_complementos(e: dict, base: dict) -> dict:
    r = e["recuento_u45"]
    cambio = BCE_EUR_USD["2026-12-07"]
    n_ejes = r["cul_01_a"] + r["cul_01_cierres"]
    n_vmc = r["cul_01_total"] + r["tap_01"]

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
    for maquina, inferior, superior in (("L2000", 200, 1020), ("VF-6/40", 102, 864), ("VF-6/50", 127, 889)):
        limites[maquina] = {
            "nariz_mesa_mm": [inferior, superior], "carrera_z_mm": superior - inferior,
            "margen_inferior_corte_mm": round(nariz_corte - inferior, 2),
            "margen_superior_retirada_mm": round(superior - nariz_retirada, 2),
            "vuelo_maximo_sin_suplemento_mm": round(superior - altura - retirada, 2),
        }
    geometria = {
        "caja_util_pieza_mm": {"largo": largo, "ancho": ancho, "z_min": z_min, "z_max": z_max},
        "altura_eje_hrt450_mm": altura,
        "hipotesis_a_centrado_en_ancho_z_cero": {
            "radio_mm": round(radio, 2), "margen_mesa_mm": round(altura - radio, 2),
            "retirada_mm": retirada, "margen_frente_mm": round(retirada - radio, 2),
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
            return {"unidades": unidades, "componentes": {}, "capex_eur": None,
                    "amortizacion_anual_eur": None, "exclusion": excluido}
        minimo = unidades * sum(c["eur_unidad_min"] for c in componentes.values())
        maximo = unidades * sum(c["eur_unidad_max"] for c in componentes.values())
        return {
            "unidades": unidades,
            "componentes": componentes,
            "capex_eur": {"min": round(minimo, 2), "max": round(maximo, 2)},
            "amortizacion_anual_eur": {"min": _amort(minimo, LIS_COEF_MAX), "max": _amort(maximo, LIS_COEF_MAX)},
            "exclusion": excluido,
        }

    def usd(minimo: float, maximo: float) -> dict:
        return {"eur_unidad_min": minimo / cambio, "eur_unidad_max": maximo / cambio}

    contrapunto_usd = 1895
    partidas = {
        "cuarto_eje": intervalo(n_ejes, {
            "accionamiento": usd(3195, 3195),
            "mesa_hrt450": usd(31795, 36895),
            "contrapunto": usd(contrapunto_usd, contrapunto_usd),
        }, "Puente excluido sin verificar montaje, barrido y apoyo exterior."),
        "configuracion_vmc": intervalo(n_vmc, {
            "husillo_12000": usd(12000 * 0.85, 12000),
        }, "Recorrido Z excluido sin comparable. Sinfín de serie en la base."),
        "compatibilidad_atc_tap": intervalo(r["tap_01"], {}, "Compatibilidad ATC excluida por falta de comparable público."),
        "op20": intervalo(r["op_20_1_activa"], {
            "srp2": usd(7495, 7495),
            "luneta_hidraulica": usd(17588.28, 17588.28),
            "extractor": usd(5295, 6295),
        }, "Contrapunto de serie no se suma de nuevo."),
        "entrega_instalacion": intervalo(r["total_maquinas_activas_4_2a"], {
            "transporte": {"eur_unidad_min": 500 * 1.6824, "eur_unidad_max": 1500 * 1.6824},
            "montaje": {"eur_unidad_min": 1330, "eur_unidad_max": 2 * 1330},
            "puesta_en_marcha": {"eur_unidad_min": 0.5 * 1460, "eur_unidad_max": 1460},
        }, "Sin grúa específica ni transporte especial, sujetos a los accesos."),
    }
    complementos = {k: round(sum(p["capex_eur"][k] for p in partidas.values() if p["capex_eur"] is not None), 2) for k in ("min", "max")}
    capex_base = base["total_bloque_4_2a"]["capex_eur"]
    masa_fresa, masa_portafresa, masa_plaquita = 4.1, 4.6, 0.00559
    numero_plaquitas, limite_masa_atc = 16, 13.6
    masa_parcial = masa_fresa + masa_portafresa + numero_plaquitas * masa_plaquita
    fresa_tapa = datos.load(ROOT / "data/fabricacion/resultados/validacion-tapa.json")["fresa_R245"]
    diametro_cad = 2 * fresa_tapa["envolvente_radial"]["radio_cilindro_mm"]
    diametro_min = 2 * fresa_tapa["radio_maximo_vertices_plaquitas_mm"]
    longitud_cad = fresa_tapa["maximo_axial_nativo_z_mm"] - fresa_tapa["extremo_axial_plaquitas_nativo_z_mm"]
    vuelo_portafresa = 50.0
    puente_usd = 14800
    longitud_max, ancho_puente = 48 * 25.4, 12 * 25.4
    radio_montado = hypot(ancho / 2, z_max - z_min)
    neto = puente_usd - contrapunto_usd
    puente = intervalo(n_ejes, {
        "puente_neto": usd(neto, neto),
    }, "Fuera de la base. Se supone que el apoyo exterior del plano sustituye al contrapunto.")
    placa = intervalo(n_ejes, {"base": usd(3000, 3425)}, "Una opción por montaje si se requiere.")
    puente.update({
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
            k: round(capex_base + complementos[k] + puente["capex_eur"][k]
                     + (placa["capex_eur"][k] if k == "max" else 0), 2)
            for k in ("min", "max")},
    })
    puente["amortizacion_conciliada_si_aplicable_eur_ano"] = {
        k: _amort(v, LIS_COEF_MAX) for k, v in puente["capex_conciliado_si_aplicable_eur"].items()}
    return {
        "fecha_consulta": "2026-12-12",
        "cribado_geometrico_cul_01_3": geometria,
        "cribado_atc_tap_01": {
            "fresa": "Sandvik R245-160Q40-12H",
            "diametro_nominal_mm": 160.0,
            "diametro_catalogo_dcx_mm": 172.5,
            "diametro_barrido_cad_mm": [round(diametro_min, 6), diametro_cad],
            "longitud_cad_mm": round(longitud_cad, 6),
            "vuelo_portafresa_mm": vuelo_portafresa,
            "longitud_nominal_caras_en_contacto_mm": round(vuelo_portafresa + longitud_cad, 6),
            "masa_cuerpo_sandvik_kg": masa_fresa,
            "rpm_maxima_fresa": 8900,
            "portafresa_comparador": "BT50-FMC40-50",
            "masa_portafresa_kg": masa_portafresa,
            "numero_plaquitas": numero_plaquitas,
            "masa_plaquita_kg": masa_plaquita,
            "masa_parcial_sin_tornillos_kg": round(masa_parcial, 5),
            "margen_masa_parcial_kg": round(limite_masa_atc - masa_parcial, 5),
            "margenes_diametrales_mm": {
                modelo: {"limite": limite, "margen_con_cilindro": limite - diametro_cad}
                for modelo, limite in (("L2000", 150), ("VF-6/40", 152), ("VF-6/50", 254))
            },
            "rpm_vf6_50": {"serie": 7500, "opcion": 10000},
            "limite_masa_atc_haas_vf6_50_kg": limite_masa_atc,
            "limite_longitud_atc_haas_vf6_50_mm": 406.0,
            "longitud_conjunto_montado_mm": None,
            "masa_conjunto_montado_kg": None,
            "estado": "diámetro y masa parcial bajo límites de VF-6/50 con huecos vacíos y husillo BT50; acoplamiento, masa completa, longitud y compatibilidad del conjunto y del cambio pendientes; BT50 no acredita compatibilidad con BBT40 de Lagun",
        },
        "sensibilidad_puente_no_incluido": puente,
        "partidas": partidas,
        "complementos_capex_eur": complementos,
        "complementos_amortizacion_anual_eur": {k: _amort(v, LIS_COEF_MAX) for k, v in complementos.items()},
        "total_conciliado_capex_eur": {k: round(capex_base + v, 2) for k, v in complementos.items()},
        "total_conciliado_amortizacion_anual_eur": {k: _amort(capex_base + v, LIS_COEF_MAX) for k, v in complementos.items()},
    }


def _evaluar_flota(
    e: dict,
    coef: Fraction,
    *,
    op20_res_activa: bool = False,
    tap_eur: float | None = None,
    vmc_eur: float = PRECIO_HAAS_VF6_40_EUR,
    modelo_vmc: str = "Haas VF-6/40 (comparable Nivel 3; ref. geom. Lagun L2000)",
    modelo_tap: str | None = None,
) -> dict:
    r, buenas = e["recuento_u45"], e["programa"]["buenas_por_familia"]
    u_tap = vmc_eur if tap_eur is None else tap_eur
    m_tap = modelo_vmc if modelo_tap is None else modelo_tap
    n_op20 = r["op_20_1_activa"] + (r["op_20_res_reserva"] if op20_res_activa else 0)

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
            "unidades_activas": sum(x["unidades"] for x in lineas),
            "capex_eur": cap,
            "amortizacion_anual_eur": amort,
            "coste_eur_pieza_buena": round(amort / buenas, 2),
            "alcance_parcial": parcial,
            "desglose": lineas,
        }

    fams = {
        "culata": _familia("culata", [
            _linea("CUL-01-BRUTO", modelo_vmc, r["cul_01_bruto"], vmc_eur),
            _linea("CUL-01-A", modelo_vmc, r["cul_01_a"], vmc_eur),
            _linea("CUL-01-CIERRES", modelo_vmc, r["cul_01_cierres"], vmc_eur),
        ]),
        "tapa": _familia("tapa", [_linea("TAP-01", m_tap, r["tap_01"], u_tap)]),
        "ciguenal": _familia("ciguenal", [_linea("OP-20", "Haas ST-30L", n_op20, PRECIO_HAAS_ST30L_EUR)], parcial=True),
    }

    return {
        "coeficiente_amortizacion": round(float(coef), 6),
        "coeficiente_exacto": f"{coef.numerator}/{coef.denominator}",
        "vida_util_equivalente_anos": round(1.0 / float(coef), 2),
        "familias": fams,
        "total_bloque_4_2a": {
            "unidades_activas": sum(f["unidades_activas"] for f in fams.values()),
            "capex_eur": round(sum(f["capex_eur"] for f in fams.values()), 2),
            "amortizacion_anual_eur": round(sum(f["amortizacion_anual_eur"] for f in fams.values()), 2),
            "referencia_900000_piezas": "no_aplicable_alcance_parcial_ciguenal",
        },
    }


def calcular_modelo(e: dict) -> dict:
    base = _evaluar_flota(e, LIS_COEF_MAX)
    bt = base["total_bloque_4_2a"]
    espec_sens = {
        "1_periodo_maximo_lis_18_anos": {"coef": LIS_COEF_MIN},
        "2_multiturno_rd_634_2015_art_4_2": {"coef": COEF_MULTITURNO},
        "3_activacion_op20_res": {"coef": LIS_COEF_MAX, "op20_res_activa": True},
        "4a_dos_tallas_tap01_cormak_mill1470": {
            "coef": LIS_COEF_MAX,
            "tap_eur": PRECIO_CORMAK_MILL1470_DE_EUR,
            "modelo_tap": "CORMAK MILL1470 (Siemens)",
        },
        "4b_contraste_vmc_economico_cormak_mill1780": {
            "coef": LIS_COEF_MAX,
            "vmc_eur": PRECIO_CORMAK_MILL1780_DE_EUR,
            "modelo_vmc": "CORMAK MILL 1780 (Siemens, contraste económico)",
        },
    }
    sensibilidades = {}
    for nombre, kwargs in espec_sens.items():
        res = _evaluar_flota(e, **kwargs)
        rt = res["total_bloque_4_2a"]
        sensibilidades[nombre] = {
            "resultados": res,
            "delta_capex_eur": round(rt["capex_eur"] - bt["capex_eur"], 2),
            "delta_amort_eur_ano": round(rt["amortizacion_anual_eur"] - bt["amortizacion_anual_eur"], 2),
        }

    return {
        "alcance": "Bloque 4.2a: Maquinaria CNC general (V300000). Base orientativa para 51 máquinas activas nuevas (0 % desc. flota), alcance parcial en cigüeñal (solo OP-20-1), tarifas EUR vivas adoptadas como base neta B2B sin IVA por hipótesis de trabajo; partidas de configuración sin tarifa pública registradas por separado para su estimación Nivel 3.",
        "fecha_consulta": FECHA_CONSULTA,
        "parametros_internos_nivel_1": e,
        "totales_base": base,
        "sensibilidades": sensibilidades,
        "complementos_4_2a": _calcular_complementos(e, base),
        "contraste_usd_haas_st30l_no_adoptado": {
            "precio_usd": PRECIO_HAAS_ST30L_USD_MTI,
            "eur_a_tipo_bce_2026_12_07": round(PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-07"], 2),
            "eur_a_tipo_bce_2026_12_04": round(PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-04"], 2),
            "cormak_mill1470_nl_vs_de_eur_ud": round(PRECIO_CORMAK_MILL1470_NL_EUR - PRECIO_CORMAK_MILL1470_DE_EUR, 2),
        },
    }


def calcular_censo_electrico(e: dict) -> dict:
    r = e["recuento_u45"]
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
            "modelo_referencia": "Haas ST-30L" if incluir else "Haas ST-30L (plaza de reserva no sumable en base)",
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
            "unidades_reserva_excluidas_de_suma": sum(eq["unidades_reserva"] for eq in equipos if not eq["incluir_en_suma_base"]),
            "suma_potencia_husillo_s1_vmc_kw": round(sum(eq["unidades_base"] * eq["potencia_husillo_s1_kw"] for eq in activos if eq["potencia_husillo_s1_kw"] is not None), 2),
            "suma_potencia_husillo_s6_vmc_kw": round(sum(eq["unidades_base"] * eq["potencia_husillo_s6_kw"] for eq in activos if eq["potencia_husillo_s6_kw"] is not None), 2),
            "suma_potencia_husillo_max_torno_kw": round(sum(eq["unidades_base"] * eq["potencia_husillo_max_kw"] for eq in activos if eq["potencia_husillo_max_kw"] is not None), 2),
            "suma_potencia_acometida_base_sin_opciones_kw": round(sum(eq["unidades_base"] * eq["potencia_acometida_base_sin_opciones_kw"] for eq in activos if eq["potencia_acometida_base_sin_opciones_kw"] is not None), 2),
            "maquinas_acometida_kw_pendiente": sum(eq["unidades_base"] for eq in activos if eq["potencia_acometida_base_sin_opciones_kw"] is None),
            "perifericos_pendientes_kw": {
                "tornos_op20_1": r["op_20_1_activa"],
                "transportadores_viruta_vmc": n_vmc,
                "opciones_husillo_12000_rpm": n_vmc,
                "accionamientos_4_eje": r["cul_01_a"] + r["cul_01_cierres"],
            },
            "aire_comprimido_conocido_l_min": round(sum(eq["unidades_base"] * eq["aire_comprimido"]["caudal_l_min"] for eq in activos if eq["aire_comprimido"] is not None), 2),
            "maquinas_aire_comprimido_pendiente": sum(eq["unidades_base"] for eq in activos if eq["aire_comprimido"] is None),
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
