"""Guarda los sitios de almacén y muelle, el patio y los recorridos de los camiones que usa el simulador."""

import json

from shapely.geometry import LineString
from shapely.ops import unary_union

import geometria_logistica as geometria
import recorridos_camion as recorridos
from exportar_turno import DESTINO

# Semiancho de la calzada dibujada alrededor de los recorridos.
CALZADA_M = 3.5
PATIO_Z_M = -1.3  # cota del patio respecto a la nave


def calzada(rutas):
    """Firme ilustrativo que cubre todos los recorridos fuera del patio."""
    ejes = [LineString([p[1:3] for p in r["poses"]]).buffer(CALZADA_M) for r in rutas.values()]
    firme = unary_union(ejes).simplify(0.05)
    return [
        {
            "contorno": [[round(v, 2) for v in p] for p in g.exterior.coords[:-1]],
            "huecos": [[[round(v, 2) for v in p] for p in h.coords[:-1]] for h in g.interiors],
        }
        for g in getattr(firme, "geoms", [firme])
    ]


if __name__ == "__main__":
    rutas = recorridos.exportar()
    datos = {
        **geometria.calcular(),
        "patio_z_m": PATIO_Z_M,
        "enganche_m": recorridos.ENGANCHE,
        "rutas": rutas,
        "calzada": calzada(rutas),
    }
    ruta = DESTINO / "logistica.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(
        len(datos["sitios"]), "sitios,", len(datos["aparcamiento"]), "plazas,", len(rutas), "rutas"
    )
