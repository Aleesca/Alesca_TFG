"""Medidas de la ventana visible y de la cohorte que sale físicamente en ella."""

import math
from collections import Counter
from statistics import fmean

from periodos_activos import diagnostico
from programa_anual import RECURSOS_MANUALES
from simulacion_estocastica.ventanas import _resumir_estaciones_ventana, percentil


def inventario(filas, inicial, a, b):
    # Salidas y entradas simultáneas forman un único cambio de inventario.
    cambios = Counter()
    for _, entrada, salida in filas:
        if a <= entrada < b:
            cambios[entrada] += 1
        if a <= salida < b:
            cambios[salida] -= 1
    anterior, nivel, pico, area = a, inicial, 0, 0.0
    for t, delta in sorted(cambios.items()) + [(b, 0)]:
        if t > anterior:
            pico = max(pico, nivel)
            area += nivel * (t - anterior)
        nivel += delta
        anterior = t
    return {"media": area / (b - a), "maximo": pico, "deriva": nivel - inicial}


def contraste_little(filas, a, b, wip):
    """Filtro conservador de estabilidad, sin asumir equilibrio por la duración del turno."""
    medio = (a + b) / 2
    salidas = [y - x for _, x, y in filas if a <= y < b]
    primera = sum(a <= y < medio for _, _, y in filas)
    entradas = sum(a <= x < medio for _, x, _ in filas)
    if not salidas or wip["deriva"] or entradas != primera or 2 * primera != len(salidas):
        return None
    producto = sum(salidas) / (b - a)
    return {
        "caudal_por_h": len(salidas) * 3600 / (b - a),
        "wip_implicito": producto,
        "diferencia_piezas": wip["media"] - producto,
    }


def estado(tipo, e):
    if tipo != "fases":
        return tipo
    if not e["fase"]:
        return "preparacion"
    return "automatico" if e["persona"] is None else "manual"


def resumen(res, parque, balance, fin_medida):
    ini, fin = res.instantaneas_cortes
    a, b = ini.instante_s, fin.instante_s
    estaciones = _resumir_estaciones_ventana(
        ini, fin, parque, b - a, recursos_manuales=RECURSOS_MANUALES, calidad_eta=None
    )
    campos = ("proceso_s", "preparacion_s", "bloqueo_s", "reparacion_s", "espera_mantenimiento_s")
    salidas = {
        f: {i: y - x for i, x, y in filas if a <= y < b} for f, filas in res.salidas_piezas.items()
    }
    tiempos = {f: Counter() for f in balance}
    puestos = {(r, u): Counter() for r, n in parque.items() for u in range(n)}
    for tipo, filas in res.eventos.items():
        for e in filas:
            x, y = e["inicio_s"], e["fin_s"]
            k = estado(tipo, e)
            if e["piezas"]:
                f = e["familia"]
                n = sum(i in salidas[f] for i in e["piezas"])
                if n:
                    tiempos[f][k] += n * ((e["entrega_s"] if tipo == "misiones" else y) - x)
            if (
                tipo not in ("fases", "esperas_personal", "bloqueos", "incidentes")
                or x >= b
                or y <= a
            ):
                continue
            p = puestos[e["recurso"], e["unidad"]]
            if tipo == "incidentes":
                t = min(y, max(x, e["reparacion_s"]))
                p["espera_mantenimiento"] += max(0, min(t, b) - max(x, a))
                x, k = t, "programada" if e["parada"] else "reparacion"
            p[k] += max(0, min(y, b) - max(x, a))
    for p in puestos.values():
        libre = b - a - p.total()
        if libre < -1e-6:
            raise ValueError("Ocupación superior a la ventana")
        p["libre"] = max(0, libre)
    # Los cortes incluyen las paradas programadas en reparación. En el reparto
    # de tiempo son categorías disjuntas para no descontar dos veces el preventivo.
    for r, n in parque.items():
        total = sum((puestos[r, u] for u in range(n)), Counter())
        medidas = (
            total["automatico"] + total["manual"],
            total["preparacion"],
            total["bloqueos"],
            total["reparacion"] + total["programada"],
            total["espera_mantenimiento"],
        )
        for campo, segundos in zip(campos, medidas, strict=True):
            if not math.isclose(estaciones[r][campo], segundos, abs_tol=1e-5):
                raise ValueError(f"{r}: {campo} no concuerda con los cortes")
    familias = {}
    for f, filas in res.salidas_piezas.items():
        paso = list(salidas[f].values())
        if not math.isclose(sum(paso), tiempos[f].total(), abs_tol=1e-5):
            raise ValueError(f"Tiempo de paso sin conciliar en {f}")
        wip = inventario(filas, balance[f]["inicial"], a, b)
        familias[f] = {
            "wip": wip,
            "little": contraste_little(filas, a, b, wip),
            "paso_s": {
                "media": fmean(paso),
                "mediana": percentil(paso, 0.5),
                "p90": percentil(paso, 0.9),
                "p95": percentil(paso, 0.95),
                "media_por_estado": {k: v / len(paso) for k, v in tiempos[f].items()},
            }
            if paso
            else None,
        }
    series = {
        "balance": ("piezas", "familia", "inventario en cortes y diferencias de contadores"),
        "familias.wip": ("piezas", "familia", "media temporal, máximo y deriva"),
        "familias.paso_s": (
            "s",
            "salida física por familia",
            "media y cuantiles de recorridos completos",
        ),
        "estaciones": ("s", "recurso", "diferencia de acumulados"),
        "puestos_s": ("s", "unidad", "suma de intersecciones por estado"),
        "actividad": ("s", "unidad", "periodos completos y solapes de líderes"),
        "cola_horaria": ("piezas", "cola medida y hora completa", "máximo"),
    }
    return {
        "series": {
            nombre: {
                "unidad": unidad,
                "intervalo_s": [a, b],
                "granularidad": granularidad,
                "agregacion": agregacion,
            }
            for nombre, (unidad, granularidad, agregacion) in series.items()
        },
        "ventana": {
            "intervalo_s": [a, b],
            "balance": balance,
            "familias": familias,
            "actividad": diagnostico(res.eventos, a, b),
            "estaciones": {r: {k: v[k] for k in campos} for r, v in estaciones.items()},
            "puestos_s": [
                {"recurso": r, "unidad": u, "tiempos": p} for (r, u), p in puestos.items()
            ],
            "cola_horaria": {
                "unidad": "piezas",
                "granularidad_s": 3600,
                "agregacion": "máximo por cola medida",
                "series": [
                    {
                        "cola": cola,
                        "horas": {
                            h: n for h, n in horas.items() if a <= h * 3600 and (h + 1) * 3600 <= b
                        },
                    }
                    for cola, horas in res.cola_horaria.items()
                ],
            },
        },
        "corrida": {
            "fin_medida_s": fin_medida,
            "fin_vaciado_s": res.makespan_s,
            "laboratorio_s": res.ocupacion_equipo_lab_s,
            "preventivo_s": res.preventivo_ejecutado_s,
            "recarga_flota_s": res.tiempo_recarga_flota_s,
        },
    }
