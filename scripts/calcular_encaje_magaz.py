"""Encaje de estudio de la agrupación M2; no valida trayectorias ni licencias."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from itertools import combinations, pairwise
from pathlib import Path

import matplotlib

import almacen_datos as _datos_sqlite

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon as PlotPolygon
from matplotlib.patches import Rectangle
from shapely.affinity import affine_transform, rotate
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import unary_union

from fuentes_externas import ruta_fuente

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "data/emplazamiento/encaje-magaz.json"
OUTPUT = ROOT / "data/emplazamiento/resultados"
NS = {
    "g": "http://www.opengis.net/gml/3.2",
    "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
}
TOL = 1e-6


def read_parcel(item, origin, u, v):
    """Exige identidad, CRS, anillo único cerrado y geometría válida."""
    tree = ET.parse(_datos_sqlite.physical_path(ROOT / item["gml"]))
    if tree.findtext(".//cp:nationalCadastralReference", namespaces=NS) != item["rc"]:
        raise ValueError("Identidad catastral distinta de la configurada")
    crs = tree.find(".//g:MultiSurface", NS).get("srsName")
    if not crs.endswith("/25830"):
        raise ValueError("CRS distinto de EPSG:25830")
    rings = tree.findall(".//g:posList", NS)
    if len(rings) != 1 or rings[0].get("srsDimension") != "2":
        raise ValueError("Se requiere un anillo bidimensional único")
    values = list(map(float, rings[0].text.split()))
    if len(values) < 8 or len(values) % 2 or not all(map(math.isfinite, values)):
        raise ValueError("Coordenadas inválidas")
    coords = list(zip(values[::2], values[1::2], strict=True))
    if coords[0] != coords[-1]:
        raise ValueError("Anillo abierto")
    local = [
        (
            (x - origin[0]) * u[0] + (y - origin[1]) * u[1],
            (x - origin[0]) * v[0] + (y - origin[1]) * v[1],
        )
        for x, y in coords
    ]
    poly = Polygon(local)
    if not poly.is_valid or poly.area <= 0:
        raise ValueError("Polígono inválido")
    return poly, float(tree.findtext(".//cp:areaValue", namespaces=NS))


def frame(config):
    """Eje x paralelo a Quiñones; y hacia La Montaña. Todo en metros."""
    origin, end = config["eje_x_utm"]
    dx, dy = end[0] - origin[0], end[1] - origin[1]
    length = math.hypot(dx, dy)
    if length <= TOL:
        raise ValueError("Eje local degenerado")
    u = (dx / length, dy / length)
    return origin, u, (-u[1], u[0])


def components(geom):
    """Itera componentes sin perder huecos ni polígonos separados."""
    if geom.is_empty:
        return []
    return list(geom.geoms) if hasattr(geom, "geoms") else [geom]


def clip_support(poly, normal, bound):
    """Recorte convexo por un soporte interior n·p >= b."""
    out = []
    for a, b in pairwise([*poly, poly[0]]):
        fa, fb = np.dot(normal, a) - bound, np.dot(normal, b) - bound
        if fa >= -1e-9:
            out.append(list(a))
        if (fa >= -1e-9) != (fb >= -1e-9):
            t = fa / (fa - fb)
            out.append([a[i] + t * (b[i] - a[i]) for i in range(2)])
    return out


def rectangular_bound(envelope, step_degrees=0.25):
    """Cota en giro libre sobre un trapecio que contiene la envolvente.

    Para cada ángulo, proyecta los vértices del politopo factible de centros
    y semilados. El máximo producto de semilados se obtiene en su frontera.
    Cubre los ángulos intermedios con una cota de pérdida por rotación:
    A <= A_muestreada + D² sin(delta) cos(delta), delta <= paso/2.
    La cota solo descarta un rectángulo único, nunca una huella adaptada.
    """
    hull = envelope.convex_hull
    xy = np.asarray(hull.exterior.coords[:-1])
    # Tres soportes ortogonales y la dirección del borde diagonal más largo.
    edges = np.roll(xy, -1, axis=0) - xy
    diagonal = max(
        (e for e in edges if abs(e[0]) > 1 and abs(e[1]) > 1),
        key=lambda e: np.linalg.norm(e),
    )
    normal = np.array([-abs(diagonal[1]), -abs(diagonal[0])])
    normal /= np.linalg.norm(normal)
    normals = np.array([[1, 0], [0, 1], [0, -1], normal])
    bounds = np.min(xy @ normals.T, axis=0)
    xmin, ymin, xmax, ymax = hull.bounds
    margin = 10 * math.hypot(xmax - xmin, ymax - ymin)
    outer = list(
        box(xmin - margin, ymin - margin, xmax + margin, ymax + margin).exterior.coords[
            :-1
        ]
    )
    for n, b in zip(normals, bounds, strict=True):
        outer = clip_support(outer, n, b)
    outer = Polygon(outer).convex_hull
    if not outer.buffer(TOL).covers(hull):
        raise ValueError("La cota rectangular no contiene la envolvente")
    vertices = np.asarray(outer.exterior.coords[:-1])
    diameter2 = max(float(np.sum((a - b) ** 2)) for a in vertices for b in vertices)
    indexes = np.array(list(combinations(range(6), 4)))
    rhs = np.r_[-bounds, 0, 0]
    best = (0.0, 0.0)
    for angle in np.arange(0, 90, step_degrees):
        theta = math.radians(angle)
        ux = np.array([math.cos(theta), math.sin(theta)])
        uy = np.array([-math.sin(theta), math.cos(theta)])
        matrix = np.column_stack([-normals, abs(normals @ ux), abs(normals @ uy)])
        matrix = np.vstack([matrix, [0, 0, -1, 0], [0, 0, 0, -1]])
        systems = matrix[indexes]
        valid = abs(np.linalg.det(systems)) > 1e-10
        solutions = np.linalg.solve(systems[valid], rhs[indexes[valid]][..., None])
        solutions = solutions[..., 0]
        solutions = solutions[np.all(solutions @ matrix.T <= rhs + TOL, axis=1)]
        sides = solutions[:, 2:]
        area_max = max(4 * a * b for a, b in sides)
        for a, b in combinations(sides, 2):
            d = b - a
            if d[0] * d[1] < -1e-12:
                t = -(a[0] * d[1] + a[1] * d[0]) / (2 * d[0] * d[1])
                if 0 < t < 1:
                    area_max = max(area_max, 4 * np.prod(a + t * d))
        if area_max > best[0]:
            best = (float(area_max), float(angle))
    delta = math.radians(step_degrees / 2)
    allowance = diameter2 * math.sin(delta) * math.cos(delta)
    return {
        "metodo": "Trapecio exterior de la envolvente; máximo rectangular por ángulos y cota conservadora entre ángulos.",
        "trapecio_exterior_local_m": list(outer.exterior.coords),
        "paso_angular_grados": step_degrees,
        "maximo_muestreado_trapecio_m2": best[0],
        "angulo_maximo_grados": best[1],
        "diametro_trapecio_m": math.sqrt(diameter2),
        "suplemento_angular_m2": allowance,
        "margen_numerico_m2": 0.01,
        "cota_superior_giro_libre_m2": best[0] + allowance + 0.01,
        "limite": "Condicionado a la envolvente de estudio 10/5 m y a sus frentes; no descarta nave escalonada o varios bloques.",
    }


def calculate(config):
    """Recalcula unión, distancias, reservas y superficies sin doble cómputo."""
    origin, u, v = frame(config)
    parcels, declared = {}, 0
    for item in config["parcelas"]:
        parcels[item["id"]], value = read_parcel(item, origin, u, v)
        declared += value
    union = unary_union(list(parcels.values()))
    if union.geom_type != "Polygon" or not union.is_valid:
        raise ValueError("Las parcelas no forman una única agrupación válida")
    if abs(sum(p.area for p in parcels.values()) - union.area) > TOL:
        raise ValueError("Las parcelas se solapan")
    shared = []
    for a, b in (("M2-10", "M2-11"), ("M2-11", "M2-12")):
        common = parcels[a].boundary.intersection(parcels[b].boundary)
        if common.length < 100:
            raise ValueError("Colindancia compartida ausente o desfasada")
        shared.append({"parcelas": [a, b], "longitud_m": common.length})

    # Clasificación según captura catastral georreferenciada: oeste lindero
    # privado; sur Quiñones; todo el resto da a vial (incluido extremo curvo).
    fronts = {"Quinones": [], "La_Montana_y_testero": [], "vecino_oeste": []}
    coords = list(union.exterior.coords)
    for a, b in pairwise(coords):
        line = LineString([a, b])
        if max(abs(a[0]), abs(b[0])) < 0.1:
            key = "vecino_oeste"
        elif max(abs(a[1]), abs(b[1])) < 0.1:
            key = "Quinones"
        else:
            key = "La_Montana_y_testero"
        fronts[key].append(line)
    fronts = {key: unary_union(lines) for key, lines in fronts.items()}
    setbacks = config["retranqueos_m"]
    envelope = union
    for key, line in fronts.items():
        envelope = envelope.difference(line.buffer(setbacks[key], quad_segs=64))

    bound = rectangular_bound(envelope)

    building = Polygon(config["nave_vertices_locales_m"])
    if not building.is_valid or not envelope.buffer(TOL).covers(building):
        raise ValueError("La nave invade parcela o retranqueos de estudio")
    storage_source = _datos_sqlite.load(ROOT / config["fuente_almacen"])
    rows = [
        r
        for r in storage_source["resultados"]
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
        and r["bloque"] == "reserva_mas_2_reposiciones"
        and r["niveles_incluido_suelo"] == 3
        and r["pasillo_m"] == 4.2
    ]
    if len(rows) != 1:
        raise ValueError("Fila de almacenamiento no unívoca")
    row = rows[0]
    envelope_source = _datos_sqlite.load(ROOT / config["fuente_envolvente"])
    programme = envelope_source.get("programa_antecedente_distribuido", envelope_source)
    blocks = programme["bloques_funcionales_A"]
    expected_a = [
        round(sum(b["superficie_minima_m2"] for b in blocks), 2),
        round(sum(b["superficie_estandar_m2"] for b in blocks), 2),
    ]
    if config["funciones_adicionales_m2"] != expected_a:
        raise ValueError("Intervalo A desfasado respecto de su fuente")
    sx, sy = config["almacen_origen_local_m"]
    sw, sd = row["lados_m"]
    storage = box(sx, sy, sx + min(sw, sd), sy + max(sw, sd))
    if not building.covers(storage):
        raise ValueError("El almacén no cabe en la nave")
    extra = building.area - storage.area
    if (
        not config["funciones_adicionales_m2"][0]
        <= extra
        <= config["funciones_adicionales_m2"][1]
    ):
        raise ValueError("Superficie adicional fuera del intervalo de intenciones")
    required = storage.area + expected_a[0]
    bound["nave_escenario_compacto_m2"] = required
    bound["rectangulo_unico_descartado_bajo_hipotesis"] = (
        bound["cota_superior_giro_libre_m2"] < required
    )
    if building.area > declared * min(config["ocupacion"], config["edificabilidad"]):
        raise ValueError("Se excede techo u ocupación de estudio a una planta")

    # Calzada de 4,5 m: apertura geométrica del contorno exterior con curvas
    # circulares de 14,5 m. No es una simulación del barrido de un vehículo.
    outer = building.convex_hull.buffer(config["banda_exterior_m"], join_style="mitre")
    radius = config["radio_exterior_estudio_m"]
    outer = outer.buffer(-radius, join_style="mitre").buffer(radius, quad_segs=128)
    inner = outer.buffer(-config["ancho_circuito_m"], quad_segs=128)
    road = outer.difference(inner)
    if not inner.buffer(TOL).covers(building):
        raise ValueError("El circuito corta la nave")
    if not union.buffer(TOL).covers(road):
        raise ValueError("El circuito sale de la parcela")
    # Reserva oriental sobre superficie disponible, sin recortar la calzada.
    yard = union.buffer(-0.5).intersection(box(*config["reserva_patio_caja_m"]))
    drop = box(*config["drop_caja_m"])
    staging = box(*config["espera_caja_m"])
    gate = box(*config["acceso_camiones_caja_m"]).intersection(union)
    turn = Point(*config["retorno_centro_m"]).buffer(radius, quad_segs=128)
    turn_contained = union.buffer(TOL).covers(turn) and (
        turn.intersection(building).area <= TOL
    )
    dock_apron = box(*config["playa_muelles_caja_m"])
    parking = box(*config["aparcamiento_caja_m"])
    car_gate = box(*config["acceso_personal_caja_m"]).intersection(union)
    truck_parts = {
        "circuito": road,
        "patio_oriental": yard,
        "drop": drop,
        "espera": staging,
        "acceso_camiones": gate,
        "playa_muelles": dock_apron,
    }
    if turn_contained:
        truck_parts["retorno"] = turn
    for name, shape in truck_parts.items():
        if not union.buffer(TOL).covers(shape):
            raise ValueError(f"{name}: sale de la parcela")
        if shape.intersection(building).area > TOL:
            raise ValueError(f"{name}: invade la nave")
    for name in ("drop", "espera"):
        if truck_parts[name].intersection(road).area > TOL:
            raise ValueError(f"{name}: ocupa la calzada del circuito")
    trucks = unary_union(list(truck_parts.values()))
    if trucks.geom_type != "Polygon":
        raise ValueError("Las zonas logísticas no forman una reserva conectada")
    cars = unary_union([parking, car_gate])
    if not union.buffer(TOL).covers(cars):
        raise ValueError("Aparcamiento/acceso personal fuera de parcela")
    if cars.intersection(unary_union([building, trucks])).area > TOL:
        raise ValueError("Acceso de personal o aparcamiento solapado")
    # Plazas ordinarias de estudio, sin acreditar dotación legal o accesibilidad.
    px, py, _, _ = config["aparcamiento_caja_m"]
    bays = [
        box(px + 2.5 * i, py + j, px + 2.5 * (i + 1), py + j + 5)
        for i in range(16)
        for j in (0, 11)
    ]
    docks = []
    dock_heading = config.get("muelles_rumbo_deg", 45)
    for x, y in config["muelles_origen_m"]:
        shape = rotate(box(0, -1.275, 13.6, 1.275), dock_heading, origin=(0, 0))
        shape = affine_transform(shape, [1, 0, 0, 1, x, y])
        if (
            not trucks.buffer(TOL).covers(shape)
            or shape.intersection(building).area > TOL
        ):
            raise ValueError("Silueta de semirremolque fuera de reserva")
        docks.append(shape)
    occupied = unary_union([building, trucks, cars])
    free = union.difference(occupied)
    # Exportar polígonos completos (incluidos huecos) y su transformación UTM.
    shapes = {
        "parcela": union,
        "envolvente": envelope,
        "nave": building,
        "almacen": storage,
        **truck_parts,
        "retorno": turn,
        "camiones_union": trucks,
        "aparcamiento": parking,
        "acceso_personal": car_gate,
        "personal_union": cars,
        "libre": free,
    }
    world = [u[0], v[0], u[1], v[1], origin[0], origin[1]]
    paths = [
        CONFIG,
        "scripts/calcular_encaje_magaz.py",
        config["fuente_almacen"],
        config["fuente_envolvente"],
        config["fuentes"],
        "data/emplazamiento/fuentes/magaz-ficha-icecyl.pdf",
        "data/emplazamiento/capturas/magaz-m2-agrupada-catastro.png",
        "pyproject.toml",
        "uv.lock",
        *[p["gml"] for p in config["parcelas"]],
    ]
    result = {
        "estado": "propuesta_geometrica_condicionada_no_validacion_operativa",
        "configuracion": config,
        "epsg": 25830,
        "origen_utm_m": origin,
        "eje_x_utm": u,
        "eje_y_utm": v,
        "area_catastral_m2": declared,
        "area_cartografica_m2": union.area,
        "diferencia_cartografica_catastral_m2": union.area - declared,
        "colindancias": shared,
        "frentes": {
            k: {"longitud_m": g.length, "geometria_local": mapping(g)}
            for k, g in fronts.items()
        },
        "separaciones_nave": {
            key: {
                "minima_m": building.distance(line),
                "exigida_estudio_m": setbacks[key],
                "holgura_m": building.distance(line) - setbacks[key],
            }
            for key, line in fronts.items()
        },
        "balance_m2": {
            "nave": building.area,
            "almacen": storage.area,
            "adicional_cubierto": extra,
            "camiones_sin_duplicar": trucks.area,
            "personal_sin_duplicar": cars.area,
            "libre_sin_asignar": free.area,
            "suma_sin_duplicar": building.area + trucks.area + cars.area + free.area,
            "techo_ficha_base_catastral": declared * config["edificabilidad"],
            "ocupacion_ficha_base_catastral": declared * config["ocupacion"],
        },
        "cota_nave_rectangular": bound,
        "contraste_programa_actual": {
            "fuente_programa": config["fuente_envolvente"],
            "base": "programa_antecedente_distribuido"
            if programme is not envelope_source
            else "programa_vigente",
            "programa_vigente_representado": programme is envelope_source,
            "reservas_adicionales_m2": expected_a,
            "escenario_cubierto_inicial_m2": [storage.area + a for a in expected_a],
            "escenario_compacto_cubierto_por_area": building.area + TOL
            >= storage.area + expected_a[0],
            "escenario_holgado_cubierto_por_area": building.area + TOL
            >= storage.area + expected_a[1],
            "margen_frente_escenario_holgado_m2": building.area
            - storage.area
            - expected_a[1],
            "distribucion_funcional_validada": False,
            "limite": "Auxiliar de tres lotes; el encaje de un almacén y una suma de áreas no demuestra distribución productiva. No sustituye la configuración activa de cinco lotes ni puede completar el programa inicial con reserva futura.",
        },
        "plazas_estudio": len(bays),
        "piezas_libres_sin_asignar": len(components(free)),
        "verificaciones": {
            "contencion_y_retranqueos_nave": True,
            "almacen_en_nave": True,
            "zonas_logisticas_conectadas": True,
            "sin_solape_nave_camiones_rodado_personal": True,
            "barrido_vehiculos_validado": False,
            "reserva_giro_contenida": turn_contained,
            "operacion_simultanea_validada": False,
            "agrupacion_formal_y_ordenanza_ratificadas": False,
            "nave_rectangular_completa": False,
            "variante_escalonada_de_estudio": True,
        },
        "geometrias": {
            k: {
                "area_m2": g.area,
                "local": mapping(g),
                "utm": mapping(affine_transform(g, world)),
            }
            for k, g in shapes.items()
        },
        "huellas_sha256": {
            p: hashlib.sha256(_datos_sqlite.read_bytes(ruta_fuente(p))).hexdigest()
            for p in paths
        },
    }
    return result, shapes, parcels, fronts, bays, docks


def plot(result, shapes, parcels, fronts, bays, docks):
    """Figura vectorial A3 apaisada, plano a 1:1000 al imprimir al 100 %."""
    ink = "#202020"
    muted = "#555555"
    hairline = "#707070"
    plt.rcParams.update(
        {
            "font.family": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
            "font.size": 9,
            "text.color": ink,
            "axes.labelcolor": ink,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4), facecolor="white")
    fig.text(
        0.055,
        0.94,
        "MAGAZ DE PISUERGA | AGRUPACIÓN M2-10 + M2-11 + M2-12",
        size=16,
        weight="bold",
        color=ink,
    )
    fig.text(
        0.055,
        0.91,
        "Propuesta geométrica escalonada · Implantación preliminar · ESP-CYL-01",
        size=11,
        color=muted,
    )
    # 260 m x 180 m en 260 x 180 mm: la relación de escala es exacta.
    ax = fig.add_axes([20 / 420, 64 / 297, 260 / 420, 180 / 297])
    ax.set(xlim=(-25, 235), ylim=(-25, 155), aspect="equal")
    ax.set_axis_off()

    def draw(geom, fill, edge=hairline, lw=0.7, **kwargs):
        for g in components(geom):
            if g.geom_type != "Polygon":
                continue
            ax.add_patch(
                PlotPolygon(
                    list(g.exterior.coords),
                    facecolor=fill,
                    edgecolor=edge,
                    linewidth=lw,
                    **kwargs,
                )
            )
            for ring in g.interiors:
                ax.add_patch(
                    PlotPolygon(
                        list(ring.coords),
                        facecolor="white",
                        edgecolor=edge,
                        linewidth=lw,
                    )
                )

    # Viales contextuales: ancho de calzada NO levantado; solo banda gráfica.
    for key, line in fronts.items():
        if key != "vecino_oeste":
            draw(line.buffer(8).difference(shapes["parcela"]), "#f2f2f2", "none")
    draw(shapes["parcela"], "white", ink, 1.25)
    for p in parcels.values():
        x, y = p.exterior.xy
        ax.plot(x, y, color="#a0a0a0", linewidth=0.5, linestyle=(0, (4, 4)))
    draw(shapes["camiones_union"], "#f1e6d3", "#9a8060")
    draw(shapes["personal_union"], "#ededed", hairline)
    draw(shapes["nave"], "#e2eaf0", "#536d7a", 1.0)
    draw(shapes["almacen"], "#dce8df", "#607c67")
    # Dibujar la envolvente como línea, sin tapar superficies ya dibujadas.
    for p in components(shapes["envolvente"]):
        x, y = p.exterior.xy
        ax.plot(x, y, color="#a46d60", lw=0.8, linestyle=(0, (5, 3)))
    for name in ("drop", "espera", "playa_muelles"):
        draw(shapes[name], "none", "#9a8060", 0.8, linestyle="--")
    for b in bays:
        draw(b, "none", hairline, 0.35)
    for d in docks:
        draw(d, "#ddc8a7", "#80684e", 0.5)
    # Círculo orientativo: reserva de radio, sin presentarlo como barrido.
    x, y = shapes["retorno"].exterior.xy
    ax.plot(x, y, color="#9a8060", lw=0.8, linestyle="--")
    ax.text(
        7.5,
        53,
        "Reserva giro\nR ext. 14,5 m\nno cabe en el frente",
        ha="center",
        va="center",
        size=7,
    )
    ax.text(
        44,
        54,
        "Almacén\n58,6 × 82,1 m\n4.811,06 m²",
        ha="center",
        va="center",
        color=ink,
        weight="bold",
        size=11,
    )
    ax.text(
        112,
        28,
        "Producción y servicios:\ndistribución pendiente",
        ha="center",
        va="center",
        size=9,
    )
    ax.text(81, 78, "Reserva*", ha="center", size=8)
    ax.text(24, 114, "32 plazas*", ha="center", size=8)
    ax.annotate(
        "Acceso de personal\npropuesto",
        xy=(8, 128),
        xytext=(-18, 145),
        arrowprops={"arrowstyle": "->", "color": hairline, "lw": 0.7},
        size=8,
    )
    ax.annotate(
        "Acceso camiones\n8 m*",
        xy=(3.5, 12),
        xytext=(-20, -8),
        arrowprops={"arrowstyle": "->", "color": hairline, "lw": 0.7},
        size=8,
    )
    ax.annotate(
        "Desenganche dúo-tráiler\n4 × 40 m*",
        xy=(2.4, 40),
        xytext=(-22, 36),
        arrowprops={"arrowstyle": "-", "color": hairline, "lw": 0.7},
        size=8,
    )
    ax.annotate(
        "2 muelles del almacén\nFrente oeste, playa de 15 m*",
        xy=(8, 52),
        xytext=(-22, 78),
        arrowprops={"arrowstyle": "-", "color": hairline, "lw": 0.7},
        size=8,
        ha="center",
    )
    ax.annotate(
        "Espera / báscula*",
        xy=(2.4, 76),
        xytext=(-18, 100),
        arrowprops={"arrowstyle": "-", "color": hairline, "lw": 0.7},
        size=8,
    )
    # Cruce peatonal explícito: un anillo que rodea la nave exige atravesarlo.
    ax.plot([24, 24], [96, 106], color=ink, lw=1.3, linestyle=":")
    ax.annotate(
        "Cruce peatonal\ncontrolado pendiente",
        xy=(24, 101),
        xytext=(-24, 89),
        arrowprops={"arrowstyle": "-", "color": hairline, "lw": 0.7},
        size=8,
    )
    ax.text(42, 97, "Acceso peatonal*", size=7)
    ax.text(64, -6, "CALLE QUIÑONES", ha="center", size=9, color=muted)
    ax.text(
        102, 118, "CALLE LA MONTAÑA", rotation=-36, ha="center", size=9, color=muted
    )
    ax.text(-5, 64, "Lindero privado", rotation=90, va="center", size=7)
    ax.text(15, 132, "M2-10", size=7)
    ax.text(56, 126, "M2-11", size=7)
    ax.text(134, 72, "M2-12", size=7)

    def dimension(a, b, label, offset=0):
        ax.annotate(
            "",
            xy=b,
            xytext=a,
            arrowprops={"arrowstyle": "|-|", "lw": 0.55, "color": hairline},
        )
        ax.text(
            (a[0] + b[0]) / 2,
            (a[1] + b[1]) / 2 + offset,
            label,
            ha="center",
            va="center",
            size=8,
            bbox={"fc": "white", "ec": "none", "pad": 1},
        )

    dimension((15, 83), (73.6, 83), "58,6 m")
    dimension((70, 12), (70, 94.1), "82,1 m")
    dimension((15, -23), (140, -23), "125 m · longitud máxima de la nave")
    dimension((0, 50), (15, 50), "15 m")
    # Norte geográfico expresado en los ejes locales.
    u, v = result["eje_x_utm"], result["eje_y_utm"]
    ax.annotate(
        "N",
        xy=(210 + 14 * u[1], 118 + 14 * v[1]),
        xytext=(210, 118),
        arrowprops={"arrowstyle": "->", "lw": 1.3},
        size=10,
        ha="center",
    )
    ax.plot([174, 224], [-15, -15], color=ink, lw=1.5)
    for xx in (174, 199, 224):
        ax.plot([xx, xx], [-17, -13], color=ink, lw=0.7)
    ax.text(199, -22, "0                 25                 50 m", ha="center", size=8)

    b = result["balance_m2"]
    panel = fig.add_axes([0.70, 0.21, 0.27, 0.60])
    panel.axis("off")
    lines = [
        ("BASE GEOMÉTRICA", True),
        ("ETRS89 / UTM 30N · EPSG:25830", False),
        ("17.584 m² catastrales", False),
        (
            f"{result['area_cartografica_m2']:,.2f} m² de polígono GML".replace(
                ",", " "
            ),
            False,
        ),
        ("", False),
        ("SUPERFICIES SIN SOLAPES", True),
        (f"Nave escalonada: {b['nave']:,.0f} m²".replace(",", " "), False),
        (f"Almacén: {b['almacen']:,.2f} m²".replace(",", " "), False),
        (
            f"Producción y servicios: {b['adicional_cubierto']:,.2f} m²".replace(
                ",", " "
            ),
            False,
        ),
        (
            f"Reserva camiones: {b['camiones_sin_duplicar']:,.0f} m²".replace(",", " "),
            False,
        ),
        (f"Personal: {b['personal_sin_duplicar']:,.0f} m²".replace(",", " "), False),
        (
            f"Libre sin asignar: {b['libre_sin_asignar']:,.0f} m²".replace(",", " "),
            False,
        ),
        ("", False),
        ("CONDICIONES DEL ESTUDIO", True),
        ("10 m a ambos viales / 5 m a vecino.", False),
        ("Ficha ICECYL: industria grande.", False),
        ("Sin retranqueo en divisorias interiores.", False),
        ("Calzada 4,5 m / curvas R ext. 14,5 m*.", False),
        ("Antiguos linderos: línea discontinua.", False),
        ("Auxiliar de tres lotes; no finalista.", False),
        ("Holgura norte de estudio: 0,69 m.", False),
        ("", False),
        ("* PENDIENTE DE CONTRASTE", True),
        ("Conjunto de hasta 32 m e itinerario.", False),
        ("Barrido, atraque y simultaneidad.", False),
        ("Cruce peatonal y dotación de plazas.", False),
        ("Licencia/proyecto: fase posterior.", False),
    ]
    for i, (text, bold) in enumerate(lines):
        panel.text(
            0,
            1 - i * 0.036,
            text,
            transform=panel.transAxes,
            size=11.5 if bold else 10.5,
            weight="bold" if bold else "normal",
            color=ink,
        )
    legend = fig.add_axes([0.055, 0.177, 0.62, 0.034])
    legend.set_axis_off()
    legend.add_patch(
        Rectangle((0, 0), 1, 1, facecolor="#f7f7f7", edgecolor="#b6b6b6", linewidth=0.7)
    )
    for x, label, fill in (
        (0.025, "Almacén", "#dce8df"),
        (0.195, "Producción y servicios", "#e2eaf0"),
        (0.475, "Reserva logística", "#f1e6d3"),
        (0.690, "Personal", "#ededed"),
    ):
        legend.add_patch(
            Rectangle(
                (x, 0.31),
                0.025,
                0.38,
                facecolor=fill,
                edgecolor=hairline,
                linewidth=0.6,
            )
        )
        legend.text(x + 0.034, 0.5, label, va="center", size=10.5, color=ink)
    legend.plot([0.835, 0.86], [0.5, 0.5], color="#a46d60", lw=1, linestyle=(0, (5, 3)))
    legend.text(0.87, 0.5, "Retranqueos", va="center", size=10.5, color=ink)
    legend.set_xlim(0, 1)
    legend.set_ylim(0, 1)
    fig.text(
        0.055,
        0.12,
        "Auxiliar de tres lotes: nave "
        + f"{b['nave']:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
        + " m² frente al extremo holgado revisado de "
        + f"{result['contraste_programa_actual']['escenario_cubierto_inicial_m2'][1]:,.2f}".replace(
            ",", "_"
        )
        .replace(".", ",")
        .replace("_", ".")
        + " m²; margen "
        + f"{result['contraste_programa_actual']['margen_frente_escenario_holgado_m2']:,.2f}".replace(
            ",", "_"
        )
        .replace(".", ",")
        .replace("_", ".")
        + " m². Distribución funcional sin validar.",
        size=9,
        color=ink,
    )
    fig.text(
        0.055,
        0.09,
        "Fuentes: GML Catastro M2-10/11/12; captura catastral de ambos viales; ficha ICECYL Magaz. Ver docs/definicion-emplazamiento.md y JSON de resultados.",
        size=9,
        color=ink,
    )
    fig.text(
        0.055,
        0.075,
        "Distribución pendiente: líneas de culata/cigüeñal, CMM a 20 °C, herramientas/mantenimiento, fluidos/virutas/residuos, recepción y personal/oficinas.",
        size=9,
        color=ink,
    )
    fig.text(
        0.055,
        0.055,
        "A3 · Escala 1:1000 al imprimir al 100 % · Viales exteriores: bandas de contexto sin anchura levantada · No es proyecto constructivo ni certificado de viabilidad operativa",
        size=9,
        color=ink,
    )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for ext in ("svg", "pdf", "png"):
        fig.savefig(OUTPUT / f"encaje-magaz.{ext}", dpi=160)
    svg = OUTPUT / "encaje-magaz.svg"
    _datos_sqlite.write_text(
        svg, "\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n"
    )
    plt.close(fig)


def main():
    """Regenera geometrías verificadas, balance y plano en tres formatos."""
    config = _datos_sqlite.load(ROOT / CONFIG)
    calculated = calculate(config)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    _datos_sqlite.save(
        OUTPUT / "encaje-magaz.json",
        calculated[0],
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    summary = magaz_summary(calculated[0])
    _datos_sqlite.save(
        OUTPUT / "encaje-magaz-resumen.json",
        summary,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    plot(*calculated)
    print(json.dumps(summary["balance_m2"], ensure_ascii=False, indent=2))


def magaz_summary(result):
    """Keep the area balance and leave coordinates in the full fit.

    Args:
        result: Calculated three-parcel Magaz fit.

    Returns:
        State and area balance for the auxiliary configuration.
    """
    return {
        "archivo_completo": "results/emplazamiento/encaje-magaz.json",
        "estado": result["estado"],
        "configuracion_estado": result["configuracion"]["estado"],
        "balance_m2": result["balance_m2"],
    }


if __name__ == "__main__":
    main()
