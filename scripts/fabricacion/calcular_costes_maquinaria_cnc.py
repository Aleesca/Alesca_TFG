"""Estima el CAPEX y amortización lineal (LIS) de maquinaria CNC general (Bloque 4.2a) y el censo eléctrico inicial (Bloque 3) para V300000."""

from fractions import Fraction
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

FUENTES = [
    {"id": "LAGUN-L2000-FICHA", "emisor": "Lagun Machinery", "fecha": "vigente", "valor": "2000x820x820 mm, BBT40, 18,5/26 kW S1/S6, 36/24/42 kW FANUC/FAGOR/HEID., 4,80x3,19 m (56,08 m2 U-45)", "url": "https://www.lagunmachinery.com/en/l-2000/ficha-producto"},
    {"id": "LANDRE-HAAS-VF6-40", "emisor": "Landré NL", "fecha": "2026-12-07", "valor": "Haas VF-6/40 desde 143.995,00 € (comparable Nivel 3)", "url": "https://www.landre.nl/verspaning/freesmachines/verticale-freesmachines/haas-vf-serie/haas-vf-6-40/"},
    {"id": "HAAS-VF6-40-TECH", "emisor": "Haas Automation UK", "fecha": "vigente", "valor": "1626x813x762 mm (-38 mm Z), CT/BT40, 8100 rpm, 22,4 kW máx., ATC 30+1 (Ø152 mm alt.), 113 l/min @ 6,9 bar", "url": "https://www.haas.co.uk/machines/vf-6-40/"},
    {"id": "HAAS-HRT310-TECH", "emisor": "Haas Automation UK", "fecha": "vigente", "valor": "4.º eje ref. geom.: centro 228,60 mm -> volteo Ø457,2 mm (>= Ø450 mm)", "url": "https://www.haas.co.uk/rotaries/hrt310/"},
    {"id": "MACHINESEEKER-ROTARY", "emisor": "Machineseeker", "fecha": "2026-12-07", "valor": "Contexto usado no adoptado: mesas giratorias desde 12.000 €", "url": "https://www.machineseeker.com/Rotary-tables/ci-1310"},
    {"id": "CORMAK-MILL1470", "emisor": "CORMAK (cormak.de)", "fecha": "2026-12-07", "valor": "MILL1470: 71.192,44 € ex VAT; 1300x700x700 mm, 8000 rpm, 15 kW, 25 kVA", "url": "https://cormak.de/product/3390-vertikales-cnc-bearbeitungszentrum-cormak-mill1470-1400700-siemens-sinumerik-5906800308955.html"},
    {"id": "CORMAK-MILL1470-NL", "emisor": "CORMAK (cormak.nl)", "fecha": "2026-12-07", "valor": "MILL1470 contexto: 71.192,56 € ex VAT (+0,12 €/ud vs DE)", "url": "https://www.cormak.nl/product/3390-cnc-bewerkingscentrum-mill-1470-1400x700-siemens-sinumerik-5906800308955.html"},
    {"id": "CORMAK-MILL1780", "emisor": "CORMAK (cormak.de)", "fecha": "2026-12-07", "valor": "MILL 1780: 88.692,44 € ex VAT; 1500x800x700 mm (-100 mm Z), BT50, 8000 rpm, ATC 24, 15 kW, 25 kVA", "url": "https://cormak.de/product/1539-cnc-bearbeitungszentrum-cormak-mill-1780-1700800-siemens-sinumerik-5906800308948.html"},
    {"id": "LANDRE-HAAS-ST30L", "emisor": "Landré NL", "fecha": "2026-12-07", "valor": "Haas ST-30L desde 104.995,00 €", "url": "https://www.landre.nl/verspaning/draaibanken/haas-st-serie/haas-st-30l/"},
    {"id": "HAAS-ST30L-TECH", "emisor": "Haas Automation", "fecha": "vigente", "valor": "ST-30L: 22,4 kW máx., plato 254 mm, Z=1587 mm, aire 113 l/min @ 6,9 bar", "url": "https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html"},
    {"id": "HAAS-ST30L-STANDARD", "emisor": "Haas Automation", "fecha": "vigente", "valor": "Equipamiento estándar ST-30L (plato 254 mm y contrapunto hidráulico)", "url": "https://www.haascnc.com/hr/machines/lathes/st/models/standard/st-30l.html"},
    {"id": "HAAS-ST30L-PREINSTALL", "emisor": "Haas Automation", "fecha": "vigente", "valor": "35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA); aire mín. 5,5 bar", "url": "https://haascnc.com/pre-install-guide/st-30l"},
    {"id": "HAAS-SRP2", "emisor": "Haas Automation", "fecha": "vigente", "valor": "Provisión de luneta SRP-2 (opción de configuración sin tarifa pública EUR)", "url": "https://haascnc.com/reference-container/Technical-Details/Options/product-options/srp-2.html"},
    {"id": "MTI-HAAS-ST30L", "emisor": "Machine Tool Index", "fecha": "2026-10-02", "valor": "Contraste US secundario no adoptado: 119.995 USD", "url": "https://machinetoolindex.com/machines/haas-st-30l"},
    {"id": "BCE-FX-GRAFICO-20261207", "emisor": "BCE", "fecha": "2026-12-07", "valor": "1 EUR = 1,0865 USD", "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html"},
    {"id": "BCE-FX-PDF-20261204", "emisor": "BCE", "fecha": "2026-12-04", "valor": "1 EUR = 1,0801 USD", "url": "https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261204.pdf"},
    {"id": "LEY-27-2014-LIS", "emisor": "BOE", "fecha": "2014-11-27", "valor": "art. 12.1.a Maquinaria: coef. máx. 12 %, período máx. 18 años", "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328"},
    {"id": "RD-634-2015-RIS", "emisor": "BOE", "fecha": "2015-07-10", "valor": "art. 4.2 multi-turno (excluye elementos de uso continuado por naturaleza técnica)", "url": "https://www.boe.es/buscar/pdf/2015/BOE-A-2015-7771-consolidado.pdf"},
]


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
        "sha256": {p.relative_to(ROOT).as_posix(): datos.digest(p) for p in (ENCAJE_COMERCIAL, RENDIMIENTO, DIMENSIONADO)},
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
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "totales_base": base,
        "sensibilidades": sensibilidades,
        "partidas_no_valoradas_en_base_4_2a": [
            "37 conjuntos 4.º eje (accionamiento + mesa >= Ø450 mm / centro >= 225 mm, ref. geom. Haas HRT310 + puente + contrapunto)",
            "50 VMC: ajuste de configuración Z >= 800 mm (-38 mm en VF-6/40 vs 820 mm Lagun L2000), husillo 12.000 rpm y extractor de virutas",
            "5 TAP-01: compatibilidad ATC fresa Ø160 mm (R245-160Q40-12H; contraste Ø114 mm RA200-114R38-13M)",
            "OP-20-1: provisión de luneta (SRP-2) + luneta hidráulica + extractor de virutas",
            "Entrega, rigging, instalación y puesta en marcha de las 51 máquinas",
        ],
        "contraste_usd_haas_st30l_no_adoptado": {
            "precio_usd": PRECIO_HAAS_ST30L_USD_MTI,
            "eur_a_tipo_bce_2026_12_07": round(PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-07"], 2),
            "eur_a_tipo_bce_2026_12_04": round(PRECIO_HAAS_ST30L_USD_MTI / BCE_EUR_USD["2026-12-04"], 2),
            "cormak_mill1470_nl_vs_de_eur_ud": round(PRECIO_CORMAK_MILL1470_NL_EUR - PRECIO_CORMAK_MILL1470_DE_EUR, 2),
        },
        "fuentes": FUENTES,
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
        "fuentes_internas_sha256": e["sha256"],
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
        "fuentes": [f for f in FUENTES if f["id"] in {"LAGUN-L2000-FICHA", "HAAS-VF6-40-TECH", "HAAS-ST30L-TECH", "HAAS-ST30L-PREINSTALL"}],
    }


def main() -> None:
    entradas = _leer_entradas()
    datos.save(DESTINO, calcular_modelo(entradas), ensure_ascii=False, indent=2)
    datos.save(DESTINO_CENSO, calcular_censo_electrico(entradas), ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DESTINO_CENSO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
