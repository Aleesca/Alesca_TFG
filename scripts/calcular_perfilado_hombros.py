"""Sensibilidad temporal basada en recorridos CAM locales de M1.

No sustituye el ciclo vigente ni acredita el acceso del conjunto CoroCut 2.
La geometría CAM es aproximada, su comparación está recortada y el avance,
la extrapolación a cuatro muñequillas y los auxiliares son hipótesis.
"""
import json
import math


def calcular():
    hombros = 8
    munequillas = 4
    rpm = 240
    avance = 0.05  # mm/vuelta, hipótesis de estudio
    # Trayectorias locales A y B: salida de fusion_generar_perfilado_hombro.py.
    feed_mm = 58.17840218112434 + 44.18492316371599
    rapid_mm = 79.63068199157715 + 150.06356811523438
    feed_s = munequillas * feed_mm / (rpm * avance) * 60
    rapid_s = munequillas * rapid_mm / 50  # 3000 mm/min, supuesto anterior
    eventos = hombros * 10  # posicionamiento, arranque y parada; hipótesis
    cambios = munequillas * 3 * 30  # torneado → lado 1 → lado 2 → torneado
    incremento = feed_s + rapid_s + eventos + cambios
    # Mantener el ascenso del presupuesto base como redundancia conservadora.
    base_residencia = 6736.3
    preparacion = 120.0
    carga = base_residencia + preparacion + incremento
    horas = 5640
    piezas = 300000
    entradas = 303461
    disponibilidad = 0.85
    return {
        "recorrido_avance_m1_mm": feed_mm,
        "recorrido_rapido_m1_mm": rapid_mm,
        "tiempo_avance_cuatro_munequillas_s": feed_s,
        "tiempo_rapido_cuatro_munequillas_s": rapid_s,
        "auxiliares_adicionales_s": eventos + cambios,
        "incremento_s": incremento,
        "carga_equivalente_s_pieza": carga,
        "puestos_nominales": math.ceil(piezas * carga / (horas * 3600)),
        "puestos_con_perdidas": math.ceil(entradas * carga / (horas * 3600 * disponibilidad)),
        "limite": "Cuatro repeticiones de M1 con herramienta CAM aproximada; incluye el ascenso anterior. No es ciclo adoptado ni verifica la máquina.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
