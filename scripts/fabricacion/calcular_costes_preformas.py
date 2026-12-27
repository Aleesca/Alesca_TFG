"""Estima las preformas conformadas a salida del proveedor (V300000)."""

import almacen_datos as datos

ROOT = datos.ROOT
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


def estimar(familia, masa, precios, cambio, lotes, entradas, buenas):
    """Separa el coste de transformar una pieza del precio del metal consumido."""
    acero = familia == "ciguenal"
    culata = familia == "culata"
    if acero:
        barra_aleada = 493112 / 471678
        base_comercial_t, recargo_t = 750, 159
        precios_exw = [(base_comercial_t + recargo_t) / 1000, barra_aleada, barra_aleada]
        rendimientos = (0.80, 7 / 10.8, 0.60)
        cuotas = (0.50, 0.45, 0.40)
        tratamientos = (0.20, 0.30, 0.40)
        minutos = (2, 3, 4)
    else:
        precios_exw = [p - km * 1.6824 / 25000 for p, km in zip(precios, (1500, 500), strict=True)]
        precios_exw.insert(1, sum(precios_exw) / 2)
        rendimientos = (0.97, 0.95, 0.93)
        tratamientos = (0.15, 0.225, 0.30) if culata else (0, 0, 0)
        minutos = (1, 1.5, 2) if culata else (0, 0, 0)

    metal_base = masa * precios_exw[1] / rendimientos[1]

    def servicios_origen(i, numero_lotes):
        return {
            "tratamiento": masa * tratamientos[i] / cambio / (0.45359237 if acero else 1),
            "certificado": 60 * numero_lotes / entradas if acero or culata else 0,
            # La culata reparte el tiempo supuesto entre LP por pieza y examen interno por lote.
            "end": (
                minutos[i]
                / 60
                * 85
                / cambio
                * ((0.5 + 0.5 * numero_lotes / entradas) if culata else 1)
            ),
        }

    def valorar(metal, proceso, servicios, rendimiento=None, numero_lotes=None, precio_kg=None):
        # Índices 0, 1 y 2 para favorable, referencia y desfavorable.
        rendimiento = metal if rendimiento is None else rendimiento
        numero_lotes = lotes if numero_lotes is None else numero_lotes
        precio_kg = precios_exw[metal] if precio_kg is None else precio_kg
        if acero:
            util = 45000 / cambio / (30000, 22500, 15000)[proceso]
            conversion = metal_base * (1 / cuotas[proceso] - 1) - util
        else:
            # Los valores unitarios de producción propia incluyen el metal y los servicios.
            motores = masa * 2592 / 264
            if culata:
                total = (
                    masa * 2689 / 300,
                    motores,
                    metal_base * (100 - 8) / 31 + sum(servicios_origen(1, lotes).values()),
                )[proceso]
                amort = 6 if proceso == 2 else 9
            else:
                total = (masa * 823906 / 121440, metal_base * (100 - 3) / 32, motores)[proceso]
                amort = 13
            util = total * amort / 200
            conversion = total - metal_base - sum(servicios_origen(1, lotes).values()) - util

        componentes = {
            "metal_exw": masa * precio_kg / rendimientos[rendimiento],
            "conversion": conversion,
            "utillaje": util,
            **servicios_origen(servicios, numero_lotes),
        }
        return {
            "metal_eur_kg": precio_kg,
            "rendimiento_neto": rendimientos[rendimiento],
            "desglose_eur_preforma": {k: round(v, 2) for k, v in componentes.items()},
            **escalar(sum(componentes.values()), entradas, buenas),
        }

    resultado = {nombre: valorar(i, i, i) for i, nombre in enumerate(("min", "base", "max"))}
    resultado["sensibilidad"] = {}
    for j, grupo in enumerate(("metal_y_rendimiento", "conversion", "tratamiento_y_end")):
        resultado["sensibilidad"][grupo] = {
            nombre: valorar(i if j == 0 else 1, i if j == 1 else 1, i if j == 2 else 1)
            for nombre, i in (("min", 0), ("max", 2))
        }
    resultado["sensibilidad"]["precio_metal"] = {
        nombre: valorar(i, 1, 1, rendimiento=1) for nombre, i in (("min", 0), ("max", 2))
    }
    resultado["sensibilidad"]["rendimiento"] = {
        nombre: valorar(1, 1, 1, rendimiento=i) for nombre, i in (("min", 0), ("max", 2))
    }
    if acero:
        recargo_alternativo_t = 182
        kg_barra = masa / rendimientos[1]
        resultado["contraste_recargo_barra"] = {
            "kg_barra_por_preforma": round(kg_barra, 4),
            "toneladas_barra_ano": round(kg_barra * entradas / 1000, 3),
            "base_comercial_eur_t": base_comercial_t,
            "recargos_eur_t": [recargo_t, recargo_alternativo_t],
            "alternativo": valorar(
                1, 1, 1, precio_kg=(base_comercial_t + recargo_alternativo_t) / 1000
            ),
            "delta_sobre_barra_comercial": escalar(
                kg_barra * (recargo_alternativo_t - recargo_t) / 1000, entradas, buenas
            ),
        }
    if acero or culata:
        resultado["sensibilidad"]["numero_lotes"] = {
            nombre: valorar(1, 1, 1, numero_lotes=n)
            for nombre, n in (("min", lotes // 2), ("max", lotes * 2))
        }
        resultado["servicios_origen_frecuencias"] = {
            "lotes_anuales_referencia": lotes,
            "certificados_anuales": lotes,
            "end_superficial_piezas_anuales": entradas,
            "end_interno_examenes_anuales": lotes if culata else entradas,
            "minutos_end_superficial_por_pieza": minutos[1] / 2,
            "minutos_end_interno_por_examen": minutos[1] / 2,
            "tratamiento_kg_anuales": masa * entradas,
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

    precios = {"culata": cul_kg, "tapa_culata": tapa_kg, "ciguenal": None}
    for nombre, ficha in payload["familias"].items():
        ficha["preforma_conformada"] = {
            "estado": "estimacion_nivel_3",
            **estimar(
                nombre,
                ficha["masa_bruta_kg"],
                precios[nombre],
                cambio,
                payload["programa"]["muestras_destructivas_ciguenal_incluidas"],
                entradas,
                buenas,
            ),
        }
    datos.save(DESTINO, payload, ensure_ascii=False, indent=2)
    print(f"Guardado {DESTINO.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
