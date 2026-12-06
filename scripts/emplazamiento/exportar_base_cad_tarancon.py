"""Exporta a DXF métrico la hipótesis de salidas de I-12 para AutoTURN."""

import argparse
import math
from pathlib import Path

import ezdxf
from ezdxf import units
from shapely.affinity import translate
from shapely.geometry import box

import calcular_maniobras_preliminares as motor
import diagnosticar_maniobras_implantaciones as diag
from ensayar_salidas_tarancon import VEHICLES, WAIT_OFFSET_M, route, study_case


def route_vertices(trace):
    """Representa el eje trasero de la tractora con rectas y arcos exactos."""
    x, y, heading = trace["start"]
    vertices = []
    for _, length, curvature, direction in trace["segments"]:
        distance = length * direction
        delta = distance * curvature
        vertices.append((x, y, math.tan(delta / 4)))
        if curvature:
            end_heading = heading + delta
            x += (math.sin(end_heading) - math.sin(heading)) / curvature
            y += (math.cos(heading) - math.cos(end_heading)) / curvature
            heading = end_heading
        else:
            x += distance * math.cos(heading)
            y += distance * math.sin(heading)
    return [*vertices, (x, y, 0)]


def write_dxf(output, polylines):
    """Escribe LWPOLYLINE en DXF 2000, con unidades de inserción en metros."""
    drawing = ezdxf.new("R2000", units=units.M)
    modelspace = drawing.modelspace()
    for layer, color, closed, vertices in polylines:
        if layer not in drawing.layers:
            drawing.layers.add(layer, color=color)
        modelspace.add_lwpolyline(
            vertices, format="xyb", close=closed, dxfattribs={"layer": layer}
        )
    with output.open("x", encoding=drawing.output_encoding) as file:
        drawing.write(file)


def export(output):
    config = diag.load(diag.CONFIG)
    case = study_case(config)
    shapes = diag.diagnostic_shapes(case, config)
    polylines = []

    def line(layer, color, points, closed=False):
        polylines.append((layer, color, closed, [(x, y, 0) for x, y in points]))

    def area(layer, color, geometry):
        if geometry.is_empty:
            return
        parts = [geometry] if geometry.geom_type == "Polygon" else geometry.geoms
        for part in parts:
            for ring in [part.exterior, *part.interiors]:
                line(layer, color, list(ring.coords)[:-1], closed=True)

    for key, color in (
        ("parcela", 7),
        ("nave", 1),
        ("almacen", 8),
        ("patio", 3),
        ("personal", 6),
        ("ampliacion", 9),
    ):
        area(key.upper(), color, shapes[key])
    for coords in case["vial_pci_cajas_m"]:
        area("VIAL_PCI", 30, box(*coords))
    area("ESPERAS_ESTUDIO", 2, translate(shapes["esperas"], xoff=WAIT_OFFSET_M))
    line("EJE_ACCESO_CONCEPTUAL", 4, case["acceso_trazado_m"])
    area("ACCESO_CONCEPTUAL", 4, shapes["acceso"])
    for dock in case["trazados_muelles"]["muelles"]:
        name = dock["id"].upper()
        x, y = dock["target_xy_m"]
        line(f"MUELLE_{name}", 7, [(x - 1, y), (x, y), (x + 1, y)])
        line(f"MUELLE_{name}", 7, [(x, y - 1), (x, y), (x, y + 1)])
        for (kind, offset, kwargs), color in zip(VEHICLES, (5, 140, 200), strict=True):
            trace = route(y, offset)
            label = f"{name}_{kind.upper()}"
            polylines.append(
                (f"EJE_REFERENCIA_{label}", color, False, route_vertices(trace))
            )
            tractor, chain, _ = motor.make_vehicle({"geometria": kind}, **kwargs)
            state = [*trace["start"], *([trace["start"][2]] * len(chain))]
            for row in motor.pose_geometry(state, tractor, chain):
                area(f"POSICION_MUELLE_{label}", color, motor.rectangle_for_pose(row))

    write_dxf(output, polylines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Ruta de un DXF nuevo")
    export(parser.parse_args().output)
