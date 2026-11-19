"""Barridos cinemáticos 2D para maniobras de acceso de estudio."""

import argparse
import math
from pathlib import Path

from shapely.geometry import Polygon, mapping
from shapely.ops import unary_union

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/emplazamiento/vehiculos-preliminares.json"
DEFAULT_OUTPUT = ROOT / "data/emplazamiento/resultados/maniobras-preliminares.json"
TRACTOR_KINGPIN_AHEAD_OF_REAR_AXLE_M = 0.375
TRACTOR_WIDTH_M = 2.5
TRACTOR_REAR_OVERHANG_M = 0.825
TRACTOR_NOSE_AHEAD_OF_REAR_AXLE_M = 4.865
SEMI_FRONT_OVERHANG_M = 1.7
SEMI_REAR_FROM_KINGPIN_M = 12.0
SEMI_AXLE_EQUIVALENT_M = 7.7
SEMI_WIDTH_M = 2.55
LINK_LENGTH_TO_REAR_HITCH_M = 8.76
LINK_FRONT_OVERHANG_M = 0.94
LINK_WIDTH_M = 2.55
DOLLY_EYE_TO_REAR_M = 5.085
DOLLY_EYE_TO_FIFTH_WHEEL_M = 3.5
DOLLY_WIDTH_M = 2.55


def unit(theta):
    """Devuelve el vector unitario de un rumbo en radianes."""
    return (math.cos(theta), math.sin(theta))


def normal(theta):
    """Devuelve la normal izquierda de un rumbo en radianes."""
    return (-math.sin(theta), math.cos(theta))


def dot(a, b):
    """Devuelve el producto escalar de dos vectores planos."""
    return a[0] * b[0] + a[1] * b[1]


def add(a, b):
    """Devuelve la suma de dos vectores planos."""
    return (a[0] + b[0], a[1] + b[1])


def scale(a, value):
    """Devuelve un vector plano multiplicado por un escalar."""
    return (a[0] * value, a[1] * value)


def wrap_angle(value):
    """Reduce un ángulo en radianes al intervalo (-pi, pi]."""
    return (value + math.pi) % (2 * math.pi) - math.pi


def make_vehicle(spec, link_axle_m=None, dolly_delta_m=None):
    """Devuelve la cadena cinemática y las cajas de los módulos de estudio."""
    common_semi = {
        "id": "semirremolque",
        "axle_m": SEMI_AXLE_EQUIVALENT_M,
        "rear_hitch_m": None,
        "front_m": SEMI_FRONT_OVERHANG_M,
        "rear_m": SEMI_REAR_FROM_KINGPIN_M,
        "width_m": SEMI_WIDTH_M,
        "axles_from_hitch_m": [6.39, 7.7, 9.01],
        "axle_tag": "fabricante",
    }
    tractor = {
        "id": "tractor",
        "front_m": TRACTOR_NOSE_AHEAD_OF_REAR_AXLE_M,
        "rear_m": TRACTOR_REAR_OVERHANG_M,
        "width_m": TRACTOR_WIDTH_M,
        "hitch_from_rear_axle_m": TRACTOR_KINGPIN_AHEAD_OF_REAR_AXLE_M,
    }
    if spec["geometria"] == "convencional":
        chain = [common_semi]
        variants = {"largo_kingpin_a_cola_m": 12.0}
    elif spec["geometria"] == "b_double":
        if link_axle_m is None:
            raise ValueError("El Link necesita un eje equivalente parametrizado")
        chain = [
            {
                "id": "link_fliegl",
                "axle_m": float(link_axle_m),
                "rear_hitch_m": LINK_LENGTH_TO_REAR_HITCH_M,
                "front_m": LINK_FRONT_OVERHANG_M,
                "rear_m": LINK_LENGTH_TO_REAR_HITCH_M,
                "width_m": LINK_WIDTH_M,
                "axles_from_hitch_m": None,
                "axle_tag": "hipotesis",
            },
            common_semi,
        ]
        variants = {
            "eje_equivalente_link_m": float(link_axle_m),
            "kingpin_a_quinta_rueda_link_m": LINK_LENGTH_TO_REAR_HITCH_M,
        }
    elif spec["geometria"] == "duo":
        if dolly_delta_m is None:
            raise ValueError("El dolly necesita una sensibilidad delta")
        chain = [
            {
                "id": "semirremolque_delantero_con_enganche",
                "axle_m": SEMI_AXLE_EQUIVALENT_M,
                "rear_hitch_m": SEMI_REAR_FROM_KINGPIN_M,
                "front_m": SEMI_FRONT_OVERHANG_M,
                "rear_m": SEMI_REAR_FROM_KINGPIN_M,
                "width_m": SEMI_WIDTH_M,
                "axles_from_hitch_m": [6.39, 7.7, 9.01],
                "axle_tag": "fabricante",
            },
            {
                "id": "dolly_krone",
                "axle_m": DOLLY_EYE_TO_FIFTH_WHEEL_M + float(dolly_delta_m),
                "rear_hitch_m": DOLLY_EYE_TO_FIFTH_WHEEL_M,
                "front_m": 0.0,
                "rear_m": DOLLY_EYE_TO_REAR_M,
                "width_m": DOLLY_WIDTH_M,
                "axles_from_hitch_m": None,
                "axle_tag": "hipotesis",
            },
            common_semi,
        ]
        variants = {
            "dolly_eye_a_centro_grupo_m": DOLLY_EYE_TO_FIFTH_WHEEL_M
            + float(dolly_delta_m),
            "delta_dolly_m": float(dolly_delta_m),
            "ojo_a_quinta_rueda_dolly_m": DOLLY_EYE_TO_FIFTH_WHEEL_M,
        }
    else:
        raise ValueError(f"Geometría desconocida: {spec['geometria']}")
    return tractor, chain, variants


def derivatives(state, curvature, direction, chain, tractor_hitch_m):
    """Derivadas por metro de recorrido para tractor y cadena de módulos."""
    headings = state[2:]
    theta_tractor = headings[0]
    u0 = unit(theta_tractor)
    n0 = normal(theta_tractor)
    tractor_heading_rate = direction * curvature
    hitch_velocity = add(
        scale(u0, direction), scale(n0, tractor_hitch_m * tractor_heading_rate)
    )
    rates = [direction * u0[0], direction * u0[1], tractor_heading_rate]
    for index, body in enumerate(chain):
        theta = headings[index + 1]
        theta_rate = dot(hitch_velocity, normal(theta)) / body["axle_m"]
        rates.append(theta_rate)
        if body["rear_hitch_m"] is not None:
            hitch_velocity = add(
                hitch_velocity,
                scale(normal(theta), -body["rear_hitch_m"] * theta_rate),
            )
    return rates


def add_scaled(state, derivative, factor):
    """Avanza un estado sumando una derivada escalada."""
    return [
        value + factor * change for value, change in zip(state, derivative, strict=True)
    ]


def rk4_step(state, ds, curvature, direction, chain, tractor_hitch_m):
    """Avanza el estado articulado un paso RK4 de longitud ds."""
    f = lambda current: derivatives(
        current, curvature, direction, chain, tractor_hitch_m
    )
    k1 = f(state)
    k2 = f(add_scaled(state, k1, ds / 2))
    k3 = f(add_scaled(state, k2, ds / 2))
    k4 = f(add_scaled(state, k3, ds))
    return [
        value + (ds / 6) * (a + 2 * b + 2 * c + d)
        for value, a, b, c, d in zip(state, k1, k2, k3, k4, strict=True)
    ]


def pose_geometry(state, tractor, chain):
    """Calcula puntos de articulación, centros de ejes y rectángulos en una pose."""
    position = (state[0], state[1])
    headings = state[2:]
    tractor_u = unit(headings[0])
    current_hitch = add(position, scale(tractor_u, tractor["hitch_from_rear_axle_m"]))
    rows = []
    rows.append(
        {
            "id": tractor["id"],
            "center": position,
            "heading_rad": headings[0],
            "front_hitch": current_hitch,
            "rear_hitch": None,
            "axle_centers": [position],
            "front_m": tractor["front_m"],
            "rear_m": tractor["rear_m"],
            "width_m": tractor["width_m"],
        }
    )
    for index, body in enumerate(chain):
        theta = headings[index + 1]
        u = unit(theta)
        center = add(current_hitch, scale(u, -body["axle_m"]))
        axles = (
            [
                add(current_hitch, scale(u, -distance))
                for distance in body["axles_from_hitch_m"]
            ]
            if body["axles_from_hitch_m"]
            else [center]
        )
        rear_hitch = (
            add(current_hitch, scale(u, -body["rear_hitch_m"]))
            if body["rear_hitch_m"] is not None
            else None
        )
        rows.append(
            {
                "id": body["id"],
                "center": center,
                "heading_rad": theta,
                "front_hitch": current_hitch,
                "rear_hitch": rear_hitch,
                "axle_centers": axles,
                "front_m": body["front_m"],
                "rear_m": body["rear_m"],
                "width_m": body["width_m"],
            }
        )
        if rear_hitch is not None:
            current_hitch = rear_hitch
    return rows


def rectangle_for_pose(row):
    """Devuelve el rectángulo del módulo para una pose registrada."""
    theta = row["heading_rad"]
    u = unit(theta)
    n = normal(theta)
    origin = row["front_hitch"] if row["id"] != "tractor" else row["center"]
    points = []
    for longitudinal, lateral in [
        (-row["rear_m"], -row["width_m"] / 2),
        (row["front_m"], -row["width_m"] / 2),
        (row["front_m"], row["width_m"] / 2),
        (-row["rear_m"], row["width_m"] / 2),
    ]:
        points.append(add(add(origin, scale(u, longitudinal)), scale(n, lateral)))
    return Polygon(points)


def scenario_segments(vehicle, direction, turn_radius_m):
    """Devuelve la trayectoria recta o el giro de 90 grados de estudio."""
    if direction == "retroceso":
        return [
            {
                "tipo": "retroceso_recto_alineado",
                "length_m": 20.0,
                "curvature": 0.0,
                "direction": -1,
            }
        ]
    radius = float(turn_radius_m)
    return [
        {
            "tipo": "aproximacion_recta",
            "length_m": 15.0,
            "curvature": 0.0,
            "direction": 1,
        },
        {
            "tipo": "giro_90_estudio",
            "length_m": radius * math.pi / 2,
            "curvature": 1 / radius,
            "direction": 1,
        },
        {"tipo": "salida_recta", "length_m": 20.0, "curvature": 0.0, "direction": 1},
    ]


def simulate(spec, ds=0.1, turn_radius_m=15.0, link_axle_m=None, dolly_delta_m=None):
    """Integra un vehículo y un sentido y devuelve sus poses barridas."""
    if ds <= 0:
        raise ValueError("La resolución ds debe ser positiva")
    tractor, chain, variant = make_vehicle(spec, link_axle_m, dolly_delta_m)
    segment_direction = (
        "retroceso" if spec.get("scenario") == "retroceso" else "entrada"
    )
    segments = scenario_segments(spec, segment_direction, turn_radius_m)
    state = [0.0, 0.0] + [0.0] * (1 + len(chain))
    total_components = 1 + len(chain)
    sampled_rows = [[] for _ in range(total_components)]
    sampled_shapes = [[] for _ in range(total_components)]
    sample_records = []
    articulation_max = [0.0] * len(chain)
    lateral_max = [0.0] * len(chain)
    segment_boundaries = []
    station = 0.0
    next_sample_station = 0.0

    def record_pose(segment_name):
        nonlocal next_sample_station
        rows = pose_geometry(state, tractor, chain)
        for index, row in enumerate(rows):
            sampled_rows[index].append(row)
            sampled_shapes[index].append(rectangle_for_pose(row))
        articulation = [
            wrap_angle(state[3 + i] - state[2 + i]) for i in range(len(chain))
        ]
        for i, angle in enumerate(articulation):
            articulation_max[i] = max(articulation_max[i], abs(angle))
            center_offset = (
                rows[i + 1]["center"][0] - state[0],
                rows[i + 1]["center"][1] - state[1],
            )
            lateral_max[i] = max(
                lateral_max[i], abs(dot(center_offset, normal(state[2])))
            )
        sample_records.append(
            {
                "recorrido_m": round(station, 4),
                "segmento": segment_name,
                "posicion_eje_motriz_m": [round(state[0], 4), round(state[1], 4)],
                "angulos_modulos_deg": {
                    row["id"]: round(math.degrees(row["heading_rad"]), 4)
                    for row in rows
                },
                "articulaciones_deg": [round(math.degrees(a), 4) for a in articulation],
                "puntos_enganche_m": [
                    [round(row["rear_hitch"][0], 4), round(row["rear_hitch"][1], 4)]
                    for row in rows
                    if row["rear_hitch"] is not None
                ],
            }
        )

    record_pose("inicio")
    for segment in segments:
        remaining = segment["length_m"]
        before_segment = station
        while remaining > 1e-9:
            step = min(ds, remaining)
            state = rk4_step(
                state,
                step,
                segment["curvature"],
                segment["direction"],
                chain,
                tractor["hitch_from_rear_axle_m"],
            )
            for index in range(2, len(state)):
                state[index] = wrap_angle(state[index])
            station += step
            remaining -= step
            should_sample = station >= next_sample_station + 1.0 - 1e-8
            should_sample = should_sample or remaining <= 1e-9
            if should_sample:
                record_pose(segment["tipo"])
                next_sample_station = math.floor(station + 1e-8)
        segment_boundaries.append(
            {
                "segmento": segment["tipo"],
                "recorrido_inicio_m": round(before_segment, 4),
                "recorrido_fin_m": round(station, 4),
            }
        )

    component_sweeps = {}
    for index, rows in enumerate(sampled_rows):
        polygons = sampled_shapes[index]
        sweep = unary_union(polygons)
        component_sweeps[rows[0]["id"]] = {
            "area_barrida_m2": round(float(sweep.area), 4),
            "bounds_m": [round(v, 4) for v in sweep.bounds],
            "geojson": mapping(sweep),
        }
    overall_union = unary_union([unary_union(items) for items in sampled_shapes])
    return {
        "vehiculo_id": spec["id"],
        "nombre": spec["nombre"],
        "escenario": segment_direction,
        "resolucion_m": ds,
        "radio_eje_tractora_giro_estudio_m": turn_radius_m
        if segment_direction == "entrada"
        else None,
        "longitud_total_ensamblada_m": spec["longitud_total_ensamblada_m"],
        "longitud_cierre": spec["longitud_cierre"],
        "variantes": variant,
        "recorrido_total_m": round(station, 4),
        "segmentos": segment_boundaries,
        "articulaciones": [
            {
                "padre": "tractor" if i == 0 else chain[i - 1]["id"],
                "modulo": body["id"],
                "angulo_absoluto_maximo_deg": round(math.degrees(value), 4),
                "limite_fabricante_deg": None,
                "desplazamiento_lateral_maximo_eje_equivalente_m": round(
                    lateral_max[i], 4
                ),
                "limite": "No publicado / no evaluado; el valor es resultado de la trayectoria hipotética.",
            }
            for i, (body, value) in enumerate(zip(chain, articulation_max, strict=True))
        ],
        "componentes_barridos": component_sweeps,
        "union_huellas_componentes_geojson": mapping(overall_union),
        "muestras_pose": sample_records,
        "limitaciones": [
            "Modelo bicicleta articulado de baja velocidad, con ejes de remolque fijos salvo las sensibilidades parametrizadas.",
            "La geometría del Link, la posición exacta eje-grupo del dolly y el enganche trasero del semi dúo incluyen hipótesis etiquetadas en la entrada.",
            "La unión de huellas corresponde a poses discretizadas; no comprueba colisiones internas en articulaciones, contacto con cabina, bordillos, paredes ni cargas sobresalientes.",
            "El giro de 90 grados y el radio de eje de tractora son una trayectoria de estudio, no una prueba circular de la norma ni una certificación de acceso.",
            "No se valida continuidad del viario público, radios de borde, portones, pendientes, resistencia de pavimento, emergencias ni maniobra de atraque.",
        ],
    }


def variants_for(spec):
    """Devuelve las variantes de eje o dolly de un vehículo de estudio."""
    if spec["geometria"] == "b_double":
        return [{"link_axle_m": value} for value in (6.5, 7.5, 8.5)]
    if spec["geometria"] == "duo":
        return [{"dolly_delta_m": value} for value in (0.0, 0.08, 0.1)]
    return [{}]


def calculate(config, ds=None, turn_radius_m=None):
    """Simula cada vehículo de estudio, cada variante y cada sentido."""
    ds = float(
        ds if ds is not None else config["convenciones"]["resolucion_integracion_m"]
    )
    turn_radius_m = float(
        turn_radius_m
        if turn_radius_m is not None
        else config["convenciones"]["radio_eje_tractora_giro_estudio_m"]
    )
    runs = []
    for vehicle in config["vehiculos_estudio"]:
        for variant in variants_for(vehicle):
            for scenario in ("entrada", "retroceso"):
                runs.append(
                    simulate(
                        {**vehicle, "scenario": scenario},
                        ds=ds,
                        turn_radius_m=turn_radius_m,
                        **variant,
                    )
                )
    return {
        "titulo": config["titulo"],
        "estado": config["estado"],
        "parametros_comunes": config["convenciones"],
        "fuentes_componentes": config["componentes"],
        "resultados": runs,
    }


def main():
    """Lee el registro de vehículos y escribe el barrido preliminar."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--ds", type=float, default=None)
    parser.add_argument("--radio", type=float, default=None)
    args = parser.parse_args()
    config = _datos_sqlite.load(args.input)
    result = calculate(config, ds=args.ds, turn_radius_m=args.radio)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        args.output, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(f"Resultados escritos en {args.output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
