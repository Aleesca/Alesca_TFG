"""Cota conservadora de area rectangular mediante un triangulo exterior al GML."""

import hashlib
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOL = 1e-7
CONFIG = "data/emplazamiento/cota-rectangular-magaz.json"


def dot(a, b):
    """Calcula el producto escalar en el plano local."""
    return sum(x * y for x, y in zip(a, b, strict=True))


def enclosing_triangle(points, directions):
    """Desplaza tres rectas de soporte hacia fuera y verifica un triangulo cerrado."""
    if len(directions) != 3:
        raise ValueError("Se necesitan tres direcciones")
    planes = []
    for i, j in directions:
        p, q = points[i], points[j]
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = math.hypot(dx, dy)
        if length <= TOL:
            raise ValueError("Direccion degenerada")
        # Direcciones con recorrido horario: normal hacia el interior.
        normal = [dy / length, -dx / length]
        planes.append((normal, min(dot(normal, p) for p in points)))
    vertices = []
    for k in range(3):
        n, b = planes[k]
        m, c = planes[(k + 1) % 3]
        det = n[0] * m[1] - n[1] * m[0]
        if abs(det) <= TOL:
            raise ValueError("Rectas de soporte paralelas")
        vertex = [(b * m[1] - n[1] * c) / det, (n[0] * c - b * m[0]) / det]
        if any(dot(normal, vertex) < bound - TOL for normal, bound in planes):
            raise ValueError("Los semiplanos no encierran un triangulo")
        vertices.append(vertex)
    if any(dot(n, p) < b - TOL for n, b in planes for p in points):
        raise ValueError("El triangulo no contiene todos los vertices")
    area = (
        abs(
            sum(
                p[0] * q[1] - q[0] * p[1]
                for p, q in zip(vertices, vertices[1:] + vertices[:1], strict=True)
            )
        )
        / 2
    )
    if area <= TOL:
        raise ValueError("Triangulo degenerado")
    return vertices, planes, area


def calculate(config):
    """Comprueba identidad, geometria y comparaciones sin redondear la cota."""
    ns = {
        "g": "http://www.opengis.net/gml/3.2",
        "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
    }
    tree = ET.parse(ROOT / config["gml"])
    rc = tree.find(".//cp:nationalCadastralReference", ns).text
    crs = tree.find(".//g:MultiSurface", ns).attrib["srsName"]
    if rc != config["referencia_catastral"] or not crs.endswith(f"/{config['epsg']}"):
        raise ValueError("Referencia o CRS incompatibles")
    rings = tree.findall(".//g:posList", ns)
    if len(rings) != 1:
        raise ValueError("Se requiere un unico anillo sin huecos")
    ring = rings[0]
    values = list(map(float, ring.text.split()))
    if ring.attrib.get("srsDimension") != "2" or len(values) % 2:
        raise ValueError("Coordenadas no bidimensionales")
    utm = [values[i : i + 2] for i in range(0, len(values), 2)]
    if len(utm) < 4 or utm[0] != utm[-1]:
        raise ValueError("Anillo no cerrado")
    utm = utm[:-1]
    origin = utm[0]
    points = [[p[i] - origin[i] for i in range(2)] for p in utm]
    vertices, planes, area = enclosing_triangle(points, config["direcciones_vertices"])
    bound = area / 2
    storage = json.loads((ROOT / config["fuente_almacen"]).read_text(encoding="utf-8"))
    comparisons = []
    for block in ("reserva_sola", "reserva_mas_2_reposiciones"):
        rows = [
            row
            for row in storage["resultados"]
            if row["entregas"] == "ENTREGAS_CONTINUADAS"
            and row["bloque"] == block
            and row["niveles_incluido_suelo"] == 3
        ]
        if not rows:
            raise ValueError(f"Falta el bloque de almacen {block}")
        row = min(rows, key=lambda r: r["superficie_m2"])
        comparisons.append(
            {
                "bloque": block,
                "niveles_incluido_suelo": 3,
                "pasillo_m": row["pasillo_m"],
                "lados_m": row["lados_m"],
                "menor_area_explorada_m2": row["superficie_m2"],
                "excede_cota_cualquier_giro": row["superficie_m2"] > bound + TOL,
            }
        )
    return {
        "configuracion": config,
        "metodo": "Todo rectangulo contenido en un triangulo tiene area no mayor que la mitad de este; la parcela completa esta contenida en el triangulo de soporte.",
        "area_catastral_declarada_m2": float(tree.find(".//cp:areaValue", ns).text),
        "origen_local_utm_m": origin,
        "parcela_vertices_utm_m": utm,
        "triangulo_vertices_utm_m": [
            [p[i] + origin[i] for i in range(2)] for p in vertices
        ],
        "semiplanos_locales": [
            {"normal_interior": n, "cota_producto_escalar_m": b} for n, b in planes
        ],
        "vertices_catastrales_comprobados": len(utm),
        "area_triangulo_exterior_m2": area,
        "cota_superior_rectangulo_m2": bound,
        "retranqueos_aplicados_m": 0,
        "comparaciones": comparisons,
        "limite": config["limite"],
        "huellas_sha256": {
            path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            for path in [
                config["gml"],
                config["fuente_almacen"],
                CONFIG,
                str(Path(__file__).relative_to(ROOT)).replace("\\", "/"),
            ]
        },
    }


def main():
    """Guarda la cota y las comparaciones actuales de Magaz."""
    config = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))
    result = calculate(config)
    (ROOT / "results/emplazamiento/cota-rectangular-magaz.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
