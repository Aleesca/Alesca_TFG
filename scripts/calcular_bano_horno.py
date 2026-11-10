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

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
CONDICIONES = "data/fabricacion/condiciones-bano-horno.json"
GEOMETRIA = "data/fabricacion/geometria-termica-ciguenal.json"


def leer(path):
    return _datos_sqlite.load(ROOT / path)


def huella(path):
    return hashlib.sha256(_datos_sqlite.read_bytes(ROOT / path)).hexdigest()


def subir_escalon(value, step):
    if value <= 0 or step <= 0:
        raise ValueError("Magnitud y escalón deben ser positivos")
    return math.ceil(value / step) * step


def comprobar_referencia_fluido(bath):
    """Compara propiedades de la dilución, sin tratar el concentrado como baño."""
    ref = bath["referencia_propiedades"]
    cp_reading = (
        ref["cp_lectura_inferior_Btu_lb_F"] * ref["conversion_Btu_lb_F_a_J_kgK"]
    )
    rho_reading = (
        ref["gravedad_especifica_inferior"] * ref["rho_agua_referencia_inferior_kg_m3"]
    )
    cp = ref["cp_inferior_redondeado_J_kgK"]
    rho = ref["rho_inferior_redondeada_kg_m3"]
    if min(cp, rho) <= 0 or cp > cp_reading or rho > rho_reading:
        raise ValueError("El redondeo de propiedades debe ser positivo y hacia abajo")
    if (
        ref["temperatura_C"][0] > min(bath["banda_entrada_C"])
        or ref["temperatura_C"][1] < bath["retorno_medio_10s_max_C"]
    ):
        raise ValueError("Las propiedades no cubren la banda del líquido")
    design = bath["rho_min_diseno_kg_m3"] * bath["cp_min_diseno_J_kgK"]
    if rho * cp < design:
        raise ValueError("La referencia de mezcla no sostiene la capacidad de diseño")
    return {
        "producto": ref["producto"],
        "concentracion_vol_pct": ref["concentracion_vol_pct"],
        "cp_lectura_inferior_J_kgK": cp_reading,
        "rho_lectura_inferior_kg_m3": rho_reading,
        "rho_cp_inferior_referencia_J_m3K": rho * cp,
        "rho_cp_de_diseno_J_m3K": design,
        "factor_capacidad_referencia_sobre_diseno": rho * cp / design,
        "envolvente_sostenida_por_esta_referencia": True,
        "adoptado_como_fluido_de_proceso": False,
        "limite": ref["limite_aplicacion"],
    }


def balance_tanque(
    zonas,
    capacidad_J_K,
    temperatura_C,
    potencia_W,
    calor_s,
    ducha_s,
    indexado_s,
    pulso=False,
    temperatura_inicial_C=None,
    caudal_L_min=None,
    capacidad_volumetrica_J_m3K=None,
):
    """Tanque perfectamente mezclado y enfriador con termostato; no es CFD.

    Se comparan aportación uniforme durante la ducha y un pulso de toda la
    energía al principio. No representa la curva local de retorno real.
    """
    if capacidad_J_K <= 0 or min(potencia_W, calor_s, indexado_s) < 0 or ducha_s <= 0:
        raise ValueError("Capacidad y tiempos incompatibles con el balance de tanque")
    initial = temperatura_C if temperatura_inicial_C is None else temperatura_inicial_C
    if initial < temperatura_C:
        raise ValueError("Este balance de enfriador parte de la consigna o por encima")
    initial_energy = (initial - temperatura_C) * capacidad_J_K
    stored = initial_energy
    removed = added = 0.0
    maximum = initial
    history = []

    def enfriar(duration):
        nonlocal stored, removed
        extracted = min(stored, potencia_W * duration)
        stored -= extracted
        removed += extracted

    for row in zonas:
        enfriar(calor_s)
        entry = temperatura_C + stored / capacidad_J_K
        energy = row["energia_diseno_J"]
        added += energy
        if pulso:
            stored += energy
            peak = temperatura_C + stored / capacidad_J_K
            active = min(ducha_s, stored / potencia_W) if potencia_W > 0 else ducha_s
            integral_stored = stored * active - potencia_W * active * active / 2
            enfriar(ducha_s)
        else:
            rate = energy / ducha_s - potencia_W
            active = min(ducha_s, stored / -rate) if rate < 0 else ducha_s
            integral_stored = stored * active + rate * active * active / 2
            available = stored + energy
            extracted = min(available, potencia_W * ducha_s)
            stored = available - extracted
            removed += extracted
            peak = max(entry, temperatura_C + stored / capacidad_J_K)
        maximum = max(maximum, peak)
        outlet = temperatura_C + stored / capacidad_J_K
        enfriar(indexado_s)
        sample = {
            "zona": row["zona"],
            "temperatura_entrada_ducha_C": entry,
            "temperatura_max_tanque_C": peak,
            "temperatura_fin_ducha_C": outlet,
            "temperatura_fin_indexado_C": temperatura_C + stored / capacidad_J_K,
            "temperatura_media_tanque_durante_ducha_C": temperatura_C
            + integral_stored / capacidad_J_K / ducha_s,
        }
        if caudal_L_min is not None and capacidad_volumetrica_J_m3K is not None:
            if min(caudal_L_min, capacidad_volumetrica_J_m3K) <= 0:
                raise ValueError("Caudal y capacidad volumétrica deben ser positivos")
            sample["temperatura_media_retorno_10s_C"] = sample[
                "temperatura_media_tanque_durante_ducha_C"
            ] + energy / (caudal_L_min / 60000 * capacidad_volumetrica_J_m3K * ducha_s)
        history.append(sample)
    residual = initial_energy + added - removed - stored
    if abs(residual) > 1e-6:
        raise ValueError("El balance dinámico no conserva energía")
    return {
        "aportacion": "pulso al inicio de cada ducha"
        if pulso
        else "uniforme durante cada ducha",
        "potencia_util_enfriador_W": potencia_W,
        "temperatura_inicial_C": initial,
        "energia_inicial_sobre_consigna_J": initial_energy,
        "temperatura_max_tanque_C": maximum,
        "temperatura_final_C": temperatura_C + stored / capacidad_J_K,
        "energia_aportada_J": added,
        "energia_extraida_J": removed,
        "energia_almacenada_final_J": stored,
        "residuo_balance_J": residual,
        "zonas": history,
    }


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
    reference = comprobar_referencia_fluido(bath)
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
                "cobertura_axial_requerida_mm": zone["ancho_mm"] + 3.0,
                "vueltas_durante_ducha": 60.0 / 60 * bath["duracion_ducha_por_munon_s"],
                "caudal_especifico_min_L_min_m2": flow * 60000 / area,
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
    required_flow = max(row["caudal_termico_min_L_min"] for row in rows)
    if return_rise > delta_return or tank_rise > delta_tank:
        raise ValueError("El caudal o tanque seleccionados no cumplen el balance")
    tank_capacity = liquid_capacity * tank / 1000
    scenarios = [
        balance_tanque(
            rows,
            tank_capacity,
            bath["temperatura_consigna_C"],
            power,
            tiempo_calor_s,
            bath["duracion_ducha_por_munon_s"],
            bath["indexado_de_estudio_s_por_munon"],
            pulse,
            caudal_L_min=flow_selected,
            capacidad_volumetrica_J_m3K=liquid_capacity,
        )
        for power, pulse in ((cooler * 1000, False), (cooler * 1000, True), (0.0, True))
    ]
    warm_boundary = balance_tanque(
        rows[:1],
        tank_capacity,
        bath["temperatura_consigna_C"],
        cooler * 1000,
        0,
        bath["duracion_ducha_por_munon_s"],
        0,
        temperatura_inicial_C=max(bath["banda_entrada_C"]),
        caudal_L_min=flow_selected,
        capacidad_volumetrica_J_m3K=liquid_capacity,
    )
    warm_sample = warm_boundary["zonas"][0]
    warm_boundary["cumple_limite_tanque"] = warm_sample[
        "temperatura_max_tanque_C"
    ] <= max(bath["banda_entrada_C"])
    warm_boundary["cumple_limite_retorno_medio"] = (
        warm_sample["temperatura_media_retorno_10s_C"]
        <= bath["retorno_medio_10s_max_C"]
    )
    start_limit = min(
        max(bath["banda_entrada_C"]) - tank_rise,
        bath["retorno_medio_10s_max_C"] - tank_rise - return_rise,
    )
    if (
        not bath["temperatura_consigna_C"]
        <= bath["temperatura_max_inicio_bloque_C"]
        <= start_limit
    ):
        raise ValueError(
            "El inicio del bloque no sostiene conjuntamente tanque y retorno"
        )
    accepted_start = balance_tanque(
        rows,
        tank_capacity,
        bath["temperatura_consigna_C"],
        0,
        tiempo_calor_s,
        bath["duracion_ducha_por_munon_s"],
        bath["indexado_de_estudio_s_por_munon"],
        pulso=True,
        temperatura_inicial_C=bath["temperatura_max_inicio_bloque_C"],
        caudal_L_min=flow_selected,
        capacidad_volumetrica_J_m3K=liquid_capacity,
    )
    if accepted_start["temperatura_max_tanque_C"] > max(bath["banda_entrada_C"]) or any(
        row["temperatura_media_retorno_10s_C"] > bath["retorno_medio_10s_max_C"]
        for row in accepted_start["zonas"]
    ):
        raise ValueError("La comprobación acoplada del inicio de bloque no cumple")
    block_time = len(rows) * (
        tiempo_calor_s
        + bath["duracion_ducha_por_munon_s"]
        + bath["indexado_de_estudio_s_por_munon"]
    )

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

    def cycle(cp, speed, factor, paso, cooling_speed=None):
        capacity = (mass + oven["masa_util_max_kg"]) * cp
        cooling_speed = speed if cooling_speed is None else cooling_speed

        def conductance(part_t, air_t):
            velocity = cooling_speed if air_t == oven["aire_enfriamiento_C"] else speed
            return (
                transferencia(part_t, air_t, diameter, velocity, air)["h_W_m2K"]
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
        arrival_150 = tiempo_rampa(
            oven["temperatura_inicial_calculo_C"],
            150.0,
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
            "llegada_150_C_s": arrival_150,
        }

    base = cycle(
        oven["cp_diseno_J_kgK"],
        oven["velocidad_aire_m_s"],
        oven["factor_transferencia"],
        oven["paso_integracion_K"],
        oven["velocidad_aire_enfriamiento_m_s"],
    )
    refined = cycle(
        oven["cp_diseno_J_kgK"],
        oven["velocidad_aire_m_s"],
        oven["factor_transferencia"],
        oven["paso_integracion_K"] / 2,
        oven["velocidad_aire_enfriamiento_m_s"],
    )
    mesh_error = max(
        abs(base[key] - refined[key]) for key in ("calentamiento_s", "enfriamiento_s")
    )
    if mesh_error > 0.1:
        raise ValueError("La integración no converge a 0,1 s")
    samples = [
        transferencia(t, ambient, diameter, velocity, air)
        for ambient, velocity in (
            (heat_air, oven["velocidad_aire_m_s"]),
            (oven["aire_enfriamiento_C"], oven["velocidad_aire_enfriamiento_m_s"]),
        )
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
                "velocidad_aire_enfriamiento_m_s": speed,
                "factor_transferencia": factor,
                **alternate,
                "R_s": manipulation * 2
                + alternate["calentamiento_s"]
                + alternate["permanencia_s"]
                + alternate["enfriamiento_s"],
            }
        )
    all_hold_ends = [base["temperatura_fin_permanencia_aire_min_C"]] + [
        row["temperatura_fin_permanencia_aire_min_C"] for row in sensitivity
    ]
    if not all(start_hold <= temperature <= maximum for temperature in all_hold_ends):
        raise ValueError("La permanencia calculada sale de la banda prescrita")
    return {
        "estado": "dimensionamiento_termico_calculado_con_condiciones_de_diseno",
        "condiciones": CONDICIONES,
        "geometria": GEOMETRIA,
        "bano": {
            "comprobacion_propiedades_referencia": reference,
            "consigna_C": bath["temperatura_consigna_C"],
            "banda_entrada_C": bath["banda_entrada_C"],
            "alcance_banda_entrada": bath["alcance_banda_entrada"],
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
            "distribucion": {
                "circuitos_activos_simultaneos": 1,
                "caudal_peor_zona_min_L_min": required_flow,
                "deficit_fraccional_max_del_caudal_en_peor_zona": 1
                - required_flow / flow_selected,
                "capacidad_volumetrica_min_a_caudal_seleccionado_J_m3K": liquid_capacity
                * required_flow
                / flow_selected,
                "ejemplo_nominal_con_incertidumbre_5pct_L_min": subir_escalon(
                    required_flow / 0.95, bath["redondeo_caudal_L_min"]
                ),
                "alcance": "Reparto de demanda energética y cobertura axial requerida, no diseño ni validación de boquillas. El déficit se refiere a caudal total de la zona activa: no es un permiso de desuniformidad local de la película.",
            },
            "balance_dinamico_tanque": {
                "escenarios": scenarios,
                "contraejemplo_apertura_a_35_C": warm_boundary,
                "temperatura_max_inicio_bloque_C": bath[
                    "temperatura_max_inicio_bloque_C"
                ],
                "comprobacion_inicio_max_sin_enfriador": accepted_start,
                "duracion_bloque_nueve_zonas_s": block_time,
                "carga_termica_media_de_diseno_kW": total_energy / block_time / 1000,
                "margen_medio_para_cargas_auxiliares_kW": cooler
                - total_energy / block_time / 1000,
                "temperatura_inicial_max_para_completar_pieza_sin_enfriador_C": max(
                    bath["banda_entrada_C"]
                )
                - tank_rise,
                "alcance": "Nodo de tanque perfectamente mezclado y enfriador ideal con capacidad útil constante mientras T>consigna. El pulso acota el pico del nodo frente a repartir la misma energía durante 10 s. No verifica estratificación ni temperatura local del retorno. Bomba, tuberías, paredes y ambiente no se añaden como calor medido: su carga media conjunta debe caber en el margen indicado y se debe verificar su perfil transitorio.",
            },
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
            "velocidad_aire_calentamiento_m_s": oven["velocidad_aire_m_s"],
            "velocidad_aire_enfriamiento_m_s": oven["velocidad_aire_enfriamiento_m_s"],
            "h_cilindro_min_W_m2K": h_min,
            "h_cilindro_max_W_m2K": h_max,
            "factor_transferencia": oven["factor_transferencia"],
            "Biot_V_A_con_h_max_sin_reduccion": biot,
            "temperatura_fin_permanencia_aire_min_C": base[
                "temperatura_fin_permanencia_aire_min_C"
            ],
            "error_refinamiento_temporal_s": mesh_error,
            "margen_hasta_150_en_calentamiento_s": base["calentamiento_s"]
            - base["llegada_150_C_s"],
            "factor_conductancia_min_para_150_al_fin_calentamiento": oven[
                "factor_transferencia"
            ]
            * base["llegada_150_C_s"]
            / base["calentamiento_s"],
            "alcance_margen_conductancia": "Inversión del modelo capacitivo con el mismo C/A, aire y correlación; no es prueba de uniformidad espacial ni fracción de superficie descubierta medida.",
            "manipulacion": {
                "masa_trasladada_si_se_mueve_el_util_kg": mass
                + oven["masa_util_max_kg"],
                "fuerza_inercial_minima_sin_rozamiento_N": (
                    mass + oven["masa_util_max_kg"]
                )
                * acceleration,
                "fuerza_vertical_minima_al_acelerar_arriba_N": (
                    mass + oven["masa_util_max_kg"]
                )
                * (9.80665 + acceleration),
                "potencia_gravitatoria_a_velocidad_prescrita_W": (
                    mass + oven["masa_util_max_kg"]
                )
                * 9.80665
                * velocity,
                "tiempo_cinematico_por_carga_o_descarga_s": travel
                * handling["trayectos_por_carga_o_descarga"],
                "presupuesto_auxiliar_por_carga_o_descarga_s": manipulation
                - travel * handling["trayectos_por_carga_o_descarga"],
                "naturaleza": "Cota de presupuesto condicionada a confirmación de cada maniobra dentro de sus plazos; no tiempos medidos. Las fuerzas son mínimos de cuerpo trasladado si se mueve también el útil, no fuerzas verificadas de un actuador: excluyen fricción, masa de mecanismos, pérdidas y coeficiente de seguridad. El incumplimiento detiene la secuencia, no demuestra un ciclo de 60,8 s.",
            },
            "tramos_R_s": segments,
            "R_estudio_s": sum(segments.values()),
            "naturaleza_R": "Suma envolvente de tramos bajo las condiciones de diseño, no una trayectoria térmica única. La subida y permanencia usan aire mínimo a 174 °C; la bajada parte del máximo admisible de 180 °C, aunque la permanencia anterior termina por debajo. No es una cota superior validada para cualquier instalación.",
            "sensibilidad": sensitivity,
            "limite": "Modelo capacitivo de pieza aislada y útil térmicamente acoplado, con condiciones prescritas de aire y factor de transferencia elegido. Bi pequeño comprueba la aproximación interna bajo ese contorno; no prueba que el aire llegue uniformemente a todas las caras. No es un ciclo de horno medido ni una ocupación por lote.",
        },
        "pendientes_de_cualificacion": [
            "Propiedades de la mezcla finalmente elegida y compatibilidad producto-presión. La envolvente térmica está contrastada con UCON A al 10 % vol, que no queda seleccionado para la ducha a 0,40–0,50 MPa.",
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
