"""Inversión, amortización y censo de potencias de la maquinaria especial y auxiliar."""

from math import asin, ceil, cos, degrees, pi, sin, sqrt

import almacen_datos as datos
from calcular_costes_maquinaria_cnc import (
    BCE_EUR_USD,
    CAMPOS_ENERGIA_PENDIENTES,
    COEF_MULTITURNO,
    LIS_COEF_MAX,
    LIS_COEF_MIN,
    PRECIO_HAAS_ST30L_EUR,
    _amort,
)
from calcular_costes_maquinaria_cnc import (
    _leer_entradas as entradas_cnc,
)

ROOT = datos.ROOT
RECUENTO = ROOT / "data/fabricacion/resultados/recuento-puestos.json"
DESTINO = ROOT / "data/costes/resultados/costes-maquinaria-especial-v300000.json"
DESTINO_CENSO = ROOT / "data/costes/resultados/censo-electrico-maquinaria-especial-v300000.json"
FECHA = "2026-12-12"
PARQUE = {
    "CUL-03": 4,
    "TAP-03": 1,
    "OP-15": 1,
    "OP-30-50": 4,
    "OP-60/110": 3,
    "OP-70": 2,
    "OP-80": 3,
    "OP-90": 4,
    "OP-100": 2,
    "OP-120": 3,
    "OP-130": 2,
}
INR_EUR = 91.097
GBP_EUR = 0.86415
CNY_EUR_2014_10_24 = 7.7426
HICP_EA_2014_10 = 77.75
HICP_EA_2026_11 = 104.09
LAVADORA = 150000 / GBP_EUR
EQUILIBRADO_USD = (10000, 100000)
PRECIO = {
    "CUL-03": LAVADORA,
    "TAP-03": LAVADORA,
    "OP-120": LAVADORA,
    "OP-15": 3_500_000 / CNY_EUR_2014_10_24 * (HICP_EA_2026_11 / HICP_EA_2014_10),
    "OP-30-50": 25.12e6 / INR_EUR,
    "OP-60/110": 271995,
    "OP-70": 11.58e6 / INR_EUR,
    "OP-80": 45760,
    "OP-90": 133.94e6 / INR_EUR,
    "OP-100": PRECIO_HAAS_ST30L_EUR,
    "OP-130": sum(EQUILIBRADO_USD) / 2 / BCE_EUR_USD["2026-12-07"],
}
AUXILIARES = {"rugosimetro": 3999, "cortadora": 4357, "microscopio": 3000, "presetter": 10748}
LAB = RECUENTO.with_name("metodo-humano-sup03.json")


def dimensionar_laboratorio(lab):
    horas = lab["calendario"]["horas_efectivas_anuales"]
    resumen = lab["resumen_por_equipo"]
    cargas = {
        k: resumen[k]["carga_equipo_h_anuales"]
        for k in ("CMM", "extraccion_ISO_16232_Al", "extraccion_ISO_16232_Fe")
    }
    cajas = {"CUL": [566.9, 270, 80.56], "TAP": [567, 270, 86], "CIG": [726.7, 152, 160]}
    reservas = [100, 100, 150]
    volumen = [
        max(eje) + extra
        for eje, extra in zip(zip(*cajas.values(), strict=True), reservas, strict=True)
    ]
    recorridos = [1000, 800, 600]
    largo, ancho, alto = cajas["CIG"]
    recinto = [700, 600, 700]
    proyeccion = (largo + alto) / sqrt(2)
    margen = min(
        (disponible - ocupado) / 2
        for disponible, ocupado in zip(recinto, (proyeccion, ancho, proyeccion), strict=True)
    )
    # Giro en planta que iguala el espacio sobrante en X e Y. Entrada recta según Y.
    angulo = pi / 4 - asin((recinto[0] - recinto[1]) / (sqrt(2) * (largo - ancho)))
    x = largo * cos(angulo) + ancho * sin(angulo)
    y = largo * sin(angulo) + ancho * cos(angulo)
    margen_xy = min(recinto[0] - x, recinto[1] - y, recinto[2] - alto) / 2
    if any(v > r for v, r in zip(volumen, recorridos, strict=True)):
        raise ValueError("El volumen de medida excede el comparable CMM")
    equipos = {}

    def incluir(nombre, cantidad, precio, moneda):
        cambio = {"GBP": GBP_EUR, "INR": INR_EUR, "USD": BCE_EUR_USD["2026-12-07"], "EUR": 1}[
            moneda
        ]
        unitario = round(precio / cambio, 2)
        equipos[nombre] = {
            "unidades": cantidad,
            "precio_original": precio,
            "moneda": moneda,
            "unitario_eur": unitario,
            "capex_eur": round(cantidad * unitario, 2),
        }

    incluir("CMM", ceil(cargas["CMM"] / horas), 47880, "GBP")
    for metal in ("Al", "Fe"):
        n = ceil(cargas[f"extraccion_ISO_16232_{metal}"] / horas)
        incluir(f"cabina_{metal}", n, 20000, "USD")
    # Cota conservadora: ocupar cada equipo compartido durante todo el ensayo.
    carga_comun = sum(h for k, h in cargas.items() if k != "CMM")
    comunes = ceil(carga_comun / horas)
    incluir("estufa", comunes, 1778.22, "EUR")
    incluir("balanza", comunes, 435000, "INR")
    incluir("analisis_filtros", comunes, 25000, "USD")
    total = round(sum(p["capex_eur"] for p in equipos.values()), 2)
    cambio = BCE_EUR_USD["2026-12-07"]
    arranque = {}
    for tarifa, licencia, curso in (("oferta", 8184, 5370.75), ("lista", 8800, 5775)):
        licencias = round(equipos["CMM"]["unidades"] * licencia / cambio, 2)
        formacion = round(curso / cambio, 2)
        arranque[tarifa] = {
            "licencia_unitaria_usd": licencia,
            "curso_grupo_usd": curso,
            "licencias_eur": licencias,
            "formacion_eur": formacion,
            "desembolso_sup03_eur": round(total + licencias + formacion, 2),
        }
    return {
        "horas_disponibles": horas,
        "cargas_h": cargas,
        "cota_compartidos_h": carga_comun,
        "cajas_mm": cajas,
        "reservas_mm": reservas,
        "medida_necesaria_mm": volumen,
        "recorridos_orientados_mm": recorridos,
        "equipos": equipos,
        "capex_eur": total,
        "cabina_fe": {
            "recinto_mm": recinto,
            "proyeccion_xz_45_mm": round(proyeccion, 2),
            "holgura_minima_por_cara_mm": round(margen, 2),
            "entrada_frontal_sin_util": {
                "giro_xy_grados": round(degrees(angulo), 4),
                "paso_xz_mm": [round(x, 3), alto],
                "fondo_ocupado_mm": round(y, 3),
                "holgura_minima_centrada_mm": round(margen_xy, 3),
                "alcance": "Traslación paralela a Y. Sin cotas de puerta, apoyos ni conexiones.",
            },
        },
        "amortizacion_anual_eur": _amort(total, LIS_COEF_MAX),
        "cmm_con_carga_doble": ceil(2 * cargas["CMM"] / horas),
        "software_y_formacion": arranque,
    }


def leer_entradas():
    rec = datos.load(RECUENTO)
    for puesto, recurso in (("CUL-03", "lavadora_culata"), ("TAP-03", "lavadora_tapa")):
        encontrados = [p for p in rec["puestos"] if p["recurso"] == recurso]
        if len(encontrados) != 1 or encontrados[0]["unidades_validadas_des"] != PARQUE[puesto]:
            raise ValueError(f"El recuento DES contradice el parque cerrado para {puesto}")
    return {
        "programa": entradas_cnc()["programa"],
        "parque": PARQUE.copy(),
        "laboratorio": dimensionar_laboratorio(datos.load(LAB)["laboratorio_sup03"]),
    }


def evaluar(e, coef):
    lineas = []
    familias = {}
    for puesto, unidades in e["parque"].items():
        familia = {"CUL-03": "culata", "TAP-03": "tapa"}.get(puesto, "ciguenal")
        unitario = round(PRECIO[puesto], 2)
        capex = round(unidades * unitario, 2)
        lineas.append(
            {
                "id": puesto,
                "familia": familia,
                "unidades": unidades,
                "unitario_eur": unitario,
                "capex_eur": capex,
                "amortizacion_anual_eur": _amort(capex, coef),
            }
        )
    for puesto, precio in AUXILIARES.items():
        lineas.append(
            {
                "id": puesto,
                "familia": "planta",
                "unidades": 1,
                "unitario_eur": precio,
                "capex_eur": precio,
                "amortizacion_anual_eur": _amort(precio, coef),
            }
        )

    def sumar(filas):
        return {
            k: round(sum(x[k] for x in filas), 2) for k in ("capex_eur", "amortizacion_anual_eur")
        }

    for familia in ("culata", "tapa", "ciguenal", "planta"):
        subtotal = sumar([x for x in lineas if x["familia"] == familia])
        if familia != "planta":
            subtotal["coste_eur_pieza_buena"] = round(
                subtotal["amortizacion_anual_eur"] / e["programa"]["buenas_por_familia"], 2
            )
        familias[familia] = subtotal
    return {
        "coeficiente_exacto": str(coef),
        "lineas": lineas,
        "familias": familias,
        "total": sumar(lineas),
    }


def integrar(parque, subtotal):
    cnc = datos.load(DESTINO.with_name("costes-maquinaria-cnc-v300000.json"))
    partidas = cnc["complementos_4_2a"]["partidas"]
    servicios = partidas["instalacion"]["componentes"]
    torno = partidas["op20"]["componentes"]
    escenarios = {}
    for extremo in ("min", "max"):
        clave = f"eur_unidad_{extremo}"
        filas = {}
        for puesto, n in parque.items():
            ciclos = {"OP-30-50": 3, "OP-60/110": 2, "OP-90": 4}.get(puesto, 1)
            costes = {k: round(n * v[clave], 2) for k, v in servicios.items()}
            costes["integracion"] = round(n * ciclos * servicios["puesta_en_marcha"][clave], 2)
            if puesto == "OP-100":
                costes["luneta_y_preparacion"] = round(
                    n * sum(torno[k][clave] for k in ("srp2", "luneta_hidraulica")), 2
                )
            filas[puesto] = {
                "unidades": n,
                "etapas": ciclos,
                "costes_eur": costes,
                "capex_eur": round(sum(costes.values()), 2),
            }
        adicion = round(sum(f["capex_eur"] for f in filas.values()), 2)
        total = round(subtotal + adicion, 2)
        escenarios[extremo] = {
            "puestos": filas,
            "adicional_eur": adicion,
            "capex_eur": total,
            "amortizacion_anual_eur": _amort(total, LIS_COEF_MAX),
        }
    return escenarios


def calcular_modelo(e):
    base = evaluar(e, LIS_COEF_MAX)
    sensibilidades = {}
    for nombre, coef in (("periodo_maximo", LIS_COEF_MIN), ("multiturno", COEF_MULTITURNO)):
        resultado = evaluar(e, coef)
        sensibilidades[nombre] = {
            "resultado": resultado,
            "delta_capex_eur": round(
                resultado["total"]["capex_eur"] - base["total"]["capex_eur"], 2
            ),
            "delta_amortizacion_anual_eur": round(
                resultado["total"]["amortizacion_anual_eur"]
                - base["total"]["amortizacion_anual_eur"],
                2,
            ),
        }
    for nombre, precio in (
        ("equilibradora_min", EQUILIBRADO_USD[0] / BCE_EUR_USD["2026-12-07"]),
        ("equilibradora_max", EQUILIBRADO_USD[1] / BCE_EUR_USD["2026-12-07"]),
        ("horno_3600_l", 58870),
    ):
        puesto = "OP-80" if nombre == "horno_3600_l" else "OP-130"
        delta = round((round(precio, 2) - round(PRECIO[puesto], 2)) * e["parque"][puesto], 2)
        sensibilidades[nombre] = {
            "delta_capex_eur": delta,
            "delta_amortizacion_anual_eur": _amort(delta, LIS_COEF_MAX),
        }
    lab = e["laboratorio"]
    total = round(base["total"]["capex_eur"] + lab["capex_eur"], 2)
    sensibilidades["lunetas_rectificado_si_ausentes_eur"] = round(e["parque"]["OP-90"] * 3200, 2)
    sensibilidades["cabinas_manuales_op120_no_equivalentes_eur"] = e["parque"]["OP-120"] * 7850
    return {
        "fecha_consulta": FECHA,
        "entradas": {k: e[k] for k in ("programa", "parque")},
        "actualizacion_op15_2026_eur": {
            "comparable": "SM-002(A), folleto OPV Guilin Fuda (24-10-2014)",
            "precio_origen_cny": 3_500_000,
            "cambio_bce_2014_10_24_cny_eur": CNY_EUR_2014_10_24,
            "eur_2014": round(3_500_000 / CNY_EUR_2014_10_24, 2),
            "hicp_zona_euro_2014_10_base_2025": HICP_EA_2014_10,
            "hicp_zona_euro_2026_11_base_2025": HICP_EA_2026_11,
            "factor_inflacion": round(HICP_EA_2026_11 / HICP_EA_2014_10, 6),
            "eur_2026": round(PRECIO["OP-15"], 2),
        },
        "base": base,
        "sensibilidades": sensibilidades,
        "sup03": lab,
        "con_integracion": integrar(e["parque"], total),
        "con_laboratorio": {
            "capex_eur": total,
            "amortizacion_anual_eur": _amort(total, LIS_COEF_MAX),
        },
    }


def calcular_censo_electrico(e):
    energia = dict.fromkeys(CAMPOS_ENERGIA_PENDIENTES)
    vacio = {"potencia_acometida_kw": None, **energia}

    def fila(id, unidades, **extra):
        return {"id": id, "unidades_base": unidades, **vacio, **extra}

    equipos = [
        fila(
            "CUL-03",
            4,
            componentes_kw={
                "bomba_lavado": [5.5, 11],
                "calentador_lavado": 36,
                "bomba_aclarado": [5.5, 11],
                "calentador_aclarado": 36,
                "ventilador_secado": 2.2,
                "calentador_secado": 24,
                "vacio_opcional": 7.5,
            },
        ),
        fila("TAP-03", 1, potencia_ultrasonidos_kw=8),
        fila(
            "OP-15",
            1,
            potencia_aparente_kva=20,
            nota="Schenck 400 TBTZ (20 kVA publicados; sin kW activos publicados; comparable económico SM-002(A) actualizado a EUR 2026).",
        ),
        fila("OP-30-50", 4),
        fila("OP-60/110", 3, potencia_husillo_kw=7.5),
        fila("OP-70", 2, salida_mf_kw_min=120, salida_mf_kw_max=1500),
        fila("OP-80", 3, potencia_calefaccion_kw=96),
        fila("OP-90", 4),
        fila("OP-95", 0),
        fila("OP-100", 2, potencia_husillo_max_kw=22.4, aire_comprimido=None),
        fila("OP-120", 3),
        fila("OP-130", 2),
        fila("CMM SUP-03", e["laboratorio"]["equipos"]["CMM"]["unidades"]),
        fila("rugosimetro", 1),
        fila("cortadora", 1, potencia_kw=3),
        fila("microscopio", 1, iluminacion_kw=0.005),
        fila("presetter SUP-04", 1),
        fila("SUP-05-06", 0, variantes_kw=[11, 15]),
        *(fila(k, p["unidades"]) for k, p in e["laboratorio"]["equipos"].items() if k != "CMM"),
    ]
    por_id = {x["id"]: x for x in equipos}
    return {
        "fecha_consulta": "2026-12-11",
        "equipos": equipos,
        "resumen": {
            "calefaccion_op80_kw": por_id["OP-80"]["unidades_base"]
            * por_id["OP-80"]["potencia_calefaccion_kw"],
            "husillo_max_op100_kw": round(
                por_id["OP-100"]["unidades_base"] * por_id["OP-100"]["potencia_husillo_max_kw"], 2
            ),
            "husillo_mollart_kw": por_id["OP-60/110"]["unidades_base"]
            * por_id["OP-60/110"]["potencia_husillo_kw"],
            "cortadora_kw": por_id["cortadora"]["potencia_kw"],
        },
    }


def main():
    e = leer_entradas()
    datos.save(DESTINO, calcular_modelo(e))
    datos.save(DESTINO_CENSO, calcular_censo_electrico(e))
    print("Guardados los resultados del Bloque 4.2b")


if __name__ == "__main__":
    main()
