"""Guarda los sitios de almacén y muelle, el patio y los recorridos de los camiones que usa el simulador."""

import json

from shapely.ops import unary_union

import cierre_parcela
import geometria_logistica as geometria
import recorridos_camion as recorridos
from exportar_turno import DESTINO

# Margen entre el barrido de cada camión y el borde de la calzada. Es un criterio propio.
RESGUARDO_M = 1.0
PATIO_Z_M = -1.3  # cota del patio respecto a la nave


def calzada(rutas):
    """Firme que cubre los barridos de todos los recorridos, con los conjuntos largos."""
    barridos = [recorridos.barrido(r["poses"]) for r in rutas.values()]
    # El cierre morfológico une los dos carriles cuando entre ellos queda menos de 3 m.
    return unary_union(barridos).buffer(RESGUARDO_M + 1.5).buffer(-1.5).simplify(0.05)


if __name__ == "__main__":
    rutas = recorridos.exportar()
    datos = {
        **geometria.calcular(),
        "patio_z_m": PATIO_Z_M,
        "enganche_m": recorridos.ENGANCHE,
        "rutas": rutas,
        "cierre": cierre_parcela.calcular(calzada(rutas)),
    }
    ruta = DESTINO / "logistica.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(
        len(datos["sitios"]), "sitios,", len(datos["aparcamiento"]), "plazas,", len(rutas), "rutas"
    )
