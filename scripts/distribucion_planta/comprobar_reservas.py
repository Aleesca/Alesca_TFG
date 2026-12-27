"""Polígonos libres para apartaderos, cargadores y rescate.

Un módulo es el área frontal de referencia de un cargador MiR (``cribar_rutas_compartidas``) con su
frente sobre un pasillo vehicular. Se colocan en el suelo que no ocupa ningún bloque ni pasillo,
a distancia de los corredores y cruces peatonales. No hay envolvente ni radio de giro de los
vehículos: los barridos se contrastan solo con las anchuras de giro ya adoptadas en el cribado.
"""

import json
import math
from collections import defaultdict
from itertools import pairwise

from shapely.geometry import LineString, box
from shapely.ops import unary_union

import almacen_datos as datos
import distribucion_elegida
from simulador import planta

ROOT = datos.ROOT
import cribar_rutas_compartidas as trafico
import simular_trafico as dinamico

DESTINO = "data/distribucion-planta/resultados/reservas.json"
PASO_M = 0.5
SEPARACION_PEATONAL_M = 3.0
GIRO_90_M = {"MiR": 1.90, "MP2000": 2.0, "T300": 0.60, "ALM_5N": 3.40}
# Pasillos en fondo de saco que se evitan para puestos fijos mientras haya alternativa.
PASILLOS_EVITAR = {"TRUNK-DIV-W"}
# Pasillos de servicio de las subflotas sin ruta en el grafo O-D.
PASILLOS_CELDA_CUL01 = ("BR-AL1N", "BR-AL2N", "BR-AL3N", "BR-AL4")
PASILLOS_ALMACEN = ("TRUNK-MID1", "TRUNK-MID2", "TRUNK-DIV-W")
GRUPO_SUBFLOTA = {"TALLER_AL_HORIZ": "Al", "TALLER_FE_HORIZ": "Fe", "TERMICO_OP80": "Te"}
TOLERANCIA = 1e-6


def geometria():
    distribucion = distribucion_elegida.cargar()
    layout = distribucion["layout"]
    elementos = layout["elementos"]
    rect = lambda e: box(e["x_m"], e["y_m"], e["x_m"] + e["ancho_m"], e["y_m"] + e["alto_m"])
    pasillos = {
        e["id"]: rect(e)
        for e in elementos
        if e["categoria"] == "aisle" and min(e["ancho_m"], e["alto_m"]) >= 4.19
    }
    peatonales = [
        rect(e) for e in elementos if e["categoria"] == "aisle" and e["id"] not in pasillos
    ]
    cruces = [
        box(x - 0.01, y - 0.01, x + 0.01, y + 0.01)
        for x, y in (c["ubicacion_m"] for c in distribucion["cruces_catalogados"]["cruces"])
    ]
    nave = box(0, 0, layout["largo_m"], layout["ancho_m"])
    libre = nave.difference(unary_union([rect(e) for e in elementos]))
    return {
        "pasillos": pasillos,
        "exclusion": unary_union([*peatonales, *cruces]),
        "libres": sorted(getattr(libre, "geoms", [libre]), key=lambda p: (-p.area, p.bounds)),
        "reservas": [rect(e) for e in elementos if e["categoria"] == "reserve"],
        "ancho": {
            k: min(v.bounds[2] - v.bounds[0], v.bounds[3] - v.bounds[1])
            for k, v in pasillos.items()
        },
        "puertas": distribucion["validacion_geometrica"][
            "puertas_transferencia_directa_almacen_playa"
        ],
    }


def contactos(poligono, pasillo):
    """Tramos rectos del borde común entre un polígono libre y un pasillo."""
    comun = poligono.boundary.intersection(pasillo.boundary)
    for linea in getattr(comun, "geoms", [comun]):
        if (
            isinstance(linea, LineString)
            and linea.length >= trafico.CARGADOR_MIR_FRENTE_M - TOLERANCIA
        ):
            yield linea.coords[0], linea.coords[-1]


def modulo(inicio, fin, desplazamiento, normal):
    """Rectángulo de frente 4,0 m sobre el contacto y profundidad 4,6 m hacia el polígono."""
    frente, fondo = trafico.CARGADOR_MIR_FRENTE_M, trafico.CARGADOR_MIR_PROFUNDIDAD_M
    (x0, y0), (x1, y1) = inicio, fin
    if math.isclose(y0, y1):
        xa = min(x0, x1) + desplazamiento
        return box(xa, min(y0, y0 + normal * fondo), xa + frente, max(y0, y0 + normal * fondo))
    ya = min(y0, y1) + desplazamiento
    return box(min(x0, x0 + normal * fondo), ya, max(x0, x0 + normal * fondo), ya + frente)


def sitios(g):
    """Módulos que caben, sin solapes, en cada polígono libre y para cada pasillo de acceso."""
    resultado = []
    for i, poligono in enumerate(g["libres"]):
        dentro = poligono.buffer(TOLERANCIA)
        colocados = []
        for nombre, pasillo in g["pasillos"].items():
            for inicio, fin in contactos(poligono, pasillo):
                largo = math.dist(inicio, fin)
                for normal in (1, -1):
                    for k in range(
                        int((largo - trafico.CARGADOR_MIR_FRENTE_M) / PASO_M + TOLERANCIA) + 1
                    ):
                        m = modulo(inicio, fin, k * PASO_M, normal)
                        if (
                            dentro.contains(m)
                            and m.distance(g["exclusion"]) >= SEPARACION_PEATONAL_M
                            and all(m.intersection(c).area < TOLERANCIA for c, _ in colocados)
                        ):
                            colocados.append((m, nombre))
        resultado += [
            {"poligono": i, "acceso": nombre, "caja": [round(v, 2) for v in m.bounds]}
            for m, nombre in colocados
        ]
    return resultado


def grupos_por_pasillo():
    """Grupos de flujo cuyas rutas O-D recorren cada pasillo."""
    red, f = dinamico.Red(), dinamico.flujos()
    por_pasillo = defaultdict(set)
    for fid, grupo, origen, destino, _ in f["base"]:
        nodos = red.ruta(origen, destino, fid)
        for a, b in pairwise(nodos):
            if p := red.pasillo(*((a, b) if a <= b else (b, a))):
                por_pasillo[p].add(grupo)
    return por_pasillo


def servicio(subflotas, por_pasillo, todos):
    """Pasillos desde los que se atiende cada subflota; el rescate puede acceder desde cualquiera."""
    resultado = {
        s: {p for p, gs in por_pasillo.items() if GRUPO_SUBFLOTA[s] in gs}
        for s in subflotas
        if s in GRUPO_SUBFLOTA
    }
    resultado["CUL01_CELDA"] = set(PASILLOS_CELDA_CUL01)
    resultado["ALM_5N_RETRACTIL"] = set(PASILLOS_ALMACEN)
    resultado["RESCATE"] = set(todos)
    return resultado


def asignar(sitios_, requisitos, atiende):
    """Máximo emparejamiento entre módulos y necesidades, evitando fondos de saco si hay alternativa."""

    def _emparejar(indices_req, indices_sit, asignado):
        def intentar(r, visto):
            for j in indices_sit:
                if j in visto or sitios_[j]["acceso"] not in atiende[requisitos[r][0]]:
                    continue
                visto.add(j)
                if j not in asignado or intentar(asignado[j], visto):
                    asignado[j] = r
                    return True
            return False

        return sum(intentar(r, set()) for r in indices_req)

    preferidos = [j for j, s in enumerate(sitios_) if s["acceso"] not in PASILLOS_EVITAR]
    respaldo = [j for j, s in enumerate(sitios_) if s["acceso"] in PASILLOS_EVITAR]
    asignado = {}
    cubiertos = _emparejar(range(len(requisitos)), preferidos, asignado)
    pendientes = [r for r in range(len(requisitos)) if r not in set(asignado.values())]
    if pendientes and respaldo:
        cubiertos += _emparejar(pendientes, respaldo, asignado)
    return cubiertos, {
        f"{requisitos[r][0]}:{requisitos[r][1]}": sitios_[j] for j, r in asignado.items()
    }


def calcular():
    g = geometria()
    intra = datos.load(dinamico.INTRA)
    reservas = {s["id"]: s["standby_fisico_n_mas_1"] for s in intra["subflotas_agv_amr"]}
    encontrados = sitios(g)
    atiende = servicio(reservas, grupos_por_pasillo(), g["pasillos"])
    cargadores = {planta.SUBFLOTAS[g]: n for g, n in planta.CARGADORES.items()}
    requisitos = [
        (s, f"{tipo}{i}")
        for s, n in reservas.items()
        for i, tipo in enumerate(["reserva"] * n + ["cargador"] * cargadores.get(s, 1))
    ] + [("RESCATE", "rescate")]
    cubiertos, asignacion = asignar(encontrados, requisitos, atiende)
    accesos = sorted({x["acceso"] for x in encontrados})
    return {
        "hipotesis": {
            "modulo_frente_m": trafico.CARGADOR_MIR_FRENTE_M,
            "modulo_profundidad_m": trafico.CARGADOR_MIR_PROFUNDIDAD_M,
            "paso_busqueda_m": PASO_M,
            "separacion_a_corredores_y_cruces_peatonales_m": SEPARACION_PEATONAL_M,
            "anchura_giro_90_m": GIRO_90_M,
            "banda_peatonal_m": trafico.BANDA_PEATONAL_M,
            "necesidades": {
                s: [t for s2, t in requisitos if s2 == s]
                for s in dict.fromkeys(s for s, _ in requisitos)
            },
        },
        "suelo_libre": {
            "area_total_m2": round(sum(p.area for p in g["libres"]), 2),
            "poligonos": [
                {"id": i, "area_m2": round(p.area, 2), "caja": [round(v, 2) for v in p.bounds]}
                for i, p in enumerate(g["libres"])
            ],
            "poligonos_que_admiten_modulo": sorted({x["poligono"] for x in encontrados}),
        },
        "reservas_de_flexibilidad": {
            "area_m2": round(sum(r.area for r in g["reservas"]), 2),
            "bloques": len(g["reservas"]),
        },
        "modulos": {
            "total": len(encontrados),
            "por_pasillo_de_acceso": {
                p: sum(x["acceso"] == p for x in encontrados) for p in accesos
            },
            "sitios": encontrados,
        },
        "cobertura_de_necesidades": {
            "necesarios": len(requisitos),
            "cubiertos": cubiertos,
            "sin_sitio": [f"{s}:{t}" for s, t in requisitos if f"{s}:{t}" not in asignacion],
            "accesos_por_subflota": {
                s: sorted({x["acceso"] for x in encontrados} & a) for s, a in atiende.items()
            },
            "asignacion": {
                k: {"poligono": v["poligono"], "acceso": v["acceso"], "caja": v["caja"]}
                for k, v in asignacion.items()
            },
        },
        "margen_de_giro_90_m": {
            p: {
                v: round(g["ancho"][p] - trafico.BANDA_PEATONAL_M - w, 2)
                for v, w in GIRO_90_M.items()
            }
            for p in accesos
        },
        "puertas_de_transferencia": [
            {
                "almacen": p["almacen"],
                "playa": p["playa"],
                "paso_m": p["paso_m"],
                "tipo_paso": "paso_recto",
                "giro_90_en_puerta": False,
                "nota": "Paso recto entre almacén y playa; no equivale a un giro a 90° ni valida el barrido con carga.",
            }
            for p in g["puertas"]
        ],
        "limites": [
            "El módulo es el área frontal de referencia de un cargador MiR; espera y rescate usan el mismo rectángulo.",
            "Faltan largo, anchura con campo de protección y radio de giro de cada vehículo: no hay barrido cargado ni curva de entrada.",
            "No hay salidas de evacuación en los datos; el rescate solo evita corredores y cruces peatonales.",
            "El suelo libre es el residuo geométrico del encaje; no sustituye la retícula de pilares ni los servicios.",
        ],
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False)
    c = resultado["cobertura_de_necesidades"]
    print(
        json.dumps(
            {
                "modulos": resultado["modulos"]["total"],
                "necesarios": c["necesarios"],
                "cubiertos": c["cubiertos"],
                "sin_sitio": c["sin_sitio"],
            },
            ensure_ascii=False,
        )
    )
