"""Comprobación parcial de maniobras y esperas de U-45-COM.

Coordenadas de nave: Oeste x=0 y Sur y=0. Los recorridos ensayados se
limitan a la playa de muelles. Quedan fuera los accesos, la entrada a
las plazas de espera y los márgenes operativos.
"""

import json
import math
from itertools import combinations
from pathlib import Path

from shapely.geometry import box

import almacen_datos as datos
import calcular_maniobras_preliminares as motor
from _encaje_iu_grafo import build_aisle_graph_and_distances
from calcular_encaje_comercial import _distancia_od_layout
from diagnosticar_maniobras_implantaciones import simulate_route

RESULTADOS = Path(__file__).resolve().parents[2] / "data/distribucion-planta/resultados"
VEHICULO = {"geometria": "convencional"}
FRENTES = {"OUT": (59.4, 71.4), "IN": (76.4, 88.4)}
PLAYA = box(-32, 0, 0, 125.2)
PLAZAS = (box(-36, 8, -32, 28), box(-36, 97, -32, 117))
RADIO_SALIDA_M = 15.0
RECTA_SALIDA_M = 20.0
RECTA_SALIDA_CUATRO_MUELLES_M = 19.0


def unidades_estudio(tractor, semirremolque):
    """Calcula la envolvente alineada del articulado y su posición en cada espera."""
    largo_trasero = semirremolque["rear_m"] - tractor["hitch_from_rear_axle_m"]
    largo = largo_trasero + tractor["front_m"]
    ancho = max(tractor["width_m"], semirremolque["width_m"])
    esperas = [
        box(
            -34 - ancho / 2,
            plaza.bounds[1] + 2,
            -34 + ancho / 2,
            plaza.bounds[1] + 2 + largo,
        )
        for plaza in PLAZAS
    ]
    return largo_trasero, largo, ancho, esperas


def salidas(ds=0.1):
    """Ensaya dos salidas serializadas y su inversión cinemática, sin accesos."""
    tractor, chain, _ = motor.make_vehicle(VEHICULO)
    largo_trasero, largo, ancho, esperas = unidades_estudio(tractor, chain[0])
    centro_out = sum(FRENTES["OUT"]) / 2
    centro_in = sum(FRENTES["IN"]) / 2
    results = {}
    for name, y, other_y, sign in (
        ("OUT", centro_out, centro_in, 1),
        ("IN", centro_in, centro_out, -1),
    ):
        segments = segmentos_salida(sign)
        route = {"start": [-largo_trasero, y, math.pi], "segments": segments}
        sweep, _, _, _, _, _, joints, rows, *_ = simulate_route(VEHICULO, route, ds=ds)
        parked = box(-largo, other_y - ancho / 2, 0, other_y + ancho / 2)
        # Integrar desde la pose final con mandos invertidos en orden inverso.
        state = [*rows[0]["center"], *(row["heading_rad"] for row in rows)]
        for _, length, curvature, _ in reversed(segments):
            remaining = length
            while remaining > 1e-9:
                step = min(ds, remaining)
                state = motor.rk4_step(
                    state, step, curvature, -1, chain, tractor["hitch_from_rear_axle_m"]
                )
                remaining -= step
        results[name] = {
            "radio_eje_tractor_m": RADIO_SALIDA_M,
            "recta_despues_giro_m": RECTA_SALIDA_M,
            "limites_barrido_xy_m": [round(x, 4) for x in sweep.bounds],
            "profundidad_maxima_m": round(-sweep.bounds[0], 4),
            "area_fuera_patio_m2": round(sweep.difference(PLAYA).area, 6),
            "distancia_vehiculo_atracado_m": round(sweep.distance(parked), 4),
            "distancia_minima_esperas_m": round(
                min(sweep.distance(w) for w in esperas), 4
            ),
            "articulacion_maxima_deg": joints[0]["maximo_absoluto_deg"],
            "articulacion_final_deg": joints[0]["final_deg"],
            "error_retorno_eje_m": round(
                math.hypot(state[0] + largo_trasero, state[1] - y), 8
            ),
            "error_retorno_angulos_deg": [
                round(math.degrees(motor.wrap_angle(a - math.pi)), 8) for a in state[2:]
            ],
        }
    return results


def segmentos_salida(sign, recta_m=RECTA_SALIDA_M):
    return [
        ("giro", RADIO_SALIDA_M * math.pi / 2, sign / RADIO_SALIDA_M, 1),
        ("recta", recta_m, 0, 1),
    ]


def centros_cuatro_muelles():
    return {
        flujo: [(bajo + alto) / 2 + offset for offset in (-3.0, 3.0)]
        for flujo, (bajo, alto) in FRENTES.items()
    }


def salidas_cuatro_muelles(ds=0.1, *, hacia_sur=False):
    """Criba cuatro ejes centrados en los frentes con tres tráileres atracados."""
    tractor, chain, _ = motor.make_vehicle(VEHICULO)
    largo_trasero, largo, ancho, esperas = unidades_estudio(tractor, chain[0])
    ejes = {
        f"{flujo}-{numero}": y
        for flujo, centros in centros_cuatro_muelles().items()
        for numero, y in enumerate(centros, 1)
    }
    atracados = {
        puerta: box(-largo, y - ancho / 2, 0, y + ancho / 2)
        for puerta, y in ejes.items()
    }
    resultados = {}
    for puerta, y in ejes.items():
        es_puerta_norte = puerta.endswith("-2")
        signo = 1 if hacia_sur or not es_puerta_norte else -1
        avance_m = 3.0 if hacia_sur and es_puerta_norte else 0.0
        segmentos = segmentos_salida(signo, RECTA_SALIDA_CUATRO_MUELLES_M)
        if avance_m:
            segmentos.insert(0, ("avance_alineado", avance_m, 0, 1))
        ruta = {
            "start": [-largo_trasero, y, math.pi],
            "segments": segmentos,
        }
        barrido, _, _, _, _, _, juntas, *_ = simulate_route(VEHICULO, ruta, ds=ds)
        resultados[puerta] = {
            "eje_y_m": round(y, 4),
            "sentido_giro": signo,
            "avance_alineado_m": avance_m,
            "recta_despues_giro_m": RECTA_SALIDA_CUATRO_MUELLES_M,
            "limites_barrido_xy_m": [round(x, 4) for x in barrido.bounds],
            "articulacion_final_deg": juntas[0]["final_deg"],
            "profundidad_maxima_m": round(-barrido.bounds[0], 4),
            "area_fuera_patio_m2": round(barrido.difference(PLAYA).area, 6),
            "holgura_atracados_min_m": round(
                min(
                    barrido.distance(cuerpo)
                    for nombre, cuerpo in atracados.items()
                    if nombre != puerta
                ),
                4,
            ),
            "holgura_esperas_min_m": round(
                min(barrido.distance(e) for e in esperas), 4
            ),
        }
    return resultados


def calcular():
    """Mide barridos exactos para conjuntos inicialmente alineados y rectos."""
    tractor, chain, _ = motor.make_vehicle(VEHICULO)
    _, length, width, waits = unidades_estudio(tractor, chain[0])
    # Cola inicial a 14,375 m de fachada; se retrocede hasta la cara x=0.
    reverse = 14.375
    centers = centros_cuatro_muelles()
    sweeps = {
        f"{name}-{i}": box(-length - reverse, y - width / 2, 0, y + width / 2)
        for name, ys in centers.items()
        for i, y in enumerate(ys, 1)
    }
    pairs = list(combinations(sweeps.items(), 2))
    return {
        "modelo": "Retrocesos rectos y salidas con giro ensayados por separado; sin acceso.",
        "longitud_conjunto_m": round(length, 3),
        "ancho_conjunto_m": width,
        "frentes_y_m": FRENTES,
        "centros_puertas_y_m": centers,
        "retroceso_m": reverse,
        "longitud_barrida_m": round(length + reverse, 3),
        "barridos_dentro_patio": all(PLAYA.covers(s) for s in sweeps.values()),
        "distancia_minima_entre_barridos_m": round(
            min(a.distance(b) for (_, a), (_, b) in pairs), 3
        ),
        "vehiculos_dentro_de_sus_plazas": all(
            plaza.covers(vehiculo)
            for plaza, vehiculo in zip(PLAZAS, waits, strict=True)
        ),
        "distancia_minima_esperas_barridos_m": round(
            min(p.distance(s) for p in waits for s in sweeps.values()), 3
        ),
        "holgura_espera_lateral_m": round((4 - width) / 2, 3),
        "longitud_fondo_saco_m": 42.4,
        "ancho_fondo_saco_m": 5.0,
        "bolsa_referencia_i_m": [19.5, 16.0],
        "ancho_adicional_bolsa_referencia_m": 11.0,
        "ensayo_bolsa_pegada_a_fachada": {
            "caja_xy_m": [0, 71.4, 19.5, 87.4],
            "solape_op_in_m2": round(
                box(0, 71.4, 19.5, 87.4).intersection(box(0, 76.4, 42, 88.4)).area, 3
            ),
            "nota": "Una ubicación de ejemplo, no demuestra que no exista otra solución.",
        },
        "salidas_y_retroceso_inverso": salidas(),
        "salidas_cuatro_muelles_dos_esperas_ocupadas": salidas_cuatro_muelles(),
        "salidas_cuatro_muelles_hacia_sur": salidas_cuatro_muelles(hacia_sur=True),
        "limites": [
            "Las trayectorias se limitan al patio. El enlace con portería, calle y esperas queda fuera del modelo.",
            "El retroceso inverso parte de la articulación final indicada, no de un vehículo perfectamente alineado.",
            "La unión de poses discretas no es un barrido continuo certificado; no se conoce el límite de giro del vehículo real.",
            "Las separaciones son geométricas y no incluyen holgura de seguridad ni obstáculos.",
            "La bolsa de I es una referencia geométrica, no una exigencia demostrada para U; falta el equipo y su trayectoria.",
            "La caja exterior y la operación simultánea completa no quedan validadas.",
        ],
    }


def contrastar_troncal():
    """Comprueba los pares internos dejando fuera de ruta 36 m del extremo oeste."""
    layout = datos.load(
        RESULTADOS / "encaje-comercial.json", pointer="/layouts/U-45/layout"
    )
    pares = datos.load(
        RESULTADOS / "encaje-espacial-iu.json",
        pointer="/intralogistica_y_distancias/matriz_origen_destino",
    )
    inicio = 36.0
    variante = dict(
        layout,
        elementos=[
            dict(bloque, x_m=inicio, ancho_m=round(bloque["ancho_m"] - inicio, 3))
            if bloque["id"] == "TRUNK-DIV-W"
            else bloque
            for bloque in layout["elementos"]
        ],
    )
    base = build_aisle_graph_and_distances(layout)["distancia_fn"]
    red = build_aisle_graph_and_distances(variante)
    cambios = {}
    for par in pares:
        original = _distancia_od_layout(base, par["origen"], par["destino"])
        corta = _distancia_od_layout(red["distancia_fn"], par["origen"], par["destino"])
        if original != corta:
            cambios[par["id"]] = [original, corta]
    return {
        "tramo_excluido_m": inicio,
        "pares_conectados": len(pares),
        "distancias_eje_modificadas_m": cambios,
        "extremo_grafo": [
            hoja["punto_m"]
            for hoja in red["nodos_hoja_grafo_ejes"]
            if "TRUNK-DIV-W" in hoja["aisles"]
        ],
    }


if __name__ == "__main__":
    resultado = calcular()
    resultado["contraste_grafo_troncal"] = contrastar_troncal()
    print(json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False))
