"""Motor cinemático 2D de vehículos articulados para las maniobras de estudio."""

import math

from shapely.geometry import Polygon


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
