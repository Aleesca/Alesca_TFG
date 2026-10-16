"""Cribado convexo por semiplanos; coordenadas locales en metros."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOL = 1e-7


def dot(a, b):
    """Calcula el producto escalar de dos vectores de igual dimension."""
    return sum(x * y for x, y in zip(a, b, strict=True))


def area(poly):
    """Obtiene el area positiva del poligono mediante sus vertices ordenados."""
    return (
        abs(
            sum(
                p[0] * q[1] - q[0] * p[1]
                for p, q in zip(poly, poly[1:] + poly[:1], strict=True)
            )
        )
        / 2
    )


def clip(poly, normal, bound):
    """Interseccion con n.p >= bound."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1], strict=True):
        fp, fq = dot(normal, p) - bound, dot(normal, q) - bound
        if fp >= -TOL:
            out.append(p)
        if (fp >= -TOL) != (fq >= -TOL):
            t = fp / (fp - fq)
            out.append([p[i] + t * (q[i] - p[i]) for i in range(2)])
    return out


def planes(poly, front_index, front, other):
    """Construye normales interiores y retranqueos de cada borde convexo."""
    signed = sum(
        p[0] * q[1] - q[0] * p[1]
        for p, q in zip(poly, poly[1:] + poly[:1], strict=True)
    )
    sign = 1 if signed > 0 else -1
    result = []
    for i, (p, q) in enumerate(zip(poly, poly[1:] + poly[:1], strict=True)):
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        n = [-sign * dy / length, sign * dx / length]
        if any(dot(n, v) < dot(n, p) - TOL for v in poly):
            raise ValueError("El metodo requiere parcela convexa")
        result.append((n, dot(n, p), front if i == front_index else other))
    return result


def anchor_region(poly, constraints, width, depth):
    """Recorta las posiciones factibles de la esquina del rectangulo orientado."""
    region = poly[:]
    for n, b, setback in constraints:
        minimum = min(0, n[0] * width) + min(0, n[1] * depth)
        region = clip(region, n, b + setback - minimum)
        if not region:
            break
    return region


def rectangle(anchor, width, depth):
    """Devuelve los cuatro vertices locales desde la esquina de menor x e y."""
    x, y = anchor
    return [[x, y], [x + width, y], [x + width, y + depth], [x, y + depth]]


def separations(poly, constraints):
    """Mide la distancia minima a cada borde y su holgura sobre el retranqueo."""
    return [
        {
            "borde_indice": i,
            "exigido_m": s,
            "separacion_minima_m": min(dot(n, p) - b for p in poly),
            "holgura_m": min(dot(n, p) - b - s for p in poly),
        }
        for i, (n, b, s) in enumerate(constraints)
    ]


def calculate(config):
    """Valida las fuentes y calcula el encaje en la orientacion configurada."""
    storage = json.loads((ROOT / config["fuente_almacen"]).read_text(encoding="utf-8"))
    matches = [
        row
        for row in storage["resultados"]
        if row["entregas"] == "ENTREGAS_CONTINUADAS"
        and row["bloque"] == "reserva_mas_2_reposiciones"
        and row["niveles_incluido_suelo"] == 3
        and math.isclose(row["pasillo_m"], 4.2, abs_tol=TOL)
    ]
    if len(matches) != 1:
        raise ValueError("Debe existir una unica fila de almacen de referencia")
    row = matches[0]
    sides = config["almacen_estudio_m"]
    if not all(
        math.isclose(a, b, abs_tol=TOL)
        for a, b in zip(sorted(sides), sorted(row["lados_m"]), strict=True)
    ):
        raise ValueError("Dimensiones de almacen desfasadas respecto de su fuente")
    if not math.isclose(math.prod(sides), row["superficie_m2"], abs_tol=TOL):
        raise ValueError("Area de almacen desfasada respecto de su fuente")
    tree = ET.parse(ROOT / config["gml"])
    ns = {
        "g": "http://www.opengis.net/gml/3.2",
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    }
    actual_rc = tree.find(".//cp:nationalCadastralReference", ns).text
    actual_crs = tree.find(".//g:MultiSurface", ns).attrib["srsName"]
    if actual_rc != config["referencia_catastral"] or not actual_crs.endswith(
        f"/{config['epsg']}"
    ):
        raise ValueError("Referencia o CRS del GML distintos de la configuracion")
    values = list(map(float, tree.find(".//g:posList", ns).text.split()))
    utm = [values[i : i + 2] for i in range(0, len(values) - 2, 2)]
    origin, end = config["frente_vertices_utm"]
    vx, vy = end[0] - origin[0], end[1] - origin[1]
    length = math.hypot(vx, vy)
    u = [vx / length, vy / length]
    v = [u[1], -u[0]]  # +y hacia el interior, aproximadamente sur

    def local(p):
        """Transforma un punto UTM a los ejes del frente supuesto."""
        delta = [p[i] - origin[i] for i in range(2)]
        return [dot(delta, u), dot(delta, v)]

    def world(p):
        """Transforma un punto local a las coordenadas UTM del GML."""
        return [origin[i] + p[0] * u[i] + p[1] * v[i] for i in range(2)]

    poly = [local(p) for p in utm]
    front_index = next(
        i for i, p in enumerate(utm) if p == origin and utm[(i + 1) % len(utm)] == end
    )
    constraints = planes(
        poly, front_index, config["retranqueo_frente_m"], config["retranqueo_otros_m"]
    )
    inset = anchor_region(poly, constraints, 0, 0)
    declared = float(tree.find(".//cp:areaValue", ns).text)
    limit = declared * config["ocupacion_maxima"]
    trials = []
    regions = []
    for w, d in config["rectangulos_estudio_m"]:
        region = anchor_region(poly, constraints, w, d)
        regions.append(region)
        trials.append(
            {
                "dimensiones_m": [w, d],
                "area_m2": w * d,
                "region_anclaje_local_m": region,
                "cabe_geometricamente": bool(region),
                "dentro_ocupacion_teorica": w * d <= limit,
            }
        )
    # Centroide de vertices de la region factible: combinacion convexa reproducible.
    chosen = 1 if regions[1] else 0
    region = regions[chosen]
    if not region:
        raise ValueError("Tampoco encaja la geometria 100 x 120 m")
    anchor = [sum(p[i] for p in region) / len(region) for i in range(2)]
    base = rectangle(anchor, 100, 120)
    shapes = {"base": base}
    if chosen == 1:
        shapes["franja_estudio"] = rectangle([anchor[0] + 100, anchor[1]], 20, 120)
        shapes["conjunto_estudio"] = rectangle(anchor, 120, 120)
    aw, ad = config["almacen_estudio_m"]
    if aw > 100 or ad > 120:
        raise ValueError("Almacen fuera de la base")
    shapes["almacen_estudio"] = rectangle(anchor, aw, ad)
    geometry = {}
    for name, shape in shapes.items():
        checks = separations(shape, constraints)
        if any(c["holgura_m"] < -TOL for c in checks):
            raise ValueError(f"{name}: invade retranqueo")
        geometry[name] = {
            "vertices_locales_m": shape,
            "vertices_utm_m": [world(p) for p in shape],
            "area_m2": area(shape),
            "bordes": checks,
        }
    if area(shapes.get("conjunto_estudio", base)) > limit + TOL:
        raise ValueError("Ocupacion excedida")
    return {
        "condicion": config["limites"],
        "orientacion_condicion": "Solo orientacion paralela al frente supuesto; el fallo de 120 x 120 m no descarta otras orientaciones.",
        "almacen_fila_fuente": {
            key: row[key]
            for key in [
                "entregas",
                "bloque",
                "niveles_incluido_suelo",
                "pasillo_m",
                "lados_m",
                "superficie_m2",
            ]
        },
        "configuracion": config,
        "epsg": config["epsg"],
        "origen_utm_m": origin,
        "eje_local_x_utm": u,
        "eje_local_y_utm": v,
        "parcela_vertices_utm_m": utm,
        "parcela_local_m": poly,
        "area_gml_declarada_m2": declared,
        "area_poligono_m2": area(poly),
        "ocupacion_teorica_maxima_m2": limit,
        "edificabilidad_teorica_m2": declared * config["edificabilidad"],
        "retranqueo_poligono_local_m": inset,
        "pruebas": trials,
        "seleccion_anclaje": "Media de vertices de region factible del mayor rectangulo; almacen en esquina local de menor x/y (aproximadamente NO).",
        "geometrias": geometry,
        "resto_base_para_estudio_m2": 12000 - aw * ad,
        "resto_condicion": "Diferencia geometrica, no superficie util comprobada ni dimensionado de otras zonas.",
        "huellas_sha256": {
            p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
            for p in [
                config["gml"],
                config["registro"],
                config["fuente_almacen"],
                "data/emplazamiento/encaje-preliminar.json",
                "scripts/calcular_encaje_preliminar.py",
            ]
        },
    }


def svg(result):
    """Plano local escalado, +y hacia abajo; cartela separada."""

    def points(poly):
        """Expresa los vertices locales en pixeles a escala constante."""
        return " ".join(f"{100 + p[0] * 3:.2f},{80 + p[1] * 3:.2f}" for p in poly)

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="760" viewBox="0 0 1100 760">',
        '<rect width="1100" height="760" fill="white"/>',
        '<g font-family="sans-serif" font-size="14">',
        '<text x="30" y="28" font-size="20">Reigosa P-08: pruebas geometricas preliminares</text>',
    ]
    layers = [
        (result["parcela_local_m"], "#eeeeee", "#222", ""),
        (
            result["retranqueo_poligono_local_m"],
            "none",
            "#555",
            'stroke-dasharray="5 4"',
        ),
    ]
    colors = {
        "base": "#b9dcec",
        "franja_estudio": "#f5cc87",
        "almacen_estudio": "#a7d4ac",
    }
    for name, color in colors.items():
        if name in result["geometrias"]:
            layers.append(
                (result["geometrias"][name]["vertices_locales_m"], color, "#333", "")
            )
    for poly, fill, stroke, extra in layers:
        parts.append(
            f'<polygon points="{points(poly)}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" {extra}/>'
        )
    labels = [
        "EPSG:25829 | cotas en metros",
        "Gris: parcela catastral, 21.470 m2",
        "Discontinuo: retranqueos 10 m norte / 5 m resto",
        "Azul: base de estudio 100 x 120 m",
        (
            "Naranja: franja de estudio 20 x 120 m"
            if "franja_estudio" in result["geometrias"]
            else "120 x 120 m: NO encaja; sin franja propuesta"
        ),
        "Verde: almacen de estudio 58,6 x 82,1 m",
        "Almacen: 4.811,06 m2; tres niveles NO validados",
        "Resto base: 7.188,94 m2 para estudiar otras zonas",
        "Frente norte: hipotesis segun plano Xestur",
        "No acredita encaje de planta ni A-02 / I-01",
        "Pendientes: urbanismo, servidumbres, accesos,",
        "incendios, acometidas y distribucion completa.",
        "Fuentes: GML Catastro y ordenanza Xestur art.60.",
        "Solo orientacion paralela al frente supuesto.",
        "El fallo de 120 x 120 no excluye otros giros.",
    ]
    for i, label in enumerate(labels):
        parts.append(f'<text x="610" y="{100 + i * 28}">{label}</text>')
    parts.extend(
        [
            '<path d="M 100 80 H 190 M 100 80 V 170" fill="none" stroke="#111"/>',
            '<text x="195" y="85">+x local (frente)</text>',
            '<text x="20" y="185">+y interior</text>',
            '<path d="M 100 680 V 670 H 250 V 680" fill="none" stroke="#111" stroke-width="2"/>',
            '<text x="145" y="700">50 m</text>',
            "</g></svg>",
        ]
    )
    return "\n".join(parts)


def main():
    """Lee la configuracion del caso y guarda el resultado y su esquema SVG."""
    config = json.loads(
        (ROOT / "data/emplazamiento/encaje-preliminar.json").read_text(encoding="utf-8")
    )
    result = calculate(config)
    (ROOT / "results/emplazamiento/encaje-preliminar.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (ROOT / "results/emplazamiento/encaje-reigosa-p08.svg").write_text(
        svg(result), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
