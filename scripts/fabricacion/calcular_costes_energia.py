"""Calcula la referencia parcial de energía a plena potencia por fase."""

import almacen_datos as datos

ROOT = datos.ROOT
COSTES = ROOT / "data/costes/resultados"
CENSO_CNC = COSTES / "censo-electrico-v300000.json"
CENSO_ESPECIAL = COSTES / "censo-electrico-maquinaria-especial-v300000.json"
CENSO_MANUTENCION = COSTES / "censo-electrico-manutencion-v300000.json"
RUTA = ROOT / "data/fabricacion/resultados/ruta-tiempos-ciguenal.json"
DESTINO = COSTES / "costes-energia-v300000.json"

# Límites superiores exclusivos en MWh/año y precios sin IVA ni impuestos recuperables.
BANDAS = (
    (20, "IA", 0.1286),
    (500, "IB", 0.2417),
    (2000, "IC", 0.1631),
    (20000, "ID", 0.1336),
    (70000, "IE", 0.1177),
    (150000, "IF", 0.0917),
    (float("inf"), "IG", 0.0777),
)
PIEZAS_CESTA = 36
SECADO_S_PIEZA = 60


def calcular_modelo(cnc, especial, manutencion, ruta):
    esp = {e["id"]: e for e in especial["equipos"]}
    ops = {e["op"]: e for e in ruta["operaciones"]}
    entradas = ruta["programa"]["entradas_anuales_hipotesis"]
    cestas = (entradas + PIEZAS_CESTA - 1) // PIEZAS_CESTA
    lavado = esp["CUL-03"]["componentes_kw"]
    potencia_secado = lavado["ventilador_secado"] + lavado["calentador_secado"]
    horno = {
        "carga": "OP-80 calefacción",
        "potencia_kw": esp["OP-80"]["potencia_calefaccion_kw"],
        "piezas_por_cesta": PIEZAS_CESTA,
        "cestas_ano": cestas,
        "segundos_por_cesta": ops["OP-80"]["proceso_s"],
        "cos_phi": None,
        "limite": "Plena potencia durante subida y meseta; regulación de meseta pendiente. La conexión puede superar la calefacción publicada.",
    }
    horno["consumo_kwh_ano"] = horno["potencia_kw"] * horno["segundos_por_cesta"] * cestas / 3600
    secado = {
        "carga": "CUL-03 secado",
        "potencia_kw": potencia_secado,
        "componentes_kw": {
            "ventilador_secado": lavado["ventilador_secado"],
            "calentador_secado": lavado["calentador_secado"],
        },
        "segundos_por_entrada": SECADO_S_PIEZA,
        "cos_phi": None,
        "limite": "Plena potencia durante el secado; no se aplica al ciclo de 200 s ni a los 230 s de cámara.",
    }
    secado["consumo_kwh_ano"] = potencia_secado * SECADO_S_PIEZA * entradas / 3600
    grupos = {
        "cnc": {
            "cargas_cuantificadas": [],
            "consumo_kwh_ano": None,
            "cargas_excluidas": [
                "Acometida VMC 1800 kW",
                "husillos VMC 18,5/26 kW",
                "OP-20-1 husillo 22,4 kW",
                "opcionales y periféricos",
            ],
        },
        "maquinaria_especial_y_auxiliares": {
            "cargas_cuantificadas": [horno, secado],
            "cargas_excluidas": [
                "CUL-03 bombas y calentadores de baño de 36 kW",
                "rangos y opcionales",
                "TAP-03 8 kW",
                "OP-60/110 y OP-100 husillos 7,5 kW y otros husillos",
                "OP-70",
                "cortadora 3 kW",
                "iluminación del microscopio",
                "extracción 2,6 kW",
                "resto de maquinaria especial y auxiliares",
            ],
            "consumo_kwh_ano": horno["consumo_kwh_ano"] + secado["consumo_kwh_ano"],
        },
        "recarga_manutencion": {
            "cargas_cuantificadas": [],
            "consumo_kwh_ano": None,
            "cargas_excluidas": [
                "138 kW de hipótesis de puntos no son demanda; no se multiplican por 5.640 h"
            ],
        },
        "servicios_nave_sup08": {
            "cargas_cuantificadas": [],
            "consumo_kwh_ano": None,
            "cargas_excluidas": ["alumbrado", "climatización", "compresor", "fuerza general"],
            "nota": "CTE DB-HE3 de 10 o 25 W/m² no se aplica al taller industrial.",
        },
    }
    for grupo in grupos.values():
        grupo["consumo_excluido_kwh_ano"] = None
    total = grupos["maquinaria_especial_y_auxiliares"]["consumo_kwh_ano"]
    mwh = total / 1000
    _, banda, precio = next(b for b in BANDAS if mwh < b[0])
    vmc = [
        e
        for e in cnc["equipos"]
        if e["incluir_en_suma_base"] and e["potencia_acometida_base_sin_opciones_kw"] is not None
    ]
    return {
        "escenario": "V300000",
        "entradas": [
            datos.logical_name(p) for p in (CENSO_CNC, CENSO_ESPECIAL, CENSO_MANUTENCION, RUTA)
        ],
        "programa": {"entradas_anuales_por_familia": entradas},
        "potencia_acometida": {
            "unidades_vmc": sum(e["unidades_base"] for e in vmc),
            "potencia_kw": sum(
                e["unidades_base"] * e["potencia_acometida_base_sin_opciones_kw"] for e in vmc
            ),
            "alcance": "Acometida base de las VMC; no es demanda ni conexión total.",
        },
        "potencias_componentes": {
            "maquinaria_especial_resumen_kw": especial["resumen"],
            "maquinaria_especial_desglose": especial["equipos"],
            "alcance": "Componentes separados de la acometida; solo se cuantifican las fases indicadas.",
        },
        "demanda": {
            "potencia_kw": None,
            "nota": "No determinada; los puntos de recarga no son demanda.",
        },
        "hipotesis_recarga": manutencion,
        "grupos": grupos,
        "referencia_precio": {
            "columna": "X_VAT",
            "unidad": "EUR/kWh",
            "precios_por_banda": {b: p for _, b, p in BANDAS},
            "nota": "Sin IVA ni impuestos recuperables. 0,1604 EUR/kWh corresponde a I_TAX de ID y no se aplica.",
        },
        "total_alcance_cuantificado": {
            "consumo_kwh_ano": total,
            "consumo_mwh_ano": mwh,
            "banda_consumo_parcial": banda,
            "tarifa_eur_kwh": precio,
            "coste_eur_ano": total * precio,
            "incertidumbre": "Referencia de plena potencia para dos fases, no total de planta: faltan husillos, baños, nave y recarga; al incluirlos puede cambiar la banda.",
        },
    }


def main():
    resultado = calcular_modelo(
        *(datos.load(p) for p in (CENSO_CNC, CENSO_ESPECIAL, CENSO_MANUTENCION, RUTA))
    )
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    print(f"Resultado guardado: {datos.logical_name(DESTINO)}")


if __name__ == "__main__":
    main()
