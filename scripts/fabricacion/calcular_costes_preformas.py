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
    }

    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
