"""Mide el vial PCI dibujado con las esperas ocupadas.

Usa la recta de 5 m, la corona de 5,3 m y 12,5 m con 7,2 m libres y la banda
de maniobra de 6 m del RD 164/2025. La fachada del 15 % es la de la
especificación: 95,46 m sobre 636,4 m. No define un vehículo de bomberos.
"""

import json
import math
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "data/emplazamiento/encajes-finalistas.json"
OUTPUT = ROOT / "data/emplazamiento/resultados/giros-pci-esperas.json"
INNER_RADIUS_M = 5.3
OUTER_RADIUS_M = 12.5
STRAIGHT_WIDTH_M = 5.0
MANEUVER_WIDTH_M = 6.0
FACADE_FRACTION = 0.15


def sector(cx, cy, r_in, r_out, a0, a1, n=48):
    """Corona circular del giro, entre dos rumbos."""
    outer = [
        (
            cx + r_out * math.cos(a0 + (a1 - a0) * i / n),
            cy + r_out * math.sin(a0 + (a1 - a0) * i / n),
        )
        for i in range(n + 1)
    ]
    inner = [
        (
            cx + r_in * math.cos(a1 - (a1 - a0) * i / n),
            cy + r_in * math.sin(a1 - (a1 - a0) * i / n),
        )
        for i in range(n + 1)
    ]
    return Polygon(outer + inner)


def fits(road, cx, cy, r_in, r_out, a0, a1):
    """La corona cabe entera en el vial libre."""
    return sector(cx, cy, r_in, r_out, a0, a1).within(road.buffer(1e-6))


def max_outer_radius(road, cx, cy, a0, a1):
    """Mayor radio exterior que cabe con el radio interior de 5,3 m."""
    if not fits(road, cx, cy, INNER_RADIUS_M, INNER_RADIUS_M + 0.05, a0, a1):
        return None
    lo, hi = INNER_RADIUS_M, INNER_RADIUS_M + 30
    best = None
    for _ in range(30):
        mid = (lo + hi) / 2
        if fits(road, cx, cy, INNER_RADIUS_M, mid, a0, a1):
            best = mid
            lo = mid
        else:
            hi = mid
    return None if best is None else round(best, 2)


def legs(boxes):
    """Separa los cuatro tramos del bucle y sus esquinas interiores."""
    vertical = [b for b in boxes if (b[3] - b[1]) > (b[2] - b[0])]
    horizontal = [b for b in boxes if (b[2] - b[0]) > (b[3] - b[1])]
    west = min(vertical, key=lambda b: (b[0] + b[2]) / 2)
    east = max(vertical, key=lambda b: (b[0] + b[2]) / 2)
    south = min(horizontal, key=lambda b: (b[1] + b[3]) / 2)
    north = max(horizontal, key=lambda b: (b[1] + b[3]) / 2)
    named = {"oeste": west, "este": east, "sur": south, "norte": north}
    corners = {
        "suroeste": (west[2], south[3], math.pi, 1.5 * math.pi),
        "noroeste": (west[2], north[1], math.pi / 2, math.pi),
        "sureste": (east[0], south[3], -math.pi / 2, 0),
        "noreste": (east[0], north[1], 0, math.pi / 2),
    }
    return named, corners


def measure(case):
    """Mide anchos, coronas y fachada con las esperas restadas del vial."""
    pci_boxes = [box(*coords) for coords in case["vial_pci_cajas_m"]]
    wait_boxes = [box(*coords) for coords in case["esperas_cajas_m"]]
    pci = unary_union(pci_boxes)
    waits = unary_union(wait_boxes)
    free = pci.difference(waits)
    named, corners = legs(case["vial_pci_cajas_m"])
    nx0, ny0, nx1, ny1 = case["nave_caja_m"]
    perimeter = 2 * ((nx1 - nx0) + (ny1 - ny0))
    bands = {
        "oeste": box(nx0 - MANEUVER_WIDTH_M, ny0, nx0, ny1),
        "este": box(nx1, ny0, nx1 + MANEUVER_WIDTH_M, ny1),
        "sur": box(nx0, ny0 - MANEUVER_WIDTH_M, nx1, ny0),
        "norte": box(nx0, ny1, nx1, ny1 + MANEUVER_WIDTH_M),
    }
    stretches = []
    for side, coords in named.items():
        width = min(coords[2] - coords[0], coords[3] - coords[1])
        length = max(coords[2] - coords[0], coords[3] - coords[1])
        leg = box(*coords)
        stretches.append(
            {
                "lado": side,
                "ancho_m": round(width, 2),
                "largo_m": round(length, 2),
                "solape_esperas_m2": round(leg.intersection(waits).area, 3),
            }
        )
    corner_rows = []
    crown_fits = False
    for side, (cx, cy, a0, a1) in corners.items():
        contained = fits(free, cx, cy, INNER_RADIUS_M, OUTER_RADIUS_M, a0, a1)
        crown_fits = crown_fits or contained
        corner_rows.append(
            {
                "esquina": side,
                "centro_m": [round(cx, 2), round(cy, 2)],
                "contiene_corona_5_3_12_5": contained,
                "radio_exterior_maximo_m": max_outer_radius(free, cx, cy, a0, a1),
            }
        )
    facades = []
    accessible = 0.0
    for side, band in bands.items():
        length = (ny1 - ny0) if side in {"oeste", "este"} else (nx1 - nx0)
        on_pci = band.intersection(pci)
        free_of_waits = on_pci.difference(waits)
        accessible_length = free_of_waits.area / MANEUVER_WIDTH_M
        accessible += accessible_length
        facades.append(
            {
                "lado": side,
                "longitud_fachada_m": round(length, 2),
                "banda_6_m_sobre_pci_libre_de_esperas_m": round(accessible_length, 2),
            }
        )
    return {
        "espacio_id": case["espacio_id"],
        "nombre": case.get("nombre"),
        "esperas": len(case["esperas_cajas_m"]),
        "solape_esperas_pci_m2": round(pci.intersection(waits).area, 3),
        "distancia_esperas_pci_m": round(waits.distance(pci), 3),
        "ancho_recto_minimo_m": min(row["ancho_m"] for row in stretches),
        "cumple_recta_5_m": min(row["ancho_m"] for row in stretches) + 1e-9
        >= STRAIGHT_WIDTH_M,
        "cumple_corona_curva": crown_fits,
        "perimetro_nave_m": round(perimeter, 2),
        "fachada_15_por_ciento_m": round(perimeter * FACADE_FRACTION, 2),
        "fachada_accesible_sobre_pci_m": round(accessible, 2),
        "cumple_fachada_15_por_ciento": accessible + 1e-9
        >= perimeter * FACADE_FRACTION,
        "tramos": stretches,
        "esquinas": corner_rows,
        "fachadas": facades,
    }


def calculate():
    """Mide las implantaciones con un vial dibujado mediante cajas."""
    config = datos.load(CONFIG)
    return {
        "alcance": (
            "Vial PCI de los encajes, con las cajas de espera ocupadas y "
            "restadas. La corona se prueba en la esquina interior de cada "
            "giro. No mide la calle ni un vehículo del SEIS."
        ),
        "criterios_m": {
            "recta": STRAIGHT_WIDTH_M,
            "radio_interior": INNER_RADIUS_M,
            "radio_exterior": OUTER_RADIUS_M,
            "ancho_curva": round(OUTER_RADIUS_M - INNER_RADIUS_M, 2),
            "banda_maniobra": MANEUVER_WIDTH_M,
            "fraccion_fachada": FACADE_FRACTION,
        },
        "fuente": "data/emplazamiento/encajes-finalistas.json",
        "resultados": [measure(case) for case in config["casos"] if "vial_pci_cajas_m" in case],
        "viales_curvos_en_cad": {
            case["espacio_id"]: case["plano_vial_pci"]
            for case in config["casos"]
            if "plano_vial_pci" in case
        },
    }


if __name__ == "__main__":
    result = calculate()
    datos.save(OUTPUT, result, ensure_ascii=False, indent=2, suffix="\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
