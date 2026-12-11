"""Bloque 4.2b: CAPEX adoptado, amortización y censo de potencias publicadas."""
from pathlib import Path

import almacen_datos as datos
from calcular_costes_maquinaria_cnc import (
    PRECIO_HAAS_ST30L_EUR, LIS_COEF_MAX, LIS_COEF_MIN, COEF_MULTITURNO,
    CAMPOS_ENERGIA_PENDIENTES, _leer_entradas as entradas_cnc, _amort,
)

ROOT = Path(__file__).resolve().parents[2]
RECUENTO = ROOT / "data/fabricacion/resultados/recuento-puestos.json"
DESTINO = ROOT / "data/costes/resultados/costes-maquinaria-especial-v300000.json"
DESTINO_CENSO = ROOT / "data/costes/resultados/censo-electrico-maquinaria-especial-v300000.json"
FECHA = "2026-12-11"
PARQUE = {"CUL-03": 4, "TAP-03": 1, "OP-30-50": 4, "OP-60/110": 3, "OP-70": 2, "OP-80": 3, "OP-90": 4, "OP-100": 2, "OP-120": 3, "OP-130": 2}
PRECIO = {"OP-100": PRECIO_HAAS_ST30L_EUR, "rugosimetro": 3999, "cortadora": 4357, "microscopio": 3000, "presetter": 10748}


def leer_entradas():
    rec = datos.load(RECUENTO)
    for puesto, recurso in (("CUL-03", "lavadora_culata"), ("TAP-03", "lavadora_tapa")):
        encontrados = [p for p in rec["puestos"] if p["recurso"] == recurso]
        if len(encontrados) != 1 or encontrados[0]["unidades_validadas_des"] != PARQUE[puesto]:
            raise ValueError(f"El recuento DES contradice el parque cerrado para {puesto}")
    return {"programa": entradas_cnc()["programa"], "parque": PARQUE.copy()}


def evaluar(e, coef):
    unidades = {"OP-100": e["parque"]["OP-100"], "rugosimetro": 1, "cortadora": 1, "microscopio": 1, "presetter": 1}
    lineas = []
    for id, uds in unidades.items():
        capex = round(uds * PRECIO[id], 2)
        linea = {"id": id, "unidades": uds, "unitario_eur": PRECIO[id], "capex_eur": capex, "amortizacion_anual_eur": _amort(capex, coef)}
        if id == "OP-100":
            linea["coste_eur_pieza_buena"] = round(linea["amortizacion_anual_eur"] / e["programa"]["buenas_por_familia"], 2)
        lineas.append(linea)
    op100 = lineas[0]
    capex = round(sum(x["capex_eur"] for x in lineas), 2)
    return {
        "coeficiente_exacto": str(coef),
        "lineas": lineas,
        "familias": {"ciguenal": {"capex_eur": op100["capex_eur"], "amortizacion_anual_eur": op100["amortizacion_anual_eur"], "coste_eur_pieza_buena": op100["coste_eur_pieza_buena"], "alcance_parcial": True}},
        "total": {"capex_eur": capex, "amortizacion_anual_eur": round(sum(x["amortizacion_anual_eur"] for x in lineas), 2)},
    }


def calcular_modelo(e):
    base = evaluar(e, LIS_COEF_MAX)
    sensibilidades = {}
    for nombre, coef in (("periodo_maximo", LIS_COEF_MIN), ("multiturno", COEF_MULTITURNO)):
        resultado = evaluar(e, coef)
        sensibilidades[nombre] = {
            "resultado": resultado,
            "delta_capex_eur": round(resultado["total"]["capex_eur"] - base["total"]["capex_eur"], 2),
            "delta_amortizacion_anual_eur": round(resultado["total"]["amortizacion_anual_eur"] - base["total"]["amortizacion_anual_eur"], 2),
        }
    return {"fecha_consulta": FECHA, "entradas": e, "base": base, "sensibilidades": sensibilidades}


def calcular_censo_electrico(e):
    energia = dict.fromkeys(CAMPOS_ENERGIA_PENDIENTES)
    vacio = {"potencia_acometida_kw": None, **energia}

    def fila(id, unidades, **extra):
        return {"id": id, "unidades_base": unidades, **vacio, **extra}

    equipos = [
        fila("CUL-03", 4, componentes_kw={"bomba_lavado": [5.5, 11], "calentador_lavado": 36, "bomba_aclarado": [5.5, 11], "calentador_aclarado": 36, "ventilador_secado": 2.2, "calentador_secado": 24, "vacio_opcional": 7.5}),
        fila("TAP-03", 1, potencia_ultrasonidos_kw=8),
        fila("OP-30-50", 4),
        fila("OP-60/110", 3, potencia_husillo_kw=7.5),
        fila("OP-70", 2, salida_mf_kw_min=120, salida_mf_kw_max=1500),
        fila("OP-80", 3, potencia_calefaccion_kw=96),
        fila("OP-90", 4),
        fila("OP-95", 0),
        fila("OP-100", 2, potencia_husillo_max_kw=22.4, aire_comprimido=None),
        fila("OP-120", 3),
        fila("OP-130", 2),
        fila("CMM SUP-03", None),
        fila("rugosimetro", 1),
        fila("cortadora", 1, potencia_kw=3),
        fila("microscopio", 1, iluminacion_kw=0.005),
        fila("presetter SUP-04", 1),
        fila("SUP-05-06", 0, variantes_kw=[11, 15]),
        fila("extraccion PCCXL referencia", None, potencia_kw=2.6),
    ]
    por_id = {x["id"]: x for x in equipos}
    return {
        "fecha_consulta": FECHA,
        "equipos": equipos,
        "resumen": {
            "calefaccion_op80_kw": por_id["OP-80"]["unidades_base"] * por_id["OP-80"]["potencia_calefaccion_kw"],
            "husillo_max_op100_kw": round(por_id["OP-100"]["unidades_base"] * por_id["OP-100"]["potencia_husillo_max_kw"], 2),
            "husillo_mollart_kw": por_id["OP-60/110"]["unidades_base"] * por_id["OP-60/110"]["potencia_husillo_kw"],
            "cortadora_kw": por_id["cortadora"]["potencia_kw"],
        },
    }


def main():
    e = leer_entradas()
    datos.save(DESTINO, calcular_modelo(e), ensure_ascii=False, indent=2)
    datos.save(DESTINO_CENSO, calcular_censo_electrico(e), ensure_ascii=False, indent=2)
    print("Guardados los resultados del Bloque 4.2b")


if __name__ == "__main__":
    main()
