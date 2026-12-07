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

# Tarifas comerciales EUR verificadas (Nivel 2/3, tratadas como base neta B2B sin IVA por hipótesis de trabajo; pendiente confirmar en RFQ)
LAGUN_L1600 = {
    "base_fanuc": 145076.0,
    "columna_z825_9320004L1416": 4808.0,
    "husillo_12000_rpm_correas": 2862.0,
    "extractor_virutas_cadena": 6491.0,
    "preinstalacion_4_eje_fanuc": 3521.0,
    "tsc_20bar_correas": 6944.0,
    "tsc_40bar_correas": 13358.0,
}
LAGUN_L2000_FALLBACK_EUR = 251305.0
DETRON_REF_CONTEXTUAL = {
    "gxa_320h": 17323.0,
    "contrapunto_manual_210mm": 1354.0,
    "total_contextual": 18677.0,
    "altura_centro_mm": 210,
    "altura_centro_min_requerida_mm": 225,
}
WIPS_RENISHAW_OMP60_OTS_EUR = 15435.0
HAAS_ST30L = {
    "precio_desde_landre_nl_eur": 104995.0,
    "contraste_usd_mti": 119995.0,
    "bce_eur_usd_2026_12_07": 1.0865,
    "bce_eur_usd_2026_12_04": 1.0801,
}
CORMAK_MILL1470 = {
    "precio_cormak_de_ex_vat_eur": 74750.0,
    "precio_cormak_nl_ex_vat_eur": 71192.56,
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
        "id": "LAGUN-EXPORT-2024",
        "emisor": "Lagun Machinery / CNC Hungaria",
        "fecha": "2024-09",
        "valor": (
            "L1600 FANUC 145.076 €; 9320004L1416: 'Extra charge for higher column to reach 825mm. traverse on the Z axis (only for model L1600)' "
            "(4.808 €); 12.000 rpm correas 2.862 €; extractor cadena 6.491 €; preinst. 4.º eje 3.521 €; TSC 20/40 bar 6.944/13.358 €; "
            "WIPS 15.435 €; Detron GXA-320H 17.323 € + contrapunto 1.354 €; L2000 FANUC 251.305 €; alimentación estándar 400 V 3F 50 Hz. "
            "Descarta Lagun L1400 (1.430×670×640 mm) porque la extensión Z=825 mm es exclusiva 'only for model L1600'. "
            "Advertencia URL: cnchungaria.hu devolvió HTTP 404 en la comprobación en vivo (recuperado de copia indexada el 2026-12-07), "
            "por lo que la RFQ OEM debe confirmar tarifa EUR vigente y que 9320004L1416 aporta recorrido útil Z >= 800 mm (no solo luz husillo-mesa)."
        ),
        "url": "https://cnchungaria.hu/wp-content/uploads/2025/01/L-series-Export-List-Price-September-2024.pdf",
    },
    {
        "id": "LAGUN-L1600-FICHA",
        "emisor": "Lagun Machinery",
        "fecha": "vigente",
        "valor": (
            "X=1.620, Y=700, Z=640 mm (husillo-mesa 65–705 mm); mesa 1.700×620 mm; BBT40; ATC 30 (Ø76 cont. / Ø150 alt.); "
            "8.000 rpm (15/22 kW S1/S6); 3.800×3.040×2.900 mm; 11.000 kg; potencia instalada sin opciones 29,5/36/28 kW (FAGOR/HEIDENHAIN/FANUC)"
        ),
        "url": "https://www.lagunmachinery.com/en/l-1600/ficha-producto",
    },
    {
        "id": "LAGUN-L2000-FICHA",
        "emisor": "Lagun Machinery",
        "fecha": "vigente",
        "valor": (
            "Alternativa de respaldo documentada (si RFQ OEM no confirma recorrido útil Z=825 mm en L1600): "
            "recorridos nativos 2.000×820×820 mm; cuerpo 4.800×3.190×3.385 mm (7,80×7,19 m = 56,08 m² <= 64,00 m² orientado por el lado de 5 m en U-45); "
            "19.000 kg; tarifa de lista Sept 2024 251.305 € (FANUC)."
        ),
        "url": "https://www.lagunmachinery.com/en/l-2000/ficha-producto",
    },
    {
        "id": "DETRON-GXA-320H",
        "emisor": "Detron",
        "fecha": "vigente",
        "valor": "GXA-320H: altura de centro 210 mm (< 225 mm requeridos)",
        "url": "https://www.detron-rotary.com/gxa-h-gx-h-series/gxa-320h",
    },
    {
        "id": "DETRON-GXA-400H",
        "emisor": "Detron",
        "fecha": "vigente",
        "valor": "GXA-400H: altura de centro 255 mm (sin tarifa EUR publicada en lista Lagun)",
        "url": "https://www.detron-rotary.com/gxa-h-gx-h-series/gxa-400h",
    },
    {
        "id": "DETRON-GXA-CATALOGO",
        "emisor": "Detron",
        "fecha": "vigente",
        "valor": "Catálogo serie GXA-H (dimensiones y alturas de centro)",
        "url": "https://www.detron-rotary.com/upload-files/products/4-axis/gxa-h-gx-h-series/gxa-h-series.pdf",
    },
    {
        "id": "CORMAK-MILL1470",
        "emisor": "CORMAK (cormak.de)",
        "fecha": "2026-12-07",
        "valor": (
            "MILL1470: 74.750,00 € ex VAT (cota superior conservadora de las dos páginas live UE); 1.300×700×700 mm; "
            "discrepancia publicada en ficha entre husillo BT40 y ATC BT50-24; 8.000 rpm estándar; 3,92×2,80×2,81 m; "
            "15 kW husillo; 25 kVA; aire 5-7 kgf/cm²"
        ),
        "url": "https://cormak.de/product/3390-vertikales-cnc-bearbeitungszentrum-cormak-mill1470-1400700-siemens-sinumerik-5906800308955.html",
    },
    {
        "id": "CORMAK-MILL1470-NL",
        "emisor": "CORMAK (cormak.nl)",
        "fecha": "2026-12-07",
        "valor": "Referencia contextual no adoptada en sensibilidad: 71.192,56 € ex VAT (−3.557,44 €/ud frente a cormak.de)",
        "url": "https://www.cormak.nl/product/3390-cnc-bewerkingscentrum-mill-1470-1400x700-siemens-sinumerik-5906800308955.html",
    },
    {
        "id": "LANDRE-HAAS-ST30L",
        "emisor": "Landré NL (distribuidor europeo Haas)",
        "fecha": "2026-12-07",
        "valor": "Haas ST-30L precio publicado 'desde' 104.995 € (orientativo en EUR)",
        "url": "https://www.landre.nl/verspaning/draaibanken/haas-st-serie/haas-st-30l/",
    },
    {
        "id": "HAAS-ST30L-TECH",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "ST-30L: husillo 22,4 kW; plato hidráulico 254 mm; Z=1.587 mm; aire 113 l/min @ 6,9 bar",
        "url": "https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html",
    },
    {
        "id": "HAAS-ST30L-STANDARD",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Equipamiento estándar ST-30L (incluye plato 254 mm y contrapunto hidráulico programable)",
        "url": "https://www.haascnc.com/hr/machines/lathes/st/models/standard/st-30l.html",
    },
    {
        "id": "HAAS-ST30L-PREINSTALL",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Preinstalación ST-30L: 35 A @ 440 VAC / 70 A @ 220 VAC 3F (sin FLA 400 V ni kVA publicados); aire min. 5,5 bar (113 l/min @ 6,9 bar)",
        "url": "https://haascnc.com/pre-install-guide/st-30l",
    },
    {
        "id": "HAAS-SRP2",
        "emisor": "Haas Automation",
        "fecha": "vigente",
        "valor": "Provisión de luneta SRP-2 (opción sin tarifa EUR publicada)",
        "url": "https://haascnc.com/reference-container/Technical-Details/Options/product-options/srp-2.html",
    },
    {
        "id": "MTI-HAAS-ST30L",
        "emisor": "Machine Tool Index",
        "fecha": "2026-10-02",
        "valor": "Contraste US secundario no adoptado: 119.995 USD",
        "url": "https://machinetoolindex.com/machines/haas-st-30l",
    },
    {
        "id": "BCE-FX-GRAFICO-20261207",
        "emisor": "BCE",
        "fecha": "2026-12-07",
        "valor": "1 EUR = 1,0865 USD (gráfico oficial BCE a fecha de consulta)",
        "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-usd.en.html",
    },
    {
        "id": "BCE-FX-PDF-20261204",
        "emisor": "BCE",
        "fecha": "2026-12-04",
        "valor": "1 EUR = 1,0801 USD (boletín diario previo)",
        "url": "https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261204.pdf",
    },
    {
        "id": "LEY-27-2014-LIS",
        "emisor": "BOE",
        "fecha": "2014-11-27",
        "valor": "art. 12.1.a Maquinaria: coeficiente máximo 12,0 % (8,33 años), período máximo 18 años",
        "url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328",
    },
    {
        "id": "RD-634-2015-RIS",
        "emisor": "BOE",
        "fecha": "2015-07-10",
        "valor": "art. 4.2 amortización multi-turno: coef_min + (coef_max - coef_min) * (horas_diarias / 8), excluyendo elementos de uso continuado por naturaleza técnica",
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


def _precio_l1600_base_3_ejes() -> float:
    return (
        LAGUN_L1600["base_fanuc"]
        + LAGUN_L1600["columna_z825_9320004L1416"]
        + LAGUN_L1600["husillo_12000_rpm_correas"]
        + LAGUN_L1600["extractor_virutas_cadena"]
    )


def _precio_l1600_tap01() -> float:
    return (
        LAGUN_L1600["base_fanuc"]
        + LAGUN_L1600["husillo_12000_rpm_correas"]
        + LAGUN_L1600["extractor_virutas_cadena"]
    )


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
    tap_cormak: bool = False,
    cuarto_eje_cul_bruto: bool = False,
    tsc_cul_cierres_eur: float = 0.0,
) -> dict:
    r = e["recuento_u45"]
    buenas = e["programa"]["buenas_por_familia"]

    u_bruto = _precio_l1600_base_3_ejes() + (LAGUN_L1600["preinstalacion_4_eje_fanuc"] if cuarto_eje_cul_bruto else 0.0)
    u_3p1 = _precio_l1600_base_3_ejes() + LAGUN_L1600["preinstalacion_4_eje_fanuc"]
    u_cierres = u_3p1 + tsc_cul_cierres_eur
    u_tap = CORMAK_MILL1470["precio_cormak_de_ex_vat_eur"] if tap_cormak else _precio_l1600_tap01()
    n_op20 = r["op_20_1_activa"] + (r["op_20_res_reserva"] if op20_res_activa else 0)

    rfq_3p1 = "Indexador eje A (giro >= Ø450 mm, altura de centro >= 225 mm) + puente/plato trunnion + contrapunto"
    rfq_tap_l1600 = (
        "Verificar con OEM/herramienta la fresa de planeado Ø160 mm (CoroMill 245 R245-160Q40-12H) en ATC BBT40 de Lagun L1600 "
        "(la ficha oficial limita puestos alternos a Ø150 mm; alternativas: opción de puesto sobredimensionado, carga manual o contraste Ø114 mm RA200-114R38-13M)."
    )
    rfq_tap_cormak = (
        "Verificar extractor de virutas, 4 conjuntos preajustados y paso Ø160 mm en ATC, "
        "discrepancia husillo BT40 vs ATC BT50-24 en cormak.de, y ~9.095 rpm requeridas en primer mandrinado (vc=200 m/min a Ø7 mm) frente a 8.000 rpm estándar."
    )
    rfq_op20 = "Provisión de luneta (SRP-2) + luneta hidráulica completa + extractor de virutas"

    l_bruto = _linea_equipo(
        "CUL-01-BRUTO",
        "Lagun L1600 FANUC (3+1 ejes)" if cuarto_eje_cul_bruto else "Lagun L1600 FANUC (3 ejes)",
        r["cul_01_bruto"],
        u_bruto,
        coef,
        rfq_3p1 if cuarto_eje_cul_bruto else None,
    )
    l_a = _linea_equipo("CUL-01-A", "Lagun L1600 FANUC (3+1 ejes)", r["cul_01_a"], u_3p1, coef, rfq_3p1)
    l_cierres = _linea_equipo("CUL-01-CIERRES", "Lagun L1600 FANUC (3+1 ejes)", r["cul_01_cierres"], u_cierres, coef, rfq_3p1)
    l_tap = _linea_equipo(
        "TAP-01",
        "CORMAK MILL1470 (Siemens)" if tap_cormak else "Lagun L1600 FANUC (3 ejes, Z=640 mm, 12.000 rpm)",
        r["tap_01"],
        u_tap,
        coef,
        rfq_tap_cormak if tap_cormak else rfq_tap_l1600,
    )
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
    fam_cig = _familia(
        "ciguenal",
        [l_op20],
        alcance_parcial=True,
        nota=nota_cig,
    )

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
        "4_dos_tallas_tap01_cormak_mill1470": {
            "descripcion": (
                f"Dos tallas VMC: 45 Lagun L1600 en culata + 5 CORMAK MILL1470 (74.750,00 €/ud ex VAT en cormak.de como cota superior conservadora; "
                f"referencia contextual cormak.nl 71.192,56 €/ud ex VAT, {delta_cormak_nl_de:+.2f} €/ud) en TAP-01; "
                "pendiente verificar discrepancia husillo BT40 vs ATC BT50-24 en cormak.de, extractor de virutas, paso Ø160 mm en ATC y ~9.095 rpm frente a 8.000 rpm estándar."
            ),
            "referencia_contextual_cormak_nl_eur_ud": CORMAK_MILL1470["precio_cormak_nl_ex_vat_eur"],
            "delta_cormak_nl_vs_de_eur_ud": delta_cormak_nl_de,
            "kwargs": {"coef": LIS_COEF_MAX, "tap_cormak": True},
        },
        "5_cuarto_eje_cul_bruto": {
            "descripcion": "Preinstalación de 4.º eje (+3.521 €/ud) en las 8 CUL-BRUTO, más 8 conjuntos adicionales indexador/puente/contrapunto en RFQ.",
            "kwargs": {"coef": LIS_COEF_MAX, "cuarto_eje_cul_bruto": True},
        },
        "6a_tsc_20bar_cul_cierres": {
            "descripcion": "Refrigeración interna TSC 20 bar por correas (+6.944 €/ud) en 18 CUL-CIERRES.",
            "kwargs": {"coef": LIS_COEF_MAX, "tsc_cul_cierres_eur": LAGUN_L1600["tsc_20bar_correas"]},
        },
        "6b_tsc_40bar_cul_cierres": {
            "descripcion": "Refrigeración interna TSC 40 bar por correas (+13.358 €/ud) en 18 CUL-CIERRES.",
            "kwargs": {"coef": LIS_COEF_MAX, "tsc_cul_cierres_eur": LAGUN_L1600["tsc_40bar_correas"]},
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

    usd = HAAS_ST30L["contraste_usd_mti"]
    return {
        "alcance": (
            "Bloque 4.2a: Fábrica — Maquinaria CNC general (V300000). Piso valorado para 51 máquinas activas nuevas "
            "(0 % descuento por flota), con alcance parcial en cigüeñal (solo OP-20-1), sobre tarifas publicadas en EUR "
            "tratadas como base neta B2B sin IVA por hipótesis de trabajo (sin confirmación expresa de exclusión de IVA ni "
            "Incoterm EXW en la lista Lagun ni en Landré NL; pendiente de confirmar en RFQ)."
        ),
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": e["sha256"],
        "parametros_internos_nivel_1": {k: v for k, v in e.items() if k != "sha256"},
        "configuracion_flota_base": {
            "criterio_talla_vmc": (
                "Plataforma unificada Lagun L1600 (FANUC 0i MF Plus) para los 50 VMC al cubrir Y=700 mm de serie y Z=825 mm en CUL-01 con extensión de columna 9320004L1416 "
                "(47,87 m² <= 64,00 m² en U-45). Se añade el husillo por correas de 12.000 rpm (+2.862 €/ud) también a las 5 TAP-01 porque el primer mandrinado "
                "(vc=200 m/min a Ø7 mm) exige ~9.095 rpm > 8.000 rpm estándar. Lagun L1400 (1.430×670×640 mm) queda descartada porque 9320004L1416 es exclusiva 'only for model L1600'. "
                f"Respaldo documentado si la RFQ OEM no confirma recorrido útil Z>=800 mm en L1600: Lagun L2000 (2.000×820×820 mm nativos, 56,08 m² <= 64,00 m², {LAGUN_L2000_FALLBACK_EUR:,.0f} € FANUC lista Sept 2024)."
            ),
            "retirada_previa": "Haas VF-4SS excluida de base, inventario y sensibilidades por envolvente (Y=508 < 650 mm, Z=635 < 800 mm). Haas VF-6/40..VF-9/40 también quedan en Z=762 < 800 mm.",
            "estado_equipos": "nuevos",
            "descuento_flota_base_pct": 0.0,
            "descuento_por_flota": {
                "estado": "no_evaluada_sin_evidencia_publica",
                "nota": "Sin tabla pública de descuento por volumen en Haas, Lagun, DMG MORI, Okuma, Hurco ni Mazak.",
            },
            "tarifas_lagun_l1600_eur": LAGUN_L1600,
            "tarifa_haas_st30l_eur": HAAS_ST30L["precio_desde_landre_nl_eur"],
            "nota_tarifa_lagun": (
                "Lista histórica Export Sept 2024 (Nivel 2/3), cuya URL en cnchungaria.hu devolvió HTTP 404 en la comprobación en vivo "
                "(recuperada de copia indexada el 2026-12-07). Tarifas publicadas en EUR tratadas como base neta B2B sin IVA por hipótesis de trabajo "
                "(sin confirmación expresa de exclusión de IVA ni Incoterm EXW en la lista Lagun ni en Landré NL; pendiente de confirmar en RFQ)."
            ),
            "nota_tarifa_haas": (
                "Precio publicado 'desde' en distribuidor europeo Landré NL; tarifas publicadas en EUR tratadas como base neta B2B sin IVA por hipótesis de trabajo "
                "(sin confirmación expresa de exclusión de IVA ni Incoterm EXW en la lista Lagun ni en Landré NL; pendiente de confirmar en RFQ)."
            ),
        },
        "totales_base": base,
        "sensibilidades": sensibilidades,
        "partidas_rfq_y_frontera": {
            "rfq_obligatorias_en_4_2a": [
                {
                    "partida": "37 conjuntos eje A (indexador >= Ø450 mm, centro >= 225 mm) + puente/plato trunnion + contrapunto para 19 CUL-A + 18 CUL-CIERRES",
                    "estado": "RFQ",
                    "referencia_contextual_no_adoptada": {
                        **DETRON_REF_CONTEXTUAL,
                        "motivo_exclusion": "DETRON GXA-320H tiene altura de centro 210 mm < 225 mm (2×210=420 < 450 mm); DETRON GXA-400H (255 mm) y puente carecen de tarifa EUR publicada.",
                    },
                },
                {
                    "partida": "5 × TAP-01: verificación OEM/herramienta de fresa Ø160 mm (CoroMill 245 R245-160Q40-12H) en ATC BBT40 de Lagun L1600 (ficha limita alternos a Ø150 mm: puesto sobredimensionado, carga manual o contraste Ø114 mm RA200-114R38-13M)",
                    "estado": "RFQ",
                },
                {
                    "partida": "Confirmación OEM Lagun sobre tarifa EUR vigente y verificación de que 9320004L1416 aporta recorrido útil Z >= 800 mm en L1600 (respaldo L2000 si no se confirma)",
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
                {"partida": "Sondas WIPS (Renishaw OMP60 + OTS AA)", "precio_catalogo_eur_ud": WIPS_RENISHAW_OMP60_OTS_EUR, "motivo": "Opcional no de serie indivisible."},
                {"partida": "Refrigeración interna TSC (20/40 bar)", "precio_catalogo_eur_ud": [LAGUN_L1600["tsc_20bar_correas"], LAGUN_L1600["tsc_40bar_correas"]], "motivo": "CUL-01.5G no exige TSC expresamente; evaluada en sensibilidades 6a/6b."},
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
    nota_vmc_base = "Potencia eléctrica instalada de catálogo de máquina estándar sin opciones (excluye opción husillo 12.000 rpm, extractor de virutas de cadena y TSC opcional)."
    nota_vmc_3p1 = "Potencia eléctrica instalada de catálogo de máquina estándar sin opciones (excluye opción husillo 12.000 rpm, extractor de virutas de cadena, servodrive/indexador de 4.º eje y TSC opcional)."

    equipos = [
        {
            "id_puesto": "CUL-01-BRUTO",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L1600 FANUC (3 ejes, 12.000 rpm)",
            "unidades_base": r["cul_01_bruto"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 15.0,
            "potencia_husillo_s6_kw": 22.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 28.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_base,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "CUL-01-A",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L1600 FANUC (3+1 ejes, 12.000 rpm)",
            "unidades_base": r["cul_01_a"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 15.0,
            "potencia_husillo_s6_kw": 22.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 28.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_3p1,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "CUL-01-CIERRES",
            "bloque_coste": "4.2a",
            "familia": "culata",
            "modelo_referencia": "Lagun L1600 FANUC (3+1 ejes, 12.000 rpm)",
            "unidades_base": r["cul_01_cierres"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 15.0,
            "potencia_husillo_s6_kw": 22.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 28.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz",
            "corriente_plena_carga_ref_oem": None,
            "perifericos_excluidos_de_acometida": nota_vmc_3p1,
            "aire_comprimido": None,
            **_campos_energia_pendientes(),
        },
        {
            "id_puesto": "TAP-01",
            "bloque_coste": "4.2a",
            "familia": "tapa",
            "modelo_referencia": "Lagun L1600 FANUC (3 ejes, 12.000 rpm)",
            "unidades_base": r["tap_01"],
            "unidades_reserva": 0,
            "incluir_en_suma_base": True,
            "potencia_husillo_s1_kw": 15.0,
            "potencia_husillo_s6_kw": 22.0,
            "potencia_husillo_max_kw": None,
            "potencia_acometida_base_sin_opciones_kw": 28.0,
            "potencia_acometida_kva": None,
            "tension_alimentacion": "400 V 3F 50 Hz",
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
            "nota_alcance": (
                "Suma exclusivamente equipos con incluir_en_suma_base=true (51 máquinas activas); OP-20-RES tiene unidades_base=0 y no suma. "
                "No mezcla regímenes S1 de VMC (750,0 kW S1 / 1.100,0 kW S6 en 50 Lagun L1600) con la potencia máxima publicada del torno Haas ST-30L (22,4 kW; S1 no publicado). "
                "Faltan los bloques 4.3 y 4.2b y el bloque 3 de Energía."
            ),
        },
        "fuentes": [
            f
            for f in FUENTES
            if f["id"] in {"LAGUN-L1600-FICHA", "LAGUN-EXPORT-2024", "HAAS-ST30L-TECH", "HAAS-ST30L-PREINSTALL"}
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
