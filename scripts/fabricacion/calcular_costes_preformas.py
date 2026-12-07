"""Registra las referencias de metal base y el estado pendiente de estimación Nivel 3 de preformas (V300000)."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
CULATA = ROOT / "data/fabricacion/interfaces-laterales-culata.json"
TAPA = ROOT / "data/fabricacion/resultados/presupuesto-reservas-tapa.json"
CIGUENAL = ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
DESTINO = ROOT / "data/costes/resultados/costes-preformas-v300000.json"

FECHA_CONSULTA = "2026-12-06"
EUR_USD_BCE = 1.0801

# Fuentes públicas usadas en cálculo o restricción técnica (consulta 2026-12-06)
FUENTES = [
    {"id": "BCE-FX", "emisor": "BCE", "fecha": "2026-12-04", "valor": 1.0801, "unidad": "USD/EUR", "flete": None, "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html"},
    {"id": "FM-MB-AL-0005", "emisor": "Fastmarkets", "fecha": "2026-01-23", "valor": [2430.0, 2530.0], "unidad": "EUR/t", "flete": "DAP Europa (no separable)", "url": "https://www.fastmarkets.com/insights/eu-secondary-aluminium-prices-firm-as-scrap-shortages-bite/"},
    {"id": "LME-AL-CASH", "emisor": "Westmetall/LME", "fecha": "2026-12-04", "valor": 2997.50, "unidad": "USD/t", "flete": "LME Cash", "url": "https://www.westmetall.com/en/markdaten.php?action=table&field=LME_Al_cash&year=2026"},
    {"id": "FM-MB-AL-0339", "emisor": "Fastmarkets", "fecha": "2026-05", "valor": [975.0, 1075.0], "unidad": "USD/t", "flete": "DDP Alemania + CBAM (no separable)", "url": "https://www.fastmarkets.com/insights/correction-to-may-averages-for-aluminium-primary-foundry-alloy-premiums/"},
    {"id": "DOBROSTEEL-17225QT", "emisor": "Dobrosteel", "fecha": "sin_fecha", "valor": 2.10, "unidad": "EUR/kg", "flete": "desconocido (minorista sin IVA)", "url": "https://www.dobrosteel.eu/round-bar-rolled-diameter-100-mm-1-7225-qt-42crmo4-qt-15-142-qt/"},
    {"id": "OVAKO-42CRMO4", "emisor": "Ovako", "fecha": "2026-01-01", "valor": 423.80, "unidad": "EUR/t (solo recargos aleación+chatarra)", "flete": "desconocido", "url": "https://www.ovako.com/globalassets/surcharges/2026/01_january/deliveries-from-imatra-to-finland-202601.pdf"},
    {"id": "SIDENOR-SBQ", "emisor": "Sidenor", "fecha": "2026-12", "valor": {"chatarra": 383.0, "Cr_1pct": 35.0, "Mo_1pct": 924.0, "energia": [89.0, 103.0]}, "unidad": "EUR/t (solo recargos)", "flete": "desconocido", "url": "https://www.sidenor.com/wp-content/uploads/pdf/Recargos-EN.pdf"},
    {"id": "COMFORSA-8000T", "emisor": "Comforsa", "fecha": "vigente", "valor": {"prensa_t": 8000, "masa_max_kg": 40.0, "longitud_max_mm": 600.0}, "unidad": "capacidad", "flete": None, "url": "https://www.comforsa.com/en/product/raw-forging-crankshaft/"},
    {"id": "EFF-2024", "emisor": "EFF", "fecha": "2024", "valor": {"espana_eur_kg": 7.50, "europa_eur_kg": 5.56}, "unidad": "EUR/kg (no férreo agregado)", "flete": None, "url": "https://eff-eu.org/wp-content/uploads/2026/01/Non-Ferrous-foundries-2024.pdf"},
    {"id": "CASAROTTO-2011", "emisor": "Univ. Padua", "fecha": "2011-03-08", "valor": {"material_pct": 37, "fundicion_pct": 18, "lote": 7000}, "unidad": "%", "flete": "10 % en origen", "url": "https://research.unipd.it/retrieve/e14fb26f-ef0f-3de1-e053-1705fe0ac030/tesi_federico_casarotto.pdf"},
    {"id": "REFORCH-2014", "emisor": "CORDIS", "fecha": "2014", "valor": {"utilizacion_pct": [60, 80], "material_hasta_pct": 50}, "unidad": "%", "flete": None, "url": "https://cordis.europa.eu/project/id/315106/reporting"},
]


def escalar(eur_preforma: float, entradas: int, buenas: int) -> dict[str, float]:
    eur_ano = eur_preforma * entradas
    return {
        "eur_preforma": round(eur_preforma, 2),
        "eur_ano": round(eur_ano, 2),
        "eur_pieza_buena": round(eur_ano / buenas, 2),
    }


def main() -> None:
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    entradas = int(rend["entradas_planificadas_por_familia"])
    buenas = int(rend["buenas_por_familia"])

    m_culata = round(datos.load(CULATA)["preforma"]["volumen_mm3"] * 1e-9 * 2660.0, 4)
    m_tapa = float(datos.load(TAPA)["propiedades_fisicas_AC46000"]["preforma_entrada"]["masa_kg"])
    m_ciguenal = round(float(datos.load(CIGUENAL)["candidate_mass_kg_at_7800"]), 3)

    cul_kg = [(2997.50 + p) / EUR_USD_BCE / 1000.0 for p in (975.0, 1075.0)]
    tapa_kg = [2.43, 2.53]

    payload = {
        "alcance": "Bloque 1 (preformas/pieza bruta, V300000). Referencias aritméticas de metal base; coste de preforma conformada pendiente de estimación orientativa documentada (Nivel 3) sin recurrir a solicitudes de presupuesto externas.",
        "fecha_consulta": FECHA_CONSULTA,
        "fuentes_internas_sha256": {
            p.relative_to(ROOT).as_posix(): datos.digest(p)
            for p in (RENDIMIENTO, CULATA, TAPA, CIGUENAL)
        },
        "programa": {
            "escenario": "V300000",
            "entradas_anuales_por_familia": entradas,
            "piezas_buenas_anuales_por_familia": buenas,
            "muestras_destructivas_ciguenal_incluidas": 304,
            "merma_externa_anadida": 0,
            "credito_viruta_eur": 0.0,
            "transporte_externo": "excluido",
        },
        "familias": {
            "culata": {
                "masa_bruta_kg": m_culata,
                "material": "AlSi7MgCu0.5 T5 (GDC con machos)",
                "metal_nominal_no_adoptable": {
                    "nivel": 3,
                    "eur_kg": [round(x, 4) for x in cul_kg],
                    "min": escalar(m_culata * cul_kg[0], entradas, buenas),
                    "max": escalar(m_culata * cul_kg[1], entradas, buenas),
                    "limite": "Suma asíncrona (LME dic-2026 + prima PFA Si7 may-2026 DDP Alemania con CBAM, sin 0,5 % Cu).",
                },
                "preforma_conformada": {"estado": "pendiente_estimacion_nivel_3", "eur_preforma": None, "eur_ano": None, "eur_pieza_buena": None},
            },
            "tapa_culata": {
                "masa_bruta_kg": m_tapa,
                "material": "EN 1706 AC-46000-D-F (HPDC estado F)",
                "metal_nominal_no_adoptable": {
                    "nivel": 2,
                    "eur_kg": tapa_kg,
                    "min": escalar(m_tapa * tapa_kg[0], entradas, buenas),
                    "max": escalar(m_tapa * tapa_kg[1], entradas, buenas),
                    "limite": "Lingote DIN 226/A380 DAP Europa (flete no separable); sin rendimiento HPDC, conversión ni molde.",
                },
                "preforma_conformada": {"estado": "pendiente_estimacion_nivel_3", "eur_preforma": None, "eur_ano": None, "eur_pieza_buena": None},
            },
            "ciguenal": {
                "masa_bruta_kg": m_ciguenal,
                "material": "42CrMo4 (1.7225) +QT (forja en estampa, 732,7 mm)",
                "metal_nominal_no_adoptable": {
                    "nivel": 3,
                    "eur_kg": 2.10,
                    "ref_minorista": escalar(m_ciguenal * 2.10, entradas, buenas),
                    "limite": "Barra minorista Ø100 mm +QT sin IVA ni fecha/flete; Ovako y Sidenor solo publican recargos sin precio base SBQ. Comforsa (8.000 t) limita longitud a 600 mm < 732,7 mm.",
                },
                "preforma_conformada": {"estado": "pendiente_estimacion_nivel_3", "eur_preforma": None, "eur_ano": None, "eur_pieza_buena": None},
            },
        },
        "fuentes": FUENTES,
    }

    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
