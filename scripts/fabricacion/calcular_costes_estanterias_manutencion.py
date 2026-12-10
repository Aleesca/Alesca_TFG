"""Bloque 4.3: estimación de Nivel 3 de estanterías y manutención (V300000)."""

from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
TECNICO = ROOT / "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
LABORAL = ROOT / "data/costes/resultados/costes-laboral-v300000.json"
DESTINO = ROOT / "data/costes/resultados/costes-estanterias-manutencion-v300000.json"
CENSO = ROOT / "data/costes/resultados/censo-electrico-manutencion-v300000.json"

# Tarifas netas de la lectura y, si difiere, de la envolvente (bajo, alto).
MODULO, POSICIONES = 379.0, 6
RETRACTIL, SUELO, TERMICO = 34228.0, 137025.0, 30000.0
CELDA = 9500.0
RESIDUAL, RESIDUAL_BAJO, RESIDUAL_ALTO = 20400.0, 15999.0, 24900.0
LICENCIA, COEF, KW_PUNTO = 2991.46, 0.10, 6
INTERES_RENTING, PLAZO_RENTING = 0.0325, 10
TARIFA = {
    "ALM_5N_RETRACTIL": (RETRACTIL, RETRACTIL, SUELO),
    "TALLER_AL_HORIZ": (SUELO, SUELO, SUELO),
    "TALLER_FE_HORIZ": (SUELO, SUELO, SUELO),
    "TERMICO_OP80": (TERMICO, TERMICO, TERMICO),
}

# Tarifas recuperadas de 39352f4; los enlaces se contrastaron el 2026-12-10.
FUENTES = {
    "BITO": {"url": "https://shop.bito.com/es-es/p/estanterias-para-palets-modulo-adicional-peso-por-palet-1000-kg-p109498/115978/3098851", "consulta": "2026-12-10", "condiciones": "379 € sin IVA ni envío por módulo adicional de 2,50 m y 6 palets europeos; anclajes incluidos, montaje excluido."},
    "KPC": {"url": "https://microrriego.org/uploads/o_1jtnf26pcthc11sli3g17ioc89a.pdf", "consulta": "2026-12-10", "condiciones": "Tarifa 2026, FBR20-8: 34.228 € sin IVA, batería de plomo y cargador; precio informativo sujeto a cambios."},
    "MIR": {"url": "https://elmark-automation.com/shop/mobile-industrial-robots/autonomous-pallet-truck-mir1200-pallet-jack", "consulta": "2026-12-10", "condiciones": "MiR1200: precio desde 137.025 € netos; capacidad 1.200 kg. El anuncio cita tres baterías de ion-litio; la integración no entra en ese precio."},
    "MP2000": {"url": "https://www.rh-bots.com/robots/mp2000/", "consulta": "2026-12-10", "condiciones": "Pudu MP2000: 30.000 € más IVA; carga útil nominal 2.000 kg; horquillas de 80 a 200 mm. No acredita cesta térmica, entorno de horno ni estación de carga."},
    "T150": {"url": "https://www.rh-bots.com/robots/t150/", "consulta": "2026-12-10", "condiciones": "Pudu T150, página viva: 9.500 € más IVA y carga máxima 150 kg. Hay versión Lifting sin precio propio. No se adopta en el total."},
    "TORKKA": {"url": "https://torkka.com/es/modelos/fe-fb20/", "consulta": "2026-12-10", "condiciones": "FE FB20: 20.400 € sin IVA, con batería de 11,6 kWh y cargador de 80 V/65 A incluidos; transporte aparte, tarifa hasta 31-12-2026. No se suma otra batería."},
    "TVL151": {"url": "https://ep-store.com/es/products/carretillas-elevadoras-electricas/tvl151", "consulta": "2026-12-10", "condiciones": "EP TVL151: 15.999 € sin IVA, 1.500 kg, batería de litio y cargador integrado de 35 A incluidos. Cota baja del residual; no acredita la rampa."},
    "MB": {"url": "https://www.europeadecarretillas.com/carretilla-elevadora-electrica-4-ruedas-mb-forklift-efl303-litio-80v-205ah-3751015.html", "consulta": "2026-12-10", "condiciones": "EFL303: 24.900 € sin impuestos; la ficha describe batería y cargador, sin confirmar su inclusión en el precio."},
    "AMS": {"url": "https://esd.equipment/de/bosch-3842560814.html", "consulta": "2026-12-10", "condiciones": "AMS 2.0: 2.991,46 € netos por vehículo y año; integración y compatibilidad no acreditadas. No es la puesta en marcha."},
    "LIS": {"url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328", "consulta": "2026-12-10", "condiciones": "Art. 12.1.a: transporte interno y mobiliario, máximo lineal 10 % y período máximo 20 años. Se clasifican las estanterías como mobiliario de almacén; las baterías incluidas no son activos separados y la licencia anual no es software amortizable."},
    "INTERES_LEGAL_2023": {"url": "https://www.boe.es/eli/es/l/2022/12/23/31", "fecha_norma": "2022-12-23", "condiciones": "Ley 31/2022, disposición adicional 42: interés legal del dinero del 3,25 % hasta el 31-12-2023. Referencia histórica para sensibilidad, no oferta de financiación ni tipo vigente supuesto."},
    "TOPREGAL_MONTANTE": {"url": "https://www.topregal.es/es/estanterias-pales/tipo-pr9000/piezas-sueltas-y-accesorios/estanterias-de-paletizacion-pr9000-montantes/", "consulta": "2026-12-10", "condiciones": "Montantes PR9000 de fondo 80 cm, con 21 % de IVA: 129,90 € a 2,5 m, 142,90 € a 3 m y 170,90 € a 3,5 m. El rango de catálogo acaba en 7,5 m. No se adopta."},
    "BITO_P25_OCASION": {"url": "https://www.werktuigen.nl/30%2C80+lfm+bito+p25+12+palettenregal-h+8%2C40+m+%7C+t+1%2C10+m+%7C+2.700+kg%2Ffach/wt-232-95471", "consulta": "2026-12-10", "condiciones": "Lote usado BITO P25: 12 bastidores de 8,40 m, 88 travesaños de 2,70 m y 176 pasadores; 30,8 m lineales por 3.920 € sin IVA. Carga declarada 2.700 kg por nivel. Transporte y montaje aparte. No se adopta."},
}
REFERENCIAS = {
    "ALM_5N_RETRACTIL": ("KPC", "KPC", "MIR", "Retráctil tripulada, con batería de plomo y cargador en la tarifa. No hay factor de automatización ni se acredita la carga residual a 7,20 m."),
    "TALLER_AL_HORIZ": ("MIR", "MIR", "MIR", "Cubre 1.200 kg frente a bastidor de hasta 1.000 kg. No acredita la interfaz ni incluye la integración."),
    "TALLER_FE_HORIZ": ("MIR", "MIR", "MIR", "Cubre 1.200 kg frente a bastidor de hasta 1.000 kg. No acredita la cuna ni incluye la integración."),
    "TERMICO_OP80": ("MP2000", "MP2000", "MP2000", "Peldaño de catálogo por encima de la cesta de 1.500 kg. No acredita la cesta, el horno ni la integración."),
    "tripulado_residual": ("TORKKA", "TVL151", "MB", "Lectura y cota baja incluyen batería y cargador. La cota alta no confirma esa inclusión. Ninguna acredita la rampa."),
}


def _leer_entradas():
    tecnico = datos.load(TECNICO)
    return {
        "resumen": tecnico["resumen_parque_unico_3_turnos"],
        "almacenes": tecnico["desglose_cargas_y_flujos_u45"]["almacenes_5n"],
        "sensibilidades": tecnico["sensibilidades"],
        "ahorro": datos.load(LABORAL)["contraste_escenario_tripulado_anterior"]["central"]["ahorro_anual_manutencion_eur"],
    }


def _linea(id_, cantidad, lectura, bajo, alto):
    importe = round(cantidad * lectura, 2)
    cota_baja, cota_alta = sorted((round(cantidad * bajo, 2), round(cantidad * alto, 2)))
    return {"id": id_, "cantidad": cantidad, "tarifa_eur": lectura, "importe_eur": importe,
            "importe_min_eur": cota_baja, "importe_max_eur": cota_alta}


def _delta(base, otro):
    lectura = minimo = maximo = 0.0
    for id_, (unit, bajo, alto) in TARIFA.items():
        cambio = otro[id_]["fisicos"] - base[id_]["fisicos"]
        lectura += cambio * unit
        cota_baja, cota_alta = sorted((cambio * bajo, cambio * alto))
        minimo += cota_baja
        maximo += cota_alta
    return {"delta_eur": round(lectura, 2), "delta_min_eur": round(minimo, 2), "delta_max_eur": round(maximo, 2)}


def calcular_modelo(e):
    resumen, almacenes, sens = e["resumen"], e["almacenes"], e["sensibilidades"]
    ref, cota = sens["referencia_base"], sens["1_carga_oportunidad_5pct"]
    if cota["delta_fisicos"] != 0 or cota["fisicos_totales"] != ref["fisicos_totales"] or cota["activos"] != ref["activos"]:
        raise ValueError("El desglose de subflotas no corresponde al parque base")
    detalle = cota["detalle"]
    partidas = [_linea("estanterias_" + zona, almacenes[zona]["capacidad_bastidores"], MODULO / POSICIONES, MODULO / POSICIONES, MODULO / POSICIONES)
                for zona in ("alm_ent", "alm_pt")]
    partidas += [_linea(id_, detalle[id_]["fisicos"], *TARIFA[id_]) for id_ in TARIFA]
    partidas.append(_linea("tripulado_residual", resumen["equipos_tripulados_residuales_en_servicio"], RESIDUAL, RESIDUAL_BAJO, RESIDUAL_ALTO))
    celda_n = detalle["CUL01_CELDA"]["fisicos"]
    no_adoptadas = [{"id": "CUL01_CELDA", "cantidad": celda_n, "tarifa_eur": CELDA, "importe_eur": 0.0,
                     "fuente": "T150", "limite": "9.500 € más IVA y 150 kg en página viva. Dos culatas en bruto suman 30,85 kg y la tara del soporte no figura, así que no se acredita el límite de 150 kg. La variante Lifting no tiene precio propio."}]
    for partida in partidas:
        id_ = partida["id"]
        if id_.startswith("estanterias_"):
            refs = ("BITO", "BITO", "BITO", "Módulo adicional de 2,50 m para europalet; no acredita la configuración 5N ni la coronación de 8,70 m del diseño.")
        else:
            refs = REFERENCIAS[id_]
        partida.update({"fuente_lectura": refs[0], "fuente_min": refs[1], "fuente_max": refs[2], "limite": refs[3]})
    capex = round(sum(p["importe_eur"] for p in partidas), 2)
    capex_min = round(sum(p["importe_min_eur"] for p in partidas), 2)
    capex_max = round(sum(p["importe_max_eur"] for p in partidas), 2)
    flota = [p for p in partidas if p["id"] in TARIFA]
    capex_flota = round(sum(p["importe_eur"] for p in flota), 2)
    n_valorados = sum(detalle[id_]["fisicos"] for id_ in TARIFA)
    licencia = round(n_valorados * LICENCIA, 2)
    coste_automatizado = round(capex_flota * COEF + licencia, 2)
    escenarios = {}
    for nombre, clave in (("margenes_separados", "3a_margenes_separados_10pct_carga_fuera_ociosidad"),
                          ("estres", "3b_estres_combinado_margenes_separados_15pct_y_95pct"),
                          ("carga_oportunidad_15pct", "2_carga_oportunidad_15pct_en_ociosidad"),
                          ("carga_oportunidad_20pct", "2b_carga_oportunidad_20pct_supera_ociosidad"),
                          ("disponibilidad_95pct", "3_disponibilidad_tecnica_95pct")):
        escenario = sens[clave]
        escenarios[nombre] = {"origen": clave, "delta_fisicos": escenario["delta_fisicos"], **_delta(detalle, escenario["detalle"])}
    sin_reserva = {id_: {"fisicos": fila["activos"]} for id_, fila in detalle.items()}
    escenarios["sin_reserva_fisica"] = {"delta_fisicos": -ref["standby"], **_delta(detalle, sin_reserva)}
    pool = sens["4_almacen_5n_pool_y_retardo_110m"]
    taller = sens["5_taller_sin_portacargas_universal_bastidor_vs_bandeja"]
    celda = sens["6_cul01_pool_teorico_y_sensibilidad_2_4_piezas"]["refuerzo_dedicado_1_2_2_1"]
    reserva = sens["8_standby_compartido_fe_y_termico"]
    escenarios["pool_almacen"] = {"origen": "4_almacen_5n_pool_y_retardo_110m", "delta_fisicos": pool["delta_fisicos_pool_vs_base_2_mas_2"], "delta_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * RETRACTIL, "delta_min_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * SUELO, "delta_max_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * RETRACTIL}
    escenarios["taller_portacargas_separados"] = {"origen": "5_taller_sin_portacargas_universal_bastidor_vs_bandeja", "delta_fisicos": taller["delta_fisicos_con_standby_propio"], "delta_eur": taller["delta_fisicos_con_standby_propio"] * SUELO}
    escenarios["refuerzo_celda"] = {"origen": "6_cul01_pool_teorico_y_sensibilidad_2_4_piezas/refuerzo_dedicado_1_2_2_1", "delta_fisicos": celda["delta_fisicos_vs_base"], "delta_eur": 0.0, "limite": "Célula sin tarifa adoptada."}
    escenarios["reserva_compartida_fe_termico"] = {"origen": "8_standby_compartido_fe_y_termico", "delta_fisicos": reserva["delta_fisicos_vs_base"], "fisicos_totales": reserva["fisicos_totales"], "standby_totales": reserva["standby_totales"], "delta_eur_si_mir": reserva["delta_fisicos_vs_base"] * SUELO, "delta_eur_si_mp2000": reserva["delta_fisicos_vs_base"] * TERMICO, "limite": "El dato técnico no identifica el vehículo retirado."}
    cuota = capex * INTERES_RENTING / (1 - (1 + INTERES_RENTING) ** -PLAZO_RENTING)
    return {
        "alcance": "Base parcial de equipos con comparables de alcance limitado. Las partidas sin tarifa o sin factor de catálogo quedan fuera del total, no pendientes.",
        "fuentes": FUENTES,
        "estanterias_altura": {"decision": "no_extrapolada", "fuente": "TOPREGAL_MONTANTE",
                               "motivo": "Entre 2,5 m y 3,5 m el montante sube 13 € y luego 28 € por cada 0,5 m, IVA incluido. El factor no es estable y el rango publicado acaba en 7,5 m, por debajo de la coronación de 8,70 m. Se mantiene el módulo BITO de 2,50 m.",
                               "ocasion": {"decision": "no_adoptada", "fuente": "BITO_P25_OCASION", "altura_m": 8.4, "longitud_m": 30.8, "precio_sin_iva_eur": 3920.0, "eur_por_m": round(3920.0 / 30.8, 2),
                                           "motivo": "Comparable usado de 8,40 m. No se reparte sobre los huecos del diseño: el lote no es equipo nuevo, no mide 8,70 m y la cantidad del proyecto no está en metros lineales. El montaje no está incluido."}},
        "excluido_sin_valorar": [
            "montaje, protecciones y señalización: sin precio ni factor de catálogo",
            "estaciones P&D: el objeto no está definido como equipo y no hay tarifa de la estación",
            "puesta en marcha FMS/RCS: la licencia anual no es la implantación",
            "sala de plomo-ácido: el layout no fija superficie y no se multiplica el €/m² de la nave del bloque 4.1",
            "batería o cargador fuera de la tarifa del vehículo",
            "retráctil automatizada: no hay suplemento de automatización; la lectura es la KPC tripulada",
            "célula: el T150 no entra en el total",
        ],
        "partidas": partidas,
        "no_adoptadas": no_adoptadas,
        "vehiculos_con_tarifa": n_valorados,
        "capex_lectura_eur": capex, "capex_min_eur": capex_min, "capex_max_eur": capex_max,
        "capex_vehiculos_lectura_eur": capex_flota,
        "amortizacion_eur_ano": {
            "vehiculos": round(capex_flota * COEF, 2),
            "estanterias": round((capex - capex_flota - partidas[-1]["importe_eur"]) * COEF, 2),
            "tripulado_residual": round(partidas[-1]["importe_eur"] * COEF, 2),
            "total": round(capex * COEF, 2),
        },
        "coeficiente_amortizacion": {"valor": COEF, "fuente": "LIS"},
        "clasificacion_amortizacion": {"estanterias": "mobiliario", "vehiculos": "transporte interno", "baterias": "Sin activo separado: incluidas en KPC, Torkka y TVL151; sin partida propia en MiR ni MP2000.", "licencia": "Gasto anual, no adquisición de software amortizable."},
        "renting_sensibilidad": {"principal_eur": capex, "tipo_anual": INTERES_RENTING, "fuente_tipo": "INTERES_LEGAL_2023", "plazo_anos": PLAZO_RENTING, "cuotas": "anuales vencidas constantes, sin entrada ni valor residual", "cuota_eur_ano": round(cuota, 2), "principal_eur_ano_medio": round(capex / PLAZO_RENTING, 2), "intereses_totales_eur": round(cuota * PLAZO_RENTING - capex, 2), "intereses_eur_ano_medio": round((cuota * PLAZO_RENTING - capex) / PLAZO_RENTING, 2)},
        "licencia_eur_ano": licencia,
        "fuente_licencia": "AMS",
        "contraste_tripulado": {"parque_fisico": "no_dimensionado", "capex_eur": None,
                                "limite": "El antecedente de 16 puestos por turno no dimensiona vehículos físicos por función; no se resta CAPEX tripulado. Estanterías y equipos residuales se consideran comunes."},
        "coste_anual_automatizado_valorado_eur": coste_automatizado,
        "efecto_neto_eur_ano": round(e["ahorro"] - coste_automatizado, 2),
        "ahorro_laboral_eur_ano": e["ahorro"],
        "sensibilidades": escenarios,
    }


def calcular_censo(n_vehiculos):
    return {"vehiculos": n_vehiculos, "incluye_celda_sin_tarifa_adoptada": True, "kw_por_punto": KW_PUNTO,
            "kw_si_un_punto_por_vehiculo": n_vehiculos * KW_PUNTO, "es_demanda": False,
            "nota": "Hipótesis de un punto por vehículo físico del diseño, incluida la célula no valorada. No es la potencia de placa ni la demanda. La energía en €/año queda en el bloque 3."}


def main():
    entradas = _leer_entradas()
    modelo = calcular_modelo(entradas)
    datos.save(DESTINO, modelo, ensure_ascii=False, indent=2)
    datos.save(CENSO, calcular_censo(entradas["resumen"]["agv_amr_parque_fisico_total"]), ensure_ascii=False, indent=2)
    print(modelo["capex_lectura_eur"], modelo["efecto_neto_eur_ano"])


if __name__ == "__main__":
    main()
