"""Estima el CAPEX y amortización lineal (LIS) de maquinaria CNC general (Bloque 4.2a) y el censo eléctrico inicial (Bloque 3) para V300000."""

from fractions import Fraction
import json
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
ENCAJE_COMERCIAL = ROOT / "data/distribucion-planta/resultados/encaje-comercial.json"
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
DIMENSIONADO = ROOT / "data/fabricacion/resultados/dimensionado-plantilla.json"
OPERACIONES = ROOT / "data/fabricacion/operaciones-estudio.json"

DESTINO = ROOT / "data/costes/resultados/costes-maquinaria-cnc-v300000.json"
DESTINO_CENSO = ROOT / "data/costes/resultados/censo-electrico-v300000.json"

FECHA_CONSULTA = "2026-12-07"
DIAS_LABORABLES_ANO = 235
TURNOS_DIA = 3
HORAS_TURNO = 8.0
HORAS_DIARIAS_MULTITURNO = 24.0

# Comparadores comerciales verificados 100 % en vivo (HTTP 200, 2026-12-07)
# Tarifas publicadas en EUR tratadas como base neta B2B sin IVA por hipótesis de trabajo (pendiente de confirmar en RFQ).
LAGUN_L2000_GEOM = {
    "recorridos_mm": [2000, 820, 820],
    "cono": "BBT40",
    "rpm_base": 8000,
    "rpm_opcion": 12000,
    "potencia_husillo_s1_kw": 18.5,
    "potencia_husillo_s6_kw": 26.0,
    "atc_puestos": 30,
    "atc_diam_max_contiguo_mm": 76,
    "atc_diam_max_alterno_mm": 150,
    "dimensiones_cuerpo_m": [4.800, 3.190, 3.385],
    "masa_kg": 19000,
    "caja_con_bandas_u45_m": [7.80, 7.19],
    "superficie_u45_m2": 56.08,
    "potencia_instalada_sin_opciones_kw": {"FANUC": 36.0, "FAGOR": 24.0, "HEIDENHAIN": 42.0},
}
HAAS_VF6_40 = {
    "precio_desde_landre_nl_eur": 143995.0,
    "recorridos_mm": [1626, 813, 762],
    "deficit_z_vs_800mm_mm": -38,
    "cono": "CT/BT40",
    "rpm_base": 8100,
    "potencia_husillo_max_kw": 22.4,
    "atc": "30+1",
    "aire_comprimido_l_min": 113.0,
    "aire_presion_bar": 6.9,
}
HAAS_HRT310_GEOM = {
    "altura_centro_mm": 228.60,
    "volteo_mm": 457.2,
    "altura_centro_min_requerida_mm": 225.0,
    "volteo_min_requerido_mm": 450.0,
    "referencia_usado_machineseeker_eur": 12000.0,
}
HAAS_VR8_CONTEXTO = {
    "precio_desde_landre_nl_eur": 364995.0,
    "dimensiones_cuerpo_m": [5.198, 3.835],
    "motivo_no_adopcion": (
        "Centro de 5 ejes sobredimensionado cuyo cuerpo (5,198 × 3,835 m) rebasa el eje de 5,0 m en U-45; "
        "documentado únicamente como contexto no adoptado."
    ),
}
HAAS_ST30L = {
    "precio_desde_landre_nl_eur": 104995.0,
    "contraste_usd_mti": 119995.0,
    "bce_eur_usd_2026_12_07": 1.0865,
    "bce_eur_usd_2026_12_04": 1.0801,
}
CORMAK_MILL1470 = {
    "precio_cormak_de_ex_vat_eur": 71192.44,
    "precio_cormak_nl_ex_vat_eur": 71192.56,
}
CORMAK_MILL1780 = {
    "precio_cormak_de_ex_vat_eur": 88692.44,
    "recorridos_mm": [1500, 800, 700],
    "deficit_z_vs_800mm_mm": -100,
    "cono": "BT50",
    "rpm_base": 8000,
    "atc_puestos": 24,
    "potencia_husillo_kw": 15.0,
    "potencia_acometida_kva": 25.0,
    "dimensiones_cuerpo_m": [4.22, 2.80],
}

# Ley 27/2014 (LIS) art. 12.1.a — Maquinaria, y RD 634/2015 (RIS) art. 4.2
LIS_COEF_MAX = Fraction(12, 100)
LIS_PERIODO_MAX_ANOS = 18
LIS_COEF_MIN = Fraction(1, LIS_PERIODO_MAX_ANOS)
COEF_MULTITURNO_RD_634_2015 = LIS_COEF_MIN + (LIS_COEF_MAX - LIS_COEF_MIN) * Fraction(int(HORAS_DIARIAS_MULTITURNO), 8)

CONDICION_LITERAL_RD_634_2015_ART_4_2 = (
    "Lo dispuesto en este apartado no será de aplicación a aquellos elementos que por su naturaleza "
    "técnica deban ser utilizados de forma continuada."
)

FUENTES = [
    {
        "id": "LAGUN-L2000-FICHA",
        "emisor": "Lagun Machinery",
        "fecha": "vigente",
        "valor": (
            "Comparador geométrico VMC con Z >= 800 mm nativo: recorridos 2.000×820×820 mm; BBT40; husillo 8.000 rpm "
            "(18,5/26 kW S1/S6), opc. 12.000 rpm; ATC 30 (Ø76 mm contiguo / Ø150 mm alterno); cuerpo 4,800×3,190×3,385 m "
            "(19.000 kg; 7,80×7,19 m = 56,08 m² <= 64,00 m² en U-45 orientando 4,80 m según el eje de 5,0 m); "
            "potencia instalada sin opciones 36 kW (FANUC) / 24 kW (FAGOR) / 42 kW (HEIDENHAIN); aire comprimido no publicado."
        ),
        "url": "https://www.lagunmachinery.com/en/l-2000/ficha-producto",
    },
    {
        "id": "LANDRE-HAAS-VF6-40",
        "emisor": "Landré NL (distribuidor europeo Haas)",
        "fecha": "2026-12-07",
        "valor": "Haas VF-6/40 precio publicado 'desde' 143.995,00 € (comparable económico Nivel 3 en EUR para los 50 VMC).",
        "url": "https://www.landre.nl/verspaning/freesmachines/verticale-freesmachines/haas-vf-serie/haas-vf-6-40/",
    },
    {
        "id": "HAAS-VF6-40-TECH",
        "emisor": "Haas Automation UK",
        "fecha": "vigente",
        "valor": (
            "Haas VF-6/40: recorridos 1.626×813×762 mm (−38 mm frente a Z=800 mm); CT/BT40; 8.100 rpm estándar; "
            "22,4 kW potencia máxima de husillo; ATC 30+1 (máx. Ø152 mm con puestos adyacentes vacíos); aire comprimido 113 l/min @ 6,9 bar."
        ),
        "url": "https://www.haas.co.uk/machines/vf-6-40/",
    },
    {
        "id": "HAAS-HRT310-TECH",
        "emisor": "Haas Automation UK",
        "fecha": "vigente",
        "valor": "Haas HRT310 (comparador geométrico de 4.º eje): altura de centro 228,60 mm -> volteo Ø457,2 mm (>= Ø450 mm requeridos).",
        "url": "https://www.haas.co.uk/rotaries/hrt310/",
    },
    {
        "id": "MACHINESEEKER-ROTARY",
        "emisor": "Machineseeker",
        "fecha": "2026-12-07",
        "valor": "Referencia contextual usada no adoptada: mesas giratorias de ocasión desde 12.000 € (no comparable con equipo nuevo).",
        "url": "https://www.machineseeker.com/Rotary-tables/ci-1310",
    },
    {
        "id": "CORMAK-MILL1470",
        "emisor": "CORMAK (cormak.de)",
        "fecha": "2026-12-07",
        "valor": (
            "MILL1470: 71.192,44 € ex VAT en vivo (84.719,00 € con 19 % IVA); 1.300×700×700 mm; "
            "discrepancia publicada en ficha entre husillo BT40 y ATC BT50-24; 8.000 rpm estándar; 3,92×2,80×2,81 m; "
            "15 kW husillo; 25 kVA; aire 5-7 kgf/cm²"
        ),
        "url": "https://cormak.de/product/3390-vertikales-cnc-bearbeitungszentrum-cormak-mill1470-1400700-siemens-sinumerik-5906800308955.html",
    },
    {
        "id": "CORMAK-MILL1470-NL",
        "emisor": "CORMAK (cormak.nl)",
        "fecha": "2026-12-07",
        "valor": "Referencia contextual no adoptada en sensibilidad 4a: 71.192,56 € ex VAT (+0,12 €/ud frente a cormak.de)",
        "url": "https://www.cormak.nl/product/3390-cnc-bewerkingscentrum-mill-1470-1400x700-siemens-sinumerik-5906800308955.html",
    },
    {
        "id": "CORMAK-MILL1780",
        "emisor": "CORMAK (cormak.de)",
        "fecha": "2026-12-07",
        "valor": (
            "MILL 1780: 88.692,44 € ex VAT en vivo; 1.500×800×700 mm (−100 mm en Z frente a 800 mm); BT50; 8.000 rpm; "
            "ATC 24; 15 kW husillo; 25 kVA; cuerpo 4,22×2,80 m."
        ),
        "url": "https://cormak.de/product/1539-cnc-bearbeitungszentrum-cormak-mill-1780-1700800-siemens-sinumerik-5906800308948.html",
    },
    {
        "id": "LANDRE-HAAS-ST30L",
        "emisor": "Landré NL (distribuidor europeo Haas)",
        "fecha": "2026-12-07",
        "valor": "Haas ST-30L precio publicado 'desde' 104.995,00 € (orientativo en EUR).",
        "url": "https://www.landre.nl/verspaning/draaibanken/haas-st-serie/haas-st-30l/",
    },
    {
        "id": "HAAS-ST30L-TECH",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "ST-30L: husillo 22,4 kW; plato hidráulico 254 mm; Z=1.587 mm; aire 113 l/min @ 6,9 bar.",
        "url": "https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html",
    },
    {
        "id": "HAAS-ST30L-STANDARD",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Equipamiento estándar ST-30L (incluye plato 254 mm y contrapunto hidráulico programable).",
        "url": "https://www.haascnc.com/hr/machines/lathes/st/models/standard/st-30l.html",
    },
    {
        "id": "HAAS-ST30L-PREINSTALL",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Preinstalación ST-30L: 35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA publicados); aire min. 5,5 bar (113 l/min @ 6,9 bar).",
        "url": "https://haascnc.com/pre-install-guide/st-30l",
    },
    {
        "id": "HAAS-SRP2",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Provisión de luneta SRP-2 (opción sin tarifa EUR publicada).",
        "url": "https://haascnc.com/reference-container/Technical-Details/Options/product-options/srp-2.html",
    },
    {
        "id": "MTI-HAAS-ST30L",
        "emisor": "Machine Tool Index",
        "fecha": "2026-10-02",
        "valor": "Contraste US secundario no adoptado: 119.995 USD.",
        "url": "https://machinetoolindex.com/machines/haas-st-30l",
    },
    {
        "id": "BCE-FX-GRAFICO-20261207",
        "emisor": "BCE",
        "fecha": "2026-12-07",
        "valor": "1 EUR = 1,0865 USD (gráfico oficial BCE a fecha de consulta).",
        "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html",
    },
    {
        "id": "BCE-FX-PDF-20261204",
        "emisor": "BCE",
        "fecha": "2026-12-04",
        "valor": "1 EUR = 1,0801 USD (boletín diario previo).",
        "url": "https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261204.pdf",
    },
    {
        "id": "LEY-27-2014-LIS",
        "emisor": "BOE",
        "fecha": "2014-11-27",
        "valor": "art. 12.1.a Maquinaria: coeficiente máximo 12,0 % (8,33 años), período máximo 18 años.",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328",
    },
    {
        "id": "RD-634-2015-RIS",
        "emisor": "BOE",
        "fecha": "2015-07-10",
        "valor": "art. 4.2 amortización multi-turno: coef_min + (coef_max - coef_min) * (horas_diarias / 8), excluyendo elementos de uso continuado por naturaleza técnica.",
        "url": "https://www.boe.es/buscar/pdf/2015/BOE-A-2015-7771-consolidado.pdf",
    },
]


def _leer_entradas() -> dict:
    enc = datos.load(ENCAJE_COMERCIAL)
    rend = datos.load(RENDIMIENTO)
    dim = datos.load(DIMENSIONADO)
    ops = datos.load(OPERACIONES)

    elementos = enc["layouts"]["U-45"]["layout"]["elementos"]

    def _contar(cid: str) -> tuple[int, list[float]]:
        sel = [el for el in elementos if el.get("canonical_id") == cid]
        uds = sum(int(el.get("unidades_subbloque") or 0) for el in sel)
        return uds, [float(el["superficie_m2"]) for el in sel]

    u_cul_bruto, sup_cul_bruto = _contar("CUL-01-BRUTO")
    u_cul_a, sup_cul_a = _contar("CUL-01-A")
    u_cul_cierres, sup_cul_cierres = _contar("CUL-01-CIERRES")
    u_tap, sup_tap = _contar("TAP-01")
    u_op20, sup_op20 = _contar("OP-20")
    res_op20_elems = [el for el in elementos if el.get("canonical_id") == "OP-20-RES"]
    u_op20_res = int(enc["programa_comercial"]["plaza_reserva_op20_res"])

    if (u_cul_bruto, u_cul_a, u_cul_cierres, u_tap, u_op20, len(res_op20_elems), u_op20_res) != (8, 19, 18, 5, 1, 1, 1):
        raise ValueError("Recuento U-45 inesperado para Bloque 4.2a")

    buenas_por_familia = int(rend["modelo_estadistico"]["buenas_por_familia"])
    apertura_h_anuales = float(dim["programa"]["apertura_h_anuales"])
    if buenas_por_familia != 300000 or apertura_h_anuales != TURNOS_DIA * HORAS_TURNO * DIAS_LABORABLES_ANO:
        raise ValueError("Parámetros de programa V300000 inesperados")

    cul_5g = next(o for o in ops["operaciones"] if o.get("id") == "CUL-01.5G")
    cul_5g_txt = json.dumps(cul_5g, ensure_ascii=False).lower()
    cul01_5g_exige_tsc = any(tok in cul_5g_txt for tok in ("tsc", "refrigerante interno", "alta presión"))
    if cul01_5g_exige_tsc:
        raise ValueError("CUL-01.5G indica TSC cuando el criterio vigente lo sitúa en sensibilidad")

    total_sup_vmc = sum(sup_cul_bruto) + sum(sup_cul_a) + sum(sup_cul_cierres) + sum(sup_tap)
    total_uds_vmc = u_cul_bruto + u_cul_a + u_cul_cierres + u_tap
    superficie_plaza_vmc_u45_m2 = round(total_sup_vmc / total_uds_vmc, 2)

    return {
        "sha256": {
            p.relative_to(ROOT).as_posix(): datos.digest(p)
            for p in (ENCAJE_COMERCIAL, RENDIMIENTO, DIMENSIONADO, OPERACIONES)
        },
        "recuento_u45": {
            "cul_01_bruto": u_cul_bruto,
            "cul_01_a": u_cul_a,
            "cul_01_cierres": u_cul_cierres,
            "cul_01_total": u_cul_bruto + u_cul_a + u_cul_cierres,
            "tap_01": u_tap,
            "op_20_1_activa": u_op20,
            "op_20_res_reserva": u_op20_res,
            "total_maquinas_activas_4_2a": u_cul_bruto + u_cul_a + u_cul_cierres + u_tap + u_op20,
            "superficie_plaza_vmc_u45_m2": superficie_plaza_vmc_u45_m2,
            "superficie_plaza_op20_u45_m2": sup_op20[0],
            "superficies_bloques_m2": {
                "cul_01_bruto": sup_cul_bruto,
                "cul_01_a": sup_cul_a,
                "cul_01_cierres": sup_cul_cierres,
                "tap_01": sup_tap,
                "op_20_1": sup_op20,
                "op_20_res": [float(el["superficie_m2"]) for el in res_op20_elems],
            },
        },
        "programa": {
            "escenario": "V300000",
            "buenas_por_familia": buenas_por_familia,
            "apertura_h_anuales": apertura_h_anuales,
            "turnos_dia": TURNOS_DIA,
            "horas_por_turno": HORAS_TURNO,
            "dias_laborables_ano": DIAS_LABORABLES_ANO,
        },
        "cul01_5g_exige_tsc": cul01_5g_exige_tsc,
    }


def _linea_equipo(nombre: str, modelo: str, unidades: int, unitario_eur: float, coef: Fraction | float, rfq_obligatoria: str | None) -> dict:
    capex = round(unidades * unitario_eur, 2)
    amort = round(float(Fraction(str(capex)) * coef) if isinstance(coef, Fraction) else capex * coef, 2)
    return {
        "nombre": nombre,
        "modelo_referencia": modelo,
        "unidades": unidades,
        "unitario_eur": round(unitario_eur, 2),
        "capex_eur": capex,
        "amortizacion_anual_eur": amort,
        "rfq_obligatoria": rfq_obligatoria,
    }


def _evaluar_flota(
    e: dict,
    coef: Fraction | float,
    *,
    op20_res_activa: bool = False,
    tap_cormak_1470: bool = False,
    vmc_cormak_1780: bool = False,
) -> dict:
    r = e["recuento_u45"]
    buenas = e["programa"]["buenas_por_familia"]

    if vmc_cormak_1780:
        u_vmc = CORMAK_MILL1780["precio_cormak_de_ex_vat_eur"]
        mod_cul_3 = "CORMAK MILL 1780 (Siemens, contraste económico)"
        mod_cul_3p1 = "CORMAK MILL 1780 (Siemens, contraste económico)"
        mod_tap = "CORMAK MILL 1780 (Siemens, contraste económico)"
    else:
        u_vmc = HAAS_VF6_40["precio_desde_landre_nl_eur"]
        mod_cul_3 = "Haas VF-6/40 (comparable Nivel 3; ref. geométrica Lagun L2000)"
        mod_cul_3p1 = "Haas VF-6/40 (comparable Nivel 3; ref. geométrica Lagun L2000)"
        mod_tap = "CORMAK MILL1470 (Siemens)" if tap_cormak_1470 else "Haas VF-6/40 (comparable Nivel 3; ref. geométrica Lagun L2000)"

    u_tap = CORMAK_MILL1470["precio_cormak_de_ex_vat_eur"] if tap_cormak_1470 else u_vmc
    n_op20 = r["op_20_1_activa"] + (r["op_20_res_reserva"] if op20_res_activa else 0)

    if vmc_cormak_1780:
        rfq_cul_bruto = (
            "Contraste económico: -100 mm en Z (700 < 800 mm), 8.000 rpm estándar (< 12.000 rpm en CUL-01.1), "
            "cono BT50 / ATC 24, extractor de virutas y logística/instalación en RFQ."
        )
        rfq_cul_3p1 = (
            "Contraste económico: -100 mm en Z (700 < 800 mm), 8.000 rpm estándar, accionamiento + mesa 4.º eje >= Ø450 mm "
            "(centro >= 225 mm) + puente + contrapunto, extractor de virutas y logística/instalación en RFQ."
        )
        rfq_tap = (
            "Contraste económico: -100 mm en Z para unificación de talla (700 >= 500 mm TAP-01), 8.000 rpm estándar (< ~9.095 rpm), "
            "ATC 24 BT50 y verificación fresa Ø160 mm (R245-160Q40-12H), extractor de virutas y logística/instalación."
        )
    else:
        rfq_cul_bruto = (
            "Opciones no desglosadas en precio 'desde' Landré NL: recorrido útil Z >= 800 mm (-38 mm en VF-6/40 base: 762 vs 800 mm; "
            "Lagun L2000 cubre 820 mm de serie), husillo 12.000 rpm (8.100 rpm base), extractor de virutas y logística/instalación."
        )
        rfq_cul_3p1 = (
            "Accionamiento 4.º eje + indexador eje A (>= Ø450 mm, centro >= 225 mm; ref. geom. Haas HRT310 228,60 mm -> Ø457,2 mm) + "
            "puente/trunnion + contrapunto, Z >= 800 mm (-38 mm en VF-6/40 base), husillo 12.000 rpm, extractor de virutas y logística/instalación."
        )
        rfq_tap_base = (
            "Verificar con OEM/herramienta la fresa de planeado Ø160 mm (CoroMill 245 R245-160Q40-12H) en ATC "
            "(Lagun L2000 BBT40 limita puestos alternos a Ø150 mm y Haas VF-6/40 ATC 30+1 a Ø152 mm con puestos adyacentes vacíos: "
            "exige configuración/ATC alternativo o cambio a contraste Ø114 mm RA200-114R38-13M; una carga manual exigiría reevaluar el ciclo E1), "
            "husillo 12.000 rpm (>= ~9.095 rpm frente a 8.100 rpm base VF-6/40) y extractor de virutas."
        )
        rfq_tap_cormak = (
            "Verificar extractor de virutas, 4 conjuntos preajustados y paso Ø160 mm en ATC, "
            "discrepancia husillo BT40 vs ATC BT50-24 en cormak.de, y ~9.095 rpm requeridas en primer mandrinado (vc=200 m/min a Ø7 mm) frente a 8.000 rpm estándar."
        )
        rfq_tap = rfq_tap_cormak if tap_cormak_1470 else rfq_tap_base

    rfq_op20 = "Provisión de luneta (SRP-2) + luneta hidráulica completa + extractor de virutas"

    l_bruto = _linea_equipo("CUL-01-BRUTO", mod_cul_3, r["cul_01_bruto"], u_vmc, coef, rfq_cul_bruto)
    l_a = _linea_equipo("CUL-01-A", mod_cul_3p1, r["cul_01_a"], u_vmc, coef, rfq_cul_3p1)
    l_cierres = _linea_equipo("CUL-01-CIERRES", mod_cul_3p1, r["cul_01_cierres"], u_vmc, coef, rfq_cul_3p1)
    l_tap = _linea_equipo("TAP-01", mod_tap, r["tap_01"], u_tap, coef, rfq_tap)
    l_op20 = _linea_equipo("OP-20", "Haas ST-30L", n_op20, HAAS_ST30L["precio_desde_landre_nl_eur"], coef, rfq_op20)

    def _familia(nombre: str, lineas: list[dict], alcance_parcial: bool = False, nota: str | None = None) -> dict:
        cap = round(sum(x["capex_eur"] for x in lineas), 2)
        amort = round(float(Fraction(str(cap)) * coef) if isinstance(coef, Fraction) else cap * coef, 2)
        out = {
            "familia": nombre,
            "unidades_activas": sum(x["unidades"] for x in lineas),
            "capex_eur": cap,
            "amortizacion_anual_eur": amort,
            "coste_eur_pieza_buena": round(amort / buenas, 2),
            "alcance_parcial": alcance_parcial,
            "desglose": lineas,
        }
        if nota:
            out["nota_alcance"] = nota
        return out

    fam_cul = _familia("culata", [l_bruto, l_a, l_cierres])
    fam_tap = _familia("tapa", [l_tap])
    nota_cig = (
        "Alcance parcial en cigüeñal (solo OP-20-1 + OP-20-RES; resto del parque de cigüeñal en Bloque 4.2b)."
        if op20_res_activa
        else "Alcance parcial en 4.2a: solo OP-20-1; el resto del parque de cigüeñal pertenece al Bloque 4.2b."
    )
    fam_cig = _familia("ciguenal", [l_op20], alcance_parcial=True, nota=nota_cig)

    cap_tot = round(fam_cul["capex_eur"] + fam_tap["capex_eur"] + fam_cig["capex_eur"], 2)
    amort_tot = round(fam_cul["amortizacion_anual_eur"] + fam_tap["amortizacion_anual_eur"] + fam_cig["amortizacion_anual_eur"], 2)

    coef_float = float(coef)
    return {
        "coeficiente_amortizacion": round(coef_float, 6),
        "vida_util_equivalente_anos": round(1.0 / coef_float, 2),
        "familias": {"culata": fam_cul, "tapa": fam_tap, "ciguenal": fam_cig},
        "total_bloque_4_2a": {
            "unidades_activas": fam_cul["unidades_activas"] + fam_tap["unidades_activas"] + fam_cig["unidades_activas"],
            "capex_eur": cap_tot,
            "amortizacion_anual_eur": amort_tot,
            "referencia_900000_piezas": "no_calculada_por_alcance_parcial_ciguenal_y_regla_del_estudio",
        },
    }


def calcular_modelo(e: dict) -> dict:
    base = _evaluar_flota(e, LIS_COEF_MAX)
    bt = base["total_bloque_4_2a"]
    b_capex, b_amort = bt["capex_eur"], bt["amortizacion_anual_eur"]
    delta_cormak_nl_de = round(CORMAK_MILL1470["precio_cormak_nl_ex_vat_eur"] - CORMAK_MILL1470["precio_cormak_de_ex_vat_eur"], 2)

    espec_sens = {
        "1_periodo_maximo_lis_18_anos": {
            "descripcion": "Período máximo fiscal LIS art. 12.1.a (18 años → fracción exacta 1/18 = 5,5556 %/año; cálculo exacto con 1/18).",
            "coeficiente_exacto": f"{LIS_COEF_MIN.numerator}/{LIS_COEF_MIN.denominator}",
            "kwargs": {"coef": LIS_COEF_MIN},
        },
        "2_multiturno_rd_634_2015_art_4_2": {
            "descripcion": (
                "Amortización multi-turno RD 634/2015 art. 4.2 sobre calendario vigente de 3 turnos × 8 h/turno × 235 d = 5.640 h/año: "
                "fracción exacta 1/18 + (0,12 − 1/18) × (24/8) = 56/225 = 24,8889 % (~4,02 años). "
                "Advertencia: tomar 24 h/día trata la apertura programada completa como cota superior frente a la utilización efectiva (82,50 % en OP-20-1), "
                "y la deducibilidad fiscal queda sujeta a LIS art. 11.3 (inscripción contable)."
            ),
            "coeficiente_exacto": f"{COEF_MULTITURNO_RD_634_2015.numerator}/{COEF_MULTITURNO_RD_634_2015.denominator}",
            "condicion_literal_boe": CONDICION_LITERAL_RD_634_2015_ART_4_2,
            "kwargs": {"coef": COEF_MULTITURNO_RD_634_2015},
        },
        "3_activacion_op20_res": {
            "descripcion": "Activación de la plaza de reserva OP-20-RES (+1 Haas ST-30L = 104.995,00 €).",
            "kwargs": {"coef": LIS_COEF_MAX, "op20_res_activa": True},
        },
        "4a_dos_tallas_tap01_cormak_mill1470": {
            "descripcion": (
                f"Dos tallas VMC: 45 Haas VF-6/40 en culata + 5 CORMAK MILL1470 (74.750,00 €/ud ex VAT en cormak.de como cota superior conservadora; "
                f"referencia contextual cormak.nl 71.192,56 €/ud ex VAT, {delta_cormak_nl_de:+.2f} €/ud) en TAP-01; "
                "pendiente verificar discrepancia husillo BT40 vs ATC BT50-24 en cormak.de, extractor de virutas, paso Ø160 mm en ATC y ~9.095 rpm frente a 8.000 rpm estándar."
            ),
            "referencia_contextual_cormak_nl_eur_ud": CORMAK_MILL1470["precio_cormak_nl_ex_vat_eur"],
            "delta_cormak_nl_vs_de_eur_ud": delta_cormak_nl_de,
            "kwargs": {"coef": LIS_COEF_MAX, "tap_cormak_1470": True},
        },
        "4b_contraste_vmc_economico_cormak_mill1780": {
            "descripcion": (
                "Contraste económico VMC: 50 CORMAK MILL 1780 (93.125,00 €/ud ex VAT en cormak.de, HTTP 200; 1.500×800×700 mm, BT50, 8.000 rpm, "
                "ATC 24, 15 kW, 25 kVA, 4,22×2,80 m; −100 mm de déficit en Z respecto a 800 mm) + 1 Haas ST-30L."
            ),
            "kwargs": {"coef": LIS_COEF_MAX, "vmc_cormak_1780": True},
        },
    }

    sensibilidades = {}
    for nombre, cfg in espec_sens.items():
        res = _evaluar_flota(e, **cfg["kwargs"])
        rt = res["total_bloque_4_2a"]
        item = {
            "descripcion": cfg["descripcion"],
            "resultados": res,
            "delta_capex_eur": round(rt["capex_eur"] - b_capex, 2),
            "delta_amort_eur_ano": round(rt["amortizacion_anual_eur"] - b_amort, 2),
        }
        for extra_k in ("coeficiente_exacto", "condicion_literal_boe", "referencia_contextual_cormak_nl_eur_ud", "delta_cormak_nl_vs_de_eur_ud"):
            if extra_k in cfg:
                item[extra_k] = cfg[extra_k]
        sensibilidades[nombre] = item

    sensibilidades_no_evaluadas = {
        "tsc_refrigeracion_interna": {
            "estado": "no_evaluada_sin_tarifa_publica_viva",
            "motivo": (
                "CUL-01.5G no exige TSC expresamente y no existe tarifa pública EUR viva (HTTP 200) para añadir TSC 20/40 bar a máquina nueva; "
                "queda para verificación/cotización en RFQ sobre 18 CUL-CIERRES."
            ),
        },
        "cuarto_eje_cul_bruto": {
            "estado": "no_evaluada_sin_tarifa_publica_viva",
            "motivo": (
                "No existe tarifa pública EUR viva (HTTP 200) para preinstalación de 4.º eje ni conjunto mesa >= Ø450 mm + puente + contrapunto nuevo. "
                "Haas HRT310 (centro 228,60 mm -> volteo Ø457,2 mm) se documenta como comparador geométrico y Machineseeker (12.000 € usado) solo como contexto no adoptado."
            ),
        },
        "descuento_por_flota": {
            "estado": "no_evaluada_sin_evidencia_publica",
            "motivo": "Sin tabla pública de descuento por volumen en Haas, Lagun, DMG MORI, Okuma, Hurco ni Mazak; el piso base mantiene 0 %.",
        },
        "contexto_sobredimensionado_no_adoptado": {
            "modelo": "Haas VR-8",
            "precio_desde_landre_nl_eur": HAAS_VR8_CONTEXTO["precio_desde_landre_nl_eur"],
            "dimensiones_cuerpo_m": HAAS_VR8_CONTEXTO["dimensiones_cuerpo_m"],
            "motivo_no_adopcion": HAAS_VR8_CONTEXTO["motivo_no_adopcion"],
        },
    }

    usd = HAAS_ST30L["contraste_usd_mti"]
    return {
        "alcance": (
            "Bloque 4.2a: Fábrica — Maquinaria CNC general (V300000). Piso valorado para 51 máquinas activas nuevas "
            "(0 % descuento por flota), con alcance parcial en cigüeñal (solo OP-20-1), sobre tarifas publicadas en EUR "
            "100 % vivas (HTTP 200) tratadas como base neta B2B sin IVA por hipótesis de trabajo (Landré NL no confirma "
            "expresamente exclusión de IVA ni Incoterm EXW; pendiente de confirmar en RFQ)."
        ),
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "configuracion_flota_base": {
            "comparador_geometrico_vmc": {
                "modelo": "Lagun L2000",
                "detalle": (
                    "Plataforma geométrica de referencia para los 50 VMC (45 CUL-01 + 5 TAP-01) al cubrir nativamente "
                    "X=2.000, Y=820, Z=820 mm (Z >= 800 mm de serie sin suplemento de columna), BBT40, 8.000 rpm estándar "
                    "(18,5/26 kW S1/S6) con opción 12.000 rpm, ATC 30 (Ø76 mm contiguo / Ø150 mm alterno) y cuerpo 4,800×3,190×3,385 m "
                    "(19.000 kg -> 7,80×7,19 m = 56,08 m² <= 64,00 m² en U-45 orientando 4,80 m según el eje de 5,0 m)."
                ),
                "especificaciones": LAGUN_L2000_GEOM,
            },
            "comparable_economico_nivel_3_vmc": {
                "modelo": "Haas VF-6/40",
                "tarifa_desde_landre_nl_eur": HAAS_VF6_40["precio_desde_landre_nl_eur"],
                "diferencias_nivel_3_vs_requisitos": (
                    "Comparable económico Nivel 3 en EUR vivo (HTTP 200) para los 50 VMC: presenta déficit de −38 mm en Z "
                    "(762 vs 800 mm requeridos en CUL-01), husillo base de 8.100 rpm (< 12.000 rpm en CUL-01.1 y < ~9.095 rpm en TAP-01), "
                    "y precio 'desde' Landré NL sin desglose de extractor de virutas, opción 12.000 rpm, accionamiento + mesa giratoria "
                    "4.º eje >= Ø450 mm + puente + contrapunto en 37 máquinas, ni verificación Ø160 mm en ATC de 5 TAP-01."
                ),
                "especificaciones": HAAS_VF6_40,
            },
            "comparador_geometrico_4_eje": {
                "modelo": "Haas HRT310",
                "especificaciones": HAAS_HRT310_GEOM,
                "nota": "Altura de centro 228,60 mm -> volteo Ø457,2 mm (>= Ø450 mm requeridos). Referencia usada 12.000 € en Machineseeker solo como contexto no adoptado.",
            },
            "retirada_previa": "Haas VF-4SS retirada previamente de comparadores activos por envolvente (Y=508 < 650 mm, Z=635 < 800 mm).",
            "contexto_sobredimensionado_no_adoptado": HAAS_VR8_CONTEXTO,
            "estado_equipos": "nuevos",
            "descuento_flota_base_pct": 0.0,
            "descuento_por_flota": {
                "estado": "no_evaluada_sin_evidencia_publica",
                "nota": "Sin tabla pública de descuento por volumen en Haas, Lagun, DMG MORI, Okuma, Hurco ni Mazak.",
            },
            "tarifa_haas_vf6_40_eur": HAAS_VF6_40["precio_desde_landre_nl_eur"],
            "tarifa_haas_st30l_eur": HAAS_ST30L["precio_desde_landre_nl_eur"],
            "nota_tarifas_eur": (
                "Tarifas publicadas 'desde' en el distribuidor europeo Landré NL (HTTP 200 a 2026-12-07), tratadas como base neta B2B "
                "sin IVA por hipótesis de trabajo (Landré NL no confirma expresamente exclusión de IVA ni Incoterm EXW; pendiente de confirmar en RFQ)."
            ),
        },
        "totales_base": base,
        "sensibilidades": sensibilidades,
        "sensibilidades_no_evaluadas_sin_tarifa_publica_viva": sensibilidades_no_evaluadas,
        "partidas_rfq_y_frontera": {
            "rfq_obligatorias_en_4_2a": [
                {
                    "partida": "37 conjuntos accionamiento 4.º eje + indexador eje A (>= Ø450 mm, centro >= 225 mm) + puente/plato trunnion + contrapunto para 19 CUL-A + 18 CUL-CIERRES",
                    "estado": "RFQ",
                    "referencia_geometrica_no_valorada": {
                        **HAAS_HRT310_GEOM,
                        "nota": "Haas HRT310 cubre centro 228,60 mm (>= 225 mm) y volteo Ø457,2 mm (>= Ø450 mm) sin tarifa EUR nueva publicada; Machineseeker (12.000 € usado) queda solo como contexto no adoptado.",
                    },
                },
                {
                    "partida": "50 VMC (45 CUL-01 + 5 TAP-01): confirmación OEM de recorrido útil Z >= 800 mm (-38 mm en VF-6/40 base vs Lagun L2000 Z=820 mm de serie), husillo >= 12.000 rpm en CUL-01.1 / >= 9.095 rpm en TAP-01 y extractor de virutas",
                    "estado": "RFQ",
                },
                {
                    "partida": "5 × TAP-01: verificación OEM/herramienta de fresa Ø160 mm (CoroMill 245 R245-160Q40-12H) en ATC (Lagun L2000 BBT40 limita alternos a Ø150 mm; VF-6/40 ATC 30+1: puesto sobredimensionado, carga manual o contraste Ø114 mm RA200-114R38-13M)",
                    "estado": "RFQ",
                },
                {
                    "partida": "OP-20-1: provisión de luneta (SRP-2) + luneta hidráulica completa + extractor de virutas",
                    "estado": "RFQ",
                },
                {
                    "partida": "Entrega, descarga, posicionamiento (rigging), instalación y puesta en marcha de las 51 máquinas",
                    "estado": "RFQ",
                    "contexto_no_adoptado": "CIEMAT BOE-B-2026-24947 (150.000 € agrupados no desagregables), sin tarifa unitaria publicada.",
                },
            ],
            "excluidas_de_base_4_2a": [
                {"partida": "Sondas de palpado (WIPS)", "motivo": "Opcional no de serie indivisible; sin tarifa pública EUR viva HTTP 200 para equipo nuevo."},
                {"partida": "Refrigeración interna TSC", "motivo": "CUL-01.5G no exige TSC expresamente y no existe tarifa pública EUR viva HTTP 200 para equipo nuevo."},
            ],
            "asignadas_a_otros_bloques": {
                "portaherramientas_iniciales_reutilizables": "Bloque 4.4",
                "utillajes_dedicados_y_portico_op20": "Bloque 4.2b / RFQ",
                "sup_05_06_fluidos_y_viruta_centrales": "Bloque 4.2b",
                "resto_parque_ciguenal_y_lavado": "Bloque 4.2b (OP-30-50, OP-60/110, OP-70, OP-80, OP-90, OP-95, OP-100, OP-120, OP-130, CUL-03, TAP-03)",
            },
        },
        "contraste_usd_haas_st30l_no_adoptado": {
            "precio_usd": usd,
            "fuente_usd": "Machine Tool Index (2026-10-02, secundario; no confirmado en página primaria Haas)",
            "eur_a_tipo_bce_2026_12_07": round(usd / HAAS_ST30L["bce_eur_usd_2026_12_07"], 2),
            "tipo_bce_2026_12_07": HAAS_ST30L["bce_eur_usd_2026_12_07"],
            "eur_a_tipo_bce_2026_12_04": round(usd / HAAS_ST30L["bce_eur_usd_2026_12_04"], 2),
            "tipo_bce_2026_12_04": HAAS_ST30L["bce_eur_usd_2026_12_04"],
            "exclusiones": "Flete marítimo, aranceles, rigging, impuestos e instalación.",
        },
        "fuentes": FUENTES,
    }


def _campos_energia_pendientes() -> dict:
    return {
        "factor_carga": None,
        "factor_simultaneidad": None,
        "cos_phi": None,
        "horas_activas_ano": None,
        "consumo_kwh_ano": None,
        "tarifa_eur_kwh": None,
    }


def calcular_censo_electrico(e: dict) -> dict:
    r = e["recuento_u45"]
    nota_vmc_base = (
        "Potencia eléctrica instalada FANUC sin opciones de Lagun L2000 (36,0 kW FANUC; 24,0 kW FAGOR; 42,0 kW HEIDENHAIN; "
        "excluye opción 12.000 rpm, extractor de virutas y TSC; aire comprimido no publicado en ficha Lagun L2000). "
        "Contexto comparable económico Haas VF-6/40: 22,4 kW máx. husillo y 113 l/min @ 6,9 bar aire comprimido."
    )
    nota_vmc_3p1 = (
        "Potencia eléctrica instalada FANUC sin opciones de Lagun L2000 (36,0 kW FANUC; 24,0 kW FAGOR; 42,0 kW HEIDENHAIN; "
        "excluye opción 12.000 rpm, extractor de virutas, servodrive/indexador 4.º eje y TSC; aire comprimido no publicado en ficha Lagun L2000). "
        "Contexto comparable económico Haas VF-6/40: 22,4 kW máx. husillo y 113 l/min @ 6,9 bar aire comprimido."
    )

    equipos = [
        {
            "id_puesto": "CUL-01-BRUTO",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L2000 FANUC (ref. geométrica VMC 3 ejes; comparable económico Haas VF-6/40)",
            "unidades_base": r["cul_01_bruto"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 18.5,
            "potencia_husillo_s6_kw": 26.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 36.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz (ref. estándar industrial UE; confirmar en RFQ)",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_base,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "CUL-01-A",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L2000 FANUC (ref. geométrica VMC 3+1 ejes; comparable económico Haas VF-6/40)",
            "unidades_base": r["cul_01_a"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 18.5,
            "potencia_husillo_s6_kw": 26.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 36.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz (ref. estándar industrial UE; confirmar en RFQ)",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_3p1,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "CUL-01-CIERRES",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L2000 FANUC (ref. geométrica VMC 3+1 ejes; comparable económico Haas VF-6/40)",
            "unidades_base": r["cul_01_cierres"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 18.5,
            "potencia_husillo_s6_kw": 26.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 36.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz (ref. estándar industrial UE; confirmar en RFQ)",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_3p1,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "TAP-01",
            "bloque_coste": "4.2a",
            "familia": "tapa",
            "modelo_referencia": "Lagun L2000 FANUC (ref. geométrica VMC 3 ejes; comparable económico Haas VF-6/40)",
            "unidades_base": r["tap_01"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 18.5,
            "potencia_husillo_s6_kw": 26.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 36.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz (ref. estándar industrial UE; confirmar en RFQ)",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_base,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "OP-20-1",
            "bloque_coste": "4.2a",
            "familia": "ciguenal",
            "modelo_referencia": "Haas ST-30L",
            "unidades_base": r["op_20_1_activa"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": None,
            "potencia_husillo_s6_kw": None,
            "potencia_husillo_max_kw": 22.4,
            "potencia_acometida_base_sin_opciones_kw": None,
            "potencia_acometida_kva": None,
            "tension_alimentacion": None,
            "corriente_plena_carga_ref_oem": "35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA publicados)",
            "perifericos_excluidos_de_acometida": "Sin kW ni kVA de acometida publicados en ficha ni guía de preinstalación Haas ST-30L; excluye transportador de virutas y luneta hidráulica opcionales.",
            "aire_comprimido": {
                "caudal_l_min": 113.0,
                "presion_bar": 6.9,
                "presion_min_bar": 5.5,
                "fuente": "ficha oficial Haas ST-30L",
            },
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "OP-20-RES",
            "bloque_coste": "4.2a",
            "familia": "ciguenal",
            "modelo_referencia": "Haas ST-30L (plaza de reserva no sumable en base)",
            "unidades_base": 0,
            "unidades_reserva": r["op_20_res_reserva"],
            "incluir_en_suma_base": False,
            "potencia_husillo_s1_kw": None,
            "potencia_husillo_s6_kw": None,
            "potencia_husillo_max_kw": 22.4,
            "potencia_acometida_base_sin_opciones_kw": None,
            "potencia_acometida_kva": None,
            "tension_alimentacion": None,
            "corriente_plena_carga_ref_oem": "35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA publicados)",
            "perifericos_excluidos_de_acometida": "Reserva física sin dotación en base; idéntica envolvente eléctrica que OP-20-1 si se activa (excluye transportador de virutas y luneta hidráulica opcionales).",
            "aire_comprimido": {
                "caudal_l_min": 113.0,
                "presion_bar": 6.9,
                "presion_min_bar": 5.5,
                "fuente": "ficha oficial Haas ST-30L",
            },
            **_campos_energia_pendientes(),
        },
    ]

    activos = [eq for eq in equipos if eq["incluir_en_suma_base"]]
    suma_unidades = sum(eq["unidades_base"] for eq in activos)
    suma_husillo_s1_vmc = round(
        sum(eq["unidades_base"] * eq["potencia_husillo_s1_kw"] for eq in activos if eq["potencia_husillo_s1_kw"] is not None),
        2,
    )
    suma_husillo_s6_vmc = round(
        sum(eq["unidades_base"] * eq["potencia_husillo_s6_kw"] for eq in activos if eq["potencia_husillo_s6_kw"] is not None),
        2,
    )
    suma_husillo_max_torno = round(
        sum(eq["unidades_base"] * eq["potencia_husillo_max_kw"] for eq in activos if eq["potencia_husillo_max_kw"] is not None),
        2,
    )
    suma_acometida_base_kw = round(
        sum(
            eq["unidades_base"] * eq["potencia_acometida_base_sin_opciones_kw"]
            for eq in activos
            if eq["potencia_acometida_base_sin_opciones_kw"] is not None
        ),
        2,
    )
    pend_acometida = sum(eq["unidades_base"] for eq in activos if eq["potencia_acometida_base_sin_opciones_kw"] is None)
    n_vmc_activos = r["cul_01_total"] + r["tap_01"]
    n_cuarto_eje = r["cul_01_a"] + r["cul_01_cierres"]
    suma_aire = round(
        sum(eq["unidades_base"] * eq["aire_comprimido"]["caudal_l_min"] for eq in activos if eq["aire_comprimido"] is not None),
        2,
    )
    pend_aire = sum(eq["unidades_base"] for eq in activos if eq["aire_comprimido"] is None)

    return {
        "alcance": "Censo eléctrico inicial para Bloque 3 (Energía) — cobertura parcial limitada al Bloque 4.2a (maquinaria CNC general); se completará en 4.3 y 4.2b.",
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "equipos": equipos,
        "resumen_parcial_bloque_4_2a": {
            "unidades_base": suma_unidades,
            "unidades_reserva_excluidas_de_suma": sum(eq["unidades_reserva"] for eq in equipos if not eq["incluir_en_suma_base"]),
            "suma_potencia_husillo_s1_vmc_kw": suma_husillo_s1_vmc,
            "suma_potencia_husillo_s6_vmc_kw": suma_husillo_s6_vmc,
            "suma_potencia_husillo_max_torno_kw": suma_husillo_max_torno,
            "suma_potencia_acometida_base_sin_opciones_kw": suma_acometida_base_kw,
            "maquinas_acometida_kw_pendiente": pend_acometida,
            "perifericos_y_acometidas_pendientes": {
                "tornos_op20_1_sin_fla_400v_kva": pend_acometida,
                "transportadores_viruta_vmc_sin_kw_oem": n_vmc_activos,
                "opciones_husillo_12000_rpm_sin_kw_oem": n_vmc_activos,
                "accionamientos_4_eje_sin_kw_oem": n_cuarto_eje,
                "detalle": (
                    f"{pend_acometida} torno OP-20-1 sin FLA 400 V/kVA + {n_vmc_activos} transportadores de viruta + "
                    f"{n_vmc_activos} opciones de husillo 12.000 rpm + {n_cuarto_eje} accionamientos 4.º eje sin potencia OEM desglosada."
                ),
            },
            "aire_comprimido_conocido_l_min": suma_aire,
            "maquinas_aire_comprimido_pendiente": pend_aire,
            "contexto_comparable_economico_vmc": (
                "Comparable económico Haas VF-6/40 publica 22,4 kW máx. de husillo y 113 l/min @ 6,9 bar de aire comprimido "
                "(no sumados en el censo de Lagun L2000 para no mezclar plataformas)."
            ),
            "nota_alcance": (
                "Suma exclusivamente equipos con incluir_en_suma_base=true (51 máquinas activas); OP-20-RES tiene unidades_base=0 y no suma. "
                "No mezcla regímenes S1/S6 de VMC (925,0 kW S1 / 1.300,0 kW S6 y 1.800,0 kW FANUC base sin opciones en 50 Lagun L2000; FAGOR 24 kW / HEIDENHAIN 42 kW) "
                "con la potencia máxima publicada del torno Haas ST-30L (22,4 kW; S1 no publicado). "
                "Faltan los bloques 4.3 y 4.2b y el bloque 3 de Energía."
            ),
        },
        "fuentes": [
            f
            for f in FUENTES
            if f["id"] in {"LAGUN-L2000-FICHA", "HAAS-VF6-40-TECH", "HAAS-ST30L-TECH", "HAAS-ST30L-PREINSTALL"}
        ],
    }


def main() -> None:
    entradas = _leer_entradas()
    payload = calcular_modelo(entradas)
    censo = calcular_censo_electrico(entradas)
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    datos.save(DESTINO_CENSO, censo, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DESTINO_CENSO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
