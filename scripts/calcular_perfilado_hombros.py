"""Presupuesto exploratorio de perfilado previo a inducción, en segundos.

No sustituye el ciclo vigente ni acredita el acceso del conjunto CoroCut 2.
Las longitudes, avance y auxiliares son hipótesis de estudio.
"""
import json
import math


def calcular():
    hombros = 8
    rpm = 240
    avance = 0.05  # mm/vuelta, hipótesis de estudio
    pasadas = 4
    longitud = 1.5  # mm de recorrido axial por pasada y hombro
    radial = 2.5  # mm acumulados de entrada por hombro, hipótesis de sensibilidad
    avance_radial = 0.025  # mm/vuelta, hipótesis al 50 % del axial
    radio_trayectoria = 0.2  # R1,2 del perfil menos R1,0 de la plaquita
    vueltas_s = rpm / 60
    corte_lineal = hombros * pasadas * longitud / avance / vueltas_s
    corte_radial = hombros * radial / avance_radial / vueltas_s
    corte_arco = hombros * (math.pi * radio_trayectoria / 2) / avance / vueltas_s
    eventos = hombros * 10  # posicionamiento, arranque y parada; hipótesis
    retornos = hombros * (pasadas - 1) * 2
    cambios = 2 * 30  # cambiar al conjunto y restablecer el anterior
    incremento = corte_lineal + corte_radial + corte_arco + eventos + retornos + cambios
    # Mantener el ascenso del presupuesto base como redundancia conservadora.
    base_residencia = 6736.3
    preparacion = 120.0
    carga = base_residencia + preparacion + incremento
    horas = 5640
    piezas = 300000
    entradas = 303461
    disponibilidad = 0.85
    return {
        "corte_lineal_s": corte_lineal,
        "corte_radial_s": corte_radial,
        "corte_arco_s": corte_arco,
        "auxiliares_s": eventos + retornos + cambios,
        "incremento_s": incremento,
        "carga_equivalente_s_pieza": carga,
        "puestos_nominales": math.ceil(piezas * carga / (horas * 3600)),
        "puestos_con_perdidas": math.ceil(entradas * carga / (horas * 3600 * disponibilidad)),
        "limite": "Escenario de sensibilidad, no trayectoria comprobada ni tiempo adoptado; incluye el ascenso anterior.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
