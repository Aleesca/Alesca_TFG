"""Barridos completos hipotéticos para maniobras de carga en finalistas."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as PlotPolygon
from shapely.geometry import LineString, Polygon, box, mapping
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import calcular_encajes_finalistas as encajes
import calcular_maniobras_preliminares as motor

CONFIG = ROOT / "data/emplazamiento/encajes-finalistas.json"
VEHICLES = ROOT / "data/emplazamiento/vehiculos-preliminares.json"
OUTPUT = ROOT / "results/emplazamiento/diagnostico-maniobras-implantaciones.json"
ROUTES = ROOT / "data/emplazamiento/trazados-maniobras-preliminares.json"
FIGURE_PNG = ROOT / "results/emplazamiento/figuras/maniobras-implantaciones-ems.png"
FIGURE_PDF = ROOT / "results/emplazamiento/figuras/maniobras-implantaciones-ems.pdf"
POSITION_TOL = 0.1
POSE_SAVE_INTERVAL_M = 1.0


def load(path: Path):
    """Lee un registro JSON."""
    return json.loads(path.read_text(encoding="utf-8"))


def route(case_id: str, config):
    """Lee trazas locales vinculadas a los ejes y cajas del encaje."""
    raw = config["alternativas"][case_id]
    return {
        **raw,
        "segments": [tuple(segment) for segment in raw["segments"]],
    }


def simulate_route(spec, route_spec, ds=0.1, link_axle_m=None, dolly_delta_m=None):
    """Integra un vehículo sobre una traza de emplazamiento y conserva cada pose."""
    tractor, chain, variants = motor.make_vehicle(spec, link_axle_m, dolly_delta_m)
    x, y, heading = route_spec["start"]
    state = [x, y] + [heading] * (1 + len(chain))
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
    poses = [{
        "s_m": 0.0,
        "segmento": "inicio",
        "eje_tractora_xy_m": [round(state[0], 3), round(state[1], 3)],
        "rumbos_deg": [round(math.degrees(a), 3) for a in state[2:]],
        "articulaciones_deg": [0.0] * len(chain),
    }]
    next_pose_station = POSE_SAVE_INTERVAL_M
    for name, length, curvature, direction in route_spec["segments"]:
        remaining = length
        start_station = station
        while remaining > 1e-9:
            step = min(ds, remaining)
            state = motor.rk4_step(
                state, step, curvature, direction, chain,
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
            angles = [motor.wrap_angle(state[3 + i] - state[2 + i]) for i in range(len(chain))]
            for i, angle in enumerate(angles):
                articulation_max[i] = max(articulation_max[i], abs(angle))
                offset = (rows[i + 1]["center"][0] - state[0], rows[i + 1]["center"][1] - state[1])
                lateral_max[i] = max(lateral_max[i], abs(motor.dot(offset, motor.normal(state[2]))))
            if station >= next_pose_station - 1e-8 or remaining <= 1e-9:
                poses.append({
                    "s_m": round(station, 3),
                    "segmento": name,
                    "eje_tractora_xy_m": [round(state[0], 3), round(state[1], 3)],
                    "rumbos_deg": [round(math.degrees(a), 3) for a in state[2:]],
                    "articulaciones_deg": [round(math.degrees(angle), 3) for angle in angles],
                })
                while next_pose_station <= station + 1e-8:
                    next_pose_station += POSE_SAVE_INTERVAL_M
        boundaries.append({"fase": name, "s_ini_m": round(start_station, 3), "s_fin_m": round(station, 3)})
    # Component IDs follow the vehicle model; no clipping or simplification is applied.
    ids = ["tractor", *[item["id"] for item in chain]]
    component = {key: unary_union(polys) for key, polys in zip(ids, sweeps, strict=True)}
    full = unary_union(list(component.values()))
    articulation_final = [round(math.degrees(motor.wrap_angle(state[3 + i] - state[2 + i])), 3) for i in range(len(chain))]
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
    return full, component, poses, boundaries, variants, station, joint_results, final_rows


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
            list(geometry.exterior.coords), closed=True,
            facecolor=facecolor, edgecolor=edgecolor,
            alpha=alpha, linewidth=linewidth,
        )
        ax.add_patch(patch)
        return
    for part in geometry.geoms:
        plot_geometry(ax, part, facecolor, edgecolor, alpha, linewidth)


def diagnostic_shapes(case):
    """Reconstruye solo los polígonos necesarios sin depender del interior productivo."""
    if case["base"] == "agrupacion_gml":
        plot, _group, _shared, _sources = encajes.group_parcel(case)
    else:
        plot = encajes.parcel(case)
    yard = box(*case["patio_caja_m"])
    road = LineString(case["acceso_trazado_m"]).buffer(
        case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre"
    ).intersection(plot)
    goods = [yard, road]
    goods.extend(box(*coords) for coords in case.get("reservas_mercancias_cajas_m", []))
    goods.extend(
        LineString(points).buffer(case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre")
        for points in case.get("conexiones_mercancias_trazados_m", [])
    )
    personal = [box(*case["personal_caja_m"])]
    personal.append(
        LineString(case["personal_trazado_m"]).buffer(
            case.get("personal_ancho_m", 6) / 2, cap_style="flat", join_style="mitre"
        ).intersection(plot)
    )
    nave = Polygon(case["nave_poligono_m"]) if "nave_poligono_m" in case else box(*case["nave_caja_m"])
    return {
        "parcela": plot,
        "nave": nave,
        "patio": yard,
        "mercancias": unary_union(goods),
        "personal": unary_union(personal),
        "aparcamiento": box(*case["personal_caja_m"]),
        "ampliacion": unary_union([box(*coords) for coords in case.get("ampliaciones_cajas_m", [])]),
    }


def main():
    """Escribe el diagnóstico de maniobras de las finalistas y su figura."""
    config = load(CONFIG)
    vehicle_config = load(VEHICLES)
    route_config = load(ROUTES)
    cases = [*config["casos"], *config.get("variantes_magaz", [])]
    study_vehicles = vehicle_config["vehiculos_estudio"]
    colors = {"convencional": "#1f77b4", "b_double": "#e67e22", "duo": "#2ca02c"}
    reports = []
    figure, axes = plt.subplots(2, 3, figsize=(16, 10), constrained_layout=True)
    for case in cases:
        case_id = case["espacio_id"]
        path = route(case_id, route_config)
        shapes = diagnostic_shapes(case)
        parcel = shapes["parcela"]
        dedicated = shapes["mercancias"]
        obstacles = {k: shapes[k] for k in ("nave", "personal", "ampliacion", "aparcamiento")}
        dock_x, dock_y = path["target_wall_x"], path["target_y"]
        variant_reports = []
        ax = axes.flat[len(reports)]
        plot_geometry(ax, parcel, "#eeeeee", "#333333", 0.2, 0.8)
        plot_geometry(ax, shapes["patio"], "#fff2cc", "#b38f00", 0.4, 0.7)
        plot_geometry(ax, shapes["nave"], "#bbbbbb", "#222222", 0.55, 0.8)
        for vehicle in study_vehicles:
            for variant in variants_for(vehicle):
                sweep, component, poses, _phases, resolved_variant, distance, joints, final_rows = simulate_route(
                    vehicle, path, link_axle_m=variant["kwargs"].get("link_axle_m"),
                    dolly_delta_m=variant["kwargs"].get("dolly_delta_m"),
                )
                fine_sweep, _fine_component, _fine_poses, _fine_phases, _fine_variant, _fine_distance, _fine_joints, fine_rows = simulate_route(
                    vehicle, path, ds=0.05,
                    link_axle_m=variant["kwargs"].get("link_axle_m"),
                    dolly_delta_m=variant["kwargs"].get("dolly_delta_m"),
                )
                outside = sweep.difference(parcel)
                on_parcel = sweep.intersection(parcel)
                outside_goods = on_parcel.difference(dedicated)
                position_allowed = dedicated.buffer(POSITION_TOL).covers(on_parcel)
                obstacle_hits = {
                    key: geom.intersection(sweep.buffer(POSITION_TOL)).area
                    for key, geom in obstacles.items()
                }
                tractor_axle = final_rows[0]["center"]
                semi_row = final_rows[-1]
                semi_u = motor.unit(semi_row["heading_rad"])
                tail = (
                    semi_row["front_hitch"][0] - 12.0 * semi_u[0],
                    semi_row["front_hitch"][1] - 12.0 * semi_u[1],
                )
                expected_tail = (dock_x, dock_y)
                tail_error = math.hypot(tail[0] - expected_tail[0], tail[1] - expected_tail[1])
                tail_heading_error = abs(math.degrees(motor.wrap_angle(semi_row["heading_rad"])))
                fine_semi = fine_rows[-1]
                fine_u = motor.unit(fine_semi["heading_rad"])
                fine_tail = (
                    fine_semi["front_hitch"][0] - 12.0 * fine_u[0],
                    fine_semi["front_hitch"][1] - 12.0 * fine_u[1],
                )
                fine_tail_delta = math.hypot(tail[0] - fine_tail[0], tail[1] - fine_tail[1])
                full_contained = outside.is_empty
                obstacle_free = all(v <= 1e-9 for v in obstacle_hits.values())
                internal_contained = position_allowed and obstacle_free
                tail_reaches_dock = tail_error <= POSITION_TOL
                articulation_over_90 = any(j["maximo_absoluto_deg"] > 90.0 for j in joints)
                is_duo_reverse = vehicle["geometria"] == "duo"
                variant_report = {
                    "vehiculo_id": vehicle["id"],
                    "geometria": vehicle["geometria"],
                    "variante": variant["label"],
                    "parametros_resueltos": resolved_variant,
                    "estado": "hipotesis_parametrica_no_homologacion",
                    "trayectoria": {
                        "distancia_total_m": round(distance, 3),
                        "coordenada_muelle_cara_nave_xy_m": [dock_x, dock_y],
                        "eje_trasero_tractor_final_xy_m": [round(tractor_axle[0], 3), round(tractor_axle[1], 3)],
                        "cola_semi_posterior_final_xy_m": [round(tail[0], 3), round(tail[1], 3)],
                        "error_cola_a_cara_muelle_m": round(tail_error, 3),
                        "desalineacion_cola_frente_a_fachada_deg": round(tail_heading_error, 3),
                        "cola_llega_al_muelle_con_tolerancia_posicional": tail_reaches_dock,
                        "pose_final": poses[-1],
                    },
                    "articulaciones": joints,
                    "radio_eje_tractora_estudio_m": max(
                        (1 / abs(s[2]) for s in path["segments"] if abs(s[2]) > 1e-12),
                        default=None,
                    ),
                    "radio_minimo_fabricante_m": None,
                    "radio_minimo_fabricante_estado": "no publicado en geometrías de vehículo empleadas",
                    "barrido": {
                        "area_m2": round(sweep.area, 3),
                        "bounds_m": [round(v, 3) for v in sweep.bounds],
                        "area_fuera_parcela_m2": round(outside.area, 3),
                        "area_fuera_zona_mercancias_exacta_m2": round(outside_goods.area, 3),
                        "tolerancia_posicional_m": POSITION_TOL,
                        "contenido_en_mercancias_con_buffer_posicional": position_allowed,
                        "area_fuera_parcela_exacta_m2": round(outside.area, 3),
                        "todo_barrido_dentro_parcela_con_buffer_posicional": parcel.buffer(POSITION_TOL).covers(sweep),
                        "interseccion_obstaculos_con_buffer_posicional_m2": {k: round(v, 4) for k, v in obstacle_hits.items()},
                        "sin_interseccion_obstaculos": obstacle_free,
                        "convergencia_malla_0_1_vs_0_05": {
                            "diferencia_area_barrida_m2": round(abs(sweep.area - fine_sweep.area), 4),
                            "distancia_hausdorff_barridos_m": round(sweep.hausdorff_distance(fine_sweep), 4),
                            "variacion_posicion_cola_final_m": round(fine_tail_delta, 4),
                            "resolucion_comparada_m": [0.1, 0.05],
                        },
                        "barrido_interior_contenido_geometricamente": internal_contained,
                        "cola_alcanza_muelle": tail_reaches_dock,
                        "alerta_articulacion_mayor_90deg_sin_significado_normativo": articulation_over_90,
                        "estabilidad_en_marcha_atras_validada": False,
                        "todo_el_barrido_dentro_parcela": full_contained,
                        "entrada_publica_resuelta": False,
                        "exito_geometrico_completo": internal_contained and tail_reaches_dock and obstacle_free and full_contained,
                    },
                    "barrido_completo_geojson": mapping(sweep),
                    "huellas_componentes_geojson": {key: mapping(geom) for key, geom in component.items()},
                    "poses_muestreadas": poses,
                    "limitaciones": [
                        "No se inventa ni aplica un límite angular: los fabricantes no publican límite para este conjunto exacto.",
                        "La articulación, geometría del Link y acople posterior del dúo son sensibilidades hipotéticas.",
                        "La unión de huellas aproxima el barrido con poses cada paso RK4 de 0,1 m; poses publicadas se guardan cada metro. Convergencia numérica a malla 0,05 m se reporta aparte. No es un barrido geométrico continuo exacto.",
                        "La unión de huellas conserva todos los módulos y no se recorta; colisiones módulo-módulo, estabilidad de marcha atrás y maniobras de desacople no quedan certificadas.",
                        "El enlace de acceso público no se modela; por ello no se declara éxito completo aunque quepa el barrido interior.",
                    ],
                }
                if is_duo_reverse:
                    variant_report["pendiente_duo"] = "La sensibilidad de marcha atrás presenta articulaciones próximas o superiores a 90 grados o cola que no alcanza el muelle; registrar como fallo de la trayectoria. Si la operación exige desacoplar, reservar espacio y trayectoria de desacople; no se simula ni valida aquí."
                variant_reports.append(variant_report)
                plot_geometry(ax, sweep, colors[vehicle["geometria"]], colors[vehicle["geometria"]], 0.065, 0.22)
                # Indicate every dock arrival; the rear semi tail is derived from the final articulated pose.
                ax.plot(tail[0], tail[1], marker="x", color=colors[vehicle["geometria"]], markersize=3)
        ax.set_title(case_id)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_xlabel("x local (m)")
        ax.set_ylabel("y local (m)")
        ax.grid(True, alpha=0.2)
        report = {
            "espacio_id": case_id,
            "estado": "comparacion_hipotetica_no_homologacion",
            "trayectoria": {
                "inicio_eje_trasero_m": path["start"][:2],
                "rumbo_inicial_deg": 90.0,
                "fases": [
                    {"fase": name, "longitud_m": round(length, 3), "curvatura_1_m": curvature, "sentido": "marcha atras" if direction < 0 else "marcha adelante"}
                    for name, length, curvature, direction in path["segments"]
                ],
                "coordenada_muelle_cara_nave_xy_m": [dock_x, dock_y],
                "nota": path["nota"],
            },
            "vehiculos": variant_reports,
        }
        reports.append(report)
    axes.flat[5].set_visible(False)
    figure.suptitle("Barridos completos superpuestos · entradas públicas no verificadas\nAzul convencional · naranja B-double · verde dúo; X = cola en pose final")
    FIGURE_PNG.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURE_PNG, dpi=180)
    figure.savefig(FIGURE_PDF)
    plt.close(figure)
    result = {
        "titulo": "Diagnóstico preliminar de maniobras en implantaciones finalistas",
        "estado": "comparación falsable de trayectorias hipotéticas y sensibilidades EMS; no es validación de accesibilidad",
        "resolucion_m": 0.1,
        "tolerancia_posicional_m": POSITION_TOL,
        "fuentes_geometricas": ["data/emplazamiento/encajes-finalistas.json", "data/emplazamiento/vehiculos-preliminares.json", "data/emplazamiento/trazados-maniobras-preliminares.json"],
        "figuras": ["results/emplazamiento/figuras/maniobras-implantaciones-ems.png", "results/emplazamiento/figuras/maniobras-implantaciones-ems.pdf"],
        "nota_radio": "Se informa el menor radio de curvatura de tractor prescrito en estas trazas. Ninguna fuente de vehículo empleada publica radio mínimo del conjunto; no es radio reglamentario ni certificado.",
        "alternativas": reports,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({r["espacio_id"]: [{"vehiculo": v["vehiculo_id"], "variante": v["variante"], "barrido_interior": v["barrido"]["barrido_interior_contenido_geometricamente"], "fuera_parcela_m2": v["barrido"]["area_fuera_parcela_exacta_m2"], "cola_muelle_error_m": v["trayectoria"]["error_cola_a_cara_muelle_m"], "articulaciones_max_deg": [a["maximo_absoluto_deg"] for a in v["articulaciones"]]} for v in r["vehiculos"]] for r in reports}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
