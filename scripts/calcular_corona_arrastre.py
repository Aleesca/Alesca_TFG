"""Criba elástica ideal de la corona de arrastre; no cualifica el contacto.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_corona_arrastre.py.
"""

import json
import math


def calcular():
    torque_nmm = 16.133 * 1000
    radio_diente, radio_pasador = 54.5, 45.0
    e, nu = 210000.0, 0.30  # MPa, hipótesis de estudio
    g = e / (2 * (1 + nu))
    fuerza_diente, fuerza_pasador = torque_nmm / radio_diente, torque_nmm / radio_pasador
    ancho, longitud, altura = 7.94, 11.0, 1.25
    area = ancho * longitud
    inercia = longitud * ancho**3 / 12
    flexibilidad = altura**3 / (3 * e * inercia) + 1.2 * altura / (g * area)
    desplazamiento = fuerza_diente * flexibilidad
    area_pasador = math.pi * 10**2 / 4
    return {
        "par_diseno_Nm": torque_nmm / 1000,
        "fuerza_un_diente_N": fuerza_diente,
        "deformacion_ideal_diente_mm": desplazamiento,
        "giro_ideal_diente_grados": math.degrees(desplazamiento / radio_diente),
        "fuerza_un_pasador_N": fuerza_pasador,
        "cortante_medio_un_pasador_MPa": fuerza_pasador / area_pasador,
        "aplastamiento_medio_pasador_MPa": fuerza_pasador / (10 * 12),
        "juego_angular_por_0_001mm_en_pasador_grados": math.degrees(0.001 / radio_pasador),
        "limites": "Modelo lineal ideal de diente y tensiones medias; no incluye rigidez del contacto tangencial, corona, plato, pasador o interfaces, ni acredita fase, precarga o resistencia real.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
