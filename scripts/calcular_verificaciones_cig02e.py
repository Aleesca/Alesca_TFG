"""Criba condicional de CIG-02E; no mide CAD ni adopta amarre o cargas.

Ejecutar con scripts/uv.ps1 run --locked python scripts/calcular_verificaciones_cig02e.py.
Las coordenadas son la propuesta documental; las bandas se contrastaron en H4 nominal.
"""

import json
import math

import almacen_datos as datos

CASOS = "data/fabricacion/casos-comprobacion-amarres.json"
MONTAJE = "data/fabricacion/comprobacion-montaje-excentrico.json"


def friccion_cilindrica(normal_N, mu, radio_mm, par_Nm, axial_N):
    """Presupuesto conjunto axial/tangencial de Coulomb, sin ayuda del tope.

    Normal es la suma de fuerzas normales sobre todos los contactos, no
    fuerza de accionamiento. Igual radio, coeficiente y reparto ideal de
    tracciones: condición global necesaria, sin resolver contacto local.
    """
    if not all(math.isfinite(x) for x in (normal_N, mu, radio_mm, par_Nm, axial_N)):
        raise ValueError("Entradas finitas")
    if min(normal_N, mu, radio_mm) <= 0:
        raise ValueError("Normal, coeficiente y radio deben ser positivos")
    demanda = math.hypot(par_Nm * 1000 / radio_mm, axial_N)
    capacidad = mu * normal_N
    return {
        "capacidad_solo_par_Nm": capacidad * radio_mm / 1000,
        "demanda_equivalente_N": demanda,
        "normal_minima_en_limite_N": demanda / mu,
        "utilizacion_global": demanda / capacidad,
        "reserva_global_ideal": capacidad > demanda,
    }


def reacciones_transversales(x1_mm, x2_mm, corte_x_mm, fuerza_N):
    """Reacciones firmadas que equilibran una fuerza transversal puntual."""
    if not all(math.isfinite(x) for x in (x1_mm, x2_mm, corte_x_mm, fuerza_N)):
        raise ValueError("Entradas finitas")
    if x2_mm <= x1_mm:
        raise ValueError("Los centros de apoyo deben estar ordenados y separados")
    r2 = -fuerza_N * (corte_x_mm - x1_mm) / (x2_mm - x1_mm)
    return [-fuerza_N - r2, r2]


def calcular():
    caso = datos.load(CASOS, pointer="/definicion_operativa/CIG-EXT")
    h = caso["hipotesis_numericas"]
    agarre = datos.load(
        MONTAJE,
        pointer="/cierre_areas_B_D_E_F/area_B_amarre_transmision_y_apoyos"
        "/agarre_extremos_preparados",
    )
    # Nominales documentales, no mediciones nuevas; ver ruta CIG-02E.
    bandas = [(-625.0, -610.0), (-135.0, -120.0)]
    centros = [sum(b) / 2 for b in bandas]
    radio_apoyo = 64.6 / 2
    b0, bprima, b = -658.7, 70.0, -656.7
    ft = h["Ft_N"] * h["mayoracion"]
    fr = h["Fr_N"] * h["mayoracion"]
    fa = h["Fa_N"] * h["mayoracion"]
    escenarios = []
    for nombre, x, radio in (
        ("brida_preparada", b0, agarre["brida"]["diametro_mm"] / 2),
        ("nariz_preparada", bprima, agarre["nariz"]["diametro_mm"] / 2),
    ):
        par = ft * radio / 1000
        escenarios.append(
            {
                "zona": nombre,
                "x_corte_hipotetico_mm": x,
                "radio_corte_hipotetico_mm": radio,
                "par_solo_corte_hipotetico_Nm": par,
                "reacciones_tangenciales_N": reacciones_transversales(*centros, x, ft),
                "reacciones_radiales_N": reacciones_transversales(*centros, x, fr),
                "sensibilidad_friccion": [
                    {
                        "mu_hipotetico": mu,
                        **friccion_cilindrica(
                            h["normal_total_N"], mu, radio_apoyo, par, fa
                        ),
                    }
                    for mu in (0.10, 0.20, 0.30)
                ],
            }
        )
    return {
        "estado": "criba_condicional_sin_amarre_adoptado",
        "fuentes": {CASOS: datos.digest(CASOS), MONTAJE: datos.digest(MONTAJE)},
        "fuente_nominales": "docs/rutas-fabricacion.md, transferencia CIG-02E; "
        "bandas contrastadas en H4 nominal; geometría real y carga pendientes",
        "hipotesis": {
            "bandas_x_mm": bandas,
            "centros_x_mm": centros,
            "diametro_apoyo_mm": 2 * radio_apoyo,
            "normal_total_conjunto_N": h["normal_total_N"],
            "fuerzas_mayoradas_N": {"tangencial": ft, "radial": fr, "axial_abs": fa},
            "limite": "Se exploran 15 kN totales entre ambas pinzas, no 15 kN "
            "por pinza. La fuerza heredada de CIG-EXT no acredita esa precarga "
            "en las pinzas. Radios preparados y puntos axiales de referencia "
            "son escenarios, no posiciones verificadas de filo.",
        },
        "transferencia_nominal": {
            "B0_Bprima_mm": bprima - b0,
            "B_Bprima_mm": bprima - b,
            "retirada_axial_brida_mm": b - b0,
            "residuo_cadena_nominal_mm": (bprima - b0) - (bprima - b) - (b - b0),
            "limite_axial_mm": None,
            "incertidumbre_transferencia_mm": None,
            "aceptacion": None,
        },
        "escenarios": escenarios,
        "limites": "Sin gravedad, inercia, momentos por altura de filo o "
        "rigidez. Reacciones firmadas de un modelo de dos apoyos: el signo "
        "opuesto entre apoyos exige contactos capaces de reaccionar en ambos "
        "sentidos; no presupone lunetas unilaterales estables. La criba de "
        "fricción no incluye reparto real, presión, ovalización, fase ni "
        "levantamiento del tope. No traslada el par C6 ni modifica fuerzas, "
        "precargas, diseño, trayectoria o tiempos vigentes. Sin U asignada.",
    }


if __name__ == "__main__":
    print(json.dumps(calcular(), ensure_ascii=False, indent=2))
