"""Bloque 4.3: estimación de Nivel 3 de estanterías y manutención (V300000)."""

import almacen_datos as datos

ROOT = datos.ROOT
TECNICO = ROOT / "data/fabricacion/resultados/intralogistica-automatizada.json"
LABORAL = ROOT / "data/costes/resultados/costes-laboral-v300000.json"
DESTINO = ROOT / "data/costes/resultados/costes-estanterias-manutencion-v300000.json"
CENSO = ROOT / "data/costes/resultados/censo-electrico-manutencion-v300000.json"

# Tarifas netas de la lectura y, si difiere, de la envolvente (bajo, alto).
MODULO, POSICIONES = 379.0, 6
RETRACTIL, SUELO, TERMICO = 34228.0, 137025.0, 30000.0
CELDA = 17000.0
RESIDUAL, RESIDUAL_BAJO, RESIDUAL_ALTO = 20400.0, 15999.0, 24900.0
LICENCIA, COEF, KW_PUNTO = 2991.46, 0.10, 6
INTERES_RENTING, PLAZO_RENTING = 0.0325, 10
TARIFA = {
    "ALM_5N_RETRACTIL": (RETRACTIL, RETRACTIL, SUELO),
    "TALLER_AL_HORIZ": (SUELO, SUELO, SUELO),
    "TALLER_FE_HORIZ": (SUELO, SUELO, SUELO),
    "TERMICO_OP80": (TERMICO, TERMICO, TERMICO),
    "CUL01_CELDA": (CELDA, CELDA, CELDA),
}


def _leer_entradas():
    tecnico = datos.load(TECNICO)
    laboral = datos.load(LABORAL)
    return {
        "vehiculos_automaticos": tecnico["resumen_parque_unico_3_turnos"][
            "agv_amr_parque_fisico_total"
        ],
        # Una contrapesada por conductor
        "contrapesadas": laboral["parametros_internos_nivel_1"]["puestos_turno"]["indirectos"][
            "manutencion"
        ],
        "almacenes": tecnico["desglose_cargas_y_flujos"]["almacenes_5n"],
        "sensibilidades": tecnico["sensibilidades"],
        "ahorro": laboral["contraste_escenario_tripulado_anterior"]["central"][
            "ahorro_anual_manutencion_eur"
        ],
    }


def _linea(id_, cantidad, lectura, bajo, alto):
    importe = round(cantidad * lectura, 2)
    cota_baja, cota_alta = sorted((round(cantidad * bajo, 2), round(cantidad * alto, 2)))
    return {
        "id": id_,
        "cantidad": cantidad,
        "tarifa_eur": lectura,
        "importe_eur": importe,
        "importe_min_eur": cota_baja,
        "importe_max_eur": cota_alta,
    }


def _delta(base, otro):
    lectura = minimo = maximo = 0.0
    for id_, (unit, bajo, alto) in TARIFA.items():
        cambio = otro[id_]["fisicos"] - base[id_]["fisicos"]
        lectura += cambio * unit
        cota_baja, cota_alta = sorted((cambio * bajo, cambio * alto))
        minimo += cota_baja
        maximo += cota_alta
    return {
        "delta_eur": round(lectura, 2),
        "delta_min_eur": round(minimo, 2),
        "delta_max_eur": round(maximo, 2),
    }


def calcular_modelo(e):
    almacenes, sens = e["almacenes"], e["sensibilidades"]
    ref, cota = sens["referencia_base"], sens["1_carga_oportunidad_5pct"]
    if (
        cota["delta_fisicos"] != 0
        or cota["fisicos_totales"] != ref["fisicos_totales"]
        or cota["activos"] != ref["activos"]
    ):
        raise ValueError("El desglose de subflotas no corresponde al parque base")
    detalle = cota["detalle"]
    partidas = [
        _linea(
            "estanterias_" + zona,
            almacenes[zona]["capacidad_bastidores"],
            MODULO / POSICIONES,
            MODULO / POSICIONES,
            MODULO / POSICIONES,
        )
        for zona in ("alm_ent", "alm_pt")
    ]
    partidas += [_linea(id_, detalle[id_]["fisicos"], *TARIFA[id_]) for id_ in TARIFA]
    partidas.append(
        _linea("tripulado_residual", e["contrapesadas"], RESIDUAL, RESIDUAL_BAJO, RESIDUAL_ALTO)
    )
    capex = round(sum(p["importe_eur"] for p in partidas), 2)
    capex_min = round(sum(p["importe_min_eur"] for p in partidas), 2)
    capex_max = round(sum(p["importe_max_eur"] for p in partidas), 2)
    flota = [p for p in partidas if p["id"] in TARIFA]
    capex_flota = round(sum(p["importe_eur"] for p in flota), 2)
    n_valorados = sum(detalle[id_]["fisicos"] for id_ in TARIFA)
    licencia = round(n_valorados * LICENCIA, 2)
    coste_valorado = round(capex_flota * COEF + licencia, 2)
    escenarios = {}
    for nombre, clave in (
        ("margenes_separados", "3a_margenes_separados_10pct_carga_fuera_ociosidad"),
        ("estres", "3b_estres_combinado_margenes_separados_15pct_y_95pct"),
        ("carga_oportunidad_15pct", "2_carga_oportunidad_15pct_en_ociosidad"),
        ("carga_oportunidad_20pct", "2b_carga_oportunidad_20pct_supera_ociosidad"),
        ("disponibilidad_95pct", "3_disponibilidad_tecnica_95pct"),
    ):
        escenario = sens[clave]
        escenarios[nombre] = {
            "origen": clave,
            "delta_fisicos": escenario["delta_fisicos"],
            **_delta(detalle, escenario["detalle"]),
        }
    sin_reserva = {id_: {"fisicos": fila["activos"]} for id_, fila in detalle.items()}
    escenarios["sin_reserva_fisica"] = {
        "delta_fisicos": -ref["standby"],
        **_delta(detalle, sin_reserva),
    }
    pool = sens["4_almacen_5n_pool_y_retardo_110m"]
    taller = sens["5_taller_sin_portacargas_universal_bastidor_vs_bandeja"]
    celda = sens["6_cul01_pool_teorico_y_sensibilidad_2_4_piezas"]["refuerzo_dedicado_1_2_2_1"]
    reserva = sens["8_standby_compartido_fe_y_termico"]
    escenarios["pool_almacen"] = {
        "origen": "4_almacen_5n_pool_y_retardo_110m",
        "delta_fisicos": pool["delta_fisicos_pool_vs_base_2_mas_2"],
        "delta_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * RETRACTIL,
        "delta_min_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * SUELO,
        "delta_max_eur": pool["delta_fisicos_pool_vs_base_2_mas_2"] * RETRACTIL,
    }
    escenarios["taller_portacargas_separados"] = {
        "origen": "5_taller_sin_portacargas_universal_bastidor_vs_bandeja",
        "delta_fisicos": taller["delta_fisicos_con_standby_propio"],
        "delta_eur": taller["delta_fisicos_con_standby_propio"] * SUELO,
    }
    escenarios["refuerzo_celda"] = {
        "origen": "6_cul01_pool_teorico_y_sensibilidad_2_4_piezas/refuerzo_dedicado_1_2_2_1",
        "delta_fisicos": celda["delta_fisicos_vs_base"],
        "delta_eur": celda["delta_fisicos_vs_base"] * CELDA,
    }
    escenarios["reserva_compartida_fe_termico"] = {
        "origen": "8_standby_compartido_fe_y_termico",
        "delta_fisicos": reserva["delta_fisicos_vs_base"],
        "fisicos_totales": reserva["fisicos_totales"],
        "standby_totales": reserva["standby_totales"],
        "delta_eur_si_mir": reserva["delta_fisicos_vs_base"] * SUELO,
        "delta_eur_si_mp2000": reserva["delta_fisicos_vs_base"] * TERMICO,
        "limite": "El dato técnico no identifica el vehículo retirado.",
    }
    cuota = capex * INTERES_RENTING / (1 - (1 + INTERES_RENTING) ** -PLAZO_RENTING)
    return {
        "estanterias_altura": {
            "decision": "no_extrapolada",
            "ocasion": {
                "decision": "no_adoptada",
                "altura_m": 8.4,
                "longitud_m": 30.8,
                "precio_sin_iva_eur": 3920.0,
                "eur_por_m": round(3920.0 / 30.8, 2),
            },
        },
        "excluido_sin_valorar": [
            "montaje, protecciones y señalización: sin precio ni factor de catálogo",
            "estaciones P&D: el objeto no está definido como equipo y no hay tarifa de la estación",
            "puesta en marcha FMS/RCS: la licencia anual no es la implantación",
            "sala de plomo-ácido: el layout no fija superficie y no se multiplica el €/m² de la nave del bloque 4.1",
            "batería o cargador fuera de la tarifa del vehículo",
            "retráctil automatizada: no hay suplemento de automatización; la lectura es la KPC tripulada",
            "célula: soporte, elevación y transferencia automática fuera de la tarifa del vehículo",
        ],
        "partidas": partidas,
        "vehiculos_con_tarifa": n_valorados,
        "capex_lectura_eur": capex,
        "capex_min_eur": capex_min,
        "capex_max_eur": capex_max,
        "capex_vehiculos_lectura_eur": capex_flota,
        "amortizacion_eur_ano": {
            "vehiculos": round(capex_flota * COEF, 2),
            "estanterias": round((capex - capex_flota - partidas[-1]["importe_eur"]) * COEF, 2),
            "tripulado_residual": round(partidas[-1]["importe_eur"] * COEF, 2),
            "total": round(capex * COEF, 2),
        },
        "coeficiente_amortizacion": {"valor": COEF, "fuente": "LIS"},
        "clasificacion_amortizacion": {
            "estanterias": "mobiliario",
            "vehiculos": "transporte interno",
            "baterias": "Sin activo separado: incluidas en KPC, Torkka y TVL151; sin partida propia en MiR ni MP2000.",
            "licencia": "Gasto anual, no adquisición de software amortizable.",
        },
        "renting_sensibilidad": {
            "principal_eur": capex,
            "tipo_anual": INTERES_RENTING,
            "fuente_tipo": "INTERES_LEGAL_2023",
            "plazo_anos": PLAZO_RENTING,
            "cuotas": "anuales vencidas constantes, sin entrada ni valor residual",
            "cuota_eur_ano": round(cuota, 2),
            "principal_eur_ano_medio": round(capex / PLAZO_RENTING, 2),
            "intereses_totales_eur": round(cuota * PLAZO_RENTING - capex, 2),
            "intereses_eur_ano_medio": round((cuota * PLAZO_RENTING - capex) / PLAZO_RENTING, 2),
        },
        "licencia_eur_ano": licencia,
        "fuente_licencia": "AMS",
        "contraste_tripulado": {
            "parque_fisico": "no_dimensionado",
            "capex_eur": None,
            "limite": "El antecedente de 16 puestos por turno no dimensiona vehículos físicos por función; no se resta CAPEX tripulado. Estanterías y equipos residuales se consideran comunes.",
        },
        "coste_anual_vehiculos_valorados_eur": coste_valorado,
        "efecto_neto_eur_ano": round(e["ahorro"] - coste_valorado, 2),
        "ahorro_laboral_eur_ano": e["ahorro"],
        "sensibilidades": escenarios,
    }


def calcular_censo(n_vehiculos):
    return {
        "vehiculos": n_vehiculos,
        "kw_por_punto": KW_PUNTO,
        "kw_si_un_punto_por_vehiculo": n_vehiculos * KW_PUNTO,
        "es_demanda": False,
        "nota": "Hipótesis de un punto por vehículo físico del diseño, incluida la célula. No es la potencia de placa ni la demanda. La energía en €/año queda en el bloque 3.",
    }


def main():
    entradas = _leer_entradas()
    modelo = calcular_modelo(entradas)
    datos.save(DESTINO, modelo, ensure_ascii=False, indent=2)
    datos.save(
        CENSO, calcular_censo(entradas["vehiculos_automaticos"]), ensure_ascii=False, indent=2
    )
    print(modelo["capex_lectura_eur"], modelo["efecto_neto_eur_ano"])


if __name__ == "__main__":
    main()
