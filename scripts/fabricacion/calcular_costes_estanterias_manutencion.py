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
RETRACTIL, SUELO, CELDA = 34228.0, 137025.0, 9500.0
RESIDUAL, RESIDUAL_BAJO, RESIDUAL_ALTO = 20400.0, 1300.0, 24900.0
LICENCIA, COEF, KW_PUNTO = 2991.46, 0.10, 6
TARIFA = {
    "ALM_5N_RETRACTIL": (RETRACTIL, RETRACTIL, SUELO),
    "TALLER_AL_HORIZ": (SUELO, SUELO, SUELO),
    "TALLER_FE_HORIZ": (SUELO, SUELO, SUELO),
    "TERMICO_OP80": (SUELO, RETRACTIL, SUELO),
    "CUL01_CELDA": (CELDA, CELDA, SUELO),
}

# Tarifas recuperadas de 39352f4; los enlaces se contrastaron el 2026-12-10.
FUENTES = {
    "BITO": {"url": "https://shop.bito.com/es-es/p/estanterias-para-palets-modulo-adicional-peso-por-palet-1000-kg-p109498/115978/3098851", "consulta": "2026-12-10", "condiciones": "379 € sin IVA ni envío por módulo adicional de 2,50 m y 6 palets europeos; anclajes incluidos, montaje excluido."},
    "KPC": {"url": "https://microrriego.org/uploads/o_1jtnf26pcthc11sli3g17ioc89a.pdf", "consulta": "2026-12-10", "condiciones": "Tarifa 2026, FBR20-8: 34.228 € sin IVA, batería de plomo y cargador; precio informativo sujeto a cambios."},
    "MIR": {"url": "https://elmark-automation.com/shop/mobile-industrial-robots/autonomous-pallet-truck-mir1200-pallet-jack", "consulta": "2026-12-10", "condiciones": "MiR1200: precio desde 137.025 € netos; capacidad 1.200 kg y elevación máxima de horquillas 1.120 mm."},
    "T150": {"url": "https://www.rh-bots.com/robots/t150/", "consulta": "2026-12-10", "condiciones": "Historial: Pudu T150, 9.500 € más IVA, 150 kg. La página no fue accesible en la comprobación; precio y condiciones no verificados de nuevo."},
    "TORKKA": {"url": "https://torkka.com/es/modelos/fe-fb20/", "consulta": "2026-12-10", "condiciones": "FE FB20: 20.400 € sin IVA, batería y cargador de serie; transporte aparte, tarifa hasta 31-12-2026."},
    "LIFSTAR": {"url": "https://www.cl-bcn.com/transpaletas-electricas/2117-transpaleta-electrica-lifstar-ept--h---ah.html", "consulta": "2026-12-10", "condiciones": "Historial: transpaleta 1.300 € más IVA. La página no fue accesible en la comprobación; precio y condiciones no verificados de nuevo."},
    "MB": {"url": "https://www.europeadecarretillas.com/carretilla-elevadora-electrica-4-ruedas-mb-forklift-efl303-litio-80v-205ah-3751015.html", "consulta": "2026-12-10", "condiciones": "EFL303: 24.900 € sin impuestos; la ficha describe batería y cargador, sin confirmar su inclusión en el precio."},
    "AMS": {"url": "https://esd.equipment/de/bosch-3842560814.html", "consulta": "2026-12-10", "condiciones": "AMS 2.0: 2.991,46 € netos por vehículo y año; integración y compatibilidad no acreditadas."},
    "LIS": {"url": "https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328", "consulta": "2026-12-10", "condiciones": "Art. 12.1.a: transporte interno, máximo lineal 10 % y período máximo 20 años; mobiliario y resto de instalaciones también 10 %. Clasificación de estanterías pendiente."},
}
REFERENCIAS = {
    "ALM_5N_RETRACTIL": ("KPC", "KPC", "MIR", "Retráctil tripulada como comparable de AGV; no acredita automatización ni capacidad a 7,20 m."),
    "TALLER_AL_HORIZ": ("MIR", "MIR", "MIR", "No acredita compatibilidad con el bastidor ni capacidad para la carga real."),
    "TALLER_FE_HORIZ": ("MIR", "MIR", "MIR", "No acredita compatibilidad con la cuna ni capacidad para la carga real."),
    "TERMICO_OP80": ("MIR", "KPC", "MIR", "La lectura admite 1.200 kg frente a cesta de 1.500 kg; el mínimo es tripulado y no acredita la función automatizada."),
    "CUL01_CELDA": ("T150", "T150", "MIR", "El T150 declara 150 kg; no acredita el soporte ni la capacidad de la célula."),
    "tripulado_residual": ("TORKKA", "LIFSTAR", "MB", "Comparables de tipos distintos; no se acredita la compatibilidad con la rampa."),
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
    n_retractil = detalle["ALM_5N_RETRACTIL"]["fisicos"]
    n_contrapesada = detalle["TALLER_AL_HORIZ"]["fisicos"] + detalle["TALLER_FE_HORIZ"]["fisicos"] + detalle["TERMICO_OP80"]["fisicos"]
    capex_tripulado = round(n_retractil * RETRACTIL + n_contrapesada * RESIDUAL, 2)
    licencia = round(resumen["agv_amr_parque_fisico_total"] * LICENCIA, 2)
    diferencial = round(capex_flota * COEF + licencia - capex_tripulado * COEF, 2)
    escenarios = {}
    for nombre, clave in (("margenes_separados", "3a_margenes_separados_10pct_carga_fuera_ociosidad"),
                          ("estres", "3b_estres_combinado_margenes_separados_15pct_y_95pct")):
        escenario = sens[clave]
        escenarios[nombre] = {"delta_fisicos": escenario["delta_fisicos"], **_delta(detalle, escenario["detalle"])}
    sin_reserva = {id_: {"fisicos": fila["activos"]} for id_, fila in detalle.items()}
    escenarios["sin_reserva_fisica"] = {"delta_fisicos": -ref["standby"], **_delta(detalle, sin_reserva)}
    return {
        "alcance": "Base parcial y provisional de equipos; la envolvente no cubre el proyecto completo ni acredita equivalencia de servicio.",
        "fuentes": FUENTES,
        "excluido_sin_valorar": ["montaje, protecciones y señalización de estanterías", "puntos de carga e infraestructura", "estaciones P&D", "integración y puesta en marcha FMS/RCS", "sala de carga si procede"],
        "partidas": partidas,
        "capex_lectura_eur": capex, "capex_min_eur": capex_min, "capex_max_eur": capex_max,
        "capex_vehiculos_lectura_eur": capex_flota,
        "amortizacion_eur_ano": {
            "vehiculos": round(capex_flota * COEF, 2),
            "estanterias": round((capex - capex_flota - partidas[-1]["importe_eur"]) * COEF, 2),
            "tripulado_residual": round(partidas[-1]["importe_eur"] * COEF, 2),
            "total": round(capex * COEF, 2),
        },
        "coeficiente_amortizacion": {"valor": COEF, "fuente": "LIS"},
        "licencia_eur_ano": licencia,
        "fuente_licencia": "AMS",
        "contraste_tripulado": {"retractiles": n_retractil, "contrapesadas": n_contrapesada, "capex_eur": capex_tripulado,
                                "amortizacion_eur_ano": round(capex_tripulado * COEF, 2)},
        "efecto_neto_eur_ano": round(e["ahorro"] - diferencial, 2),
        "ahorro_laboral_eur_ano": e["ahorro"],
        "sensibilidades": escenarios,
    }


def calcular_censo(n_vehiculos):
    return {"vehiculos": n_vehiculos, "kw_por_punto": KW_PUNTO, "kw_si_un_punto_por_vehiculo": n_vehiculos * KW_PUNTO, "es_demanda": False}


def main():
    entradas = _leer_entradas()
    modelo = calcular_modelo(entradas)
    datos.save(DESTINO, modelo, ensure_ascii=False, indent=2)
    datos.save(CENSO, calcular_censo(entradas["resumen"]["agv_amr_parque_fisico_total"]), ensure_ascii=False, indent=2)
    print(modelo["capex_lectura_eur"], modelo["efecto_neto_eur_ano"])


if __name__ == "__main__":
    main()
