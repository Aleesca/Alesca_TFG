"""Barridos completos hipotéticos para maniobras de carga en finalistas."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib

import almacen_datos as _datos_sqlite

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as PlotPolygon
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import calcular_encajes_finalistas as encajes
import calcular_maniobras_preliminares as motor

CONFIG = ROOT / "data/emplazamiento/encajes-finalistas.json"
VEHICLES = ROOT / "data/emplazamiento/vehiculos-preliminares.json"
OUTPUT = (
    ROOT / "data/emplazamiento/resultados/diagnostico-maniobras-implantaciones.json"
)
SUMMARY = (
    ROOT
    / "data/emplazamiento/resultados/diagnostico-maniobras-implantaciones-resumen.json"
)
ROUTES = ROOT / "data/emplazamiento/trazados-maniobras-preliminares.json"
FIGURE_PNG = (
    ROOT / "data/emplazamiento/resultados/figuras/maniobras-implantaciones-ems.png"
)
FIGURE_PDF = FIGURE_PNG.with_suffix(".pdf")
POSITION_TOL = 0.1
POSE_SAVE_INTERVAL_M = 1.0


def load(path: Path):
    """Lee un registro JSON."""
    return _datos_sqlite.load(path)


def docks_for(case, config):
    """Lee los dos frentes del almacén desde trazados o desde el caso."""
    raw = config.get("alternativas", {})
    key = case.get("configuracion_id", case["espacio_id"])
    if key not in raw:
        key = case["espacio_id"]
    alternative = raw.get(key) or case.get("trazados_muelles")
    if alternative is None:
        raise KeyError(f"Sin trazados de muelles para {case['espacio_id']}")
    docks = []
    for dock in alternative["muelles"]:
        docks.append(
            {
                **dock,
                "segments": [tuple(segment) for segment in dock["segments"]],
                "nota_alternativa": alternative["nota"],
            }
        )
    return docks


def simulate_route(
    spec, route_spec, ds=0.1, link_axle_m=None, dolly_delta_m=None, initial_state=None
):
    """Integra un vehículo sobre una traza de emplazamiento y conserva cada pose."""
    tractor, chain, variants = motor.make_vehicle(spec, link_axle_m, dolly_delta_m)
    if initial_state is None:
        x, y, heading = route_spec["start"]
        state = [x, y] + [heading] * (1 + len(chain))
    else:
        if len(initial_state) != 3 + len(chain):
            raise ValueError("El estado inicial debe contener posición y todos los rumbos")
        state = list(initial_state)
    sweeps = [[] for _ in range(1 + len(chain))]
    poses = []
    station = 0.0
    boundaries = []
    articulation_max = [0.0] * len(chain)
    lateral_max = [0.0] * len(chain)
    articulation_final = []
    initial_rows = motor.pose_geometry(state, tractor, chain)
    for i, row in enumerate(initial_rows):
        sweeps[i].append(motor.rectangle_for_pose(row))
    poses = [
        {
            "s_m": 0.0,
            "segmento": "inicio",
            "eje_tractora_xy_m": [round(state[0], 3), round(state[1], 3)],
            "rumbos_deg": [round(math.degrees(a), 3) for a in state[2:]],
            "articulaciones_deg": [0.0] * len(chain),
        }
    ]
    next_pose_station = POSE_SAVE_INTERVAL_M
    reverse_parts = []
    reverse_art_start = None
    reverse_art_end = None
    for name, length, curvature, direction in route_spec["segments"]:
        remaining = length
        start_station = station
        if direction < 0:
            rows = motor.pose_geometry(state, tractor, chain)
            reverse_parts.extend(motor.rectangle_for_pose(row) for row in rows)
            angles_now = [
                motor.wrap_angle(state[3 + i] - state[2 + i]) for i in range(len(chain))
            ]
            if reverse_art_start is None:
                reverse_art_start = [round(math.degrees(a), 3) for a in angles_now]
        while remaining > 1e-9:
            step = min(ds, remaining)
            state = motor.rk4_step(
                state,
                step,
                curvature,
                direction,
                chain,
                tractor["hitch_from_rear_axle_m"],
            )
            for i in range(2, len(state)):
                state[i] = motor.wrap_angle(state[i])
            station += step
            remaining -= step
            rows = motor.pose_geometry(state, tractor, chain)
            for i, row in enumerate(rows):
                # The full sweep retains every RK4 pose, not only the published 1 m snapshots.
                sweeps[i].append(motor.rectangle_for_pose(row))
            angles = [
                motor.wrap_angle(state[3 + i] - state[2 + i]) for i in range(len(chain))
            ]
            for i, angle in enumerate(angles):
                articulation_max[i] = max(articulation_max[i], abs(angle))
                offset = (
                    rows[i + 1]["center"][0] - state[0],
                    rows[i + 1]["center"][1] - state[1],
                )
                lateral_max[i] = max(
                    lateral_max[i], abs(motor.dot(offset, motor.normal(state[2])))
                )
            if direction < 0:
                reverse_parts.extend(motor.rectangle_for_pose(row) for row in rows)
                reverse_art_end = [round(math.degrees(angle), 3) for angle in angles]
            if station >= next_pose_station - 1e-8 or remaining <= 1e-9:
                poses.append(
                    {
                        "s_m": round(station, 3),
                        "segmento": name,
                        "eje_tractora_xy_m": [round(state[0], 3), round(state[1], 3)],
                        "rumbos_deg": [round(math.degrees(a), 3) for a in state[2:]],
                        "articulaciones_deg": [
                            round(math.degrees(angle), 3) for angle in angles
                        ],
                    }
                )
                while next_pose_station <= station + 1e-8:
                    next_pose_station += POSE_SAVE_INTERVAL_M
        boundaries.append(
            {
                "fase": name,
                "s_ini_m": round(start_station, 3),
                "s_fin_m": round(station, 3),
            }
        )
    # Component IDs follow the vehicle model; no clipping or simplification is applied.
    ids = ["tractor", *[item["id"] for item in chain]]
    component = {
        key: unary_union(polys) for key, polys in zip(ids, sweeps, strict=True)
    }
    full = unary_union(list(component.values()))
    articulation_final = [
        round(math.degrees(motor.wrap_angle(state[3 + i] - state[2 + i])), 3)
        for i in range(len(chain))
    ]
    joint_results = [
        {
            "modulo": body["id"],
            "maximo_absoluto_deg": round(math.degrees(articulation_max[i]), 3),
            "final_deg": articulation_final[i],
            "offtracking_eje_equivalente_max_m": round(lateral_max[i], 3),
            "limite_fabricante_deg": None,
            "limite_validable": False,
        }
        for i, body in enumerate(chain)
    ]
    final_rows = motor.pose_geometry(state, tractor, chain)
    reverse_sweep = unary_union(reverse_parts) if reverse_parts else Polygon()
    return (
        full,
        component,
        poses,
        boundaries,
        variants,
        station,
        joint_results,
        final_rows,
        reverse_sweep,
        reverse_art_start,
        reverse_art_end,
    )


def variants_for(vehicle):
    """Devuelve los casos de sensibilidad etiquetados de una geometría."""
    if vehicle["geometria"] == "convencional":
        return [{"label": "base", "kwargs": {}}]
    if vehicle["geometria"] == "b_double":
        return [
            {"label": f"Laxle={value:.1f} m", "kwargs": {"link_axle_m": value}}
            for value in (6.5, 7.5, 8.5)
        ]
    if vehicle["geometria"] == "duo":
        return [
            {"label": f"delta={value:.2f} m", "kwargs": {"dolly_delta_m": value}}
            for value in (0.0, 0.08, 0.1)
        ]
    raise ValueError(vehicle["geometria"])


def plot_geometry(ax, geometry, facecolor, edgecolor, alpha=0.22, linewidth=0.45):
    """Dibuja una geometría de Shapely en un eje de Matplotlib."""
    if geometry.is_empty:
        return
    if geometry.geom_type == "Polygon":
        patch = PlotPolygon(
            list(geometry.exterior.coords),
            closed=True,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            linewidth=linewidth,
        )
        ax.add_patch(patch)
        return
    for part in geometry.geoms:
        plot_geometry(ax, part, facecolor, edgecolor, alpha, linewidth)


def diagnostic_shapes(case, config):
    """Reconstruye patio, almacén y accesos sin depender del interior productivo."""
    plot = encajes.parcel(case)
    yard_parts = [box(*case["patio_caja_m"])]
    yard_parts.extend(box(*coords) for coords in case.get("patios_adicionales_m", []))
    yard = unary_union(yard_parts)
    if "almacen_poligonos_m" in case:
        almacen = unary_union([box(*b) for b in case["almacen_poligonos_m"]])
    else:
        origin_x, origin_y = case["almacen_origen_m"]
        width, depth = case.get(
            "almacen_dimensiones_m", config["almacen_dimensiones_m"]
        )
        almacen = box(origin_x, origin_y, origin_x + width, origin_y + depth)
    road = (
        LineString(case["acceso_trazado_m"])
        .buffer(case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre")
        .intersection(plot)
        if case.get("acceso_trazado_m")
        else Polygon()
    )
    waits = [box(*coords) for coords in case.get("esperas_cajas_m", [])]
    goods = [yard, road, *waits]
    goods.extend(box(*coords) for coords in case.get("reservas_mercancias_cajas_m", []))
    goods.extend(
        LineString(points).buffer(
            case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre"
        )
        for points in case.get("conexiones_mercancias_trazados_m", [])
    )
    parking_boxes = [
        box(*coords)
        for coords in case.get("aparcamiento_cajas_m", [case["personal_caja_m"]])
    ]
    personal = list(parking_boxes)
    if case.get("personal_trazado_m"):
        personal.append(
            LineString(case["personal_trazado_m"])
            .buffer(
                case.get("personal_ancho_m", 6) / 2,
                cap_style="flat",
                join_style="mitre",
            )
            .intersection(plot)
        )
    nave = (
        Polygon(case["nave_poligono_m"])
        if "nave_poligono_m" in case
        else box(*case["nave_caja_m"])
    )
    return {
        "parcela": plot,
        "nave": nave,
        "patio": yard,
        "acceso": road,
        "esperas": unary_union(waits) if waits else Polygon(),
        "almacen": almacen,
        "mercancias": unary_union(goods),
        "personal": unary_union(personal),
        "aparcamiento": unary_union(parking_boxes),
        "ampliacion": unary_union(
            [box(*coords) for coords in case.get("ampliaciones_cajas_m", [])]
        ),
    }


def tail_of(row):
    """Cola del último módulo: 12 m detrás del enganche delantero."""
    direction = motor.unit(row["heading_rad"])
    return (
        row["front_hitch"][0] - 12.0 * direction[0],
        row["front_hitch"][1] - 12.0 * direction[1],
    )


def assess_uncouple(final_rows, tail_error, articulation_abs, goods):
    """Avanza la tractora sin mover el semirremolque. La cola no cambia."""
    required = tail_error > POSITION_TOL or articulation_abs > 90.0
    tractor = motor.rectangle_for_pose(final_rows[0])
    others = unary_union([motor.rectangle_for_pose(row) for row in final_rows[1:]])
    direction = motor.unit(final_rows[0]["heading_rad"])
    distance = 0.0
    overlap = tractor.intersection(others).area
    cleared = overlap <= 1e-6
    stayed = None
    if required:
        step = 0.25
        while distance < 40.0 and not cleared:
            distance = round(distance + step, 3)
            moved = translate(tractor, distance * direction[0], distance * direction[1])
            cleared = moved.intersection(others).area <= 1e-6
            stayed = bool(goods.buffer(1e-6).covers(moved))
            if not stayed:
                break
        if stayed is None:
            stayed = bool(goods.buffer(1e-6).covers(tractor))
    return {
        "exigido_por_cola_o_articulacion": required,
        "distancia_avance_tractora_m": distance,
        "solape_inicial_modulos_m2": round(overlap, 3),
        "tractora_despeja_los_otros_modulos": cleared if required else None,
        "avance_dentro_de_mercancias": stayed,
        "error_cola_sin_cambio_m": round(tail_error, 3),
        "desacople_coloca_la_cola": False,
        "poligono_de_desenganche_guardado": False,
    }


def assess_emergency(personal, nave, parcel, footprints):
    """Mide si el paso de personal sigue uniendo nave y lindero. No lo certifica."""
    blocked = unary_union(footprints) if footprints else Polygon()
    residual = personal.difference(blocked)
    parts = [residual] if residual.geom_type == "Polygon" else list(residual.geoms)
    nave_zone = nave.buffer(0.2)
    boundary = parcel.boundary
    joined = any(
        part.intersects(nave_zone) and part.distance(boundary) <= 0.2
        for part in parts
        if not part.is_empty
    )
    return {
        "itinerario_de_emergencia_guardado": False,
        "emergencia_autorizada": False,
        "personal_toca_la_nave": nave.distance(personal) <= 0.05,
        "hueco_personal_nave_m": round(nave.distance(personal), 3),
        "personal_sigue_uniendo_nave_y_lindero_tras_atraque": joined,
        "solape_huella_atracada_con_personal_m2": round(
            personal.intersection(blocked).area, 3
        ),
    }


def evaluate_vehicle(vehicle, variant, dock, shapes, obstacles, *, fine, geojson):
    """Simula un frente y mide el retroceso sin declarar la maniobra válida."""
    kwargs = variant["kwargs"]
    (
        sweep,
        component,
        poses,
        _phases,
        resolved_variant,
        distance,
        joints,
        final_rows,
        reverse_sweep,
        reverse_art_start,
        reverse_art_end,
    ) = simulate_route(
        vehicle,
        dock,
        link_axle_m=kwargs.get("link_axle_m"),
        dolly_delta_m=kwargs.get("dolly_delta_m"),
    )
    parcel = shapes["parcela"]
    dedicated = shapes["mercancias"]
    if fine:
        fine_sweep, *_rest, fine_rows, _rev, _a0, _a1 = simulate_route(
            vehicle,
            dock,
            ds=0.05,
            link_axle_m=kwargs.get("link_axle_m"),
            dolly_delta_m=kwargs.get("dolly_delta_m"),
        )
        fine_tail = tail_of(fine_rows[-1])
    else:
        fine_sweep = None
        fine_tail = None
    outside = sweep.difference(parcel)
    on_parcel = sweep.intersection(parcel)
    outside_goods = on_parcel.difference(dedicated)
    position_allowed = dedicated.buffer(POSITION_TOL).covers(on_parcel)
    obstacle_hits = {}
    for key, geom in obstacles.items():
        probe = sweep if key == "nave" else sweep.buffer(POSITION_TOL)
        obstacle_hits[key] = geom.intersection(probe).area
    tractor_axle = final_rows[0]["center"]
    semi_row = final_rows[-1]
    tail = tail_of(semi_row)
    target = tuple(dock["target_xy_m"])
    dock_heading = dock["rumbo_atraque_rad"]
    gap = (tail[0] - target[0], tail[1] - target[1])
    heading_u = motor.unit(dock_heading)
    tail_error = math.hypot(*gap)
    longitudinal = motor.dot(gap, heading_u)
    lateral = motor.dot(gap, motor.normal(dock_heading))
    tail_heading_error = abs(
        math.degrees(motor.wrap_angle(semi_row["heading_rad"] - dock_heading))
    )
    fine_tail_delta = (
        None
        if fine_tail is None
        else math.hypot(tail[0] - fine_tail[0], tail[1] - fine_tail[1])
    )
    on_warehouse = (
        shapes["almacen"].boundary.distance(Point(target)) <= 0.05
        or shapes["nave"].boundary.distance(Point(target)) <= 0.05
    ) and shapes["patio"].distance(Point(target)) <= 0.05
    full_contained = outside.is_empty
    obstacle_free = all(value <= 1e-9 for value in obstacle_hits.values())
    internal_contained = position_allowed and obstacle_free
    tail_reaches_dock = tail_error <= POSITION_TOL
    articulation_over_90 = any(joint["maximo_absoluto_deg"] > 90.0 for joint in joints)
    articulation_abs = max(
        (joint["maximo_absoluto_deg"] for joint in joints), default=0.0
    )
    reverse_outside = reverse_sweep.difference(parcel).area
    straight_reverse = all(
        curvature == 0 and direction < 0
        for _, _, curvature, direction in dock["segments"]
    )
    radio_fits = None if straight_reverse else bool(dock["alineacion_radio_15_m"])
    fails = (
        not tail_reaches_dock
        or outside.area > 1e-6
        or not on_warehouse
        or radio_fits is False
        or reverse_outside > 1e-6
    )
    verdict = "retroceso_contenido_con_radio_de_estudio"
    if fails or (straight_reverse and not internal_contained):
        verdict = "fallo"
    elif straight_reverse:
        verdict = "retroceso_recto_contenido_alineacion_pendiente"
    uncouple = assess_uncouple(final_rows, tail_error, articulation_abs, dedicated)
    convergence = None
    if fine_sweep is not None:
        convergence = {
            "diferencia_area_barrida_m2": round(abs(sweep.area - fine_sweep.area), 4),
            "distancia_hausdorff_barridos_m": round(
                sweep.hausdorff_distance(fine_sweep), 4
            ),
            "variacion_posicion_cola_final_m": round(fine_tail_delta, 4),
            "resolucion_comparada_m": [0.1, 0.05],
        }
    report = {
        "vehiculo_id": vehicle["id"],
        "geometria": vehicle["geometria"],
        "variante": variant["label"],
        "muelle_id": dock["id"],
        "parametros_resueltos": resolved_variant,
        "estado": "hipotesis_parametrica_no_homologacion",
        "trayectoria": {
            "distancia_total_m": round(distance, 3),
            "coordenada_muelle_cara_nave_xy_m": [
                round(target[0], 3),
                round(target[1], 3),
            ],
            "eje_trasero_tractor_final_xy_m": [
                round(tractor_axle[0], 3),
                round(tractor_axle[1], 3),
            ],
            "cola_semi_posterior_final_xy_m": [round(tail[0], 3), round(tail[1], 3)],
            "error_cola_a_cara_muelle_m": round(tail_error, 3),
            "hueco_longitudinal_cola_m": round(longitudinal, 3),
            "hueco_lateral_cola_m": round(lateral, 3),
            "desalineacion_cola_frente_a_fachada_deg": round(tail_heading_error, 3),
            "cola_llega_al_muelle_con_tolerancia_posicional": tail_reaches_dock,
            "pose_final": poses[-1],
        },
        "entrada_marcha_atras": {
            "resultado": verdict,
            "objetivo_en_perimetro_de_almacen": on_warehouse,
            "error_cola_m": round(tail_error, 3),
            "hueco_longitudinal_m": round(longitudinal, 3),
            "hueco_lateral_m": round(lateral, 3),
            "area_retroceso_fuera_parcela_m2": round(reverse_outside, 3),
            "area_retroceso_fuera_mercancias_m2": round(
                reverse_sweep.intersection(parcel).difference(dedicated).area, 3
            ),
            "articulacion_al_empezar_retroceso_deg": reverse_art_start,
            "articulacion_al_terminar_retroceso_deg": reverse_art_end,
            "radio_15_cabe_en_el_frente": radio_fits,
            "fondo_patio_m": dock["fondo_patio_m"],
            "nota": dock["nota"],
        },
        "desacople": uncouple,
        "articulaciones": joints,
        "radio_eje_tractora_estudio_m": max(
            (
                1 / abs(segment[2])
                for segment in dock["segments"]
                if abs(segment[2]) > 1e-12
            ),
            default=None,
        ),
        "radio_minimo_fabricante_m": None,
        "radio_minimo_fabricante_estado": "no publicado en geometrías de vehículo empleadas",
        "barrido": {
            "area_m2": round(sweep.area, 3),
            "bounds_m": [round(value, 3) for value in sweep.bounds],
            "area_fuera_parcela_m2": round(outside.area, 3),
            "area_fuera_zona_mercancias_exacta_m2": round(outside_goods.area, 3),
            "tolerancia_posicional_m": POSITION_TOL,
            "contenido_en_mercancias_con_buffer_posicional": position_allowed,
            "area_fuera_parcela_exacta_m2": round(outside.area, 3),
            "todo_barrido_dentro_parcela_con_buffer_posicional": parcel.buffer(
                POSITION_TOL
            ).covers(sweep),
            "interseccion_obstaculos_con_buffer_posicional_m2": {
                key: round(value, 4) for key, value in obstacle_hits.items()
            },
            "sin_interseccion_obstaculos": obstacle_free,
            "convergencia_malla_0_1_vs_0_05": convergence,
            "barrido_interior_contenido_geometricamente": internal_contained,
            "cola_alcanza_muelle": tail_reaches_dock,
            "alerta_articulacion_mayor_90deg_sin_significado_normativo": articulation_over_90,
            "estabilidad_en_marcha_atras_validada": False,
            "todo_el_barrido_dentro_parcela": full_contained,
            "entrada_publica_resuelta": False,
            "barrido_articulado_certificado": False,
            "operacion_real_autorizada": False,
            "exito_geometrico_completo": False,
        },
        "poses_muestreadas": poses,
        "limitaciones": [
            "No se inventa ni aplica un límite angular: los fabricantes no publican límite para este conjunto exacto.",
            "La articulación, geometría del Link y acople posterior del dúo son sensibilidades hipotéticas.",
            "La unión de huellas aproxima el barrido con poses cada paso RK4 de 0,1 m; poses publicadas se guardan cada metro. Convergencia numérica a malla 0,05 m se reporta en el muelle de entrada. No es un barrido geométrico continuo exacto.",
            "La unión de huellas conserva todos los módulos y no se recorta. La estabilidad de marcha atrás no queda certificada.",
            "El enlace de acceso público no se modela. Un retroceso recto contenido no autoriza la operación.",
        ],
    }
    if geojson:
        report["barrido_completo_geojson"] = mapping(sweep)
        report["huellas_componentes_geojson"] = {
            key: mapping(geom) for key, geom in component.items()
        }
    if vehicle["geometria"] == "duo":
        report["pendiente_duo"] = (
            "La marcha atrás de esta sensibilidad no está validada. "
            "Si la operación exige desacoplar, reservar espacio y trayectoria de desacople; "
            "no se simula ni valida aquí."
        )
    body = unary_union([motor.rectangle_for_pose(row) for row in final_rows])
    return report, tail, sweep, body


def _assess_90deg_exits(study_vehicles, entry_dock, shapes):
    """Evalúa la salida hacia delante con giro 90° R=15 m desde muelle de entrada."""
    offsets = {"convencional": 11.625, "b_double": 20.385, "duo": 27.125}
    kwargs_map = {
        "convencional": {},
        "b_double": {"link_axle_m": 7.5},
        "duo": {"dolly_delta_m": 0.08},
    }
    tx, ty = entry_dock["target_xy_m"]
    heading = entry_dock["rumbo_atraque_rad"]
    ux, uy = motor.unit(heading)
    yard = shapes["patio"]
    parcel = shapes["parcela"]
    results = []
    for vehicle in study_vehicles:
        geom_type = vehicle["geometria"]
        offset = offsets[geom_type]
        route = {
            "start": [tx + offset * ux, ty + offset * uy, heading],
            "segments": [
                ("giro_90_salida_r15", 15.0 * math.pi / 2, -1.0 / 15.0, 1),
                ("recta_salida", 20.0, 0.0, 1),
            ],
        }
        sweep, *_rest, joints, _frows, _rev, _a0, _a1 = simulate_route(
            vehicle, route, **kwargs_map[geom_type]
        )
        out_yard = sweep.difference(yard).area
        out_parcel = sweep.difference(parcel).area
        results.append(
            {
                "vehiculo_id": vehicle["id"],
                "geometria": geom_type,
                "profundidad_barrida_m": round(tx - sweep.bounds[0], 3),
                "fondo_patio_m": entry_dock["fondo_patio_m"],
                "area_fuera_patio_m2": round(out_yard, 3),
                "area_fuera_parcela_m2": round(out_parcel, 3),
                "articulacion_maxima_deg": max(
                    (j["maximo_absoluto_deg"] for j in joints), default=0.0
                ),
                "cabe_en_fondo_patio": out_yard <= 1e-6,
            }
        )
    return results


def main():
    """Escribe el diagnóstico de maniobras de las finalistas y su figura."""
    config = load(CONFIG)
    vehicle_config = load(VEHICLES)
    route_config = load(ROUTES)
    cases = config["casos"]
    study_vehicles = vehicle_config["vehiculos_estudio"]
    colors = {"convencional": "#1f77b4", "b_double": "#e67e22", "duo": "#2ca02c"}
    reports = []
    ncols = 2 if len(cases) > 1 else 1
    nrows = max(1, math.ceil(len(cases) / ncols))
    figsize = (13, 10) if nrows > 1 else (12, 6)
    figure, axes = plt.subplots(nrows, ncols, figsize=figsize, constrained_layout=True)
    axes_list = list(axes.flat) if hasattr(axes, "flat") else [axes]
    for case in cases:
        case_id = case["espacio_id"]
        configuration_id = case.get("configuracion_id", case_id)
        docks = docks_for(case, route_config)
        shapes = diagnostic_shapes(case, config)
        parcel = shapes["parcela"]
        obstacles = {
            k: shapes[k] for k in ("nave", "personal", "ampliacion", "aparcamiento")
        }
        ax = axes_list[len(reports)]
        plot_geometry(ax, parcel, "#eeeeee", "#333333", 0.2, 0.8)
        plot_geometry(ax, shapes["patio"], "#fff2cc", "#b38f00", 0.4, 0.7)
        if not shapes["esperas"].is_empty:
            plot_geometry(ax, shapes["esperas"], "#e8f1f5", "#21536a", 0.55, 0.7)
        plot_geometry(ax, shapes["almacen"], "#d9ead3", "#38761d", 0.45, 0.8)
        plot_geometry(ax, shapes["nave"], "#bbbbbb", "#222222", 0.28, 0.8)
        for dock_mark in case.get("muelles", []):
            segment = dock_mark["segmento_m"]
            ax.plot(
                [segment[0][0], segment[1][0]],
                [segment[0][1], segment[1][1]],
                color="#7a1f1f",
                linewidth=1.6,
            )
        dock_reports = {}
        conventional = {}
        for dock in docks:
            variant_reports = []
            for vehicle in study_vehicles:
                for variant in variants_for(vehicle):
                    report_row, tail, sweep, body = evaluate_vehicle(
                        vehicle,
                        variant,
                        dock,
                        shapes,
                        obstacles,
                        fine=dock["id"] == "entrada",
                        geojson=dock["id"] == "entrada",
                    )
                    variant_reports.append(report_row)
                    plot_geometry(
                        ax,
                        sweep,
                        colors[vehicle["geometria"]],
                        colors[vehicle["geometria"]],
                        0.065,
                        0.22,
                    )
                    ax.plot(
                        tail[0],
                        tail[1],
                        marker="x",
                        color=colors[vehicle["geometria"]],
                        markersize=3,
                    )
                    if (
                        vehicle["geometria"] == "convencional"
                        and variant["label"] == "base"
                    ):
                        conventional[dock["id"]] = {"sweep": sweep, "body": body}
            dock_reports[dock["id"]] = variant_reports
        entry = next(dock for dock in docks if dock["id"] == "entrada")
        exit_dock = next(dock for dock in docks if dock["id"] == "salida")
        entry_body = conventional["entrada"]["body"]
        exit_body = conventional["salida"]["body"]
        overlap = entry_body.intersection(exit_body).area
        sweep_overlap = (
            conventional["entrada"]["sweep"].intersection(exit_body).area
            + conventional["salida"]["sweep"].intersection(entry_body).area
        )
        wait_geom = shapes["esperas"]
        if not wait_geom.is_empty:
            conv_sweeps = unary_union(
                [conventional["entrada"]["sweep"], conventional["salida"]["sweep"]]
            )
            wait_info = {
                "geometria_de_espera_guardada": True,
                "solape_silueta_reservada_con_barrido_m2": round(
                    conv_sweeps.intersection(wait_geom).area, 3
                ),
                "nota": "Plazas de espera reservadas en la banda exterior del patio; sin solape con el retroceso recto convencional.",
            }
        else:
            wait_info = {
                "geometria_de_espera_guardada": False,
                "solape_silueta_reservada_con_barrido_m2": None,
                "nota": (
                    "No hay polígono de espera en el encaje. "
                    "No se busca un rectángulo libre para llamarlo bahía."
                ),
            }
        operative = {
            "espera": wait_info,
            "desacople_coloca_la_cola": False,
            "simultaneidad": {
                "operacion_simultanea_validada": False,
                "solape_huellas_atracadas_m2": round(overlap, 3),
                "solape_barrido_con_la_otra_huella_m2": round(sweep_overlap, 3),
                "nota": "El solape nulo no autoriza la operación simultánea.",
            },
            "emergencia": assess_emergency(
                shapes["personal"], shapes["nave"], parcel, [entry_body, exit_body]
            ),
        }
        ax.set_title(case.get("nombre", case_id), fontsize=9)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_xlabel("x local (m)")
        ax.set_ylabel("y local (m)")
        ax.grid(True, alpha=0.2)
        report = {
            "espacio_id": case_id,
            "configuracion_id": configuration_id,
            "nombre": case["nombre"],
            "estado": "comparacion_hipotetica_no_homologacion",
            "barrido_articulado_certificado": False,
            "operacion_real_autorizada": False,
            "muelles": [
                {
                    "id": dock["id"],
                    "objetivo_xy_m": dock["target_xy_m"],
                    "fondo_patio_m": dock["fondo_patio_m"],
                    "alineacion_radio_15_m": dock["alineacion_radio_15_m"],
                }
                for dock in docks
            ],
            "comprobaciones_operativas": operative,
            "salidas_giro_r15_m": _assess_90deg_exits(study_vehicles, entry, shapes),
            "trayectoria": {
                "inicio_eje_trasero_m": entry["start"][:2],
                "rumbo_inicial_deg": round(math.degrees(entry["start"][2]), 3),
                "fases": [
                    {
                        "fase": name,
                        "longitud_m": round(length, 3),
                        "curvatura_1_m": curvature,
                        "sentido": "marcha atras"
                        if direction < 0
                        else "marcha adelante",
                    }
                    for name, length, curvature, direction in entry["segments"]
                ],
                "coordenada_muelle_cara_nave_xy_m": entry["target_xy_m"],
                "nota": entry["nota_alternativa"],
            },
            "vehiculos": dock_reports["entrada"],
            "muelle_salida": {
                "id": "salida",
                "objetivo_xy_m": exit_dock["target_xy_m"],
                "vehiculos": dock_reports["salida"],
            },
        }
        reports.append(report)
    for ax_extra in axes_list[len(reports) :]:
        ax_extra.set_visible(False)
    if reports:
        figure.suptitle(
            "Ensayos de retroceso interior en los dos muelles\n"
            "Azul convencional · naranja B-double · verde dúo; X = cola en pose final"
        )
        FIGURE_PNG.parent.mkdir(parents=True, exist_ok=True)
        FIGURE_PDF.parent.mkdir(parents=True, exist_ok=True)
        figure.savefig(FIGURE_PNG, dpi=180)
        figure.savefig(FIGURE_PDF)
    plt.close(figure)
    result = {
        "titulo": "Diagnóstico preliminar de maniobras en implantaciones finalistas",
        "estado": "Comparación de retrocesos interiores a muelle. El enlace con la calle y la autorización de operación quedan fuera del ensayo.",
        "resolucion_m": 0.1,
        "tolerancia_posicional_m": POSITION_TOL,
        "fuentes_geometricas": [
            "data/emplazamiento/encajes-finalistas.json",
            "data/emplazamiento/vehiculos-preliminares.json",
            "data/emplazamiento/trazados-maniobras-preliminares.json",
        ],
        "figuras": [
            "data/emplazamiento/resultados/figuras/maniobras-implantaciones-ems.png",
            "data/emplazamiento/resultados/figuras/maniobras-implantaciones-ems.pdf",
        ],
        "nota_radio": "Se informa el menor radio de curvatura de tractor prescrito en estas trazas. Ninguna fuente de vehículo empleada publica radio mínimo del conjunto; no es radio reglamentario ni certificado.",
        "alternativas": reports,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        OUTPUT, result, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    summary = implantation_verdict(reports)
    _datos_sqlite.save(
        SUMMARY, summary, ensure_ascii=False, indent=2, encoding="utf-8", suffix="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def implantation_verdict(reports):
    """Return the base-vehicle dock verdict and omit sweep geometry.

    Args:
        reports: Per-site maneuver reports, including sampled poses and GeoJSON.

    Returns:
        Mapping of configuration id to the conventional base-vehicle verdict.
    """

    def base(rows):
        return next(
            item
            for item in rows
            if item["geometria"] == "convencional" and item["variante"] == "base"
        )

    summary = {}
    for row in reports:
        arrival = base(row["vehiculos"])
        departure = base(row["muelle_salida"]["vehiculos"])
        summary[row["configuracion_id"]] = {
            "entrada_cola_m": arrival["trayectoria"]["error_cola_a_cara_muelle_m"],
            "entrada_fuera_m2": arrival["barrido"]["area_fuera_parcela_exacta_m2"],
            "entrada_resultado": arrival["entrada_marcha_atras"]["resultado"],
            "salida_cola_m": departure["trayectoria"]["error_cola_a_cara_muelle_m"],
            "salida_fuera_m2": departure["barrido"]["area_fuera_parcela_exacta_m2"],
            "salida_resultado": departure["entrada_marcha_atras"]["resultado"],
            "solape_atracados_m2": row["comprobaciones_operativas"]["simultaneidad"][
                "solape_huellas_atracadas_m2"
            ],
            "hueco_personal_nave_m": row["comprobaciones_operativas"]["emergencia"][
                "hueco_personal_nave_m"
            ],
        }
    return summary


if __name__ == "__main__":
    main()
