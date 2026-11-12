"""Diseño preliminar de desbarbado interior, inducción, rectificado,
equilibrado y lavado.

Ejecutar:
  ./scripts/uv.ps1 run --locked python scripts/calcular_soluciones_procesos_posteriores.py

No acciona Fusion, no adopta un ciclo de catálogo y no libera producción.
Las propiedades térmicas, la energía específica de rectificado y la presión
específica de corte son hipótesis de estudio: el JSON las marca.
"""

import hashlib
import json
import math
from pathlib import Path

import almacen_datos as _datos_sqlite
from calcular_bano_horno import CONDICIONES, GEOMETRIA, calcular

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "fabricacion" / "soluciones-procesos-posteriores.json"

FUSION = "data/definicion-piezas/resultados/estudio-fabricacion-fusion.json"
MEDICIONES = "data/fabricacion/mediciones-cad-operaciones-fusion.json"
ESTUDIO = "data/fabricacion/estudio-fabricacion.json"
CALCULOS = "data/definicion-piezas/resultados/estudio-fabricacion-calculos.json"
LONGITUDES = "data/definicion-piezas/resultados/longitudes-cule02.json"
PRODUCCION = "data/emplazamiento/produccion-preliminar.json"
COBERTURA = "data/fabricacion/cobertura-desbarbado-redes-2026-11-04.json"

# Decisiones de estudio. No son datos de fabricante ni resultados de ensayo.
CUERPO_OD_MM = 4.10
EXCENTRICIDAD_ENTRADA_MM = 0.30
RADIO_FILO_LIBRE_MM = 2.70
HOLGURA_FILO_APOYADO_MM = 0.05
AVANCE_HELICE_MM_REV = 0.30
RPM_DESBARBADO = 30.0
ANCHO_AXIAL_FILO_MM = 0.40
FUERZA_MUELLE_LIBRE_N = 40.0
KC_MPA = 3000.0
ESPESOR_CORTE_MM = 0.03
ANCHO_CORTE_MM = 0.30
CANTO_MM = 2.0
ANCHO_CUCHILLA_MM = 1.0
ESPESOR_CUCHILLA_MM = 0.90
TENSION_ADMISIBLE_MPA = 700.0
TUBO_LAVADO_OD_MM = 3.0
VELOCIDAD_ARRASTRE_MS = 2.0
FOCAL_PIXELES = 800
MARGEN_CAMPO_VISION = 1.25
PIXELES_MINIMOS_DEFECTO = 4
DEFECTO_SILUETA_MM = 0.15
PARTICULA_FILTRO_MM = 0.10

T0_C = 20.0
T_AUSTENIZAR_C = 880.0
T_CURIE_C = 770.0
T_SUPERFICIE_MAX_C = 1050.0
T_NUCLEO_MAX_C = 700.0
PROFUNDIDAD_NUCLEO_MM = 6.0
PROFUNDIDAD_TERMICA_OBJETIVO_MM = 3.2
VENTANA_TERMICA_MM = (2.8, 3.6)
K_W_MK = 30.0
CP_J_KGK = 600.0
RHO_ACERO = 7800.0
RESISTIVIDAD_OHM_M = 1.0e-6
MU_R_FRIO = 40.0
MU_R_CALIENTE = 1.0
FRECUENCIA_HZ = 10_000.0
FRECUENCIAS_SENSIBILIDAD_HZ = (6_000.0, 10_000.0, 15_000.0)

MUELA_DIAMETRO_MM = 650.0
MUELA_VELOCIDAD_MS = 45.0
PIEZA_VELOCIDAD_MS = 0.35
AVANCE_RADIAL_PARTIDA_MM_REV = 0.004
ENERGIA_ESPECIFICA_J_MM3 = 50.0
PARTICION_CALOR = 0.15
ALZA_TEMPERATURA_MAX_K = 120.0
COEFICIENTE_JAEGER = 1.13

RPM_MEDIDA_EQUILIBRADO = 800.0
G_MM_S = 2.5
RPM_GRADO = 6000.0
U_FRACCION = 0.1
PROFUNDIDAD_BOLSILLO_MM = 4.0
DIAMETRO_BOLSILLO_MM = 8.0
PASO_PROFUNDIDAD_MM = 0.05


def digest(path):
    return hashlib.sha256(_datos_sqlite.read_bytes(path)).hexdigest()


def load(name):
    path = ROOT / name
    return _datos_sqlite.load(path), digest(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nominal_edge_measurement():
    data, sha = load(COBERTURA)
    ref = data["referencia"]
    require(
        ref["cuerpo"] == "P-CIG-5-C estudio: nudos interiores y puntas 140 grados",
        "La medición nominal no es el cuerpo de estudio",
    )
    require(ref["caras"] == 176, "La medición nominal no tiene 176 caras")
    require(ref["guardado"] is False, "La medición nominal figura como guardada")
    stations = []
    missing = []
    for item in data["medidas"]:
        start = float(item["inicio_arista_axial_mm"])
        end = float(item["fin_arista_axial_mm"])
        hidden = item.get("longitud_oculta_muestreada_mm")
        span = round((end - start) * 1000.0)
        half = ((span + (span & 1)) // 2) / 1000.0
        stations.append(
            {
                "red": item["red"],
                "boca": item["boca"],
                "inicio_arista_axial_mm": start,
                "fin_arista_axial_mm": end,
                "semiextension_mm": half,
                "ocultacion_muestreada_mm": hidden,
            }
        )
        if hidden is None:
            missing.append(f"red {item['red']} {item['boca']}")
    half_max = max(item["semiextension_mm"] for item in stations)
    require(half_max <= 4.2, "La semiextensión medida supera el recorrido útil")
    cone = data["fondo_nominal"]
    require(
        cone["red"] == 1 and cone["boca"] == "apoyo" and cone["cara_existe"] is True,
        "El cono medido no es el apoyo de la red 1",
    )
    cone_mm = round(float(cone["longitud_axial_mm"]) * 1000.0) / 1000.0
    return {
        "fuente": COBERTURA,
        "semiextension_max_mm": half_max,
        "recorrido_util_pasado_el_nudo_mm": 4.2,
        "estaciones": stations,
        "cono_apoyo_red_1_mm": cone_mm,
        "cono_solo_esa_boca": True,
        "bocas_sin_ocultacion": missing,
        "liberado": False,
    }, sha


def r4(value):
    return round(float(value), 4)


def r3(value):
    return round(float(value), 3)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    length = norm(a)
    require(length > 0, "Vector nulo")
    return (a[0] / length, a[1] / length, a[2] / length)


def line_distance(point, origin, direction):
    return norm(cross(sub(point, origin), direction))


def skin_depth_mm(frequency_hz, mu_r):
    mu = mu_r * 4.0 * math.pi * 1.0e-7
    omega = 2.0 * math.pi * frequency_hz
    return 1000.0 * math.sqrt(2.0 * RESISTIVIDAD_OHM_M / (omega * mu))


def axial_half_extent_mm(radius_mm, gamma_rad):
    half = 0.5 * gamma_rad
    return radius_mm * max(1.0 / math.tan(half), math.tan(half))


def curve_samples(radius_mm, gamma_rad, count=72):
    """Puntos de la intersección de dos cilindros de ejes secantes.

    Eje 1 en +Z. Eje 2 en el plano XZ, a `gamma_rad` de +Z. s > 0 queda
    del lado de la punta. La comprobación de distancias va en `main`.
    """
    points = []
    sin_g = math.sin(gamma_rad)
    cos_g = math.cos(gamma_rad)
    u2 = (sin_g, 0.0, cos_g)
    for index in range(count):
        theta = 2.0 * math.pi * index / count
        cosine = math.cos(theta)
        for sign in (1.0, -1.0):
            s1 = radius_mm * cosine * (cos_g + sign) / sin_g
            point = (
                radius_mm * cosine,
                radius_mm * math.sin(theta),
                s1,
            )
            s2 = dot(point, u2)
            points.append((s1, s2))
    return points


def austenite_depth_mm(temperatures, dx_m, threshold_c):
    depth = 0.0
    for index, temperature in enumerate(temperatures):
        if temperature < threshold_c:
            if index == 0:
                return 0.0
            previous = temperatures[index - 1]
            span = previous - temperature
            fraction = 0.0 if span == 0 else (previous - threshold_c) / span
            return 1000.0 * ((index - 1) + fraction) * dx_m
        depth = 1000.0 * (index + 1) * dx_m
    return depth


def heat_conduction(
    flux_w_m2,
    frequency_hz,
    conductivity,
    heat_capacity,
    duration_s=25.0,
):
    """Calienta una pared plana con fuente volumétrica de piel.

    Por debajo de Curie usa μr frío; al pasar, μr = 1. No predice HRC ni d450.
    """
    dx = 2.0e-4
    domain = 0.020
    count = round(domain / dx)
    alpha = conductivity / (RHO_ACERO * heat_capacity)
    fourier_limit = 0.40
    dt = fourier_limit * dx * dx / alpha
    temperatures = [T0_C] * count
    centers = [(index + 0.5) * dx for index in range(count)]
    delta_cold = skin_depth_mm(frequency_hz, MU_R_FRIO) / 1000.0
    delta_hot = skin_depth_mm(frequency_hz, MU_R_CALIENTE) / 1000.0
    samples = []
    elapsed = 0.0
    next_sample = 0.0
    while elapsed < duration_s:
        delta = delta_cold if temperatures[0] < T_CURIE_C else delta_hot
        weights = [math.exp(-2.0 * x / delta) for x in centers]
        weight_sum = sum(weights) * dx
        updated = temperatures[:]
        for index, weight in enumerate(weights):
            cell_flux = flux_w_m2 * weight * dx / weight_sum
            updated[index] += cell_flux * dt / (RHO_ACERO * heat_capacity * dx)
        fourier = alpha * dt / (dx * dx)
        conducted = updated[:]
        conducted[0] = updated[0] + fourier * (updated[1] - updated[0])
        last = count - 1
        conducted[last] = updated[last] + fourier * (updated[last - 1] - updated[last])
        for index in range(1, last):
            conducted[index] = updated[index] + fourier * (
                updated[index + 1] - 2.0 * updated[index] + updated[index - 1]
            )
        temperatures = conducted
        elapsed += dt
        if elapsed >= next_sample:
            core_index = min(count - 1, int(PROFUNDIDAD_NUCLEO_MM / 1000.0 / dx))
            samples.append(
                {
                    "t_s": elapsed,
                    "superficie_C": temperatures[0],
                    "nucleo_6mm_C": temperatures[core_index],
                    "profundidad_austenizada_mm": austenite_depth_mm(
                        temperatures, dx, T_AUSTENIZAR_C
                    ),
                }
            )
            next_sample += 0.10
    return samples


def choose_recipe(conductivity, heat_capacity, frequency_hz):
    best = None
    for exponent in range(12):
        flux = 8.0e5 * (1.35**exponent)
        samples = heat_conduction(flux, frequency_hz, conductivity, heat_capacity)
        for sample in samples:
            surface_ok = sample["superficie_C"] <= T_SUPERFICIE_MAX_C
            core_ok = sample["nucleo_6mm_C"] <= T_NUCLEO_MAX_C
            low, high = VENTANA_TERMICA_MM
            depth = sample["profundidad_austenizada_mm"]
            window_ok = low <= depth <= high
            if not (surface_ok and core_ok and window_ok):
                continue
            error = abs(depth - PROFUNDIDAD_TERMICA_OBJETIVO_MM)
            candidate = {
                "flujo_equivalente_MW_m2": flux / 1.0e6,
                "tiempo_s": sample["t_s"],
                "superficie_C": sample["superficie_C"],
                "nucleo_6mm_C": sample["nucleo_6mm_C"],
                "profundidad_austenizada_mm": depth,
                "error_mm": error,
            }
            if best is None or error < best["error_mm"]:
                best = candidate
    return best


def jaeger_rise_k(
    specific_energy,
    partition,
    diameter_mm,
    radial_feed_mm,
    work_speed_m_s,
    wheel_diameter_mm,
    conductivity,
    heat_capacity,
):
    """Alza de una fuente triangular móvil. Coeficiente 1,13 sin página archivada."""
    equivalent = 1.0 / (1.0 / wheel_diameter_mm + 1.0 / diameter_mm)
    contact_mm = math.sqrt(max(radial_feed_mm, 1.0e-9) * equivalent)
    contact_m = contact_mm / 1000.0
    revolutions = work_speed_m_s / (math.pi * diameter_mm / 1000.0)
    feed_speed = radial_feed_mm / 1000.0 * revolutions
    removal_per_width = math.pi * (diameter_mm / 1000.0) * feed_speed
    power_per_width = specific_energy * 1.0e9 * removal_per_width
    flux = partition * power_per_width / contact_m
    alpha = conductivity / (RHO_ACERO * heat_capacity)
    return (
        COEFICIENTE_JAEGER
        * flux
        * math.sqrt(alpha * contact_m)
        / (conductivity * math.sqrt(work_speed_m_s))
    )


def merge_journals(cylinders):
    journals = []
    for cylinder in cylinders:
        diameter = cylinder["diametro_mm"]
        if diameter not in (60.0, 64.0):
            continue
        journals.append(
            {
                "diametro_nominal_mm": diameter,
                "familia": "apoyo" if diameter == 64.0 else "munequilla",
                "x_min_mm": cylinder["x_min_mm"],
                "x_max_mm": cylinder["x_max_mm"],
                "ancho_mm": cylinder["x_max_mm"] - cylinder["x_min_mm"],
                "origen_mm": cylinder["origen_mm"],
                "area_mm2": cylinder["area_mm2"],
                "indice_cero": cylinder["indice_cero"],
            }
        )
    journals.sort(key=lambda item: item["x_min_mm"])
    return journals


def pocket_capacity(zones):
    summary = []
    for zone in zones:
        pockets = zone["bolsillos_candidatos"]
        corrections = [item["correccion_max_g_mm"] for item in pockets]
        angles = [item["angulo_desde_Z_hacia_Y_grados"] for item in pockets]
        separations = []
        for left, right in zip(pockets, pockets[1:] + pockets[:1], strict=False):
            a = left["fin_max_mm"]
            b = right["fin_max_mm"]
            separations.append(math.dist(a, b))
        summary.append(
            {
                "plano_x_mm": zone["plano_x_mm"],
                "n": len(pockets),
                "correccion_min_g_mm": min(corrections),
                "correccion_max_g_mm": max(corrections),
                "separacion_minima_fondos_mm": min(separations),
                "paso_angular_grados": min(
                    (b - a) % 360
                    for a, b in zip(angles, angles[1:] + angles[:1], strict=True)
                ),
            }
        )
    return summary


def main():
    fusion, fusion_sha = load(FUSION)
    mediciones, mediciones_sha = load(MEDICIONES)
    estudio, estudio_sha = load(ESTUDIO)
    calculos, calculos_sha = load(CALCULOS)
    longitudes, longitudes_sha = load(LONGITUDES)
    _produccion, produccion_sha = load(PRODUCCION)
    nominal, cobertura_sha = nominal_edge_measurement()

    rectificado = estudio["rectificado_induccion"]
    stock = rectificado["reserva_radial_nominal_mm"]
    stock_tol = rectificado["variacion_reserva_mm"]
    recentrado = rectificado["recentrado_max_mm"]
    retiro_min = stock - stock_tol - recentrado
    retiro_max = stock + stock_tol + recentrado
    require(abs(retiro_min - 0.15) < 1e-9, "Retirada mínima distinta de 0,15 mm")
    require(abs(retiro_max - 0.45) < 1e-9, "Retirada máxima distinta de 0,45 mm")

    delivery = fusion["ciguenal"]
    volume_cm3 = delivery["volumen_entrega_cm3"]
    mass_kg = volume_cm3 * RHO_ACERO / 1.0e6
    com_x = delivery["centro_masa_entrega_mm"][0]
    planes = estudio["equilibrado"]["planos_x_mm"]
    omega = 2.0 * math.pi * RPM_GRADO / 60.0
    e_mm = G_MM_S / omega
    u_total = mass_kg * 1000.0 * e_mm
    stored = calculos["dependencias_fusion"]["equilibrado"]["Utotal_g_mm"]
    require(abs(u_total - stored) < 1e-6, "Utotal no reproduce el cálculo vigente")
    span = planes[1] - planes[0]
    fraction_1 = (planes[1] - com_x) / span
    fraction_2 = (com_x - planes[0]) / span
    limits = [u_total * fraction_1, u_total * fraction_2]
    measured_max = [limit * (1.0 - U_FRACCION) for limit in limits]

    networks = fusion["aproximaciones_ciguenal"]["redes"]
    bores = []
    network_reports = []
    max_object_mm = 0.0
    min_object_mm = 1.0e9
    max_window_deg = 0.0
    worst_extent = 0.0
    for network in networks:
        holes = network["taladros"]
        require(len(holes) == 2, "Cada red tiene dos bocas")
        directions = [unit(hole["direccion_entrada"]) for hole in holes]
        cosine = abs(dot(directions[0], directions[1]))
        cosine = min(1.0, max(0.0, cosine))
        gamma = math.acos(cosine)
        node = network["nudo_mm"]
        samples = curve_samples(2.5, gamma)
        for s1, _s2 in samples:
            # Distancia al eje 1 es el radio por construcción; se prueba γ = 90°.
            require(math.isfinite(s1), "Intersección no finita")
        extents = []
        hole_reports = []
        for hole, direction in zip(holes, directions, strict=True):
            mouth = hole["boca_mm"]
            length_node = math.dist(mouth, node)
            axis_gap = line_distance(node, mouth, direction)
            require(axis_gap < 0.05, "El nudo no cae en el eje de la boca")
            stored_length = hole["longitud_desde_boca_entrega_mm"]
            require(
                abs(stored_length - (length_node + 5.0)) < 0.05,
                "La longitud archivada no es boca–nudo más 5 mm",
            )
            available = (5.0 - 0.20) - ANCHO_AXIAL_FILO_MM - 0.20
            points = curve_samples(2.525, gamma)
            s_values = [s1 for s1, _s2 in points]
            extent = max(abs(value) for value in s_values)
            analytical = axial_half_extent_mm(2.525, gamma)
            require(abs(extent - analytical) < 0.05, "Extensión axial incoherente")
            object_distances = [length_node + s1 for s1 in s_values]
            window = 2.0 * math.degrees(math.atan(2.525 / min(object_distances)))
            max_object_mm = max(max_object_mm, max(object_distances))
            min_object_mm = min(min_object_mm, min(object_distances))
            max_window_deg = max(max_window_deg, window)
            worst_extent = max(worst_extent, extent)
            extents.append(extent)
            hole_reports.append(
                {
                    "boca_mm": [r3(value) for value in mouth],
                    "longitud_boca_nudo_mm": r3(length_node),
                    "distancia_eje_nudo_mm": r4(axis_gap),
                    "extension_interseccion_mm": r3(extent),
                    "recorrido_util_pasado_el_nudo_mm": r3(available),
                    "cubre_con_esta_boca": extent <= available,
                    "objeto_min_mm": r3(min(object_distances)),
                    "objeto_max_mm": r3(max(object_distances)),
                    "ventana_angular_grados": r3(window),
                    "caras": hole["caras_exteriores_cruzadas_por_envolvente"],
                }
            )
        # Cada punto queda cubierto si alguna boca puede pasar su coordenada.
        available = (5.0 - 0.20) - ANCHO_AXIAL_FILO_MM - 0.20
        points = curve_samples(2.525, gamma, count=180)
        uncovered = [(s1, s2) for s1, s2 in points if s1 > available and s2 > available]
        both_cover = all(item["cubre_con_esta_boca"] for item in hole_reports)
        extent_min = axial_half_extent_mm(4.95 / 2.0, gamma)
        extent_max = axial_half_extent_mm(5.05 / 2.0, gamma)
        require(extent_max <= available, "Ø5,05 supera el recorrido útil")
        require(extent_min <= extent_max, "La semiextensión no crece con el diámetro")
        network_reports.append(
            {
                "red": network["red"],
                "angulo_entre_ejes_grados": r3(math.degrees(gamma)),
                "extension_max_mm": r3(max(extents)),
                "extension_ideal_mm": {
                    "en_diametro_4_95_mm": r3(extent_min),
                    "en_diametro_5_05_mm": r3(extent_max),
                },
                "cada_boca_cubre_la_curva_entera": both_cover,
                "puntos_no_cubiertos_por_ninguna_boca": len(uncovered),
                "esfera_comun_min_archivada_mm": r3(
                    network["radio_esfera_comun_min_mm"]
                ),
                "bocas": hole_reports,
            }
        )
        bores.extend(hole_reports)

    right_angle = curve_samples(2.5, math.pi / 2.0)
    require(
        max(abs(s1) for s1, _s2 in right_angle) < 2.55,
        "A 90° la extensión debe ser el radio",
    )
    require(
        all(
            item["puntos_no_cubiertos_por_ninguna_boca"] == 0
            for item in network_reports
        ),
        "La intersección entra en las dos puntas y el filo no la alcanza",
    )

    radius_min = 4.95 / 2.0
    radius_max = 5.05 / 2.0
    body_radius = CUERPO_OD_MM / 2.0
    entry_body = body_radius + EXCENTRICIDAD_ENTRADA_MM
    entry_edge = RADIO_FILO_LIBRE_MM - EXCENTRICIDAD_ENTRADA_MM
    require(entry_body <= radius_min - 0.05, "El cuerpo no entra en Ø4,95")
    require(entry_edge <= radius_min - 0.05, "El filo libre no entra excéntrico")
    gap_cuerpo_mm = radius_min - entry_body
    retraccion_mm = RADIO_FILO_LIBRE_MM - (radius_min - HOLGURA_FILO_APOYADO_MM)
    retraccion_mayor_mm = RADIO_FILO_LIBRE_MM - (
        radius_max - HOLGURA_FILO_APOYADO_MM
    )
    require(gap_cuerpo_mm > 0, "El cuerpo roza la pared en Ø4,95")
    require(
        retraccion_mm > retraccion_mayor_mm > 0,
        "La retracción de entrada no la gobierna Ø4,95",
    )
    breaks = {
        "en_diametro_min_mm": RADIO_FILO_LIBRE_MM - radius_min,
        "en_diametro_max_mm": RADIO_FILO_LIBRE_MM - radius_max,
    }
    require(0.10 <= breaks["en_diametro_max_mm"], "Rotura insuficiente en Ø5,05")
    require(breaks["en_diametro_min_mm"] <= 0.25, "Rotura excesiva en Ø4,95")
    force_n = KC_MPA * ESPESOR_CORTE_MM * ANCHO_CORTE_MM
    modulus = (ANCHO_CUCHILLA_MM * ESPESOR_CUCHILLA_MM**3 / 12.0) / (
        ESPESOR_CUCHILLA_MM / 2.0
    )
    stress = force_n * CANTO_MM / modulus
    require(stress <= TENSION_ADMISIBLE_MPA, "La cuchilla supera la tensión de estudio")
    require(FUERZA_MUELLE_LIBRE_N >= force_n, "El muelle no cubre el corte")

    tube_radius = TUBO_LAVADO_OD_MM / 2.0
    longest = max(item["longitud_boca_nudo_mm"] for item in bores)
    lateral = longest * math.tan(math.radians(0.1)) + 0.05
    inscribed = min(
        network["radio_esfera_comun_min_mm"]
        for network in fusion["aproximaciones_ciguenal"]["redes"]
    )
    require(tube_radius + lateral < inscribed, "El tubo de lavado no pasa el nudo")
    bore_area_m2 = math.pi * (0.00495**2) / 4.0
    flow_m3_s = VELOCIDAD_ARRASTRE_MS * bore_area_m2
    flow_l_min = flow_m3_s * 1000.0 * 60.0
    chip_diameter_m = 0.5e-3
    chip_mass = RHO_ACERO * math.pi * chip_diameter_m**3 / 6.0
    drag = (
        0.5
        * 1000.0
        * 0.5
        * VELOCIDAD_ARRASTRE_MS**2
        * math.pi
        * chip_diameter_m**2
        / 4.0
    )
    require(drag > chip_mass * 9.81, "2 m/s no arrastran una esfera de 0,5 mm")
    purga_s_red = 20
    secado_s_red = 10
    volumen_direccion_l = flow_l_min * (purga_s_red / 2.0) / 60.0
    annulus_mm2 = math.pi * (radius_min**2 - tube_radius**2)
    cone_h = radius_max / math.tan(math.radians(70.0))
    cone_mm3 = math.pi * radius_max**2 * cone_h / 3.0

    fov_deg = max(8.0, max_window_deg * MARGEN_CAMPO_VISION)
    pixel_mm = max_object_mm * math.tan(math.radians(fov_deg / FOCAL_PIXELES))
    pixels_on_defect = DEFECTO_SILUETA_MM / pixel_mm
    require(
        pixels_on_defect >= PIXELES_MINIMOS_DEFECTO,
        "La óptica pedida no resuelve 0,15 mm",
    )
    radial_gap_vj3 = (4.95 - 2.2) / 2.0

    recipe = choose_recipe(K_W_MK, CP_J_KGK, FRECUENCIA_HZ)
    require(recipe is not None, "Ningún flujo cumple la ventana térmica")
    sensitivity = []
    for frequency in FRECUENCIAS_SENSIBILIDAD_HZ:
        for conductivity, capacity in (
            (K_W_MK, CP_J_KGK),
            (25.0, 700.0),
            (40.0, 500.0),
        ):
            found = choose_recipe(conductivity, capacity, frequency)
            sensitivity.append(
                {
                    "frecuencia_kHz": frequency / 1000.0,
                    "k_W_mK": conductivity,
                    "cp_J_kgK": capacity,
                    "hay_receta": found is not None,
                    "tiempo_s": None if found is None else r3(found["tiempo_s"]),
                    "flujo_MW_m2": None
                    if found is None
                    else r3(found["flujo_equivalente_MW_m2"]),
                    "profundidad_mm": None
                    if found is None
                    else r3(found["profundidad_austenizada_mm"]),
                }
            )
    require(
        any(item["hay_receta"] for item in sensitivity),
        "La ventana térmica no sobrevive ninguna variante",
    )

    cylinders = []
    for measurement in mediciones["identificacion_geometrica_2026_10_28"]["mediciones"]:
        archivo = measurement.get("archivo", "")
        cuerpo = measurement.get("cuerpo", "")
        if archivo.endswith("ciguenal-estudio.f3d") and "P-CIG-5-C" in cuerpo:
            cylinders = measurement["cilindros"]
    journals = merge_journals(cylinders)
    require(len(journals) == 9, "Se esperaban cinco apoyos y cuatro muñequillas")
    for journal in journals:
        full_area = math.pi * journal["diametro_nominal_mm"] * journal["ancho_mm"]
        journal["deficit_area_mm2"] = r3(full_area - journal["area_mm2"])
        journal["diametro_pre_rectificado_mm"] = r3(
            journal["diametro_nominal_mm"] + 2.0 * stock
        )
        rise = jaeger_rise_k(
            ENERGIA_ESPECIFICA_J_MM3,
            PARTICION_CALOR,
            journal["diametro_pre_rectificado_mm"],
            AVANCE_RADIAL_PARTIDA_MM_REV,
            PIEZA_VELOCIDAD_MS,
            MUELA_DIAMETRO_MM,
            K_W_MK,
            CP_J_KGK,
        )
        feed = AVANCE_RADIAL_PARTIDA_MM_REV
        while rise > ALZA_TEMPERATURA_MAX_K and feed > 0.0005:
            feed *= 0.8
            rise = jaeger_rise_k(
                ENERGIA_ESPECIFICA_J_MM3,
                PARTICION_CALOR,
                journal["diametro_pre_rectificado_mm"],
                feed,
                PIEZA_VELOCIDAD_MS,
                MUELA_DIAMETRO_MM,
                K_W_MK,
                CP_J_KGK,
            )
        revolutions = PIEZA_VELOCIDAD_MS / (
            math.pi * journal["diametro_pre_rectificado_mm"] / 1000.0
        )
        rough_revs = (stock - 0.05) / feed
        finish_feed = min(feed, 0.001)
        finish_revs = 0.05 / finish_feed
        spark_revs = 8.0
        time_s = (rough_revs + finish_revs + spark_revs) / revolutions
        area = (
            math.pi
            * journal["diametro_pre_rectificado_mm"]
            * journal["ancho_mm"]
            / 1.0e6
        )
        power_kw = recipe["flujo_equivalente_MW_m2"] * area * 1000.0
        journal.update(
            {
                "avance_desbaste_mm_rev": r4(feed),
                "alza_calculada_K": r3(rise),
                "tiempo_rectificado_s": r3(time_s),
                "potencia_termica_induccion_kW": r3(power_kw),
                "tiempo_calor_s": r3(recipe["tiempo_s"]),
            }
        )
    grind_time = sum(item["tiempo_rectificado_s"] for item in journals)
    heat_time = len(journals) * recipe["tiempo_s"]
    index_time = len(journals) * 20.0
    crank_box = None
    for design in mediciones["disenos"]:
        if not str(design.get("archivo", "")).replace("\\", "/").endswith(
            "ciguenal-estudio.f3d"
        ):
            continue
        for body in design["cuerpos"]:
            if "P-CIG-5-C" in body.get("cuerpo", ""):
                crank_box = body["caja_mm"]
    require(crank_box is not None, "Falta la caja del cigüeñal de estudio")
    (x0, y0, z0), (x1, y1, z1) = crank_box
    length_mm = x1 - x0
    pin_axes = {
        (journal["origen_mm"][1], journal["origen_mm"][2])
        for journal in journals
        if journal["familia"] == "munequilla"
    }
    swing_radius = max(
        math.hypot(y - axis_y, z - axis_z)
        for axis_y, axis_z in pin_axes
        for y in (y0, y1)
        for z in (z0, z1)
    )
    zones = pocket_capacity(
        fusion["aproximaciones_ciguenal"]["zonas_correccion_equilibrado"]
    )
    balance_planes = []
    for zone, limit, measured in zip(zones, limits, measured_max, strict=True):
        half_step = zone["paso_angular_grados"] / 2.0
        residual = limit * math.sin(math.radians(half_step))
        depth = PROFUNDIDAD_BOLSILLO_MM * limit / zone["correccion_min_g_mm"]
        increment = (PASO_PROFUNDIDAD_MM / PROFUNDIDAD_BOLSILLO_MM) * zone[
            "correccion_min_g_mm"
        ]
        require(
            zone["separacion_minima_fondos_mm"] > DIAMETRO_BOLSILLO_MM,
            "Bolsillos solapados",
        )
        require(zone["correccion_min_g_mm"] >= limit, "Un bolsillo no cubre el límite")
        require(residual <= measured, "La cuantización angular sale del máximo medido")
        require(depth <= PROFUNDIDAD_BOLSILLO_MM, "Profundidad sobre el máximo")
        balance_planes.append(
            {
                "plano_x_mm": zone["plano_x_mm"],
                "limite_g_mm": r3(limit),
                "maximo_medido_g_mm": r3(measured),
                "correccion_minima_de_un_bolsillo_g_mm": r3(
                    zone["correccion_min_g_mm"]
                ),
                "paso_grados": zone["paso_angular_grados"],
                "residual_de_cuantizacion_g_mm": r3(residual),
                "profundidad_para_el_limite_mm": r3(depth),
                "incremento_0_05mm_g_mm": r3(increment),
                "separacion_fondos_mm": r3(zone["separacion_minima_fondos_mm"]),
            }
        )

    # Barra uniforme como cota, no como modo del cigüeñal.
    length_m = (73.0 - (-659.7)) / 1000.0

    def bending_hz(diameter_mm):
        inertia = math.pi * (diameter_mm / 1000.0) ** 4 / 64.0
        mu = mass_kg / length_m
        return (
            (math.pi / length_m) ** 2
            * math.sqrt(2.1e11 * inertia / mu)
            / (2.0 * math.pi)
        )

    flush_one_way_s = 5.0
    cone_pulse_s = 3.0 * 2.0
    crank_wash_s = (
        30.0 + 2.0 * flush_one_way_s + 2.0 * cone_pulse_s + 20.0 + 4.0 * 10.0 + 90.0
    )
    head_axes = longitudes["ejes"]
    guide_volume_mm3 = sum(
        math.pi
        * (item["diametro_alojamiento_mm"] / 2.0) ** 2
        * item["longitud_alojamiento_mm"]
        for item in head_axes
    )
    head_envelope = fusion["culata"]["envolvente_mm"]
    head_size = [
        head_envelope[1][index] - head_envelope[0][index] for index in range(3)
    ]
    head_mass = fusion["culata"]["volumen_entrega_cm3"] * 2660.0 / 1.0e6
    crank_envelope = delivery["envolvente_mm"]
    crank_size = [
        crank_envelope[1][index] - crank_envelope[0][index] for index in range(3)
    ]
    band_mm = max(item["extension_max_mm"] for item in network_reports) * 2.0 + 1.0
    deburr_time = 8.0 * (band_mm / AVANCE_HELICE_MM_REV) / RPM_DESBARBADO * 60.0

    shortfall_rows = []
    for shortfall in (0.2, 0.3, 0.5):
        remaining = VENTANA_TERMICA_MM[0] - shortfall - retiro_max
        shortfall_rows.append(
            {
                "profundidad_de_partida_mm": VENTANA_TERMICA_MM[0],
                "base": "Suelo de la ventana térmica de estudio; sensibilidad conservadora, no profundidad de la receta.",
                "retraso_de_la_dureza_respecto_de_lo_austenizado_mm": shortfall,
                "d450_tras_retiro_max_mm": r3(remaining),
                "cumple_2mm": remaining >= 2.0,
            }
        )

    thermal_design = calcular(
        journals,
        r3(recipe["flujo_equivalente_MW_m2"]),
        r3(recipe["tiempo_s"]),
    )
    document = {
        "fecha": "2026-10-29",
        "papel": (
            "Diseño preliminar de estudio para desbarbado, inspección y "
            "evacuación de las cuatro redes, e inducción, rectificado, "
            "equilibrado y lavado. No es liberación de producción."
        ),
        "estado": "estudio_preliminar_con_comprobaciones_por_resolver",
        "liberacion_produccion": False,
        "como_recalcular": (
            "scripts/uv.ps1 run --locked python "
            "scripts/calcular_soluciones_procesos_posteriores.py"
        ),
        "no_adoptado": [
            "HEULE COFA-X: el archivo empieza en Ø5,0 mm y no publica el ángulo de estas bocas.",
            "CoroPlus ToolGuide, 2026-11-04, con F.8232-42CrMo4 P2.5.Z.HT y 311 HB de catálogo: pieza en rotación ofrece Hole in rotation component, Thread, External, Internal y Parting and Groove. No ofrece desbarbado, lavado ni inspección. 311 HB no es la dureza del lote y no se pidió Get results.",
            "HEULE CBD: desarrollo a medida sin diámetro, ángulo ni recorrido.",
            "VJ-3 de Ø2,2 mm: cabe, y el hueco radial centrado es menor que el enfoque publicado de 3 mm. No es el instrumento de aceptación.",
            "Flujo abrasivo y desbarbado térmico: los pasajes no cubren estas bocas y el medio o la seguridad quedan fuera de la parada.",
            "EcoCvelox: la envolvente publicada de 200 mm no contiene el cigüeñal.",
            "La FLEX 1.5 queda descartada porque es de camión, autobús y agricultura. Su mínimo de catálogo no es el ciclo. El amarre publicado de la JUCRANK y el ciclo LPW tampoco son recetas de estas piezas.",
            "La comunicación abierta no equivale a arista vista ni a residuo ausente.",
            "GH Induction y ROCHO QZCH150 no seleccionan máquina, potencia acoplada ni ciclo. 50–55 HRC no sustituye 54–58 HRC.",
            "Búsqueda web ordinaria del 2026-11-04, sin Exa. El cigüeñal de estudio es de coche. BAZ-2 y FAST-NG publican longitud hasta 0,7 m y masa hasta 30 kg: la masa cabe y la caja de 726,7 mm no. Esas páginas no publican giro. La FLEX 1.5 queda descartada: su página de producto es de camión, autobús y agricultura, y este cigüeñal es de coche. GH no publica la envolvente completa. ROCHO contiene longitud, giro y masa y publica 50–55 HRC. Ninguna ficha selecciona la máquina. La página de la Asociación de Fundición de Shandong, 2014-11-19, da para un cigüeñal de ejemplo en 42CrMo un PAG al 5–10 % y 0,45±0,05 MPa de presión de ducha. No publica temperatura de baño ni caudal volumétrico. El calor residual de 180–220 °C de esa tabla es autorevenido y no entra en el baño ni en R. THERMISOL QH18 del artículo de 34CrNi3MoA es aceite de temple y no se adopta. Una comparación de 2024 sobre polímero en 42CrMo4 no se abrió. El catálogo GlobalSpec del SMS Elotherm G-KWH no se abrió y no se copian sus cifras. La permanencia de ejemplo es de al menos 3600 s a temperatura, dentro de 150–180 °C en aire. R sigue sumando carga, calentamiento, esa permanencia, enfriamiento y descarga.",
            "CoroPlus, sesión posterior del 2026-11-04: ToolGuide en sandvik.coromant.cn redirigió al inicio de sesión y no renovó la ficha. En www.sandvik.coromant.com, misma fecha y sesión Helicoptero Apache sin empresa vinculada, sí renovó F.8232-42CrMo4 P2.5.Z.HT a 311 HB de catálogo. Rotación: agujero en componente rotativo, rosca, exterior, interior, tronzado y ranurado. No rotativo: agujero, rosca, superficie plana y escuadra, ranura, cavidad y superficie del perfil. No aparecen inducción, revenido, rectificado, desbarbado, lavado ni inspección. No se pidió Obtener resultados; el botón seguía deshabilitado en la tarea no rotativa. Tool Library, misma sesión, recorrió el catálogo de conjuntos hasta el final. Tres familias y doce grupos, y las cuentas cierran. Plaquita (14761): definición ISO (7956) y concepto específico (6805). Herramienta (25315): torneado (8365), broca (7933), fresa (5717), macho (2800), cartucho (331) y escariador (169). Elemento adaptador (5090): rotación simétrico (2263), unidades de sujeción y adaptadores estáticos (1985), pinza (572) y adaptador para mandrinar (270). No hay cuarta familia. La búsqueda devolvió cero resultados para rectificado, muela, inducción, revenido, desbarbado, lavado y equilibrado. CBN devolvió 617 productos: plaquita (592) y herramienta de torneado (25). La palabra temple devolvió 4336 productos de corte: plaquita (2455) y herramienta (1881, broca, fresa, torneado y macho), sin familia de tratamiento térmico. No se seleccionó herramienta ni conjunto.",
        ],
        "restricciones_duras": {
            "dureza_HRC": [54, 58],
            "d450_final_mm": 2.0,
            "reserva_radial_mm": [stock - stock_tol, stock + stock_tol],
            "retiro_local_mm": [retiro_min, retiro_max],
            "diametros_finales_mm": {
                "apoyos": [63.990, 64.000],
                "munequillas": [59.990, 60.000],
            },
            "forma": {
                "redondez_mm": 0.003,
                "cilindricidad_mm": 0.005,
                "excentricidad_mm": [43.98, 44.02],
                "fase_grados": 0.05,
                "Ra_um": 0.20,
            },
            "conductos_mm": [4.95, 5.05],
            "limpieza_mg": {"culata": 5, "ciguenal": 1},
            "radios": (
                "El rectificado en plongée termina en el llano cilíndrico "
                "medido y no entra en el acuerdo. Los 17 acuerdos del sólido "
                "de estudio miden 1,500 mm; ese radio no sale del filtro de "
                "cilindros."
            ),
            "capa_frente_a_retiro": shortfall_rows,
        },
        "desbarbado_inspeccion_evacuacion": {
            "estado": "receta_inicial_de_estudio",
            "liberado": False,
            "geometria_usada": (
                "Ejes nominales de P-CIG-5-C en estudio-fabricacion-fusion.json. "
                "La cobertura nominal no acredita detección ni eliminación "
                "de toda rebaba en las intersecciones."
            ),
            "paso_a_induccion": {
                "estado": "retenido_por_cobertura_de_inspeccion_no_demostrada",
                "redes": [1, 2, 3, 4],
                "controles_necesarios_no_suficientes": [
                    "Aristas e intersección observadas desde ambas bocas; calibre de boca y probeta vigente.",
                    "Volumen recogido por sentido, filtro y testigo de secado conforme al protocolo.",
                ],
                "limitacion": (
                    "Una rebaba adherida fuera de silueta o menor que la resolución "
                    "declarada puede permanecer aunque pasen esos controles. La "
                    "probeta caracteriza otra muestra y el filtro solo lo extraído. "
                    "Los casos de aplicación HEULE y XEBEC aportados no validan "
                    "estas redes ni su inspección."
                ),
                "condicion_para_levantar_retencion": (
                    "Definir y justificar un método de eliminación y comprobación "
                    "que cubra la arista completa de cada intersección, incluida "
                    "la rebaba adherida no visible en silueta, y la evacuación y "
                    "secado de las cuatro redes. Ese método no está establecido "
                    "en el estudio; no se exige ejecutar ensayos físicos para "
                    "documentar esta limitación."
                ),
                "consecuencia": (
                    "UT-CIG-DEB-01 sigue como propuesta, sin accesos auxiliares. "
                    "No se libera CIG-03 aunque los controles propuestos pasen. "
                    "El tiempo de banco excluye la resolución de esta retención; "
                    "la capacidad de ruta sigue condicionada. El límite de "
                    "limpieza final de 1 mg no es umbral de entrada a inducción."
                ),
            },
            "redes": network_reports,
            "medicion_nominal_2026_11_04": nominal,
            "herramienta_UT_CIG_DEB_01": {
                "cuerpo_mm": CUERPO_OD_MM,
                "excentricidad_de_entrada_mm": EXCENTRICIDAD_ENTRADA_MM,
                "radio_filo_libre_mm": RADIO_FILO_LIBRE_MM,
                "holgura_del_filo_cuando_el_talon_apoya_mm": HOLGURA_FILO_APOYADO_MM,
                "rotura_radial_mm": {key: r3(value) for key, value in breaks.items()},
                "por_que_no_marca_la_pared": (
                    "Si el talón apoya como pide el útil, el filo queda 0,05 mm "
                    "por dentro de la pared. Solo avanza al tope libre cuando "
                    "el talón pierde la pared en la intersección. El diámetro "
                    "de aceptación sigue siendo 4,95–5,05 mm."
                ),
                "fuerza_de_corte_N": r3(force_n),
                "tension_de_flexion_MPa": r3(stress),
                "muelle_en_el_tope_libre_N": FUERZA_MUELLE_LIBRE_N,
                "muelle": (
                    f"Muelle de fuerza constante {FUERZA_MUELLE_LIBRE_N:g} N "
                    f"desde el tope libre hasta {r3(retraccion_mm)} mm de "
                    "retracción. Es la condición pedida al útil: una rigidez "
                    "positiva aumentaría la fuerza por encima del único valor "
                    "conocido. Guía, rozamiento y apoyo del talón no están "
                    "definidos, así que esa cifra no es la fuerza de contacto. "
                    "No se calcula p = N/A: el área del talón no es una cota "
                    "del estudio y no se elige para aparentar un límite. El "
                    "calibre y la probeta, cuando se hagan, dirán si la pared "
                    "y el filo salen bien; no demuestran esa cadena de fuerza."
                ),
                "entrada_y_retirada": (
                    f"Antes de la boca el filo se retiene {r3(retraccion_mm)} mm "
                    f"por detrás del tope libre. Así queda {HOLGURA_FILO_APOYADO_MM:g} mm "
                    "dentro de la pared en Ø4,95 mm, y más holgura en Ø5,05 mm. "
                    f"En el lado excéntrico el cuerpo deja {r3(gap_cuerpo_mm)} mm "
                    "hasta esa pared. Al apoyar el talón, el filo permanece "
                    f"{HOLGURA_FILO_APOYADO_MM:g} mm dentro de la pared de ese "
                    "diámetro. En el cruce el talón pierde la pared, el muelle "
                    "lleva el filo al tope libre y corta al retroceder. Al "
                    "recuperar la pared, el filo vuelve a la holgura y sale sin "
                    "el tope libre. La carrera axial ya comprobada cubre la "
                    "semiextensión de las cuatro redes. Esta relación es la "
                    "geometría pedida al útil; no demuestra el mecanismo ni "
                    "un recorrido en pieza."
                ),
                "helice_mm_por_vuelta": AVANCE_HELICE_MM_REV,
                "rpm": RPM_DESBARBADO,
                "banda_axial_mm": r3(band_mm),
                "tiempo_de_las_ocho_bocas_s": r3(deburr_time),
                "kc_MPa": KC_MPA,
                "kc_es_hipotesis": True,
            },
            "bocas_exteriores": (
                "Chaflán con piloto de Ø4,70 mm y 6 mm de entrada, menor que "
                "la boca más corta. No llega a la intersección. Rotura de "
                "boca 0,10–0,40 mm. El piloto no es un tapón."
            ),
            "evacuacion": {
                "chorro": (
                    f"El conducto necesita {r3(flow_l_min)} L/min para sostener "
                    "2 m/s en Ø4,95 mm. La boquilla no obtura la boca y la otra "
                    f"queda abierta. Cada sentido dura {purga_s_red / 2:g} s. "
                    f"Se acepta si en la boca de salida se recogen al menos "
                    f"{r3(volumen_direccion_l)} L en ese tiempo. Un suministro "
                    "mayor no sustituye ese volumen. La esfera de 0,5 mm sigue "
                    "siendo el defecto libre de prueba, no una rebaba adherida."
                ),
                "secado": (
                    f"Tras el líquido, aire filtrado seco {secado_s_red / 2:g} s "
                    f"por sentido. En esos {secado_s_red / 2:g} s, un papel seco en la boca "
                    "de salida tiene que seguir seco y la óptica no puede ver "
                    "película. El fluido de los conductos es agua sin aditivo "
                    "que deje residuo al evaporar. Un filtro limpio no seca."
                ),
                "cono": (
                    f"Tubo rígido de Ø{TUBO_LAVADO_OD_MM} mm hasta el tramo "
                    f"cilíndrico. El cono analítico de Ø5,05 mm mide {r3(cone_h)} mm "
                    f"y {r3(cone_mm3)} mm³, y no es una cara medida. En el apoyo de "
                    f"la red 1 la cara cónica nominal mide "
                    f"{nominal['cono_apoyo_red_1_mm']:.3f} mm y esa cifra fija la parada "
                    "del tubo solo en esa boca. Tres pulsos de 2 s por boca."
                ),
                "holgura_del_tubo_mm": r3(inscribed - tube_radius - lateral),
                "seccion_anular_mm2": r3(annulus_mm2),
                "arrastre": (
                    "Una esfera de acero de 0,5 mm tiene resistencia mayor que "
                    "su peso a 2 m/s. Es el defecto de prueba, no una rebaba medida."
                ),
                "filtro": (
                    f"Toda partícula metálica ≥ {PARTICULA_FILTRO_MM} mm en el "
                    "filtro, vista a 20 aumentos fuera de la pieza, retiene la red."
                ),
            },
            "inspeccion": {
                "instrumento": (
                    "Óptica rígida de visión frontal, Ø ≤ 2,0 mm, apoyada en la "
                    "boca. No se articula: el conducto es recto y el objeto está "
                    "decenas de milímetros por delante."
                ),
                "por_que_no_es_la_VJ3": (
                    f"Centrada, una sonda de Ø2,2 mm deja {r3(radial_gap_vj3)} mm "
                    "hasta la pared, por debajo del enfoque publicado de 3 mm. "
                    "Ese hueco no es la distancia al objeto de esta óptica."
                ),
                "campo_grados": r3(fov_deg),
                "cubre_la_ventana_mayor": True,
                "pixeles_en_el_campo": FOCAL_PIXELES,
                "objeto_minimo_mm": r3(min_object_mm),
                "objeto_maximo_mm": r3(max_object_mm),
                "enfoque_pedido_mm": [r3(min_object_mm - 2.0), r3(max_object_mm + 2.0)],
                "tamano_de_pixel_mm": r4(pixel_mm),
                "pixeles_en_0_15_mm": r3(pixels_on_defect),
                "aceptacion_optica": (
                    "Desde las dos bocas de cada red, una protrusión de 0,15 mm "
                    "hacia el hueco debe ocupar al menos cuatro píxeles de la "
                    "silueta. Eso es resolución geométrica si el contraste existe. "
                    "Por debajo de 0,15 mm, la textura de la pared y una rebaba "
                    "adherida que no entre en la silueta no se dan por detectadas. "
                    "La probeta es otra muestra y el filtro recoge lo extraído: "
                    "ninguno detecta esa rebaba en la pieza."
                ),
                "probeta": (
                    "Al preparar cada cuchilla, y otra vez si el husillo alcanza "
                    f"{r4(2.0 * force_n * 0.0025)} N·m, se seccionan probetas de "
                    "75,342°, 83,509° y 87,441° con una entalla de 0,15 mm y otra "
                    "menor. A 20 aumentos, la rotura queda entre 0,05 y 0,25 mm, "
                    "sin grieta ni marca que saque el conducto de Ø4,95–5,05 mm. "
                    "La entalla de 0,15 mm tiene que verse en la óptica; la menor "
                    "se registra como no aceptada por silueta. La probeta no "
                    "sustituye la silueta ni el filtro de esa pieza, ni detecta "
                    "una rebaba adherida que no entre en su silueta. El disparo "
                    "de par anula la pasada."
                ),
                "par_de_husillo_Nm": r4(force_n * 0.0025),
                "umbral_de_parada_Nm": r4(2.0 * force_n * 0.0025),
            },
            "secuencia": [
                "Redes 1 a 4, después del segundo taladro de cada una.",
                "Chaflán de las dos bocas con el piloto corto.",
                "Pasada helicoidal interior desde cada boca, talón apoyado, corte al retroceder.",
                "Chorro en los dos sentidos y pulsos del tubo en los dos conos.",
                "Filtro, silueta desde las dos bocas y aire hasta el testigo seco.",
                "Si fallan la silueta, el filtro, el calibre, el volumen recogido, el testigo de secado o la probeta vigente, la pieza no entra en inducción.",
                "Aunque pasen, mantener la retención descrita en paso_a_induccion hasta justificar la cobertura de rebabas adheridas en las cuatro intersecciones.",
            ],
            "calibre_de_boca": "Después del desbarbado, Ø4,95–5,05 mm en cada boca.",
            "tiempos_anadidos_s": {
                "rotura_exterior": 8 * 5,
                "pulsos_cono": 8 * 6,
                "purga_bidireccional": 4 * purga_s_red,
                "secado_aire": 4 * secado_s_red,
            },
        },
        "bano_horno": thermal_design,
        "induccion": {
            "estado": "receta_inicial_de_estudio",
            "liberado": False,
            "entrada": "Conductos comprobados y secos. 42CrMo4 forjado recibido +QT. 270–320 HBW es hipótesis previa, no dureza de lote.",
            "zonas": journals,
            "modelo": {
                "que_es": (
                    "Pared plana del llano, fuente volumétrica con profundidad "
                    "de piel. μr pasa de 40 a 1 al superar 770 °C. No cubre "
                    "el acuerdo, la boca ni el calor acumulado del muñón "
                    "vecino. No es d450 ni HRC."
                ),
                "hipotesis": {
                    "k_W_mK": K_W_MK,
                    "cp_J_kgK": CP_J_KGK,
                    "rho_kg_m3": RHO_ACERO,
                    "resistividad_ohm_m": RESISTIVIDAD_OHM_M,
                    "austenizar_C": T_AUSTENIZAR_C,
                    "superficie_max_C": T_SUPERFICIE_MAX_C,
                    "nucleo_6mm_max_C": T_NUCLEO_MAX_C,
                },
                "frecuencia_kHz": FRECUENCIA_HZ / 1000.0,
                "piel_fria_mm": r3(skin_depth_mm(FRECUENCIA_HZ, MU_R_FRIO)),
                "piel_caliente_mm": r3(skin_depth_mm(FRECUENCIA_HZ, MU_R_CALIENTE)),
                "receta": {
                    "flujo_MW_m2": r3(recipe["flujo_equivalente_MW_m2"]),
                    "tiempo_s": r3(recipe["tiempo_s"]),
                    "superficie_C": r3(recipe["superficie_C"]),
                    "nucleo_6mm_C": r3(recipe["nucleo_6mm_C"]),
                    "profundidad_austenizada_mm": r3(
                        recipe["profundidad_austenizada_mm"]
                    ),
                },
                "sensibilidad": sensitivity,
            },
            "util": {
                "inductores": (
                    "Media caña por familia. Diámetro interior de estudio: "
                    "diámetro previo más 3 mm de entrehierro, 1,5 mm por lado."
                ),
                "apoyos_mm": {
                    "apoyo": r3(64.0 + 2.0 * stock + 3.0),
                    "munequilla": r3(60.0 + 2.0 * stock + 3.0),
                },
                "giro_rpm": 60,
                "eje": (
                    "El eje de giro es el del muñón que se trata. En muñequillas "
                    "el descentrado de estudio es 44 mm. El tope axial es la cara "
                    "de brida. No se apoya el muñón que está al rojo."
                ),
                "temple": (
                    "Polímero en agua, inicio antes de 0,5 s tras cortar la "
                    "potencia. Este cigüeñal no tiene ficha de baño. La página "
                    "de la Asociación de Fundición de Shandong, "
                    "«发动机曲轴感应淬火工艺», 2014-11-19, "
                    "https://www.foundry-sd.com/jishuluntandetail/6245255.html , "
                    "publica para un cigüeñal de ejemplo en 42CrMo, como tabla "
                    "de referencia, PAG al 5–10 % y presión de ducha "
                    "0,45±0,05 MPa. Esa concentración y esa presión quedan "
                    "como hipótesis de estudio. El manual UCON, p. 22, tabla 11, "
                    "recomienda en general menos de 20 psig (0,138 MPa) para "
                    "ducha abierta y más de 40 psig para sumergida, con variación "
                    "según diseño. No son condiciones intercambiables ni "
                    "demuestran equivalencia con este ejemplo. UCON A se usa "
                    "solo como referencia de propiedades al 10 % vol, no como "
                    "fluido adoptado a 0,40–0,50 MPa. La tabla del ejemplo no publica "
                    "temperatura de baño ni caudal en L/min. El bloque "
                    "bano_horno calcula el dimensionamiento con consigna "
                    f"{thermal_design['bano']['consigna_C']:g} °C. La ventana "
                    f"{thermal_design['bano']['banda_entrada_C'][0]:g}–"
                    f"{thermal_design['bano']['banda_entrada_C'][1]:g} °C "
                    "dimensiona el tanque y no autoriza el arranque. El bloque "
                    "de nueve zonas inicia como máximo a "
                    + f"{thermal_design['bano']['balance_dinamico_tanque']['temperatura_max_inicio_bloque_C']:.1f}".replace(".", ",")
                    + " °C, con retorno medio de diseño hasta "
                    f"{thermal_design['bano']['retorno_medio_10s_max_C']:g} °C, "
                    "dentro de los 25–40 °C recomendados para PAG por FUCHS. El "
                    "caudal térmico de diseño es "
                    f"{thermal_design['bano']['caudal_termico_de_diseno_L_min']:g} "
                    "L/min por muñón activo, calculado desde la energía de "
                    "inducción con margen del 25 %, no desde la presión. "
                    "Las propiedades mínimas del fluido son requisitos de "
                    "diseño declarados, no una ficha de mezcla certificada. "
                    "Ese caudal no demuestra la severidad del temple; "
                    "distribución de ducha y h(T) siguen por cualificar. "
                    "Se conservan los 9×10 s de temple y los 180 s de "
                    "enfriamiento. Los 100±10 kW, 7–12 s de calor y 4–8 s "
                    "de ducha de la misma tabla no sustituyen 10 kHz, "
                    "3,587 MW/m² ni 13,102 s. Shi et al., Front. Mater. 10 "
                    "(2023) 1240087, usan THERMISOL QH18 a 25 °C y 12 % en "
                    "una probeta en H de 34CrNi3MoA; la serie QH de Fuchs es "
                    "aceite de temple y no se adopta. Una comparación de 2024 "
                    "sobre polímero en 42CrMo4 no se abrió. ROCHO lista agua, "
                    "aceite, sal o álcali y una alarma de agua a 40 °C. Este "
                    "trabajo no ejecuta la probeta física."
                ),
                "revenido": (
                    "Salir en 54–58 HRC no omite el revenido. R es carga, "
                    "calentamiento, permanencia, enfriamiento y descarga. "
                    "La ficha Ovako del 42CrMo4, revisada el 2026-11-02, "
                    "recomienda tras la inducción un alivio a 150–180 °C en "
                    "aire y no publica permanencia. Gregory Fett, Gear "
                    "Solutions, 2026-07-14, "
                    "https://gearsolutions.com/features/tempering-of-induction-hardened-components/ , "
                    "escribe que el revenido de piezas de inducción se hace "
                    "normalmente entre 138 y 232 °C, que 177 °C es la "
                    "temperatura más usada y que el tiempo suele ser de "
                    "aproximadamente 1 h o más a temperatura. La permanencia "
                    "de estudio queda en al menos 3600 s dentro de la banda "
                    "Ovako. Se elige aire a 177±3 °C, pieza a 160 °C para "
                    "arrancar la permanencia y enfriamiento hasta 50 °C como "
                    "fin de proceso, sin afirmar seguridad de contacto manual. "
                    "El bloque bano_horno calcula calentamiento y enfriamiento "
                    "por convección forzada con masa y área reales, aire de "
                    "5 m/s y condiciones y márgenes explícitos. R de estudio "
                    f"resulta {thermal_design['horno']['R_estudio_s']:.3f} s; "
                    "no es un ciclo medido ni se transfiere a planta. El "
                    "reloj de la hora empieza tras alcanzar 160 °C, no desde "
                    "la carga. R = 0 no libera el "
                    "ciclo. 7200 s sería solo la hipótesis de 2 h y no se "
                    "adopta. La tabla del cigüeñal de ejemplo pone 180–220 °C "
                    "de calor residual para autorevenido y pide revenir antes "
                    "de 4–8 h; eso no es la permanencia ni se suma a R."
                ),
            },
            "controles": {
                "probeta": (
                    "Este trabajo es teórico y no ejecuta la probeta. La "
                    "definición de aceptación sigue siendo la misma: mismo "
                    "diámetro y la misma reserva. Tres HRC y un perfil "
                    "hasta el cruce de 450 HV, antes y después de rectificar "
                    "la retirada extrema de la probeta. Ese cruce y los 2,0 mm "
                    "son el límite del estudio. La magnitud de inducción en "
                    "UNE-EN ISO 18203:2022 es la profundidad de endurecimiento "
                    "superficial, leída en la curva de dureza sobre una sección "
                    "normal a la superficie. Su tabla, solo en HV, recomienda "
                    "450 HV cuando la dureza superficial mínima es 550–575 HV. "
                    "EN ISO 18203:2026 sustituye a EN ISO 18203:2022 y avisa de "
                    "que su tabla no convierte durezas. Para una dureza "
                    "superficial mínima de 54 HRC recomienda 475 HV; 450 HV es "
                    "la fila de 53 HRC. La adopción nacional de 2026 sigue como "
                    "PNE-EN ISO 18203. No se adopta 475 HV ni se archiva el PDF."
                ),
                "pieza": (
                    "No se hace un HRC en el llano: la huella es incompatible "
                    "con Ra ≤ 0,20 µm y con la redondez. Cada pieza conserva "
                    "la identidad de receta y la retirada medida. La dureza de "
                    "esa pieza no queda medida."
                ),
                "nucleo": (
                    "En la receta elegida el nudo de cálculo a 6 mm queda a "
                    "menos de 15 K del tope de 700 °C. Si una medición "
                    "posterior mostrara el núcleo reaustenizado, se ensaya "
                    "mayor flujo y menor tiempo, "
                    "respetando el tope superficial de 1050 °C; no se extrapola sin recalcular."
                ),
                "distorsion": (
                    "Tras el temple, la retirada necesaria para limpiar el "
                    "muñón tiene que seguir dentro de 0,15–0,45 mm. Si no, "
                    "se retiene antes de rectificar."
                ),
            },
            "tiempo_preliminar_s": {
                "calor": r3(heat_time),
                "indexado_20s_por_munon": index_time,
                "total_sin_revenido_ni_manipulacion": r3(heat_time + index_time),
                "limite": (
                    "El tiempo es el calculado. La FLEX 1.5 queda descartada "
                    "y su mínimo de catálogo no es este ciclo."
                ),
            },
            "envolvente_publicada_de_referencia": (
                "El cigüeñal de estudio es de coche. "
                "https://mafade.alfing.de/en/products/hardening-machines/"
                "induction-hardening-machines-for-crankshafts/"
                "hardening-machine-for-automotive-crankshafts-baz-2-and-fast-ng , "
                "leída el 2026-11-04, publica para BAZ-2 y FAST-NG longitud "
                "hasta 0,7 m y masa hasta 30 kg. "
                f"La caja archivada del cuerpo de estudio mide {r3(length_mm)} mm "
                f"y la masa nominal es {r3(mass_kg)} kg. La masa cabe en 30 kg "
                "y la longitud sale de 700 mm. Esas dos páginas no publican "
                "giro. Alrededor de los ejes de muñequilla, en y = 0 y z = "
                "±44 mm, la esquina de esa caja queda "
                f"a {r3(swing_radius)} mm, diámetro {r3(2.0 * swing_radius)} mm. "
                "La caja contiene el sólido. Platos, inductor y ducha quedan "
                "fuera. La FLEX 1.5 queda descartada: su página de producto "
                "la presenta para camión, autobús y agricultura. No aporta "
                "envolvente, ciclo ni potencia de esta pieza. ROCHO QZCH150 "
                "contiene longitud, giro y masa, publica 50–55 HRC y no tiene "
                "frecuencia. GH publica unos 10 kHz y 100–400 kW instalados "
                "y no publica la envolvente completa. Ninguna ficha selecciona "
                "la máquina ni el ciclo. La potencia de zona no es la potencia "
                "del convertidor."
            ),
            "geometria_de_zona": {
                "procedencia": (
                    "Importación temporal de data/cad/estudio/ciguenal-estudio.f3d "
                    "el 2026-11-04 mediante Fusion MCP, sin guardar ni exportar. "
                    "Cuerpo P-CIG-5-C estudio: nudos interiores y puntas 140 grados, "
                    "176 caras y 3552030,853 mm³. close(False). Los índices de "
                    "esa importación no se conservan."
                ),
                "acuerdos": (
                    "17 toros entre llano y hombro, radio 1,500 mm y extensión "
                    "axial 1,500 mm."
                ),
                "radio_1_2_mm": (
                    "El r_menor de 1,2 mm en "
                    "geometria-montaje-excentrico-fusion.json, "
                    "enlaces_H4_toro_inferior, es el collar de mecanizado H4 "
                    "de la muñequilla M1. No es el acuerdo del sólido de estudio."
                ),
                "cono_ultimo_apoyo": (
                    "De X = −78 a −76 mm, de Ø64 a Ø60 mm, semiángulo 45°. "
                    "No hay segundo toro. El hombro plano de ese apoyo está "
                    "solo en X = −144 mm."
                ),
                "bocas_arista_x_mm": [
                    {"llano_x_mm": [-636.5, -567.5], "hombros_x_mm": [-638.0, -566.0], "arista_x_mm": None},
                    {"llano_x_mm": [-545.0, -507.0], "hombros_x_mm": [-546.5, -505.5], "arista_x_mm": [-529.535, -522.448]},
                    {"llano_x_mm": [-484.5, -453.5], "hombros_x_mm": [-486.0, -452.0], "arista_x_mm": [-471.640, -466.362]},
                    {"llano_x_mm": [-431.0, -393.0], "hombros_x_mm": [-432.5, -391.5], "arista_x_mm": [-415.279, -408.711]},
                    {"llano_x_mm": [-370.5, -339.5], "hombros_x_mm": [-372.0, -338.0], "arista_x_mm": [-358.483, -351.573]},
                    {"llano_x_mm": [-317.0, -279.0], "hombros_x_mm": [-318.5, -277.5], "arista_x_mm": [-301.535, -294.448]},
                    {"llano_x_mm": [-256.5, -225.5], "hombros_x_mm": [-258.0, -224.0], "arista_x_mm": [-243.640, -238.362]},
                    {"llano_x_mm": [-203.0, -165.0], "hombros_x_mm": [-204.5, -163.5], "arista_x_mm": [-187.535, -180.448]},
                    {"llano_x_mm": [-142.5, -78.0], "hombros_x_mm": [-144.0], "arista_x_mm": [-116.214, -109.017]},
                ],
                "limite": (
                    "Cada arista_x_mm es la caja axial de la arista compartida "
                    "con un cilindro de Ø5,000 mm. No es distancia mínima ni "
                    "espesor de pared. El primer apoyo no comparte arista con "
                    "un conducto de ese diámetro."
                ),
            },
        },
        "rectificado": {
            "estado": "receta_inicial_de_estudio",
            "liberado": False,
            "entrada": "Inducción retenida hasta que la retirada prevista quepa en 0,15–0,45 mm.",
            "muela": {
                "especificacion": "CBN vitrificado, Ø650 mm, ancho igual al llano del muñón, velocidad 45 m/s.",
                "no_es": "No es una muela identificada en el folleto JUCRANK.",
                "acuerdo": (
                    "El plongée no invade el acuerdo. En el sólido de estudio "
                    "los 17 acuerdos entre llano y hombro miden 1,500 mm de "
                    "radio. El radio 1,2 mm es el toro inferior del collar H4 "
                    "de la muñequilla M1 en el montaje excéntrico. El extremo "
                    "positivo del último apoyo es un cono de Ø64 a Ø60 mm, "
                    "no un segundo acuerdo."
                ),
            },
            "condiciones": {
                "velocidad_de_pieza_m_s": PIEZA_VELOCIDAD_MS,
                "avance_de_partida_mm_rev": AVANCE_RADIAL_PARTIDA_MM_REV,
                "alza_maxima_de_estudio_K": ALZA_TEMPERATURA_MAX_K,
                "energia_especifica_J_mm3": ENERGIA_ESPECIFICA_J_MM3,
                "particion_al_trabajo": PARTICION_CALOR,
                "coeficiente_de_fuente_triangular": COEFICIENTE_JAEGER,
                "ambas_cifras_sin_pagina_archivada": True,
            },
            "tiempo_de_los_nueve_munones_s": r3(grind_time),
            "aceptacion": (
                "Diámetros, redondez, cilindricidad, excentricidad, fase, "
                "Ra ≤ 0,20 µm y d450 final ≥ 2,0 mm en la probeta rectificada "
                "con la misma retirada. La alza calculada no demuestra que no "
                "haya quemado: la definición incluye ataque metalográfico "
                "binario en la probeta, además del perfil de dureza. Este "
                "trabajo no ejecuta esa probeta; si una medición posterior "
                "mostrara daños se revisa el proceso."
            ),
            "d450_si_la_profundidad_termica_fuera_la_capa": {
                "aviso": (
                    "La profundidad austenizada no es d450. La tabla resta "
                    "un retraso de dureza hipotético desde el suelo de la ventana "
                    "térmica (2,8 mm); el margen siguiente parte del objetivo de 3,2 mm."
                ),
                "filas": shortfall_rows,
                "objetivo_termico_mm": PROFUNDIDAD_TERMICA_OBJETIVO_MM,
                "margen_con_retraso_0_3_y_retiro_0_45_mm": r3(
                    PROFUNDIDAD_TERMICA_OBJETIVO_MM - 0.3 - retiro_max
                ),
            },
        },
        "equilibrado": {
            "estado": "criterio_de_estudio_calculado",
            "alcance_planos": "Cribado histórico de capacidad de bolsillos Ø8 mm. Los volúmenes proceden de ese CAD y no se reinterpretan como Ø7,4 mm. La corrección adoptada de cuatro bolsillos Ø7,4 × 4 mm y sus residuales están en data/fabricacion/equilibrado-estudio.json.",
            "liberado": False,
            "rotor": "Desnudo, rígido como hipótesis, sin accesorios ni masas bob.",
            "masa_nominal_kg": r4(mass_kg),
            "no_es_masa_medida": True,
            "Utotal_g_mm": r3(u_total),
            "planos": balance_planes,
            "correccion": (
                "El tensor nominal exige corregir ambos planos; la solución geométrica "
                "posterior está en data/fabricacion/equilibrado-estudio.json. "
                "No extrapolar su residual al rotor físico: medir, corregir y medir de nuevo."
            ),
            "medida": {
                "rpm": RPM_MEDIDA_EQUILIBRADO,
                "comparacion": (
                    "El límite está calculado a 6000 min⁻¹. Para un rotor "
                    "rígido el desequilibrio en g·mm no depende de la velocidad "
                    "de medida. La barra uniforme no demuestra ese modo."
                ),
                "frecuencia_de_barra_uniforme_Hz": {
                    "diametro_64_mm": r3(bending_hz(64)),
                    "diametro_40_mm": r3(bending_hz(40)),
                    "diametro_30_mm": r3(bending_hz(30)),
                },
                "liberacion_de_produccion": (
                    "Medir a 800 y a 1200 min⁻¹. Si el vector cambia por encima "
                    "de la U de medida, la hipótesis rígida no sirve."
                ),
            },
            "especificacion_de_compra": (
                "Capacidad ≥ 40 kg, longitud útil ≥ 800 mm, apoyos en muñones "
                "rectificados, incertidumbre ≤ la U de estudio del plano "
                "más estrecho. No se atribuye esa incertidumbre a la CEMB. "
                "La longitud del ZBK200/TA sigue sin publicar."
            ),
        },
        "lavado": {
            "estado": "ciclo_preliminar_de_estudio",
            "liberado": False,
            "objetivo_sin_cambiar": {
                "culata_mg": 5,
                "ciguenal_mg": 1,
                "metal_um": 100,
                "otras_um": 200,
                "U_tamano_um": 10,
                "blanco": 0.10,
                "recuperacion": 0.90,
                "decaimiento": 0.10,
            },
            "ciguenal": {
                "envolvente_mm": [r3(value) for value in crank_size],
                "cuando": "Después del equilibrado y de cualquier viruta del bolsillo.",
                "amarre": (
                    "Brida y extremo, muñones al aire. Cuatro orientaciones de "
                    "drenaje. Copas de chorro que no entran en el conducto."
                ),
                "tiempos_s": {
                    "carga": 30,
                    "chorro_dos_sentidos_cuatro_redes_a_la_vez": 2 * flush_one_way_s,
                    "conos": 2 * cone_pulse_s,
                    "aclarado": 20,
                    "drenaje_cuatro_posiciones": 40,
                    "secado_80C": 90,
                    "residencia_de_una_pieza": r3(crank_wash_s),
                },
                "lote_de_seis": (
                    "Si las seis piezas se lavan en paralelo, la residencia "
                    f"sigue cerca de {r3(crank_wash_s)} s y no se convierte en "
                    "seis veces eso. El intervalo de planta de 240 s no sale "
                    "de este cálculo."
                ),
                "caja_LPW_960": (
                    "La página PowerJet archivada publica la cesta 960 de "
                    "1020 × 650 × 560 mm y no publica 250 kg. Seis cigüeñales "
                    "en dos pisos de tres, a paso de 180 mm, ocupan "
                    "540 × 360 × 733 mm y caben en esa cesta. No es el ciclo "
                    "ni el útil, y no demuestra el miligramo."
                ),
            },
            "culata": {
                "cuando": "Después del desbarbado accesible, pieza a pieza.",
                "masa_nominal_kg": r3(head_mass),
                "envolvente_mm": [r3(value) for value in head_size],
                "ecocflex_3L": (
                    "La pieza máxima publicada es 500 × 400 × 300 mm. La culata "
                    f"mide {r3(max(head_size))} mm en el eje mayor. No cabe en "
                    "esa pieza máxima. No es el recurso."
                ),
                "camara_funcional_mm": [700, 400, 250],
                "amarre": (
                    "Apoyos laterales, plano de junta libre y a 15° para que "
                    "las guías escurran."
                ),
                "guias": {
                    "n": len(head_axes),
                    "volumen_mm3": r3(guide_volume_mm3),
                    "nota": "El volumen de las ocho guías se renueva en menos de un segundo a 0,5 L/min. No dimensiona el ciclo.",
                },
                "tiempos_s": {
                    "carga": 30,
                    "asperjado": 40,
                    "guias_en_colector": 5,
                    "aclarado": 20,
                    "drenaje": 15,
                    "secado": 60,
                    "total": 170,
                },
                "pasos_no_identificados": "CUL-3, CUL-5 y CUL-6 siguen sin función. El ciclo no les asigna un diámetro.",
            },
            "prelavado": (
                "La evacuación anterior a la inducción es la parada de los "
                "conductos, no este lavado final. El objetivo de 1 mg no se "
                "usa como umbral de esa parada."
            ),
        },
        "afirmaciones_que_piden_soporte": [
            "k, cp, resistividad, μr y 880/770/1050/700 °C del modelo de inducción.",
            "kc = 3000 MPa y 700 MPa de tensión admisible de la cuchilla.",
            "50 J/mm³, partición 0,15 y coeficiente 1,13 del rectificado.",
            "bano_horno tiene temperatura y caudal térmico calculados. Falta cualificar las propiedades de la mezcla PAG y la transferencia local de la ducha; el balance de energía no acredita HRC ni d450.",
            "bano_horno calcula los cinco tramos de R con condiciones de diseño. La uniformidad del horno y los tiempos de manipulación no están medidos; no se adopta capacidad de planta.",
            "El bloque parametros-induccion-rectificado-ciguenal del registro de Gemini no tiene página archivada y no se usa.",
        ],
        "fuentes_abiertas_ademas_del_calculo": {
            "hawkeye_pro_microslim": (
                "Tabla Specifications: Ø1,85 mm, con tubo de espejo Ø2,13 mm, "
                "FOV 42°, DOV 0°, longitudes 3, 5 y 7 pulgadas. No publica el "
                "enfoque mínimo ni un DOV de 90°. No sustituye la óptica pedida."
            ),
            "emag_ecm": (
                "El párrafo de desbarbado ECM dice que, paralelizando piezas, "
                "el ciclo puede bajar de 10 s. No da cátodo, gap ni electrolito "
                "de estas bocas. No se adopta: un electrolito en los conos "
                "sería otro residuo antes de la inducción."
            ),
            "lpw_powerjet_de": (
                "Cestas 530, 670 y 960 con las medidas de arriba. Métodos de "
                "lavado y de secado como integración posible, no como receta."
            ),
            "ovako_42crmo4": (
                "https://steelnavigator.ovako.com/steel-grades/42crmo4/ , "
                "revisada el 2026-11-02. Tras la inducción, alivio a 150–180 °C "
                "en aire, sin permanencia. Dureza superficial mínima 53 HRC. "
                "Barra +QT de 40 a 100 mm: 270–320 HB. No es certificado del "
                "lote ni permanencia de R. La búsqueda no fue Exa."
            ),
            "gh_ciguenal": (
                "https://www.gh-ia.com/processes/hardening/steel-crankshafts . "
                "Unos 10 kHz para muñequillas y apoyos; potencia instalada "
                "100–400 kW. Revenido posterior sin temperatura ni tiempo. "
                "Los ciclos de 40,5 a 109 s son de sus instalaciones. No es Exa."
            ),
            "mafa_flex_15": (
                "https://mafade.alfing.de/en/products/hardening-machines/"
                "induction-hardening-machines-for-crankshafts/"
                "hardening-machine-for-truck-crankshafts-flex-15 , leída el "
                "2026-11-04. La página presenta la máquina para camión, "
                "autobús y agricultura. Queda descartada para este cigüeñal "
                "de coche. No aporta envolvente ni ciclo. No es Exa."
            ),
            "mafa_baz2_fast_ng": (
                "https://mafade.alfing.de/en/products/hardening-machines/"
                "induction-hardening-machines-for-crankshafts/"
                "hardening-machine-for-automotive-crankshafts-baz-2-and-fast-ng , "
                "leída el 2026-11-04. Máquinas de cigüeñal de automóvil. "
                "BAZ-2: longitud hasta 0,7 m, masa hasta 30 kg, ciclo superior "
                "a 60 s. FAST-NG: longitud hasta 0,7 m, 30 kg, ciclo inferior "
                "a 35 s. Ninguna de las dos publica giro. No es Exa."
            ),
            "ciguenal_ejemplo_42crmo": (
                "https://www.foundry-sd.com/jishuluntandetail/6245255.html , "
                "Asociación de Fundición de Shandong, 2014-11-19. Tabla de "
                "referencia para cigüeñal de 42CrMo: PAG 5–10 % y presión de "
                "ducha 0,45±0,05 MPa. Sin temperatura de baño ni caudal "
                "volumétrico. 180–220 °C es calor residual de autorevenido. "
                "Consulta original sin Exa; página reabierta con Exa el "
                "2026-11-04. No es este cigüeñal ni publica área de paso."
            ),
            "a3ts_polimero": (
                "https://en.a3ts.org/fiches-procedes/la-trempe-polymere , "
                "A3TS, Polymer quenching. Abierta con Exa el 2026-11-04. "
                "Orientación general de temperatura de baños acuosos; menciona "
                "PAG en inducción de cigüeñales, sin temperatura ni caudal de "
                "un caso de cigüeñal. Sus bandas generales no se adoptan."
            ),
            "ytc1_ciguenal_resumen": (
                "https://www.ppdoc.com/periodical/4782f321a30cd55d23de0030d38fa4ab.html , "
                "resumen sobre YTC-1 en inducción de cigüeñales de acero 45 de "
                "motores diésel serie 100. Abierto con Exa el 2026-11-04. "
                "Sin temperatura de baño ni caudal; no se consultó el artículo "
                "completo. No es una ficha de A3TS."
            ),
            "aq251_ciguenal_resumen": (
                "https://www.ppdoc.com/conference/b3967670996116fe32272e77641c726a.html , "
                "resumen sobre AQ251 en inducción de cigüeñales diésel grandes "
                "de 42CrMoA y 50CrMoA. Abierto con Exa el 2026-11-04. "
                "Sin temperatura de baño ni caudal; no se consultó el texto completo."
            ),
            "hengjin_ciguenal_pag": (
                "https://en.syheatking.com/products_details/20.html , Hengjin, "
                "máquina de temple de cigüeñales. Abierta con Exa el 2026-11-04. "
                "Circuito PAG con monitorización de temperatura, presión y "
                "caudal, sin valores de proceso. No selecciona máquina."
            ),
            "shenghua_medios_temple": (
                "https://www.lyshgs.com/home-news-fid-109-page-3.html , Luoyang "
                "Shenghua, preguntas sobre medios de temple. Abierta con Exa "
                "el 2026-11-04. Efectos cualitativos de temperatura, presión, "
                "caudal y concentración; ejemplo de rodillo corrugado. Sin "
                "temperatura ni caudal aplicables a un cigüeñal."
            ),
            "kadanik_ducha_polimero": (
                "https://doi.org/10.1515/htm-2021-0007 , Kadanik et al., "
                "Experimental Determination of Heat Transfer using a Polymer "
                "Solution Shower during Induction Hardening, HTM, 2021. "
                "Consultado con Exa el 2026-11-04. Estudio experimental de "
                "transferencia por ducha de polímero, no del cigüeñal. No se "
                "utilizan sus cifras en el cálculo de este baño."
            ),
            "fett_revenido_induccion": (
                "https://gearsolutions.com/features/tempering-of-induction-hardened-components/ , "
                "Gregory Fett, Gear Solutions, 2026-07-14. Revenido normal "
                "138–232 °C, 177 °C la temperatura más usada, tiempo de "
                "aproximadamente 1 h o más a temperatura. Consulta original "
                "sin Exa; página reabierta con Exa el 2026-11-04. No es "
                "42CrMo4 ni incluye tiempos de calentamiento/enfriamiento "
                "o coeficiente de horno para calcularlos."
            ),
            "west_yorkshire_12083": (
                "https://www.westyorkssteel.com/steel-specifications/werkstoff-standards/tool-steel-w-nr/1-2083/ , "
                "West Yorkshire Steel, 1.2083. Abierta con Exa el 2026-11-04. "
                "Alivio a 650 °C, permanencia según espesor y enfriamiento "
                "en horno hasta 500 °C, después al aire. Fuera de la banda "
                "150–180 °C; no aporta tiempos de subida y bajada ni "
                "coeficiente aplicable al alivio de este estudio."
            ),
            "rocho_qzch150": (
                "https://www.rochoinduction.com/products/induction-hardening-system/crankshaft-hardening-system.html . "
                "QZCH150: 150 kW, longitud 1500 mm, giro 50–400 mm, masa 300 kg, "
                "sin frecuencia numérica. Dureza comercial 50–55 HRC. Medios "
                "de temple: agua, aceite, sal o álcali. No es Exa. Contiene "
                "la caja y no selecciona la máquina: publica 50–55 HRC y no "
                "da frecuencia."
            ),
            "vj3": (
                "Sigue fuera. El registro de Gemini dice que el folleto tampoco "
                "trae radio de curvatura ni diámetro mínimo de articulación; "
                "este cálculo no reabre el PDF."
            ),
        },
        "decisiones_para_el_padre": [
            {
                "tema": "Acuerdo de los muñones",
                "decision_de_este_diseno": "El plongée no lo corta.",
                "opcion_si_hace_falta_rectificarlo": "El radio del sólido de estudio mide 1,500 mm. Reperfilar por debajo de ese radio. No cambia el diámetro ni la reserva.",
            },
            {
                "tema": "240 s de lavado de cigüeñal",
                "decision_de_este_diseno": (
                    f"No se cambia el intervalo ni el miligramo. La residencia "
                    f"calculada, carga incluida, es {r3(crank_wash_s)} s y cabe "
                    "en esos 240 s."
                ),
                "opcion": "Esos 240 s siguen siendo hipótesis de planta, no el ciclo medido.",
            },
            {
                "tema": "Bolsillos de equilibrado",
                "decision_de_este_diseno": "Corrección CAD adoptada: un bolsillo en el primer plano y tres en el segundo, todos Ø7,4 × 4 mm, según data/fabricacion/equilibrado-estudio.json. El cribado histórico Ø8 de equilibrado/planos no define esta corrección.",
                "texto_a_alinear": "El reparto escalar previo no autoriza la retirada. La solución geométrica de cuatro bolsillos y sus residuales son nominales; no sustituyen medir, corregir y volver a medir el rotor físico.",
            },
        ],
        "referencias": [
            "docs/diseno-fabricacion-estudio.md",
            "docs/rutas-fabricacion.md",
            "data/fabricacion/estudio-fabricacion.json",
            "data/fabricacion/decisiones-cierre-operaciones-2026-10-28.json",
            "data/fabricacion/ayuda-bloqueos-procesos-2026-10-29.json",
            FUSION,
            MEDICIONES,
            LONGITUDES,
            "data/fabricacion/fuentes/planificacion-procesos/desbarbado-conductos/cita-permitida-2026-10-28.json",
            COBERTURA,
            "data/emplazamiento/produccion-preliminar.json",
            "data/fabricacion/fuentes/planificacion-procesos/soluciones-procesos/hawkeye-pro-microslim.html",
            "data/fabricacion/fuentes/planificacion-procesos/soluciones-procesos/emag-ecm-deburring.html",
            "data/fabricacion/fuentes/planificacion-procesos/soluciones-procesos/lpw-powerjet-de.html",
        ],
        "huellas_sha256": {
            FUSION: fusion_sha,
            MEDICIONES: mediciones_sha,
            ESTUDIO: estudio_sha,
            CALCULOS: calculos_sha,
            LONGITUDES: longitudes_sha,
            PRODUCCION: produccion_sha,
            COBERTURA: cobertura_sha,
            CONDICIONES: digest(ROOT / CONDICIONES),
            GEOMETRIA: digest(ROOT / GEOMETRIA),
            "scripts/calcular_bano_horno.py": digest(
                ROOT / "scripts/calcular_bano_horno.py"
            ),
            "scripts/calcular_soluciones_procesos_posteriores.py": digest(
                Path(__file__)
            ),
        },
    }
    # La huella del script se cierra después de escribir si el archivo ya existe.
    # Se recalcula al final, con el script ya leído antes de mutar la salida.
    _datos_sqlite.save(OUT, document, ensure_ascii=False, indent=2, encoding="utf-8", suffix='\n')
    print(
        json.dumps(
            {
                "redes": len(network_reports),
                "extension_max_mm": r3(worst_extent),
                "pixel_mm": r4(pixel_mm),
                "rotura_mm": breaks,
                "tension_MPa": r3(stress),
                "induccion_s": r3(recipe["tiempo_s"]),
                "flujo_MW_m2": r3(recipe["flujo_equivalente_MW_m2"]),
                "rectificado_s": r3(grind_time),
                "lavado_ciguenal_s": r3(crank_wash_s),
                "U_g_mm": r3(u_total),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
