"""Sensibilidad de carga EDM de culata; no selecciona tecnología ni máquina."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


edm = read("data/fabricacion/comprobacion-edm-laterales.json")["planificacion_temporal"]
proxy = read("data/fabricacion/reserva-laterales-fusion.json")["alternativas_comerciales_exa"]["comparador_experimental_edm"]
calendar = read("results/emplazamiento/cadencia-objetivo.json")["cadencias"]
annual = {row["piezas_buenas_objetivo_anuales_por_familia"] for row in calendar}
assert len(annual) == 1
good = annual.pop()
hours = min(row["horas_nominales"] for row in calendar)
fixed_seconds = edm["auxiliares_min"] * 60 + edm["preparacion"]["amortizada_s_pieza"]
rows = []
for scenario in edm["sensibilidad"]:
    occupation = scenario["ocupacion_con_preparacion_s"]
    rows.append({
        "Qg_mm3_min": scenario["Qg_mm3_min"],
        "Qf_mm3_min": scenario["Qf_mm3_min"],
        "ocupacion_EDM_s_pieza": occupation,
        "carga_EDM_h_ano": good * occupation / 3600,
        "unidades_nominales": math.ceil(good * occupation / (hours * 3600)),
    })
out = {
    "fuente_tiempos": "data/fabricacion/comprobacion-edm-laterales.json#/planificacion_temporal",
    "fuente_calendario": "results/emplazamiento/cadencia-objetivo.json",
    "piezas_buenas_ano": good,
    "horas_nominales_ano_equipo": hours,
    "disponibilidad_hipotesis": 1.0,
    "salida_buena_hipotesis": 1.0,
    "ocupacion_fija_hipotetica_s_pieza": fixed_seconds,
    "unidades_nominales_por_ocupacion_fija": math.ceil(good * fixed_seconds / (hours * 3600)),
    "alcance_cota_fija": "Cota aritmetica del modelo de reserva exclusiva y auxiliares hipoteticos, incluso si la erosion tendiera a cero. No es minimo fisico ni aplica si cambia la secuencia o se libera la maquina en tareas externas.",
    "formula": "ceil(piezas_buenas * ocupacion_EDM_s / (salida_buena * horas_nominales * 3600 * disponibilidad))",
    "escenarios": rows,
    "predimensionamiento_comparador_6061": {},
    "alcance": "Malla de tasas arbitrarias heredada, sin receta ni garantia de capacidad; ocupacion conserva reserva exclusiva, auxiliares y preparacion de la ficha EDM. No incluye reposiciones, espera o fabricacion de electrodos; disponibilidad y salida buena perfectas son cotas ideales del escenario, no resultados medidos. Unidades paralelas para EDM, no lineas completas ni dotacion seleccionada. No determina superficie ni compatibilidad de equipo.",
}
test = proxy["ensayos_publicados"][0]
q = test["MRR_mm3_min"]
availability = 0.85
yield_fraction = 0.98
volume = edm["particion"]["V_grueso_mm3"] + edm["particion"]["V_fino_mm3"]
occupation = fixed_seconds + 60 * volume / q
out["predimensionamiento_comparador_6061"] = {
    "referencia": "data/fabricacion/reserva-laterales-fusion.json#/alternativas_comerciales_exa/comparador_experimental_edm/ensayos_publicados/0",
    "maquina_estudio": "GF FORM P600 con interfaz propia no rotativa de estudio; montaje y acceso pendientes de validacion",
    "tasa_unica_supuesta_mm3_min": q,
    "cobertura_tasa": "Se usa la misma tasa experimental en ambos tramos como aproximacion de calculo; no describe fases de generador ni garantiza Ra en la pieza.",
    "disponibilidad_supuesta": availability,
    "salida_buena_supuesta": yield_fraction,
    "base_factores": "85% y 98% son hipotesis de proyecto para sensibilidad, no datos de planta ni tasas de rechazo medidas.",
    "piezas_procesadas_ano": good / yield_fraction,
    "ocupacion_EDM_s_pieza": occupation,
    "carga_EDM_h_ano": good / yield_fraction * occupation / 3600,
    "unidades_paralelas_estudio": math.ceil(good * occupation / (yield_fraction * hours * 3600 * availability)),
    "limites": "Extrapolacion exploratoria de ensayo en 6061 y cavidad pequena a AlSi7MgCu0.5 T5 y cuatro frentes. No incorpora fabricacion ni reposicion de electrodos ni demuestra acceso, integridad o rugosidad. La disponibilidad incluye perdidas de tiempo, no volver a incluirlas en la ocupacion. Preparacion y auxiliares reservan EDM segun hipotesis previa. No es capacidad contratada ni dotacion definitiva.",
}
target = ROOT / "data/fabricacion/carga-edm-culata-sensibilidad.json"
target.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
