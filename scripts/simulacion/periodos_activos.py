"""Cuello retrospectivo por máquina individual, con intervalos semiabiertos."""

import math
from collections import defaultdict
from itertools import pairwise

from programa_anual import RECURSOS_MANUALES


def periodos(eventos):
    por_unidad = defaultdict(list)
    for tipo in ("fases", "incidentes"):
        for e in eventos[tipo]:
            if e["recurso"] in RECURSOS_MANUALES:
                continue
            a, b = e["inicio_s"], e["fin_s"]
            if tipo == "incidentes":
                a = max(a, e["reparacion_s"])
            if b > a:
                por_unidad[e["recurso"], e["unidad"]].append((a, b))
    for puesto, tramos in por_unidad.items():
        tramos.sort()
        inicio, fin = tramos[0]
        for x, y in tramos[1:]:
            if x > fin + 1e-9:
                yield inicio, fin, puesto
                inicio = x
            fin = max(fin, y)
        yield inicio, fin, puesto


def barrer(intervalos):
    cambios = defaultdict(list)
    for tramo in intervalos:
        a, b, _ = tramo
        cambios[a].append(tramo)
        cambios[b].append(tramo)
    activos = set()
    for a, b in pairwise(sorted(cambios)):
        activos.symmetric_difference_update(cambios[a])
        if activos:
            yield a, b, activos


def diagnostico(eventos, inicio, fin):
    # Se decide con las duraciones completas antes de recortar la atribución.
    # En los bordes se conservan también los líderes del intervalo adyacente.
    tramos = list(periodos(eventos))
    lideres = set()
    for _, _, activos in barrer(tramos):
        mayor = max(b - a for a, b, _ in activos)
        lideres.update(t for t in activos if math.isclose(t[1] - t[0], mayor, abs_tol=1e-7))
    cambios = []
    for a, b, activos in barrer(lideres):
        if b <= inicio or a >= fin:
            continue
        puestos = sorted(p for _, _, p in activos)
        if cambios and cambios[-1]["fin_s"] == a and cambios[-1]["puestos"] == puestos:
            cambios[-1]["fin_s"] = min(fin, b)
        else:
            cambios.append({"inicio_s": max(a, inicio), "fin_s": min(b, fin), "puestos": puestos})
    return {"periodos": [t for t in tramos if t[0] < fin and t[1] > inicio], "cuellos": cambios}
