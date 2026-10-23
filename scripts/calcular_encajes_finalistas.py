"""Implantaciones activas; comprueba polígonos, no operación industrial."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as PlotPolygon
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

from calcular_encaje_magaz import frame, read_parcel

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "data/emplazamiento/encajes-finalistas.json"
OUTPUT = ROOT / "results/emplazamiento"
TOL = 1e-6
SHEET_MM = (297, 210)
DRAWING_RECT = (0.03, 0.105, 0.94, 0.82)
SCALE = 1500
DRAWING_NAMES = {
    "M2-09-12": "encaje-magaz-cuatro-parcelas",
    "M2-08-12": "encaje-magaz-cinco-parcelas",
    "ESP-ARA-01": "encaje-platea-li17",
    "ESP-ARA-03": "encaje-plaza-ali30",
    "ESP-GAL-03": "encaje-reigosa-p08-finalista",
}


def read_json(path):
    """Lee una fuente local de la revisión."""
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def parcel(case):
    """Reconstruye el contorno acotado o transforma el GML a ejes locales."""
    if case["base"] == "plano_acotado":
        return Polygon(case["vertices_locales_m"])
    tree = ET.parse(ROOT / case["fuente"])
    ns = {
        "g": "http://www.opengis.net/gml/3.2",
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    }
    if (
        tree.findtext(".//cp:nationalCadastralReference", namespaces=ns)
        != case["referencia_catastral"]
    ):
        raise ValueError("Identidad catastral distinta")
    if (
        not tree.find(".//g:MultiSurface", ns)
        .get("srsName")
        .endswith(f"/{case['epsg']}")
    ):
        raise ValueError("CRS distinto")
    rings = tree.findall(".//g:posList", ns)
    if len(rings) != 1:
        raise ValueError("Se requiere un anillo único")
    coordinates = list(map(float, rings[0].text.split()))
    origin, end = case["eje_x_utm"]
    dx, dy = end[0] - origin[0], end[1] - origin[1]
    length = math.hypot(dx, dy)
    u = (dx / length, dy / length)
    v = (-u[1], u[0]) if case["interior_izquierda"] else (u[1], -u[0])
    return Polygon(
        [
            (
                (x - origin[0]) * u[0] + (y - origin[1]) * u[1],
                (x - origin[0]) * v[0] + (y - origin[1]) * v[1],
            )
            for x, y in zip(coordinates[::2], coordinates[1::2], strict=True)
        ]
    )


def reference_storage(config):
    """Evita cambiar el almacén para que quepa en una candidatura."""
    rows = read_json(config["almacen"])["resultados"]
    (row,) = [
        r
        for r in rows
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
        and r["bloque"] == "reserva_mas_2_reposiciones"
        and r["niveles_incluido_suelo"] == 3
        and math.isclose(r["pasillo_m"], 4.2)
    ]
    if sorted(row["lados_m"]) != sorted(config["almacen_dimensiones_m"]):
        raise ValueError("Almacén desfasado")
    return row["superficie_m2"]


def group_parcel(case):
    """Une componentes identificados; la continuidad no acredita agrupación legal."""
    register = read_json(case["registro_grupo"])
    (group,) = [
        g
        for g in register["configuraciones"]
        if g["configuracion_id"] == case["configuracion_id"]
    ]
    origin, u, v = frame(register)
    items = [p for p in register["parcelas"] if p["parcela"] in group["parcelas"]]
    polygons, areas = zip(*(read_parcel(p, origin, u, v) for p in items), strict=True)
    union = unary_union(polygons)
    if union.geom_type != "Polygon" or not union.is_valid:
        raise ValueError("La agrupación no es geométricamente continua")
    if not math.isclose(sum(p.area for p in polygons), union.area, abs_tol=TOL):
        raise ValueError("Los componentes se solapan")
    if sum(areas) != group["superficie_catastral_m2"]:
        raise ValueError("Superficie declarada desfasada")
    shared = [
        {
            "parcelas": [a["parcela"], b["parcela"]],
            "lindero_m": pa.boundary.intersection(pb.boundary).length,
        }
        for a, pa, b, pb in zip(
            items[:-1], polygons[:-1], items[1:], polygons[1:], strict=True
        )
    ]
    return (
        union,
        group,
        shared,
        [
            case["registro_grupo"],
            "scripts/calcular_encaje_magaz.py",
            *[p["gml"] for p in items],
        ],
    )


def calculate(config):
    """Separa incertidumbre inicial y crecimiento sin convertirlos en admisión."""
    shortlist = read_json(config["preseleccion"])["finalistas"]
    if [c["espacio_id"] for c in config["casos"]] != shortlist:
        raise ValueError("Los encajes deben coincidir con las finalistas activas")
    storage_area = reference_storage(config)
    programme = read_json(config["programa"])
    a_min = sum(r["superficie_minima_m2"] for r in programme["bloques_funcionales_A"])
    a_max = sum(r["superficie_estandar_m2"] for r in programme["bloques_funcionales_A"])
    covered = [storage_area + a_min, storage_area + a_max]
    paths = {
        CONFIG,
        config["preseleccion"],
        config["programa"],
        config["almacen"],
        Path(__file__).relative_to(ROOT).as_posix(),
    }
    results, geometries = [], []
    all_cases = [*config["casos"], *config.get("variantes_magaz", [])]
    for case in all_cases:
        shared = []
        if case["base"] == "agrupacion_gml":
            plot, group, shared, sources = group_parcel(case)
            paths.update(sources)
            declared = group["superficie_catastral_m2"]
            ceiling = declared * case["edificabilidad"]
        else:
            plot = parcel(case)
            declared, ceiling = (
                case["superficie_documental_m2"],
                case["techo_maximo_m2"],
            )
            paths.add(case["fuente"])
        if not plot.is_valid or plot.area <= 0:
            raise ValueError("Contorno inválido")
        envelope = plot.buffer(-case["retranqueo_m"], join_style="mitre")
        envelope = envelope.intersection(
            box(-1000, case["frente_retranqueo_m"], 1000, 1000)
        )
        x, y = case["almacen_origen_m"]
        width, depth = config["almacen_dimensiones_m"]
        road = (
            LineString(case["acceso_trazado_m"])
            .buffer(case["acceso_ancho_m"] / 2, cap_style="flat", join_style="mitre")
            .intersection(plot)
        )
        staff = (
            LineString(case["personal_trazado_m"])
            .buffer(
                case.get("personal_ancho_m", 6) / 2,
                cap_style="flat",
                join_style="mitre",
            )
            .intersection(plot)
        )
        future = [box(*b) for b in case["ampliaciones_cajas_m"]]
        yard = box(*case["patio_caja_m"])
        shapes = {
            "parcela": plot,
            "envolvente": envelope,
            "nave": box(*case["nave_caja_m"]),
            "almacen": box(x, y, x + width, y + depth),
            "patio": yard,
            "mercancias": unary_union(
                [
                    yard,
                    road,
                    *[box(*b) for b in case.get("reservas_mercancias_cajas_m", [])],
                    *[
                        LineString(points).buffer(
                            case["acceso_ancho_m"] / 2,
                            cap_style="flat",
                            join_style="mitre",
                        )
                        for points in case.get("conexiones_mercancias_trazados_m", [])
                    ],
                ]
            ),
            "personal": unary_union([box(*case["personal_caja_m"]), staff]),
            "aparcamiento": box(*case["personal_caja_m"]),
            "giro": Point(case["giro_centro_m"]).buffer(
                config["radio_reserva_giro_m"], quad_segs=64
            ),
            "ampliacion": unary_union(future),
        }
        building, expansion = shapes["nave"], shapes["ampliacion"]
        frontage = building.boundary.intersection(yard.boundary)
        fx0, _fy0, fx1, _fy1 = (
            frontage.bounds if not frontage.is_empty else (0, 0, 0, 0)
        )
        horizontal_depth = abs(fx1 - fx0) < TOL and frontage.length > 1
        yard_depth = (
            yard.bounds[2] - yard.bounds[0]
            if horizontal_depth
            else (yard.bounds[3] - yard.bounds[1])
        )
        vx, vy = case["vehiculos_origen_m"]
        vehicles = [
            box(vx, vy + i * 5, vx + length, vy + i * 5 + config["vehiculos_ancho_m"])
            for i, length in enumerate(config["vehiculos_longitud_m"])
        ]
        limit = min(declared * case["ocupacion"], ceiling)
        checks = {
            "patio_rectangular_dentro_parcela": plot.buffer(TOL).covers(yard),
            "patio_junto_a_nave": frontage.length > 1,
            "fondo_patio_referencia_semirremolque": yard_depth
            >= config["referencia_maniobra_semirremolque"]["fondo_m"],
            "reserva_giro_en_patio": yard.buffer(TOL).covers(shapes["giro"]),
            "nave_en_envolvente_supuesta": envelope.buffer(TOL).covers(building),
            "almacen_en_nave": building.buffer(TOL).covers(shapes["almacen"]),
            "escenario_holgado_inicial_cubierto": building.area + TOL >= covered[1],
            "exteriores_dentro_parcela": all(
                plot.buffer(TOL).covers(shapes[k]) for k in ("mercancias", "personal")
            ),
            "sin_solapes_nave_exteriores": all(
                building.intersection(shapes[k]).area < TOL
                for k in ("mercancias", "personal")
            ),
            "personal_separado_de_mercancias": shapes["personal"]
            .intersection(shapes["mercancias"])
            .area
            < TOL,
            "mercancias_conectadas": shapes["mercancias"].geom_type == "Polygon",
            "reserva_giro_en_mercancias": shapes["mercancias"]
            .buffer(TOL)
            .covers(shapes["giro"]),
            "siluetas_en_mercancias": all(
                shapes["mercancias"].buffer(TOL).covers(v) for v in vehicles
            ),
            "ocupacion_y_techo_actuales": building.area <= limit,
            "mercancias_junto_a_nave": building.boundary.intersection(
                shapes["mercancias"].boundary
            ).length
            > 1,
            "ampliacion_identificada": (
                envelope.buffer(TOL).covers(expansion)
                and building.intersection(expansion).area < TOL
                and all(
                    expansion.intersection(shapes[k]).area < TOL
                    for k in ("mercancias", "personal")
                )
                and unary_union([building, expansion]).geom_type == "Polygon"
                and math.isclose(
                    sum(p.area for p in future), expansion.area, abs_tol=TOL
                )
                and building.area + expansion.area <= limit
            ),
        }
        if not all(checks.values()):
            raise ValueError(f"{case['nombre']}: {checks}")
        if not math.isclose(shapes["almacen"].area, storage_area, abs_tol=TOL):
            raise ValueError("Área de almacén distinta")
        shapes["funciones"] = building.difference(shapes["almacen"])
        residual = plot.difference(
            unary_union([building, shapes["mercancias"], shapes["personal"]])
        )
        results.append(
            {
                "espacio_id": case["espacio_id"],
                "configuracion_id": case.get("configuracion_id", case["espacio_id"]),
                "nombre": case["nombre"],
                "tipo": case["tipo"],
                "superficie_documental_m2": declared,
                "superficie_geometrica_m2": plot.area,
                "nave_m2": building.area,
                "almacen_m2": storage_area,
                "reserva_cubierta_adicional_m2": shapes["funciones"].area,
                "escenario_cubierto_inicial_m2": covered,
                "incertidumbre_inicial_compacto_a_holgado_m2": covered[1] - covered[0],
                "holgura_dibujo_sobre_escenario_holgado_m2": building.area - covered[1],
                "mercancias_union_m2": shapes["mercancias"].area,
                "patio_rectangular_m2": yard.area,
                "fondo_libre_patio_m": yard_depth,
                "fondo_patio_horizontal": horizontal_depth,
                "frente_patio_nave_m": frontage.length,
                "personal_union_m2": shapes["personal"].area,
                "libre_sin_asignar_actual_m2": residual.area,
                "ampliacion_ilustrada_m2": expansion.area,
                "ampliacion_sobre_parcela_documental_pct": 100
                * expansion.area
                / declared,
                "ampliacion_sobre_nave_inicial_pct": 100
                * expansion.area
                / building.area,
                "nave_futura_ilustrada_m2": building.area + expansion.area,
                "piezas_crecimiento_m2": [p.area for p in future],
                "ensayos_crecimiento": [
                    {
                        "umbral_superficial_m2": a,
                        "piezas_ilustradas_alcanzan_umbral": expansion.area + TOL >= a,
                    }
                    for a in config["umbrales_crecimiento_de_estudio_m2"]
                ],
                "linderos_compartidos": shared,
                "retranqueos_condicion": case["retranqueo_condicion"],
                "nota": case["nota"],
                "acceso_referencia_m": case["acceso_trazado_m"][0],
                "acceso_personal_referencia_m": case["personal_trazado_m"][0],
                "comprobaciones_geometricas": checks,
                "admisibilidad": "inconclusa; esquema exploratorio",
                "barrido_y_operacion_simultanea_validados": False,
                "geometrias_locales_m": {k: mapping(g) for k, g in shapes.items()},
            }
        )
        geometries.append((shapes, vehicles))
    count = len(config["casos"])
    return {
        "alcance": config["alcance"],
        "escenario_cubierto_inicial_m2": covered,
        "incertidumbre_inicial_compacto_a_holgado_m2": covered[1] - covered[0],
        "vehiculos_longitud_m": config["vehiculos_longitud_m"],
        "radio_reserva_giro_m": config["radio_reserva_giro_m"],
        "plazas_estudio": config["plazas_estudio"],
        "referencia_maniobra_semirremolque": config[
            "referencia_maniobra_semirremolque"
        ],
        "casos": results[:count],
        "variantes_magaz": results[count:],
        "huellas_sha256": {
            p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
            for p in sorted(paths)
        },
    }, geometries


def draw_geometry(ax, geometry, **kwargs):
    """Dibuja contornos poligonales, respetando sus huecos."""
    if geometry.is_empty:
        return
    if hasattr(geometry, "geoms"):
        for item in geometry.geoms:
            draw_geometry(ax, item, **kwargs)
        return
    ax.add_patch(PlotPolygon(list(geometry.exterior.coords), **kwargs))
    for ring in geometry.interiors:
        ax.add_patch(
            PlotPolygon(list(ring.coords), facecolor="white", edgecolor="none")
        )


COLORS = {
    "funciones": "#ebc890",
    "almacen": "#8cb8d9",
    "mercancias": "#c8dce3",
    "personal": "#d8c9e6",
    "ampliacion": "#b3d4ad",
}


def panel(ax, row, shapes, vehicles, compact=False):
    """Representa las zonas, los accesos propuestos y el fondo libre del patio."""
    label_size = 11 if compact else 9
    draw_geometry(
        ax, shapes["parcela"], facecolor="#f5f4ed", edgecolor="black", linewidth=1.1
    )
    draw_geometry(
        ax,
        shapes["envolvente"],
        fill=False,
        edgecolor="#777777",
        linestyle="--",
        linewidth=0.7,
    )
    for k in ("mercancias", "personal", "funciones", "almacen", "ampliacion"):
        draw_geometry(
            ax,
            shapes[k],
            facecolor=COLORS[k],
            edgecolor="#555555",
            linewidth=0.5,
            hatch="///" if k == "ampliacion" else None,
        )
    draw_geometry(
        ax, shapes["giro"], fill=False, edgecolor="#465b69", linestyle=":", linewidth=1
    )
    for vehicle in vehicles:
        draw_geometry(
            ax, vehicle, facecolor="white", edgecolor="#263d4a", linewidth=0.7
        )
    for k, label in [
        ("almacen", "Almacén"),
        ("funciones", "Reserva para producción\ny servicios de planta"),
        ("aparcamiento", "Aparcamiento\nde personal"),
    ]:
        if shapes[k].is_empty:
            continue
        p = shapes[k].representative_point()
        if k == "funciones":
            b = shapes["nave"].bounds
            p = Point((b[0] + b[2]) / 2, (shapes["almacen"].bounds[3] + b[3]) / 2)
        ax.text(
            p.x,
            p.y,
            label,
            ha="center",
            va="center",
            fontsize=label_size,
            bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none", "pad": 1},
        )
    expansions = shapes["ampliacion"]
    for expansion in expansions.geoms if hasattr(expansions, "geoms") else [expansions]:
        p = expansion.representative_point()
        bounds = expansion.bounds
        if bounds[2] - bounds[0] >= 35:
            ax.text(
                p.x,
                p.y,
                "Reserva para\nampliación",
                ha="center",
                va="center",
                fontsize=label_size,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.8,
                    "edgecolor": "none",
                    "pad": 1,
                },
            )
        else:
            ax.annotate(
                "Reserva para\nampliación",
                xy=(p.x, p.y),
                xytext=(bounds[2] + 35, p.y + 15),
                ha="center",
                va="center",
                fontsize=label_size,
                bbox={
                    "facecolor": "white",
                    "alpha": 0.9,
                    "edgecolor": "none",
                    "pad": 1,
                },
                arrowprops={"arrowstyle": "-", "color": "#555555", "lw": 0.7},
            )
    yard = shapes["patio"]
    x0, y0, x1, y1 = yard.bounds
    label_positions = {
        "ESP-CYL-01": ((x1 - 4, y0 + 25), (x1 + 32, y0 + 25)),
        "ESP-ARA-01": ((x0 + 35, y0 + 2), (x0 + 35, y0 - 17)),
        "ESP-ARA-03": ((x1 - 4, y0 + 20), (x1 + 33, y0 + 20)),
        "ESP-GAL-03": ((x0 + 26, y1 - 13), None),
    }
    point, outside = label_positions[row["espacio_id"]]
    ax.annotate(
        "Patio de\nmaniobras",
        xy=point,
        xytext=outside or point,
        ha="center",
        va="center",
        fontsize=label_size,
        bbox={"facecolor": "white", "alpha": 0.9, "edgecolor": "none", "pad": 1},
        arrowprops={"arrowstyle": "-", "color": "#555555", "lw": 0.7}
        if outside
        else None,
    )
    for key, label, color in [
        ("acceso_referencia_m", "Acceso de vehículos pesados", "#21536a"),
        ("acceso_personal_referencia_m", "Acceso de personal", "#654879"),
    ]:
        gate = row[key]
        ax.annotate(
            label,
            xy=(gate[0], gate[1] + 7),
            xytext=(gate[0], gate[1] - 6),
            ha="center",
            va="bottom",
            fontsize=label_size,
            color=color,
            arrowprops={"arrowstyle": "->", "color": color, "lw": 1.1},
        )
    x0, y0, x1, y1 = shapes["patio"].bounds
    if row["fondo_patio_horizontal"]:
        a, b = (x0, y1 - 5), (x1, y1 - 5)
        text_xy = ((x0 + x1) / 2, y1 - 8)
    else:
        a, b = (x1 - 5, y0), (x1 - 5, y1)
        text_xy = (x1 - 9, (y0 + y1) / 2)
    ax.annotate(
        "",
        xy=a,
        xytext=b,
        arrowprops={"arrowstyle": "|-|", "color": "#21536a", "lw": 0.9},
    )
    ax.text(
        *text_xy,
        f"{row['fondo_libre_patio_m']:g} m",
        ha="center",
        va="center",
        fontsize=label_size,
        rotation=0 if row["fondo_patio_horizontal"] else 90,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9, "pad": 1},
    )
    # Campo en metros fijado por tamaño físico de hoja y escala, igual en todo el lote.
    x0, y0, x1, y1 = shapes["parcela"].bounds
    if compact:
        field_x, field_y = x1 - x0 + 28, y1 - y0 + 36
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 4
    else:
        field_x = SHEET_MM[0] * DRAWING_RECT[2] * SCALE / 1000
        field_y = SHEET_MM[1] * DRAWING_RECT[3] * SCALE / 1000
        if x1 - x0 + 24 > field_x or y1 - y0 + 24 > field_y:
            raise ValueError("La parcela no cabe en la hoja a la escala común")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax.set(
        xlim=(cx - field_x / 2, cx + field_x / 2),
        ylim=(cy + field_y / 2, cy - field_y / 2),
        aspect="equal",
    )
    ax.set_axis_off()
    # Barra métrica en las mismas coordenadas del dibujo; sobrevive al escalado en LaTeX.
    sx, sy = (
        (x0, y1 + 14) if compact else (cx - field_x / 2 + 12, cy + field_y / 2 - 10)
    )
    ax.plot([sx, sx + 50], [sy, sy], color="black", lw=1.4)
    for offset in (0, 25, 50):
        ax.plot([sx + offset] * 2, [sy - 2, sy + 2], color="black", lw=1)
        ax.text(sx + offset, sy - 4, f"{offset}", ha="center", fontsize=label_size)
    ax.text(sx + 57, sy, "m", va="center", fontsize=label_size)


def figure(row, shapes, vehicles, compact=False):
    """Una lámina A4 apaisada a 1:1500, con escala gráfica y sin ejes cartesianos."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Nimbus Roman", "STIXGeneral"],
            "font.size": 10,
        }
    )
    size = (11.7, 7.3) if compact else tuple(mm / 25.4 for mm in SHEET_MM)
    fig = plt.figure(figsize=size)
    ax = fig.add_axes((0.025, 0.02, 0.95, 0.96) if compact else DRAWING_RECT)
    panel(ax, row, shapes, vehicles, compact=compact)
    if not compact:
        fig.text(0.5, 0.97, row["nombre"], ha="center", va="top", fontsize=14)
        fig.text(
            0.5,
            0.925,
            f"Parcela: {row['superficie_documental_m2']:,.0f} m² · Nave inicial: {row['nave_m2']:,.0f} m²"
            f" · Reserva para ampliación: {row['ampliacion_ilustrada_m2']:,.0f} m²".replace(
                ",", " "
            ),
            ha="center",
            fontsize=10,
        )
    return fig


def plot(result, geometries):
    """Una alternativa activa por hoja, también en la colección de Magaz."""
    rows = [*result["casos"], *result["variantes_magaz"]]
    with (
        PdfPages(OUTPUT / "encajes-finalistas.pdf") as finalists,
        PdfPages(OUTPUT / "encaje-magaz-ampliacion.pdf") as magaz,
        PdfPages(OUTPUT / "encajes-finalistas-memoria.pdf") as finalists_memory,
        PdfPages(OUTPUT / "encaje-magaz-ampliacion-memoria.pdf") as magaz_memory,
    ):
        for i, (row, (shapes, vehicles)) in enumerate(
            zip(rows, geometries, strict=True)
        ):
            name = DRAWING_NAMES[row["configuracion_id"]]
            fig = figure(row, shapes, vehicles)
            fig.savefig(OUTPUT / f"{name}.pdf")
            fig.savefig(OUTPUT / f"{name}.png", dpi=170)
            if i < len(result["casos"]):
                finalists.savefig(fig)
            if row["espacio_id"] == "ESP-CYL-01":
                magaz.savefig(fig)
            plt.close(fig)
            fig = figure(row, shapes, vehicles, compact=True)
            if i < len(result["casos"]):
                finalists_memory.savefig(fig)
            if row["espacio_id"] == "ESP-CYL-01":
                magaz_memory.savefig(fig)
            plt.close(fig)
    # Las antiguas imágenes de mosaico ya no representan las colecciones por hojas.
    for name in ("encajes-finalistas.png", "encaje-magaz-ampliacion.png"):
        (OUTPUT / name).unlink(missing_ok=True)


def main():
    """Actualiza el resultado común y su figura."""
    result, geometries = calculate(read_json(CONFIG))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "encajes-finalistas.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    plot(result, geometries)
    print(
        json.dumps(
            [
                {
                    k: row[k]
                    for k in (
                        "nombre",
                        "nave_m2",
                        "mercancias_union_m2",
                        "ampliacion_ilustrada_m2",
                    )
                }
                for row in result["casos"]
            ],
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
