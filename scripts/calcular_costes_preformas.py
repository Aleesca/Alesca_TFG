"""Calcula y registra el bloque de costes de preformas/pieza bruta (V300000).

Lee las masas brutas nominales y el programa V300000 del almacén canónico SQLite,
registra el catálogo de fuentes públicas recopiladas (consulta 2026-12-06) y guarda
los resultados reproducibles en el almacén sin cerrar costes de preforma conformada
cuando falta evidencia pública verificable.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]

RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
CULATA_PREFORMA = ROOT / "data/fabricacion/interfaces-laterales-culata.json"
TAPA_PREFORMA = ROOT / "data/fabricacion/resultados/presupuesto-reservas-tapa.json"
CIGUENAL_PREFORMA = (
    ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
)

DESTINO_FUENTES = ROOT / "data/costes/fuentes/preformas-v300000.json"
DESTINO_RESULTADO = ROOT / "data/costes/resultados/costes-preformas-v300000.json"

FECHA_CONSULTA = "2026-12-06"
DENSIDAD_CULATA_KG_M3 = 2660.0
MUESTRAS_DESTRUCTIVAS_CIGUENAL = 304
EUR_USD_BCE = 1.0801


def _escalar_v300000(
    eur_por_preforma: float, entradas: int, buenas: int
) -> dict[str, float]:
    """Aplica las identidades de escala del escenario V300000."""
    eur_ano = eur_por_preforma * entradas
    eur_pieza_buena = eur_ano / buenas
    return {
        "eur_preforma": round(eur_por_preforma, 2),
        "eur_ano": round(eur_ano, 2),
        "eur_pieza_buena": round(eur_pieza_buena, 2),
    }


def construir_fuentes() -> dict[str, Any]:
    """Construye el catálogo trazable de referencias públicas consultadas."""
    return {
        "alcance": (
            "Catálogo de referencias públicas recopiladas mediante Codex gpt-6-luna "
            "(razonamiento medium) y Exa para el bloque de preformas/pieza bruta "
            "del programa V300000. Prioridad España y Europa."
        ),
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes": [
            {
                "id": "BCE-FX-2026-12-04",
                "emisor": "Banco Central Europeo (BCE)",
                "titulo": "Euro foreign exchange reference rates (EUR/USD)",
                "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html",
                "localizador": "Tabla diaria EUR/USD, 2026-12-04",
                "fecha_publicacion_o_vigencia": "2026-12-04",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "tipo_cambio",
                "nivel_trazabilidad": 2,
                "valor": EUR_USD_BCE,
                "unidad": "USD/EUR",
                "moneda": "USD",
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Tipo de referencia informativo; el BCE desaconseja usarlo como tipo de liquidación comercial.",
            },
            {
                "id": "FM-MB-AL-0005-2026-01",
                "emisor": "Fastmarkets",
                "titulo": "EU secondary aluminium prices firm as scrap shortages bite (DIN 226/A380)",
                "url": "https://www.fastmarkets.com/insights/eu-secondary-aluminium-prices-firm-as-scrap-shortages-bite/",
                "localizador": "Evaluación MB-AL-0005 (DIN 226/A380, viernes 2026-01-23)",
                "fecha_publicacion_o_vigencia": "2026-01-23",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "metal_base",
                "nivel_trazabilidad": 2,
                "valor_min": 2430.0,
                "valor_max": 2530.0,
                "unidad": "EUR/t",
                "moneda": "EUR",
                "incoterm_o_entrega": "Delivered at place (DAP Europa)",
                "flete_separable": False,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Precio de lingote secundario DIN 226/A380 (equivalente EN AC-46000) "
                    "entregado en Europa; flete no separable. No incluye rendimiento metálico "
                    "de inyección, fusión, conversión HPDC, molde ni inspección."
                ),
            },
            {
                "id": "WESTMETALL-LME-AL-2026-12-04",
                "emisor": "Westmetall (LME Aluminium Cash-Settlement)",
                "titulo": "LME Aluminium Cash-Settlement historical table 2026",
                "url": "https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2026",
                "localizador": "Fila 2026-12-04",
                "fecha_publicacion_o_vigencia": "2026-12-04",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "metal_base",
                "nivel_trazabilidad": 2,
                "valor": 2997.50,
                "unidad": "USD/t",
                "moneda": "USD",
                "incoterm_o_entrega": "LME Cash-Settlement (referencia bursátil de metal primario)",
                "flete_separable": False,
                "adoptable_como_preforma": False,
                "limitaciones": "Metal primario sin alear; no incluye prima de aleación, conversión a lingote ni entrega.",
            },
            {
                "id": "FM-MB-AL-0339-2026-05",
                "emisor": "Fastmarkets",
                "titulo": "Correction to May averages for aluminium primary foundry alloy premiums (MB-AL-0339)",
                "url": "https://www.fastmarkets.com/insights/correction-to-may-averages-for-aluminium-primary-foundry-alloy-premiums/",
                "localizador": "Promedio corregido mayo 2026, Alemania / Europa del Este; especificación MB-AL-0339",
                "fecha_publicacion_o_vigencia": "2026-05",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "metal_base",
                "nivel_trazabilidad": 2,
                "valor_min": 975.0,
                "valor_max": 1075.0,
                "unidad": "USD/t",
                "moneda": "USD",
                "incoterm_o_entrega": "DDP Alemania (incluye certificados CBAM desde 2026-01-01)",
                "flete_separable": False,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Solo prima sobre LME cash para aleación primaria PFA Si7 (AlSi7Mg0,3-0,6 de ruedas, "
                    "sin 0,5 % Cu), lote de referencia 100 t. Promedio histórico de mayo 2026 (desfase de "
                    "7 meses frente al LME de diciembre 2026) con flete y CBAM no separables."
                ),
            },
            {
                "id": "RAFFMETAL-SILVAL-2026",
                "emisor": "Raffmetal",
                "titulo": "SILVAL primary aluminium alloys from recycling (EN AB-45500 / EN AB-42100)",
                "url": "https://www.raffmetal.com/products-and-services/silval-primary-aluminium-alloys-from-recycling/",
                "localizador": "Catálogo SILVAL, aleación EN AB-45500 AlSi7MgCu0,5",
                "fecha_publicacion_o_vigencia": "2026",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "metal_base",
                "nivel_trazabilidad": 2,
                "valor": None,
                "unidad": None,
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Confirma disponibilidad comercial europea de lingote EN AB-45500, sin precio publicado ni garantía T5.",
            },
            {
                "id": "OVAKO-SURCHARGES-2026-01",
                "emisor": "Ovako",
                "titulo": "Surcharges for deliveries from Imatra to Finland (42CrMo4)",
                "url": "https://www.ovako.com/globalassets/surcharges/2026/01_january/deliveries-from-imatra-to-finland-202601.pdf",
                "localizador": "Grado 42CrMo4, tabla enero 2026",
                "fecha_publicacion_o_vigencia": "2026-01-01",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "recargo",
                "nivel_trazabilidad": 2,
                "valor": {
                    "aleacion_laminada_caliente_eur_t": 155.34,
                    "aleacion_pelada_eur_t": 186.41,
                    "aleacion_estirada_frio_eur_t": 170.88,
                    "chatarra_laminada_caliente_eur_t": 268.46,
                    "chatarra_pelada_eur_t": 322.16,
                    "suma_recargos_laminada_caliente_eur_t": 423.80,
                },
                "unidad": "EUR/t",
                "moneda": "EUR",
                "incoterm_o_entrega": "desconocido",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Publica únicamente recargos de aleación y chatarra; no incluye precio base de barra/palanquilla SBQ.",
            },
            {
                "id": "SIDENOR-RECARGOS-2026-12",
                "emisor": "Sidenor",
                "titulo": "SBQ surcharges for December 2026 deliveries",
                "url": "https://www.sidenor.com/wp-content/uploads/pdf/Recargos-EN.pdf",
                "localizador": "Tabla SBQ diciembre 2026",
                "fecha_publicacion_o_vigencia": "2026-12",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "recargo",
                "nivel_trazabilidad": 2,
                "valor": {
                    "chatarra_eur_t": 383.0,
                    "cromo_eur_t_por_1pct": 35.0,
                    "molibdeno_eur_t_por_1pct": 924.0,
                    "manganeso_eur_t_por_1pct": 7.0,
                    "silicio_eur_t_por_1pct": 14.0,
                    "energia_sin_tt_eur_t": 89.0,
                    "energia_con_tt_eur_t": 103.0,
                },
                "unidad": "EUR/t",
                "moneda": "EUR",
                "incoterm_o_entrega": "desconocido",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Solo recargos de chatarra, aleantes y energía para SBQ; no incluye precio base del acero ni condiciones de flete.",
            },
            {
                "id": "DOBROSTEEL-17225QT-RETAIL",
                "emisor": "Dobrosteel",
                "titulo": "Round bar rolled diameter 100 mm 1.7225+QT / 42CrMo4+QT",
                "url": "https://www.dobrosteel.eu/round-bar-rolled-diameter-100-mm-1-7225-qt-42crmo4-qt-15-142-qt/",
                "localizador": "Ficha de producto en stock, precio sin IVA",
                "fecha_publicacion_o_vigencia": "sin_fecha_publicada",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "metal_base",
                "nivel_trazabilidad": 2,
                "valor": 2.10,
                "unidad": "EUR/kg",
                "moneda": "EUR",
                "incoterm_o_entrega": "desconocido (distribuidor minorista en stock, sin IVA)",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Tarifa minorista en stock para barra redonda laminada Ø100 mm ya bonificada (+QT), "
                    "sin fecha de vigencia ni flete. No representa contrato industrial SBQ de gran serie "
                    "(~9,2 kt/año netas) ni incluye forja en estampa, rebaba, +QT post-forja, matrices ni END."
                ),
            },
            {
                "id": "COMFORSA-CRANKSHAFT-CAP",
                "emisor": "Comforsa (España)",
                "titulo": "Raw forging crankshaft — press capacity",
                "url": "https://www.comforsa.com/en/product/raw-forging-crankshaft/",
                "localizador": "Ficha técnica de capacidad en prensa de 8.000 t",
                "fecha_publicacion_o_vigencia": "vigente_en_consulta",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "capacidad_industrial",
                "nivel_trazabilidad": 2,
                "valor": {
                    "prensa_t": 8000,
                    "masa_max_kg": 40.0,
                    "diametro_munequilla_max_mm": 200.0,
                    "longitud_max_mm": 600.0,
                },
                "unidad": "varias",
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Sin precio publicado. Restricción técnica relevante: la longitud máxima publicada "
                    "(600 mm) es inferior a los 732,7 mm del cigüeñal del caso, por lo que esta línea "
                    "no sirve como comparable directo sin confirmar prensa de mayor capacidad."
                ),
            },
            {
                "id": "EFF-STATS-2024",
                "emisor": "European Foundry Federation (EFF)",
                "titulo": "Non-ferrous castings production and production value 2024",
                "url": "https://eff-eu.org/wp-content/uploads/2026/01/Non-Ferrous-foundries-2024.pdf",
                "localizador": "Tablas 2024 (producción y valor no férreo; publicado dic-2025 / ene-2026)",
                "fecha_publicacion_o_vigencia": "2024",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "estadistica_sectorial",
                "nivel_trazabilidad": 2,
                "valor": {
                    "espana_kt": 134.6,
                    "espana_meur": 1009.0,
                    "espana_eur_kg_agregado": round(1009.0 / 134.6, 2),
                    "total_eff_kt": 3580.8,
                    "total_eff_meur": 19928.7,
                    "total_eff_eur_kg_agregado": round(19928.7 / 3580.8, 2),
                },
                "unidad": "EUR/kg (cociente sectorial agregado)",
                "moneda": "EUR",
                "incoterm_o_entrega": "valor_produccion_estadistico",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Agregado de toda la fundición no férrea (múltiples aleaciones, procesos y sectores) "
                    "con cobertura incompleta declarada. No transferible como tarifa de culata GDC ni tapa HPDC."
                ),
            },
            {
                "id": "CASAROTTO-UNIPD-2011",
                "emisor": "Universidad de Padua (F. Casarotto)",
                "titulo": "Tesis doctoral sobre fundición HPDC en automoción",
                "url": "https://research.unipd.it/retrieve/e14fb26f-ef0f-3de1-e053-1705fe0ac030/tesi_federico_casarotto.pdf",
                "localizador": "Tabla 3.26 (capota rígida, 7.000 u/año, disparo 5,3 kg / pieza 3,15 kg)",
                "fecha_publicacion_o_vigencia": "2011-03-08",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "comparable_proceso",
                "nivel_trazabilidad": 2,
                "valor": {
                    "material_pct": 37,
                    "fundicion_pct": 18,
                    "postprocesado_y_mec_parcial_pct": 7,
                    "mecanizado_y_pintura_pct": 28,
                    "transporte_pct": 10,
                },
                "unidad": "% sobre oferta del caso",
                "moneda": "EUR",
                "incoterm_o_entrega": "incluye 10 % transporte en la oferta original",
                "flete_separable": True,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Volumen 43 veces inferior (7.000 u/año frente a 303.461), precios de 2009 y "
                    "partida del 7 % mezclada con mecanizado; solo contexto estructural no extrapolable."
                ),
            },
            {
                "id": "POLITO-HPDC-LIFE",
                "emisor": "Politecnico di Torino",
                "titulo": "Tesis sobre vida útil de moldes HPDC de aluminio",
                "url": "https://webthesis.biblio.polito.it/17511/1/tesi.pdf",
                "localizador": "Rango orientativo de vida operativa de moldes e insertos HPDC",
                "fecha_publicacion_o_vigencia": "tesis_publicada",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "comparable_proceso",
                "nivel_trazabilidad": 2,
                "valor": {
                    "vida_molde_ciclos_min": 100000,
                    "vida_molde_ciclos_max": 250000,
                    "vida_insertos_ciclos_min": 50000,
                    "vida_insertos_ciclos_max": 100000,
                },
                "unidad": "ciclos",
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Sin coste económico de molde; evidencia que a 303.461 u/año el utillaje HPDC es recurrente.",
            },
            {
                "id": "BONOLLO-2005-GDC",
                "emisor": "Bonollo, Urban, Bonatto y Botter (AIM)",
                "titulo": "Gravity and low pressure die casting of aluminium alloys: a technical and economical benchmark",
                "url": "https://fracturae.com/index.php/aim/article/view/610",
                "localizador": "Tabla 4 (caja de seguridad GDC de 13 kg, 2.143 u/año)",
                "fecha_publicacion_o_vigencia": "2005-06-03",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "comparable_proceso",
                "nivel_trazabilidad": 2,
                "valor": {
                    "rendimiento_metalico": 0.73,
                    "produccion_h_pieza": 0.15,
                    "coquilla_eur_2005": 16000.0,
                },
                "unidad": "varias",
                "moneda": "EUR",
                "incoterm_o_entrega": "no_especificado",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Pieza no automotriz de 2005, volumen 140 veces menor y sin machos complejos ni T5/END de culata.",
            },
            {
                "id": "REFORCH-CORDIS-2014",
                "emisor": "Comisión Europea (CORDIS — proyecto REFORCH)",
                "titulo": "Final Report Summary — REFORCH (flash-reduced forging of crankshafts)",
                "url": "https://cordis.europa.eu/project/id/315106/reporting",
                "localizador": "Informe final 2014 (cigüeñal 2 cilindros 38MnVS6)",
                "fecha_publicacion_o_vigencia": "2014",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "comparable_proceso",
                "nivel_trazabilidad": 2,
                "valor": {
                    "utilizacion_material_forja_convencional_pct_min": 60,
                    "utilizacion_material_forja_convencional_pct_max": 80,
                    "peso_material_coste_total_hasta_pct": 50,
                },
                "unidad": "%",
                "moneda": "EUR",
                "incoterm_o_entrega": "no_especificado",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": (
                    "Cigüeñal de 2 cilindros en 38MnVS6 (2014). Documenta el peso de la rebaba interna "
                    "del forjador, pero no aporta tarifa de conversión ni permite derivar un multiplicador "
                    "aplicable a 42CrMo4 +QT de 4 cilindros."
                ),
            },
            {
                "id": "CADA-MATEJ-2023",
                "emisor": "VSB–Technical University of Ostrava (Čada y Matěj)",
                "titulo": "Solution of a suitable method of production of contactor forgings",
                "url": "https://www.mmscience.eu/journal/issues/march-2023/articles/solution-of-a-suitable-method-of-production-of-contactor-forgings/download",
                "localizador": "Renovación de insertos de matriz en prensa mecánica (C45E)",
                "fecha_publicacion_o_vigencia": "2023-03",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "comparable_proceso",
                "nivel_trazabilidad": 2,
                "valor": {"vida_inserto_prensa_piezas": 15000},
                "unidad": "piezas",
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Otra geometría y acero (C45E); referencia cualitativa de reposición frecuente de matrices.",
            },
            {
                "id": "EUROFORGE-STATS-2024",
                "emisor": "EUROFORGE",
                "titulo": "Production Statistics 2024",
                "url": "https://www.euroforge.org/wp-content/uploads/2026/02/Production-Statistics-2024-FC2025.pdf",
                "localizador": "Forja en estampa cerrada por país, 2024",
                "fecha_publicacion_o_vigencia": "2024",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "estadistica_sectorial",
                "nivel_trazabilidad": 2,
                "valor": {"espana_kt": 259, "total_euroforge_kt": 3339},
                "unidad": "kt",
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Solo volúmenes físicos sin facturación; no permite obtener €/kg.",
            },
            {
                "id": "INE-PRODCOM-2024",
                "emisor": "INE / Eurostat",
                "titulo": "Lista PRODCOM 2024",
                "url": "https://www.ine.es/en/daco/daco42/encindpr/lista_prodcom_en.pdf",
                "localizador": "Códigos 24.53.10.10, 24.53.10.20, 25.50.12.20 y 28.15.22.30",
                "fecha_publicacion_o_vigencia": "2024",
                "fecha_consulta": FECHA_CONSULTA,
                "categoria": "clasificacion_estadistica",
                "nivel_trazabilidad": 2,
                "valor": None,
                "unidad": "kg",
                "moneda": None,
                "incoterm_o_entrega": "no_aplica",
                "flete_separable": None,
                "adoptable_como_preforma": False,
                "limitaciones": "Solo clasificación; los códigos agrupan familias heterogéneas y no se verificó extracción pública conjunta de valor y kg.",
            },
        ],
    }


def calcular_resultados(fuentes_sha256: str) -> dict[str, Any]:
    """Calcula las referencias verificables de metal base y registra el estado abierto de preformas."""
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    entradas = int(rend["entradas_planificadas_por_familia"])
    buenas = int(rend["buenas_por_familia"])

    vol_culata_mm3 = float(datos.load(CULATA_PREFORMA)["preforma"]["volumen_mm3"])
    masa_culata_kg = round(vol_culata_mm3 * 1e-9 * DENSIDAD_CULATA_KG_M3, 4)

    tapa_prop = datos.load(TAPA_PREFORMA)["propiedades_fisicas_AC46000"]
    masa_tapa_kg = float(tapa_prop["preforma_entrada"]["masa_kg"])

    cig_geo = datos.load(CIGUENAL_PREFORMA)
    masa_ciguenal_kg = round(float(cig_geo["candidate_mass_kg_at_7800"]), 3)

    # 1) Tapa de culata: Fastmarkets MB-AL-0005 DIN 226/A380 (2.430-2.530 EUR/t, DAP Europa)
    tapa_eur_kg_min = 2430.0 / 1000.0
    tapa_eur_kg_max = 2530.0 / 1000.0
    tapa_min = _escalar_v300000(masa_tapa_kg * tapa_eur_kg_min, entradas, buenas)
    tapa_max = _escalar_v300000(masa_tapa_kg * tapa_eur_kg_max, entradas, buenas)

    # 2) Culata: LME Cash dic-2026 (2.997,50 USD/t) + prima MB-AL-0339 may-2026 (975-1.075 USD/t)
    lme_eur_t = 2997.50 / EUR_USD_BCE
    prima_eur_t_min = 975.0 / EUR_USD_BCE
    prima_eur_t_max = 1075.0 / EUR_USD_BCE
    culata_eur_kg_min = (lme_eur_t + prima_eur_t_min) / 1000.0
    culata_eur_kg_max = (lme_eur_t + prima_eur_t_max) / 1000.0
    culata_min = _escalar_v300000(masa_culata_kg * culata_eur_kg_min, entradas, buenas)
    culata_max = _escalar_v300000(masa_culata_kg * culata_eur_kg_max, entradas, buenas)

    # 3) Cigüeñal: referencia minorista de stock Dobrosteel 1.7225+QT Ø100 mm (2,10 EUR/kg sin IVA)
    cig_retail_eur_kg = 2.10
    cig_retail = _escalar_v300000(masa_ciguenal_kg * cig_retail_eur_kg, entradas, buenas)

    return {
        "alcance": (
            "Evaluación del bloque de preformas/pieza bruta del estudio de costes de fabricación "
            "(escenario único V300000). Separa estrictamente las referencias aritméticas de metal "
            "base nominal del coste de preforma conformada, que permanece abierto en las tres "
            "familias por falta de evidencia pública europea equivalente."
        ),
        "fecha_consulta": FECHA_CONSULTA,
        "revision_consenso": {
            "busqueda_web": "Codex gpt-6-luna (razonamiento medium) + Exa",
            "panel_consenso": [
                "gpt-6.2-sol (high)",
                "grok-4.7 (xhigh)",
                "gemini-4-neon (high)",
            ],
            "dictamen": (
                "Consenso unánime (3/3): reportar referencias aritméticas de metal base nominal "
                "con sus sesgos y dejar el coste de preforma conformada abierto (valor_adoptado: null) "
                "en las tres familias, evitando multiplicadores no extrapolables."
            ),
        },
        "fuentes_internas_sha256": {
            RENDIMIENTO.relative_to(ROOT).as_posix(): datos.digest(RENDIMIENTO),
            CULATA_PREFORMA.relative_to(ROOT).as_posix(): datos.digest(CULATA_PREFORMA),
            TAPA_PREFORMA.relative_to(ROOT).as_posix(): datos.digest(TAPA_PREFORMA),
            CIGUENAL_PREFORMA.relative_to(ROOT).as_posix(): datos.digest(
                CIGUENAL_PREFORMA
            ),
        },
        "fuentes_externas": DESTINO_FUENTES.relative_to(ROOT).as_posix(),
        "fuentes_externas_sha256": fuentes_sha256,
        "programa": {
            "escenario": "V300000",
            "piezas_buenas_anuales_por_familia": buenas,
            "entradas_anuales_por_familia": entradas,
            "eta_hipotesis": round(float(rend["calidad_estimada"]), 4),
            "muestras_destructivas_ciguenal_incluidas": MUESTRAS_DESTRUCTIVAS_CIGUENAL,
            "merma_externa_proveedor_anadida": 0,
            "credito_viruta_chatarra_eur": 0.0,
            "transporte_externo": "excluido_de_frontera",
            "identidades_escala": {
                "eur_ano": "eur_preforma * 303461",
                "eur_pieza_buena": "eur_ano / 300000",
            },
        },
        "tipo_cambio_referencia": {
            "fuente_id": "BCE-FX-2026-12-04",
            "fecha": "2026-12-04",
            "usd_por_eur": EUR_USD_BCE,
            "caracter": "informativo",
        },
        "familias": {
            "culata": {
                "datos_internos_tfg": {
                    "nivel_trazabilidad": 1,
                    "preforma_id": "PF-CUL-J",
                    "material": "AlSi7MgCu0.5 T5",
                    "proceso_suministro": "Fundición por gravedad en coquilla metálica con machos de arena (GDC)",
                    "tratamiento_origen": "T5",
                    "inspeccion_origen": "Certificado EN 10204 3.1, dimensional, dureza HBW, LP, tracción y END interno por lote",
                    "masa_bruta_nominal_kg": masa_culata_kg,
                    "volumen_bruto_mm3": round(vol_culata_mm3, 3),
                    "densidad_hipotesis_kg_m3": DENSIDAD_CULATA_KG_M3,
                    "documento_dueno": "docs/definicion-tecnica-piezas.md",
                },
                "referencia_metal_nominal": {
                    "nivel_trazabilidad": 3,
                    "adoptable_como_preforma": False,
                    "es_cota_inferior_garantizada": False,
                    "fuentes_ids": [
                        "WESTMETALL-LME-AL-2026-12-04",
                        "FM-MB-AL-0339-2026-05",
                        "BCE-FX-2026-12-04",
                        "RAFFMETAL-SILVAL-2026",
                    ],
                    "componentes": {
                        "lme_cash_eur_t_dic_2026": round(lme_eur_t, 2),
                        "prima_pfa_si7_eur_t_may_2026_min": round(prima_eur_t_min, 2),
                        "prima_pfa_si7_eur_t_may_2026_max": round(prima_eur_t_max, 2),
                    },
                    "eur_kg_min": round(culata_eur_kg_min, 4),
                    "eur_kg_max": round(culata_eur_kg_max, 4),
                    "flete_separable": False,
                    "intervalo_referencial": {
                        "min": culata_min,
                        "max": culata_max,
                    },
                    "sesgos_y_limites": [
                        "Suma aritmética condicional de dos series con desfase temporal de 7 meses (LME 2026-12-04 y prima mayo 2026).",
                        "La prima MB-AL-0339 corresponde a PFA Si7 de ruedas (sin 0,5 % Cu) en base DDP Alemania con CBAM (flete no separable).",
                        "Excluye rendimiento metálico de fundición (mazarotas/canales), machos de arena, conversión GDC, coquilla, T5, END y certificado 3.1.",
                    ],
                },
                "preforma_conformada": {
                    "estado": "pendiente_cotizacion",
                    "valor_adoptado": {
                        "eur_preforma": None,
                        "eur_ano": None,
                        "eur_pieza_buena": None,
                    },
                    "partidas_sin_respaldo": [
                        "Precio vigente del lingote AlSi7MgCu0.5 en condiciones EXW o flete desglosado",
                        "Conversión GDC con machos de arena y rendimiento metálico interno del fundidor",
                        "Amortización de coquillas y cajas de machos a 303.461 u/año",
                        "Tratamiento térmico T5",
                        "Certificado EN 10204 3.1, dureza HBW, LP, tracción y END interno por lote",
                    ],
                    "comparables_no_equivalentes": [
                        "BONOLLO-2005-GDC",
                        "EFF-STATS-2024",
                        "INE-PRODCOM-2024",
                    ],
                    "motivo_apertura": (
                        "No existen tarifas públicas europeas ni ajustes reproducibles que permitan "
                        "estimar la conversión GDC con machos, T5, coquilla y END/3.1 para una culata "
                        "de 15,4235 kg a 303.461 u/año."
                    ),
                },
            },
            "tapa_culata": {
                "datos_internos_tfg": {
                    "nivel_trazabilidad": 1,
                    "preforma_id": "preforma-tapa-culata-estudio",
                    "material": "EN 1706 AC-46000-D-F (AlSi9Cu3(Fe))",
                    "proceso_suministro": "Fundición inyectada a alta presión (HPDC)",
                    "tratamiento_origen": "Estado F (bruto de colada, sin tratamiento térmico)",
                    "inspeccion_origen": "Tolerancias ISO 8062-3 asimétricas en pared de junta y control dimensional PC-TAP-1",
                    "masa_bruta_nominal_kg": masa_tapa_kg,
                    "volumen_bruto_cm3": float(
                        tapa_prop["preforma_entrada"]["volumen_cm3"]
                    ),
                    "densidad_hipotesis_kg_dm3": float(
                        tapa_prop["densidad_nominal_kg_dm3"]
                    ),
                    "documento_dueno": "docs/definicion-tecnica-piezas.md",
                },
                "referencia_metal_nominal": {
                    "nivel_trazabilidad": 2,
                    "adoptable_como_preforma": False,
                    "es_cota_inferior_garantizada": False,
                    "fuentes_ids": ["FM-MB-AL-0005-2026-01"],
                    "eur_kg_min": tapa_eur_kg_min,
                    "eur_kg_max": tapa_eur_kg_max,
                    "flete_separable": False,
                    "intervalo_referencial": {
                        "min": tapa_min,
                        "max": tapa_max,
                    },
                    "sesgos_y_limites": [
                        "Cotización de lingote secundario DIN 226/A380 del 2026-01-23 en base Delivered at place Europa (flete no separable).",
                        "No incluye rendimiento metálico de inyección (galleta/canales/reboses), fusión, prensa HPDC, desbarbado, molde ni inspección PC-TAP-1.",
                    ],
                },
                "preforma_conformada": {
                    "estado": "pendiente_cotizacion",
                    "valor_adoptado": {
                        "eur_preforma": None,
                        "eur_ano": None,
                        "eur_pieza_buena": None,
                    },
                    "partidas_sin_respaldo": [
                        "Conversión HPDC en prensa de alto tonelaje y rendimiento metálico interno",
                        "Coste y reposición recurrente de molde HPDC e insertos (100k-250k ciclos orientativos frente a 303.461 u/año)",
                        "Desbarbado, granallado y control dimensional de recepción PC-TAP-1",
                        "Desglose EXW sin transporte externo",
                    ],
                    "comparables_no_equivalentes": [
                        "CASAROTTO-UNIPD-2011",
                        "POLITO-HPDC-LIFE",
                        "EFF-STATS-2024",
                        "INE-PRODCOM-2024",
                    ],
                    "motivo_apertura": (
                        "Falta tarifa pública europea para pieza HPDC de ~5,8 kg en serie de 303.461 u/año; "
                        "Casarotto (7.000 u/año, 2009) y el cociente agregado no férreo de EFF 2024 no son extrapolables."
                    ),
                },
            },
            "ciguenal": {
                "datos_internos_tfg": {
                    "nivel_trazabilidad": 1,
                    "preforma_id": "preforma-ciguenal-reservas-axiales",
                    "material": "42CrMo4 (1.7225) +QT",
                    "proceso_suministro": "Forja en estampa en caliente (marco UNE-EN 10243-1)",
                    "tratamiento_origen": "Bonificado +QT en origen (temple por inducción en planta)",
                    "inspeccion_origen": "Identidad, propiedades por sección, integridad/END (UT/MT) y documentación de lote",
                    "masa_bruta_nominal_kg": masa_ciguenal_kg,
                    "envolvente_mm": [732.7, 156.0, 160.0],
                    "densidad_hipotesis_kg_m3": 7800.0,
                    "muestras_destructivas_incluidas_en_entradas": MUESTRAS_DESTRUCTIVAS_CIGUENAL,
                    "documento_dueno": "docs/diseno-fabricacion-estudio.md",
                },
                "recargos_aceria_parciales": {
                    "fuentes_ids": [
                        "OVAKO-SURCHARGES-2026-01",
                        "SIDENOR-RECARGOS-2026-12",
                    ],
                    "nota": (
                        "Ovako (423,80 EUR/t de recargos de aleación y chatarra en laminada en caliente, "
                        "ene-2026) y Sidenor (chatarra 383 EUR/t, aleantes y energía 89-103 EUR/t, dic-2026) "
                        "no publican el precio base SBQ; no permiten componer el precio total del acero."
                    ),
                },
                "referencia_metal_nominal": {
                    "nivel_trazabilidad": 3,
                    "adoptable_como_preforma": False,
                    "es_cota_inferior_garantizada": False,
                    "fuentes_ids": ["DOBROSTEEL-17225QT-RETAIL"],
                    "eur_kg_referencia_minorista": cig_retail_eur_kg,
                    "flete_separable": None,
                    "referencia_minorista_no_adoptable": cig_retail,
                    "sesgos_y_limites": [
                        "Tarifa minorista de barra laminada Ø100 mm ya bonificada (+QT) en stock, sin fecha ni flete; no equivale a compra industrial SBQ de ~9,2 kt/año netas.",
                        "No refleja pérdida por rebaba interna del forjador (60-80 % de utilización orientativa en REFORCH), ni forja en estampa pesada, matrices, +QT post-forja ni END.",
                    ],
                },
                "preforma_conformada": {
                    "estado": "pendiente_cotizacion",
                    "valor_adoptado": {
                        "eur_preforma": None,
                        "eur_ano": None,
                        "eur_pieza_buena": None,
                    },
                    "restriccion_capacidad_forja": {
                        "fuente_id": "COMFORSA-CRANKSHAFT-CAP",
                        "hallazgo": (
                            "Comforsa (prensa 8.000 t en España) cubre la masa (30,413 kg <= 40 kg), "
                            "pero su longitud máxima publicada (600 mm) es inferior a los 732,7 mm del "
                            "cigüeñal; exige confirmar prensa de mayor capacidad en RFQ."
                        ),
                    },
                    "partidas_sin_respaldo": [
                        "Precio base industrial de palanquilla/barra SBQ 42CrMo4 en contrato de gran serie",
                        "Conversión de forja en estampa pesada (>8.000 t / >732,7 mm) y aprovechamiento por rebaba",
                        "Coste y reposición frecuente de juegos de matrices e insertos",
                        "Tratamiento térmico +QT post-forja",
                        "Ensayos no destructivos (UT/MT), propiedades por sección y certificación de lote",
                        "Desglose EXW sin transporte externo",
                    ],
                    "comparables_no_equivalentes": [
                        "REFORCH-CORDIS-2014",
                        "CADA-MATEJ-2023",
                        "EUROFORGE-STATS-2024",
                        "INE-PRODCOM-2024",
                    ],
                    "motivo_apertura": (
                        "No existe tarifa pública europea de barra SBQ 42CrMo4 ni de forja en estampa "
                        "pesada con +QT y END para un cigüeñal de 30,413 kg y 732,7 mm a 303.461 u/año."
                    ),
                },
            },
        },
        "resumen_bloque": {
            "estado_bloque": "abierto_pendiente_cotizacion",
            "total_preformas_conformadas_eur_ano": None,
            "criterio_cierre": (
                "Para cerrar el coste de preforma conformada en €/preforma, €/año y €/pieza buena "
                "se requieren cotizaciones industriales (RFQ) EXW o con transporte externo desglosado "
                "para 303.461 u/año, cubriendo aleación, rendimiento metálico interno del proveedor, "
                "utillajes y reposiciones, tratamiento térmico (T5 / +QT) y plan de ensayos/certificación."
            ),
        },
    }


def main() -> None:
    """Persiste el catálogo de fuentes y los cálculos de preformas en el almacén SQLite."""
    fuentes = construir_fuentes()
    datos.save(DESTINO_FUENTES, fuentes, ensure_ascii=False, indent=2)
    fuentes_sha256 = datos.digest(DESTINO_FUENTES)

    resultado = calcular_resultados(fuentes_sha256)
    datos.save(DESTINO_RESULTADO, resultado, ensure_ascii=False, indent=2)

    print(f"Guardado {DESTINO_FUENTES.relative_to(ROOT).as_posix()}")
    print(f"Guardado {DESTINO_RESULTADO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
