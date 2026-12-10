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
        "partidas": partidas,
        "capex_lectura_eur": capex, "capex_min_eur": capex_min, "capex_max_eur": capex_max,
        "capex_vehiculos_lectura_eur": capex_flota,
        "amortizacion_eur_ano": {
            "vehiculos": round(capex_flota * COEF, 2),
            "estanterias": round((capex - capex_flota - partidas[-1]["importe_eur"]) * COEF, 2),
        },
        "licencia_eur_ano": licencia,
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
