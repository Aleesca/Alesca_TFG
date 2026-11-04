"""Dimensionamiento térmico de estudio: baño PAG y cinco tramos de R.

El generador de soluciones llama a calcular(). Este archivo también permite
recalcular el bloque con la receta y zonas archivadas, sin modificar salidas:
  ./scripts/uv.ps1 run --locked python scripts/calcular_bano_horno.py
No convierte un balance de energía en una cualificación de temple.
"""

import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDICIONES = "data/fabricacion/condiciones-bano-horno.json"
GEOMETRIA = "data/fabricacion/geometria-termica-ciguenal.json"


def leer(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def huella(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def subir_escalon(value, step):
    if value <= 0 or step <= 0:
        raise ValueError("Magnitud y escalón deben ser positivos")
    return math.ceil(value / step) * step


def transferencia(temperatura_pieza, temperatura_aire, diametro, velocidad, aire):
    """Churchill–Bernstein; propiedades aproximadas a temperatura de película."""
    film = (temperatura_pieza + temperatura_aire) / 2 + 273.15
    if min(film, diametro, velocidad) <= 0:
        raise ValueError("Temperatura absoluta, diámetro y velocidad positivos")
    mu = (
        aire["mu_referencia_Pa_s"]
        * (film / aire["T_referencia_K"]) ** 1.5
        * (aire["T_referencia_K"] + aire["Sutherland_K"])
        / (film + aire["Sutherland_K"])
    )
    rho = aire["presion_Pa"] / (aire["R_J_kgK"] * film)
    pr = aire["Pr"]
    conductivity = mu * aire["cp_J_kgK"] / pr
    re = rho * velocidad * diametro / mu
    if re * pr <= 0.2:
        raise ValueError("Fuera del criterio Re Pr > 0,2 de Churchill–Bernstein")
    nu = 0.3 + (
        0.62
        * math.sqrt(re)
        * pr ** (1 / 3)
        / (1 + (0.4 / pr) ** (2 / 3)) ** 0.25
        * (1 + (re / 282000) ** (5 / 8)) ** (4 / 5)
    )
    return {"h_W_m2K": nu * conductivity / diametro, "Re": re, "Nu": nu}


def tiempo_rampa(inicial, final, ambiente, capacidad, conductancia, paso=0.25):
    """Integra C dT/dt=G(T)(Tamb−T), sin alcanzar la asíntota.

    Integra el logaritmo exactamente por intervalo y aproxima G en su punto
    medio. conductancia(T) devuelve h(T) A; no se impone un tiempo de catálogo.
    """
    if capacidad <= 0 or paso <= 0:
        raise ValueError("Capacidad y paso positivos")
    if inicial == final:
        return 0.0
    if (ambiente - inicial) * (ambiente - final) <= 0:
        raise ValueError("La rampa no puede alcanzar ni atravesar el ambiente")
    if abs(final - ambiente) >= abs(inicial - ambiente):
        raise ValueError("La temperatura debe acercarse al ambiente")
    count = max(1, math.ceil(abs(final - inicial) / paso))
    delta = (final - inicial) / count
    elapsed = 0.0
    for index in range(count):
        first = inicial + index * delta
        last = first + delta
        g = conductancia((first + last) / 2)
        if g <= 0:
            raise ValueError("La conductancia debe ser positiva")
        elapsed += capacidad / g * abs(math.log((ambiente - first) / (ambiente - last)))
    return elapsed


def temperatura_tras_permanencia(inicial, ambiente, duracion, capacidad, conductancia):
    temperature = inicial
    elapsed = 0.0
    while elapsed < duracion:
        dt = min(1.0, duracion - elapsed)
        g = conductancia(temperature)
        temperature = ambiente - (ambiente - temperature) * math.exp(
            -g * dt / capacidad
        )
        elapsed += dt
    return temperature


def calcular(zonas, flujo_MW_m2, tiempo_calor_s, condiciones=None, geometria=None):
    conditions = condiciones or leer(CONDICIONES)
    geometry = geometria or leer(GEOMETRIA)
    if geometria is None and huella(geometry["archivo"]) != geometry["sha256"]:
        raise ValueError("La geometría térmica no corresponde al archivo CAD vigente")
    if len(zonas) != 9 or flujo_MW_m2 <= 0 or tiempo_calor_s <= 0:
        raise ValueError("Se requieren nueve muñones y una receta positiva")
    bath = conditions["bano"]
    oven = conditions["horno"]
    air = conditions["aire"]
    liquid_capacity = bath["rho_min_diseno_kg_m3"] * bath["cp_min_diseno_J_kgK"]
    delta_return = bath["retorno_medio_10s_max_C"] - max(bath["banda_entrada_C"])
    delta_tank = max(bath["banda_entrada_C"]) - bath["temperatura_consigna_C"]
    if min(delta_return, delta_tank, liquid_capacity) <= 0:
        raise ValueError("Las ventanas térmicas del baño deben ser positivas")
    rows = []
    extra_volume = 0.0
    extra_area = 0.0
    for index, zone in enumerate(zonas):
        d = zone["diametro_pre_rectificado_mm"] / 1000
        nominal = zone["diametro_nominal_mm"] / 1000
        width = zone["ancho_mm"] / 1000
        if min(d, nominal, width) <= 0 or d < nominal:
            raise ValueError("Diámetros y ancho incompatibles con la reserva")
        area = math.pi * d * width
        energy = flujo_MW_m2 * 1e6 * tiempo_calor_s * area
        design_energy = energy * bath["margen_energia"]
        flow = design_energy / (
            liquid_capacity * delta_return * bath["duracion_ducha_por_munon_s"]
        )
        rows.append(
            {
                "zona": index + 1,
                "familia": zone["familia"],
                "area_calentada_m2": area,
                "energia_modelo_J": energy,
                "energia_diseno_J": design_energy,
                "caudal_termico_min_L_min": flow * 60000,
            }
        )
        extra_volume += math.pi * (d * d - nominal * nominal) * width / 4
        # La reserva aumenta el cilindro, pero ocupa las coronas de los
        # hombros. Se descuentan dos coronas por muñón; incluso en el extremo
        # cónico se conserva ese descuento, sin atribuir área adicional.
        extra_area += math.pi * (d - nominal) * width - math.pi / 2 * (
            d * d - nominal * nominal
        )
    total_energy = sum(row["energia_diseno_J"] for row in rows)
    flow_selected = subir_escalon(
        max(row["caudal_termico_min_L_min"] for row in rows),
        bath["redondeo_caudal_L_min"],
    )
    tank_min = total_energy / (liquid_capacity * delta_tank) * 1000
    tank = subir_escalon(tank_min, bath["redondeo_tanque_L"])
    cooler_min_kw = total_energy / bath["recuperacion_termica_s"] / 1000
    cooler = subir_escalon(cooler_min_kw, bath["redondeo_enfriador_kW"])
    return_rise = max(row["energia_diseno_J"] for row in rows) / (
        flow_selected / 60000 * liquid_capacity * bath["duracion_ducha_por_munon_s"]
    )
    tank_rise = total_energy / (liquid_capacity * tank / 1000)
    if return_rise > delta_return or tank_rise > delta_tank:
        raise ValueError("El caudal o tanque seleccionados no cumplen el balance")

    volume = geometry["volumen_mm3"] / 1e9 + extra_volume
    area = geometry["area_exterior_modelo_mm2"] / 1e6 + extra_area
    mass = volume * oven["rho_acero_kg_m3"]
    # La caja transversal contiene el sólido; no se usa como masa ni volumen.
    diameter = math.hypot(*geometry["caja_mm"][1:]) / 1000
    heat_air = oven["temperatura_consigna_aire_C"] - oven["tolerancia_aire_K"]
    maximum = oven["temperatura_consigna_aire_C"] + oven["tolerancia_aire_K"]
    start_hold = oven["temperatura_inicio_permanencia_C"]
    if not 150 <= start_hold < heat_air <= maximum <= 180:
        raise ValueError("La permanencia y el aire deben quedar en 150–180 °C")
    if not 0 < oven["factor_transferencia"] <= 1:
        raise ValueError("Factor de transferencia en (0,1]")

    def cycle(cp, speed, factor, paso):
        capacity = (mass + oven["masa_util_max_kg"]) * cp

        def conductance(part_t, air_t):
            return (
                transferencia(part_t, air_t, diameter, speed, air)["h_W_m2K"]
                * area
                * factor
            )

        heating = tiempo_rampa(
            oven["temperatura_inicial_calculo_C"],
            start_hold,
            heat_air,
            capacity,
            lambda t: conductance(t, heat_air),
            paso,
        )
        final_hold = temperatura_tras_permanencia(
            start_hold,
            heat_air,
            oven["permanencia_s"],
            capacity,
            lambda t: conductance(t, heat_air),
        )
        # Se enfría desde el máximo permitido de 180 °C, no desde el resultado
        # menor del calentamiento a aire mínimo: así no se subestima la bajada.
        cooling = tiempo_rampa(
            maximum,
            oven["temperatura_fin_enfriamiento_C"],
            oven["aire_enfriamiento_C"],
            capacity,
            lambda t: conductance(t, oven["aire_enfriamiento_C"]),
            paso,
        )
        return {
            "calentamiento_s": heating,
            "permanencia_s": oven["permanencia_s"],
            "enfriamiento_s": cooling,
            "temperatura_fin_permanencia_aire_min_C": final_hold,
        }

    base = cycle(
        oven["cp_diseno_J_kgK"],
        oven["velocidad_aire_m_s"],
        oven["factor_transferencia"],
        oven["paso_integracion_K"],
    )
    refined = cycle(
        oven["cp_diseno_J_kgK"],
        oven["velocidad_aire_m_s"],
        oven["factor_transferencia"],
        oven["paso_integracion_K"] / 2,
    )
    mesh_error = max(
        abs(base[key] - refined[key]) for key in ("calentamiento_s", "enfriamiento_s")
    )
    if mesh_error > 0.1:
        raise ValueError("La integración no converge a 0,1 s")
    samples = [
        transferencia(t, ambient, diameter, oven["velocidad_aire_m_s"], air)
        for ambient in (heat_air, oven["aire_enfriamiento_C"])
        for t in (20, 50, 100, 160, 180)
    ]
    h_min = min(row["h_W_m2K"] for row in samples)
    h_max = max(row["h_W_m2K"] for row in samples)
    biot = h_max * volume / area / oven["k_diseno_W_mK"]
    if biot >= 0.1:
        raise ValueError("Bi>=0,1: no es admisible el modelo concentrado")

    handling = conditions["manipulacion"]
    distance = handling["recorrido_por_trayecto_m"]
    velocity = handling["velocidad_m_s"]
    acceleration = handling["aceleracion_m_s2"]
    if min(distance, velocity, acceleration) <= 0:
        raise ValueError("Movimiento positivo")
    if distance >= velocity * velocity / acceleration:
        travel = distance / velocity + velocity / acceleration
    else:
        travel = 2 * math.sqrt(distance / acceleration)
    manipulation = travel * handling["trayectos_por_carga_o_descarga"] + sum(
        handling[key]
        for key in (
            "abrir_puerta_s",
            "tomar_o_soltar_s",
            "posicionar_s",
            "cerrar_puerta_s",
            "comprobar_s",
        )
    )
    segments = {
        "carga_s": manipulation,
        "calentamiento_s": base["calentamiento_s"],
        "permanencia_s": base["permanencia_s"],
        "enfriamiento_s": base["enfriamiento_s"],
        "descarga_s": manipulation,
    }
    sensitivity = []
    for cp, speed, factor in ((460, 5, 0.5), (600, 2, 0.5), (600, 5, 1.0)):
        alternate = cycle(cp, speed, factor, oven["paso_integracion_K"])
        sensitivity.append(
            {
                "cp_J_kgK": cp,
                "velocidad_aire_m_s": speed,
                "factor_transferencia": factor,
                **alternate,
                "R_s": manipulation * 2
                + alternate["calentamiento_s"]
                + alternate["permanencia_s"]
                + alternate["enfriamiento_s"],
            }
        )
    return {
        "estado": "dimensionamiento_termico_calculado_con_condiciones_de_diseno",
        "condiciones": CONDICIONES,
        "geometria": GEOMETRIA,
        "bano": {
            "consigna_C": bath["temperatura_consigna_C"],
            "banda_entrada_C": bath["banda_entrada_C"],
            "retorno_medio_10s_max_C": bath["retorno_medio_10s_max_C"],
            "zonas": rows,
            "energia_nueve_munones_modelo_J": total_energy / bath["margen_energia"],
            "energia_diseno_J": total_energy,
            "caudal_termico_de_diseno_L_min": flow_selected,
            "volumen_util_min_L": tank_min,
            "volumen_util_diseno_L": tank,
            "enfriador_util_min_kW": cooler_min_kw,
            "enfriador_util_diseno_kW": cooler,
            "alza_media_retorno_en_10s_peor_zona_K": return_rise,
            "alza_tanque_sin_enfriador_por_pieza_K": tank_rise,
            "potencia_hidraulica_ducha_a_0_5MPa_kW": flow_selected
            / 60000
            * 500000
            / 1000,
            "limite": "Caudal mínimo de capacidad térmica, no caudal metalúrgicamente cualificado. La presión debe existir a la entrada de la ducha; no se deduce caudal de ella ni se dimensiona bomba sin pérdidas y rendimiento. La distribución del chorro y h(T) de temple siguen sin validar.",
        },
        "horno": {
            "masa_pieza_con_reserva_kg": mass,
            "volumen_reserva_munones_m3": extra_volume,
            "area_exterior_con_reserva_m2": area,
            "diametro_reynolds_m": diameter,
            "masa_util_incluida_kg": oven["masa_util_max_kg"],
            "h_cilindro_min_W_m2K": h_min,
            "h_cilindro_max_W_m2K": h_max,
            "factor_transferencia": oven["factor_transferencia"],
            "Biot_V_A_con_h_max_sin_reduccion": biot,
            "temperatura_fin_permanencia_aire_min_C": base[
                "temperatura_fin_permanencia_aire_min_C"
            ],
            "error_refinamiento_temporal_s": mesh_error,
            "tramos_R_s": segments,
            "R_estudio_s": sum(segments.values()),
            "naturaleza_R": "Suma envolvente de tramos bajo las condiciones de diseño, no una trayectoria térmica única. La subida y permanencia usan aire mínimo a 174 °C; la bajada parte del máximo admisible de 180 °C, aunque la permanencia anterior termina por debajo. No es una cota superior validada para cualquier instalación.",
            "sensibilidad": sensitivity,
            "limite": "Modelo capacitivo de pieza aislada y útil térmicamente acoplado, con condiciones prescritas de aire y factor de transferencia elegido. Bi pequeño comprueba la aproximación interna bajo ese contorno; no prueba que el aire llegue uniformemente a todas las caras. No es un ciclo de horno medido ni una ocupación por lote.",
        },
        "pendientes_de_cualificacion": [
            "Ficha o medición de rho y cp de la mezcla PAG para comprobar la envolvente de diseño.",
            "Distribución de ducha, coeficiente h(T), curva de enfriamiento y transformación del 42CrMo4: el balance no demuestra HRC ni d450.",
            "Uniformidad térmica del horno cargado, velocidad local de aire y exposición efectiva: el h del cigüeñal no está medido.",
            "Validación de los tiempos elementales de carga y descarga en el equipo que se seleccione.",
        ],
        "transferido_a_planta": False,
    }


def main():
    process = leer("data/fabricacion/soluciones-procesos-posteriores.json")["induccion"]
    result = calcular(
        process["zonas"],
        process["modelo"]["receta"]["flujo_MW_m2"],
        process["modelo"]["receta"]["tiempo_s"],
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
