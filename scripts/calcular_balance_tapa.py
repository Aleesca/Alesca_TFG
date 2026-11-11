"""Límites de capacidad de la tapa; no sustituye el ciclo pendiente de CAM."""

import math
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[1]


def main():
    fuente = "data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json"
    calendario = "data/emplazamiento/resultados/cadencia-objetivo.json"
    puesto = datos.load(ROOT / fuente)["puesto_estudio"]
    filas = puesto["residencias_filas_s"]
    subtotal = sum(filas)
    assert math.isclose(subtotal, puesto["residencia_total_s"], abs_tol=1e-8)
    cadencias = datos.load(ROOT / calendario)["cadencias"]
    horas = min(c["horas_nominales"] for c in cadencias if c["escenario_calendario"] == "BASE")
    manual = sum(filas[i] for i in (0, 2, 4, 6, 8, 10))
    factor = 0.85 * 0.98
    escenarios = []
    for volumen in datos.load(ROOT / "data/emplazamiento/calendario-2025.json")["volumenes_por_familia"]:
        takt = horas * 3600 / volumen
        nominal = math.ceil(subtotal / takt)
        sensibilidad = math.ceil(subtotal / (takt * factor))
        escenarios.append({
            "piezas_buenas_anuales": volumen, "intervalo_objetivo_s": takt,
            "centros_minimos_con_subtotal_nominal": nominal,
            "centros_minimos_con_subtotal_y_perdidas": sensibilidad,
            "ciclo_maximo_para_esos_centros_con_perdidas_s": sensibilidad * takt * factor,
            "margen_sobre_subtotal_s": sensibilidad * takt * factor - subtotal,
            "trabajo_manual_minimo_equivalentes_por_turno": math.ceil(manual / (takt * factor)),
        })
    resultado = {
        "estado": "balance_condicional_ciclo_incompleto",
        "fuentes": [fuente, calendario, "data/emplazamiento/calendario-2025.json"],
        "horas_nominales_base": horas, "subtotal_cortes_manipulaciones_s": subtotal,
        "manual_incluido_s": manual, "ciclo_completo_s": None,
        "preparacion_por_lote_s": None,
        "sensibilidad_disponibilidad": 0.85, "sensibilidad_salida_buena": 0.98,
        "escenarios": escenarios,
        "limites": [
            "Son mínimos calculados con el subtotal anterior, no dotación suficiente.",
            "Factor elegido por analogía con sensibilidad de culata; no es OEE medido.",
            "Trabajo manual mínimo solo de las seis manipulaciones, sin atención auxiliar, descansos ni relevos.",
            "Faltan trayectorias sin colisión, rápidos, aproximaciones, retiradas, cambios de herramienta, referencias y preparación por lote.",
            "No suma a planta una superficie ni atribuye capacidad libre a equipos comunes.",
        ],
    }
    datos.save(ROOT / "data/fabricacion/resultados/balance-tapa.json", resultado, ensure_ascii=False, indent=2)
    for e in escenarios:
        print(e)


if __name__ == "__main__":
    main()
