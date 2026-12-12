"""Estima las preformas conformadas a salida del proveedor (V300000)."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
RENDIMIENTO = ROOT / "data/fabricacion/fuentes/rendimiento-produccion.json"
CULATA = ROOT / "data/fabricacion/interfaces-laterales-culata.json"
TAPA = ROOT / "data/fabricacion/resultados/presupuesto-reservas-tapa.json"
CIGUENAL = ROOT / "data/definicion-piezas/resultados/reservas-axiales-ciguenal-fusion.json"
DESTINO = ROOT / "data/costes/resultados/costes-preformas-v300000.json"

REFERENCIAS = ROOT / "data/costes/fuentes/referencias-preformas.json"



def escalar(eur_preforma: float, entradas: int, buenas: int) -> dict[str, float]:
    eur_ano = eur_preforma * entradas
    return {
        "eur_preforma": round(eur_preforma, 2),
        "eur_ano": round(eur_ano, 2),
        "eur_pieza_buena": round(eur_ano / buenas, 2),
    }


def calcular_extremos(
    masa_bruta_kg: float,
    entradas: int,
    buenas: int,
    escenarios: dict[str, dict[str, float]],
) -> dict[str, dict]:
    """Calcula el desglose y los costes escalados de cada extremo de una familia.

    Cada escenario contiene rendimiento_neto, metal_eur_kg,
    conversion_eur_kg_bruto, utillaje_eur_pieza, tratamiento_eur_kg_bruto,
    certificado_eur_lote, lotes y end_eur_pieza.
    """
    extremos = {}
    for extremo in ("min", "max"):
        s = escenarios[extremo]
        componentes = {
            "metal_exw": masa_bruta_kg / s["rendimiento_neto"] * s["metal_eur_kg"],
            "conversion": masa_bruta_kg * s["conversion_eur_kg_bruto"],
            "utillaje": s["utillaje_eur_pieza"],
            "tratamiento": masa_bruta_kg * s["tratamiento_eur_kg_bruto"],
            "certificado": s["certificado_eur_lote"] * s["lotes"] / entradas,
            "end": s["end_eur_pieza"],
        }
        extremos[extremo] = {
            "hipotesis": s,
            "desglose_eur_preforma": {k: round(v, 2) for k, v in componentes.items()},
            **escalar(sum(componentes.values()), entradas, buenas),
        }
    return extremos


def escenarios(familia, masa, precios, usd_eur, lotes):
    resultado = {}
    for i, extremo in enumerate(("min", "max")):
        acero = familia == "ciguenal"
        culata = familia == "culata"
        if acero:
            precio = ((750, 775)[i] + 159) / 1000
            rendimiento = (0.80, 0.60)[i]
            util = 45000 / usd_eur / (30000, 15000)[i]
            # La cuota de transformación incluye las matrices, que se separan aquí.
            cuota_metal = (0.50, 0.40)[i]
            conversion = precio / rendimiento * (1 / cuota_metal - 1) - util / masa
            tratamiento = (0.20, 0.40)[i] / 0.45359237 / usd_eur
            minutos_end = (2, 4)[i]
        else:
            precio = precios[i] - (1500, 500)[i] * 1.6824 / 25000
            rendimiento = (0.97, 0.93)[i]
            # Porcentajes sobre ventas. Se retiran logística y subcontratación.
            if culata:
                metal, logistica, amort = ((38, 4, 9), (31, 0, 6))[i]
            else:
                metal, logistica, amort = ((32, 3, 13), (28, 0, 11))[i]
            punto = precio / rendimiento / metal
            util = masa * punto * amort / 2
            conversion = punto * (100 - metal - logistica - (9 if culata and not i else 8) - amort / 2)
            tratamiento = (0.15, 0.30)[i] / usd_eur if culata else 0
            minutos_end = (1, 2)[i] if culata else 0
        resultado[extremo] = {
            "metal_eur_kg": precio, "rendimiento_neto": rendimiento,
            "conversion_eur_kg_bruto": conversion, "utillaje_eur_pieza": util,
            "tratamiento_eur_kg_bruto": tratamiento,
            "certificado_eur_lote": 60 if acero or culata else 0,
            "lotes": lotes if acero or culata else 0,
            "end_eur_pieza": minutos_end / 60 * 85 / usd_eur,
        }
    return resultado


def main() -> None:
    rend = datos.load(RENDIMIENTO)["modelo_estadistico"]
    entradas = int(rend["entradas_planificadas_por_familia"])
    buenas = int(rend["buenas_por_familia"])

    m_culata = round(datos.load(CULATA)["preforma"]["volumen_mm3"] * 1e-9 * 2660.0, 4)
    m_tapa = float(datos.load(TAPA)["propiedades_fisicas_AC46000"]["preforma_entrada"]["masa_kg"])
    m_ciguenal = round(float(datos.load(CIGUENAL)["candidate_mass_kg_at_7800"]), 3)

    fuentes = datos.load(REFERENCIAS)
    valores = {f["id"]: f["valor"] for f in fuentes}
    cambio = valores["BCE-FX"]
    cul_kg = [(valores["LME-AL-CASH"] + p) / cambio / 1000 for p in valores["FM-MB-AL-0339"]]
    tapa_kg = [p / 1000 for p in valores["FM-MB-AL-0005"]]

    payload = {
        "alcance": "Bloque 1, V300000. Preformas conformadas EXW, Nivel 3, sin transporte externo.",
        "fecha_consulta": "2026-12-12",
        "fuentes": fuentes,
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
            },
        },
    }

    for nombre, ficha in payload["familias"].items():
        masa = ficha["masa_bruta_kg"]
        parametros = escenarios(
            nombre, masa, cul_kg if nombre == "culata" else tapa_kg, cambio,
            payload["programa"]["muestras_destructivas_ciguenal_incluidas"],
        )
        ficha["preforma_conformada"] = {
            "estado": "estimacion_nivel_3",
            **calcular_extremos(masa, entradas, buenas, parametros),
        }
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
