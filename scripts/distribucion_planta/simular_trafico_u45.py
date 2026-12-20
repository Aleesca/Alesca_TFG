"""Tráfico dinámico de U-45-COM: paso alterno, cruces, portapiezas, relevos peatonales y auxiliares.

Cada misión reserva su ruta completa (ida, descarga y vuelta) por ventanas de tiempo y espera en
origen hasta que todas están libres. Un tramo de pasillo no admite dos vehículos en sentido
contrario cuando, descontada la banda peatonal, no caben dos; cada nodo se ocupa un instante.
"""

import heapq
import json
import math
import random
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path

import almacen_datos as datos

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/simulacion"))
import dimensionar_intralogistica_u45 as des  # noqa: E402
import dimensionar_relevistas_u45 as rel  # noqa: E402
import simular_cobertura_turno_u45 as sim  # noqa: E402

DESTINO = "data/distribucion-planta/resultados/trafico-dinamico-u45.json"
INTRA = "data/fabricacion/resultados/intralogistica-automatizada-u45.json"
HORIZONTE_H = 72.0
SEMILLAS = (20261209, 20261210, 20261211)
BANDA_PEATONAL_M = 1.2
ANCHO_DOS_VEHICULOS_M = 3.8
PASO_NODO_S = 3.0
VELOCIDAD = des.VELOCIDAD_NAVE_M_S
MANIOBRA_S = des.MANIOBRA_S
CRUCE_PEATONAL = "CR-U-COM-05"
TRONCAL_CRUCE = "TRUNK-AL-C"
VENTANA_CAMBIO_MIN = 35
RESIDUAL = 2
SUBFLOTA = {
    "Man": "RESIDUAL",
    "Te": "TERMICO_OP80",
    "Al": "TALLER_AL_HORIZ",
    "Fe": "TALLER_FE_HORIZ",
    "Port_Al": "TALLER_AL_HORIZ",
    "Port_Fe": "TALLER_FE_HORIZ",
}
# Cola de vehículo: residual no gestionado por el FMS, cesta térmica, taller y vacíos de portapiezas.
PRIORIDAD = {"Man": 0, "Te": 1, "Al": 2, "Fe": 2, "Port_Al": 3, "Port_Fe": 3}
GRUPOS = {
    "Al": des.FLUJOS_AL_TALLER,
    "Fe": des.FLUJOS_FE_TALLER,
    "Te": des.FLUJOS_TERMICO,
    "Man": {"W-01", "W-02", "W-03A"},
}


class Red:
    """Grafo de ejes de U-45-COM con ancho de pasillo y cruces catalogados."""

    def __init__(self):
        u45 = datos.load(des.ENCAJE_COMERCIAL)["layouts"]["U-45"]
        layout = u45["layout"]
        self.graph, self.ports, _, self.points, _, _ = des._construir_grafo_detalle(layout)
        self.ancho = {
            e["id"]: min(e["ancho_m"], e["alto_m"])
            for e in layout["elementos"]
            if e["id"] in self.points
        }
        self.cruces = {c["id"]: tuple(c["ubicacion_m"]) for c in u45["cruces_catalogados"]["cruces"]}

    @cache  # noqa: B019
    def pasillo(self, a, b):
        """Pasillo más estrecho que contiene el tramo, o None si es un enlace o una puerta."""
        comunes = [p for p, pts in self.points.items() if a in pts and b in pts]
        return min(comunes, key=self.ancho.__getitem__) if comunes else None

    def ruta(self, origen, destino, flujo):
        o = des._mapear_nodo_u45(origen, True, flujo)
        d = des._mapear_nodo_u45(destino, False, flujo)
        nodos = des._trazar_ruta_corta(self.graph, self.ports, self.points, o, d)["nodos"]
        return [tuple(n) for n in nodos]


def flujos():
    """Flujos de taller y residuales, vacíos de portapiezas y la cota de W-03B."""
    intra = datos.load(INTRA)
    medidos = {f["id"]: f for f in intra["desglose_cargas_y_flujos_u45"]["flujos_od_medidos"]}
    lista = [
        (fid, grupo, medidos[fid]["origen"], medidos[fid]["destino"], int(medidos[fid]["viajes_anuales"]))
        for grupo, ids in GRUPOS.items()
        for fid in sorted(ids)
    ]
    vacios = intra["desglose_cargas_y_flujos_u45"]["analisis_corredores_y_opcion_op_in"][
        "retorno_interior_vacio_sin_od_en_matriz"
    ]["por_familia"]
    portapiezas = []
    for clave, v in vacios.items():
        origen, destino = (x.strip() for x in v["tramo"].split("->"))
        grupo = "Port_Fe" if clave.startswith("Fe") else "Port_Al"
        portapiezas.append((f"VAC-{clave}", grupo, origen, destino, int(v["viajes_anuales"])))
    w03b = medidos["W-03B"]
    cota = round(des.BOLSA_APOYO_SENS_H * 3600 / float(w03b["tiempo_ciclo_s"]))
    return {
        "base": lista,
        "portapiezas": portapiezas,
        "w03b": [("W-03B", "Man", w03b["origen"], w03b["destino"], cota)],
        "activos": {
            s["id"]: s["activos_base"] for s in intra["subflotas_agv_amr"]
        }
        | {"RESIDUAL": RESIDUAL},
        "apertura_h": intra["parametros_base"]["apertura_h_anuales"],
    }


def modo_tramo(pasillo, ancho_m, modo):
    """libre | alterno | exclusivo según el ancho útil y el modo ensayado."""
    if pasillo is None:
        return "exclusivo"
    if modo == "paralelo" or ancho_m - BANDA_PEATONAL_M - ANCHO_DOS_VEHICULOS_M > 1e-9:
        return "libre"
    return "alterno" if modo == "alterno" else "exclusivo"


def conflicto(lista, a, b, d, tipo):
    """Fin del último intervalo incompatible con [a, b] en sentido ``d``, o 0 si está libre."""
    fin = 0.0
    for ia, ib, sentido in lista:
        solape = ia < b and ib > a
        if sentido == 0 or tipo == "exclusivo":
            if solape:
                fin = max(fin, ib)
        elif tipo == "alterno":
            if sentido != d and solape:
                fin = max(fin, ib)
            elif sentido == d and abs(ia - a) < PASO_NODO_S:
                fin = max(fin, ia + PASO_NODO_S)
    return fin


def ventanas_ruta(red, nodos, modo):
    """Ventanas (recurso, tipo, sentido, desde, hasta) respecto a la salida y duración del ciclo."""
    items, t = [(("n", nodos[0]), "exclusivo", 0, -PASO_NODO_S / 2, PASO_NODO_S / 2)], 0.0
    for fase, tramos in enumerate((list(zip(nodos, nodos[1:], strict=False)), [(b, a) for a, b in reversed(list(zip(nodos, nodos[1:], strict=False)))])):
        for a, b in tramos:
            dur = math.dist(a, b) / VELOCIDAD
            clave = (a, b) if a <= b else (b, a)
            pasillo = red.pasillo(*clave)
            tipo = modo_tramo(pasillo, red.ancho.get(pasillo), modo)
            items.append((("e", clave), tipo, 1 if (a, b) == clave else -1, t, t + dur))
            items.append((("n", b), "exclusivo", 0, t + dur - PASO_NODO_S / 2, t + dur + PASO_NODO_S / 2))
            t += dur
        if fase == 0:
            t += MANIOBRA_S
    return items, t + MANIOBRA_S


def llegadas(flujos_, semilla, apertura_h):
    """Llegadas de cada flujo con el generador del DES de cruces (iguales por semilla)."""
    rng = random.Random(semilla)
    tabla = []
    for fid, _, _, _, viajes in flujos_:
        dt = apertura_h * 3600 / viajes
        t = rng.uniform(0, dt)
        while t < HORIZONTE_H * 3600:
            tabla.append((t, fid))
            t += max(1.0, rng.gauss(dt, 0.15 * dt))
    return tabla


def peatones_cruce(red):
    """Personas por turno que cruzan TRUNK-AL-C y minutos de sus paseos de pausa (ida, vuelta)."""
    elemento = {
        e["id"]: e
        for e in datos.load(des.ENCAJE_COMERCIAL)["layouts"]["U-45"]["layout"]["elementos"]
    }[TRONCAL_CRUCE]
    y_norte = elemento["y_m"] + elemento["alto_m"]
    centroides = sim._extraer_centroides_u45(datos.load(sim.ENCAJE_COMERCIAL))
    personas, paseos = 0, []
    for g in rel.calcular()["grupos"].values():
        norte = 0
        for fila in g["secuencia_min_desde_inicio"]:
            zona = rel.RECURSOS_ZONA.get(fila["puesto"].rsplit("-", 1)[0].upper())
            if zona and all(centroides[z][1] > y_norte for z in zona):
                norte += 1
                paseos += [r[f] for r in fila["rondas"] for f in ("ida_titular", "vuelta_titular")]
        if norte:
            personas += norte + g["relevistas_por_turno"]
            paseos += [p[f] for rel_ in g["pausas_relevista"] for p in rel_ for f in ("ida", "vuelta")]
    return personas, paseos, red.ancho[TRONCAL_CRUCE]


def ventanas_peatonales(red, semilla):
    """Ventanas de bloqueo de CR-U-COM-05 por el cambio de turno escalonado y las pausas."""
    personas, paseos, ancho = peatones_cruce(red)
    rng = random.Random(semilla + 5)
    duracion = ancho / sim.VELOCIDAD_PEATON_M_S
    turno_s = rel.TURNO * 60
    salida = []
    for k in range(int(HORIZONTE_H * 3600 // turno_s)):
        base = k * turno_s
        salida += [base + rng.uniform(-1, 1) * VENTANA_CAMBIO_MIN * 60 for _ in range(2 * personas)]
        salida += [base + rng.uniform(a, b) * 60 for a, b in paseos]
    return [(t, t + duracion) for t in salida]


def tramos_cruce(red, rutas):
    """Tramos de las rutas que atraviesan el cruce peatonal (tolerancia del cribado de cruces)."""
    cx, cy = red.cruces[CRUCE_PEATONAL]
    return {
        (a, b) if a <= b else (b, a)
        for nodos in rutas.values()
        for a, b in zip(nodos, nodos[1:], strict=False)
        if min(a[0], b[0]) - 3 <= cx <= max(a[0], b[0]) + 3
        and min(a[1], b[1]) - 3 <= cy <= max(a[1], b[1]) + 3
    }


def simular(red, rutas, grupos, tabla, activos, *, modo, peatones, prioridad=True):
    """Una réplica: colas de vehículo por subflota y reserva de ruta con espera en origen."""
    reservas = defaultdict(list)
    for tramo in tramos_cruce(red, rutas):
        reservas[("e", tramo)] += [(a, b, 0) for a, b in peatones]
    ventanas = {fid: ventanas_ruta(red, nodos, modo) for fid, nodos in rutas.items()}
    ev = [(t, 1, fid) for t, fid in tabla]
    heapq.heapify(ev)
    colas = defaultdict(list)
    libres = dict(activos)
    espera = defaultdict(list)
    retencion = defaultdict(list)
    trabajo = defaultdict(float)
    ocupacion = defaultdict(float)
    reservado = 0
    while ev:
        t, tipo, v = heapq.heappop(ev)
        if tipo == 1:
            sub = SUBFLOTA[grupos[v]]
            heapq.heappush(colas[sub], (PRIORIDAD[grupos[v]] if prioridad else 0, t, v))
        else:
            sub = v
            libres[sub] += 1
        while colas[sub] and libres[sub] > 0:
            _, ta, fid = heapq.heappop(colas[sub])
            items, ciclo = ventanas[fid]
            salida = t + MANIOBRA_S
            while True:
                retraso = max(
                    (conflicto(reservas[c], salida + a, salida + b, d, k) - (salida + a) for c, k, d, a, b in items),
                    default=0.0,
                )
                if retraso <= 0:
                    break
                salida += retraso
            for c, k, d, a, b in items:
                reservas[c].append((salida + a, salida + b, d))
                if c[0] == "e":
                    ocupacion[red.pasillo(*c[1]) or "enlaces_y_puertas"] += b - a
            libres[sub] -= 1
            espera[fid].append(t - ta)
            retencion[fid].append(salida - t - MANIOBRA_S)
            trabajo[sub] += salida - t + ciclo - MANIOBRA_S
            heapq.heappush(ev, (salida + ciclo - MANIOBRA_S, 0, sub))
        reservado += 1
        if reservado % 2000 == 0:
            for lista in reservas.values():
                lista[:] = [x for x in lista if x[1] > t - 600]
    return espera, retencion, trabajo, ocupacion


def _p95(x):
    x = sorted(x)
    return x[min(len(x) - 1, int(0.95 * (len(x) - 1)))] if x else 0.0


def resumir(replicas, grupos, activos):
    """Media de réplicas por subflota y los mayores tiempos de retención por pasillo."""
    salida = {"subflotas": {}, "ocupacion_pasillos_pct": {}, "flujos_mas_retenidos": {}}
    horizonte = HORIZONTE_H * 3600
    for sub in sorted(set(SUBFLOTA.values())):
        ids = [f for f, g in grupos.items() if SUBFLOTA[g] == sub]
        esp = [x for r in replicas for f in ids for x in r[0][f]]
        ret = [x for r in replicas for f in ids for x in r[1][f]]
        if not esp:
            continue
        trabajo = sum(r[2][sub] for r in replicas) / len(replicas)
        salida["subflotas"][sub] = {
            "activos": activos[sub],
            "misiones_por_replica": round(len(esp) / len(replicas)),
            "ocupacion_vehiculos_pct": round(100 * trabajo / (activos[sub] * horizonte), 2),
            "espera_vehiculo_p95_s": round(_p95(esp), 2),
            "espera_vehiculo_max_s": round(max(esp), 2),
            "retencion_en_origen_media_s": round(sum(ret) / len(ret), 3),
            "retencion_en_origen_p95_s": round(_p95(ret), 2),
            "retencion_en_origen_max_s": round(max(ret), 2),
            "misiones_retenidas_pct": round(100 * sum(x > 0 for x in ret) / len(ret), 2),
        }
    pasillos = {p for r in replicas for p in r[3]}
    salida["ocupacion_pasillos_pct"] = {
        p: round(100 * sum(r[3][p] for r in replicas) / len(replicas) / horizonte, 2)
        for p in sorted(pasillos)
    }
    mas = sorted(
        grupos,
        key=lambda f: -_p95([x for r in replicas for x in r[1][f]]),
    )[:5]
    salida["flujos_mas_retenidos"] = {
        f: {
            "p95_s": round(_p95([x for r in replicas for x in r[1][f]]), 2),
            "max_s": round(max((x for r in replicas for x in r[1][f]), default=0.0), 2),
        }
        for f in mas
    }
    return salida


def escenario(red, f, *, modo, portapiezas=False, relevos=False, w03b=False, al=None, prioridad=True):
    lista = f["base"] + (f["portapiezas"] if portapiezas else []) + (f["w03b"] if w03b else [])
    activos = dict(f["activos"])
    if al:
        activos["TALLER_AL_HORIZ"] = al
    rutas = {fid: red.ruta(o, d, fid) for fid, _, o, d, _ in lista}
    grupos = {fid: g for fid, g, *_ in lista}
    replicas = []
    for semilla in SEMILLAS:
        tabla = llegadas(lista, semilla, f["apertura_h"])
        peatones = ventanas_peatonales(red, semilla) if relevos else []
        replicas.append(
            simular(red, rutas, grupos, sorted(tabla), activos, modo=modo, peatones=peatones, prioridad=prioridad)
        )
    return resumir(replicas, grupos, activos)


def calcular():
    red = Red()
    f = flujos()
    margen = {
        p: round(red.ancho[p] - BANDA_PEATONAL_M - ANCHO_DOS_VEHICULOS_M, 2)
        for p in sorted(red.points)
    }
    completo = {"portapiezas": True, "relevos": True, "w03b": True, "al": 4}
    casos = {
        f"{modo}_od": {"modo": modo} for modo in ("paralelo", "alterno", "exclusivo")
    } | {
        "alterno_portapiezas_al3": {"modo": "alterno", "portapiezas": True},
        "alterno_portapiezas_al4": {"modo": "alterno", "portapiezas": True, "al": 4},
    } | {
        f"{modo}_completo_al4": {"modo": modo, **completo}
        for modo in ("paralelo", "alterno", "exclusivo")
    } | {
        "alterno_completo_al4_sin_prioridad": {"modo": "alterno", "prioridad": False, **completo},
    }
    personas, paseos, _ = peatones_cruce(red)
    return {
        "hipotesis": {
            "horizonte_h": HORIZONTE_H,
            "semillas": list(SEMILLAS),
            "velocidad_m_s": VELOCIDAD,
            "maniobra_carga_descarga_s": MANIOBRA_S,
            "paso_nodo_y_separacion_s": PASO_NODO_S,
            "banda_peatonal_m": BANDA_PEATONAL_M,
            "ancho_dos_vehiculos_m": ANCHO_DOS_VEHICULOS_M,
            "margen_dos_vehiculos_por_pasillo_m": margen,
            "pasillos_con_paso_en_paralelo": [p for p, m in margen.items() if m > 1e-9],
            "peatones_cruce_05": {
                "personas_por_turno_que_cruzan": personas,
                "paseos_de_pausa_por_turno": len(paseos),
                "ventana_cambio_turno_min": VENTANA_CAMBIO_MIN,
                "supuesto_conservador": (
                    "Cada paso peatonal bloquea por completo la arista vehicular en ±3 m alrededor de CR-U-COM-05 "
                    "durante ancho/v_peaton con llegadas uniformes en ±35 min del cambio de turno y en los paseos de pausa; "
                    "entre las rutas actuales solo C-05 atraviesa esa arista."
                ),
            },
            "prioridad_cola_vehiculo": PRIORIDAD,
            "vehiculos_activos": f["activos"],
            "viajes_w03b_cota": f["w03b"][0][4],
            "viajes_portapiezas_por_familia": {x[0]: x[4] for x in f["portapiezas"]},
        },
        "escenarios": {nombre: escenario(red, f, **o) for nombre, o in casos.items()},
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(json.dumps({k: {s: v["retencion_en_origen_p95_s"] for s, v in e["subflotas"].items()} for k, e in resultado["escenarios"].items()}))
