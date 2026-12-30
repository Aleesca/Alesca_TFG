"""Tráfico dinámico: paso alterno, cruces, portapiezas, relevos peatonales y auxiliares.

Cada misión reserva su ruta completa (ida, descarga y vuelta) por ventanas de tiempo y espera en
origen hasta que todas están libres. Un tramo de pasillo no admite dos vehículos en sentido
contrario cuando, descontada la banda peatonal, no caben dos; cada nodo se ocupa un instante.

El retorno de vacíos de preforma a OP-IN se hace en el mismo viaje que entrega el lleno. Sin encadenar,
el AGV vuelve de OP-IN a ALM-ENT; encadenado, recoge antes un bastidor de L-02 en REC-AL. Los AGV de
taller arrancan y frenan en cada trayecto con la aceleración de su ficha; el resto va a velocidad constante.
"""

import heapq
import json
import math
import random
from collections import defaultdict
from functools import cache
from itertools import pairwise

import almacen_datos as datos
import distribucion_elegida
from _comun import media, p95
from _encaje_iu_grafo import construir_red
from replantear_muelles import BANDA_PEATONAL_M

ROOT = datos.ROOT
import cobertura_turno as sim
import contrastar_manutencion_comercial_iu as man
import dimensionar_intralogistica as des
import dimensionar_relevistas as rel
import replantear_muelles as op_in
from simulador import planta

DESTINO = "data/distribucion-planta/resultados/trafico-dinamico.json"
INTRA = "data/fabricacion/resultados/intralogistica-automatizada.json"
CONDUCTORES = "data/fabricacion/resultados/conductores-residuales.json"
HORIZONTE_H = 72.0
SEMILLAS = (20261209, 20261210, 20261211)
ANCHO_DOS_VEHICULOS_M = 3.8
PASO_NODO_S = 3.0
# Un retraso menor no mueve el reloj por redondeo y la espera no acabaría nunca.
TOLERANCIA_S = 1e-9
# Cada cuántos sucesos se olvidan las reservas vencidas; solo afecta al tiempo de cálculo.
EVENTOS_ENTRE_PURGAS = 50
VELOCIDAD = des.VELOCIDAD_NAVE_M_S
# Velocidad máxima del AGILOX OCF, el vehículo que admite el bloque de OP-IN.
VELOCIDAD_AGILOX_M_S = 1.4
MANIOBRA_S = des.MANIOBRA_S
CRUCE_PEATONAL = "CR-U-COM-05"
TRONCAL_CRUCE = "TRUNK-AL-C"
VENTANA_CAMBIO_MIN = 35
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
# Entregas de ALM-ENT a línea que vuelven con un vacío, y flujo de aluminio que se puede encadenar.
CON_VACIO = ("L-04", "L-05", "L-06")
ENTRADA_PREFORMA = ("L-01", "L-02", "L-03A", "L-03B")
ENCADENADO = "L-02"
ENCADENABLES = ("L-04", "L-05")


class Red:
    """Grafo de ejes con ancho de pasillo y cruces catalogados."""

    def __init__(self):
        distribucion = distribucion_elegida.cargar()
        layout = distribucion["layout"]
        self.graph, self.ports, _, self.points, *_ = construir_red(layout)
        self.ancho = {
            e["id"]: min(e["ancho_m"], e["alto_m"])
            for e in layout["elementos"]
            if e["id"] in self.points
        }
        self.cruces = {
            c["id"]: tuple(c["ubicacion_m"]) for c in distribucion["cruces_catalogados"]["cruces"]
        }
        self.acceso = op_in.accesos_agv_m()
        self._insertar("TRUNK-MID1", self.acceso["vacios"])
        self._insertar("TRUNK-DIV-W", self.acceso["llenos"])

    def _insertar(self, pasillo, punto):
        """Añade un punto al eje de un pasillo, entre sus vecinos."""
        eje = sorted(self.points[pasillo])
        antes, despues = [p for p in eje if p < punto][-1:], [p for p in eje if p > punto][:1]
        if antes and despues:
            for u, v in ((antes[0], despues[0]), (despues[0], antes[0])):
                self.graph[u] = [x for x in self.graph[u] if x[0] != v]
        self.graph[punto] = []
        for p in antes + despues:
            self.graph[punto].append((p, math.dist(p, punto)))
            self.graph[p].append((punto, math.dist(p, punto)))
        self.points[pasillo].add(punto)

    @cache  # noqa: B019
    def pasillo(self, a, b):
        """Pasillo más estrecho que contiene el tramo, o None si es un enlace o una puerta."""
        comunes = [p for p, pts in self.points.items() if a in pts and b in pts]
        return min(comunes, key=self.ancho.__getitem__) if comunes else None

    def ruta(self, origen, destino, flujo):
        o = des._mapear_nodo(origen, True, flujo)
        d = des._mapear_nodo(destino, False, flujo)
        nodos = des._trazar_ruta_corta(self.graph, self.ports, self.points, o, d)["nodos"]
        return [tuple(n) for n in nodos]

    def camino(self, a, b):
        puertos = {"a": [([a], 1)], "b": [([b], 1)]}
        nodos = des._trazar_ruta_corta(self.graph, puertos, self.points, "a", "b")["nodos"]
        return [tuple(n) for n in nodos]

    def mision(self, origen, destino, flujo, *, vacios=False, encadenar=False, velocidad=VELOCIDAD):
        """Tramos ``(nodos, parada_s)`` de una misión, desde que sale cargada hasta que vuelve."""
        nodos, entrada_s = self.ruta(origen, destino, flujo), 0.0
        recogida_s, deposito_s = maniobras(flujo)
        if vacios and origen == op_in.OP_IN:
            nodos = self.camino(self.acceso["llenos"], nodos[-1])
            entrada_s = 2 * man.marcha_agv_s(op_in.entrada_media_llenos_m(), velocidad)
        if not vacios or flujo not in CON_VACIO:
            return [(nodos, deposito_s), (nodos[::-1], entrada_s)]
        carril_s = parada_carril_s(velocidad)
        tramos = [
            (nodos, deposito_s + recogida_s),
            (self.camino(nodos[-1], self.acceso["vacios"]), carril_s),
        ]
        if not (encadenar and flujo in ENCADENABLES):
            return [*tramos, (self.camino(self.acceso["vacios"], nodos[0]), 0.0)]
        siguiente = self.ruta("REC-AL", "ALM-ENT", ENCADENADO)
        return [
            *tramos,
            (self.camino(self.acceso["vacios"], siguiente[0]), recogida_s),
            (siguiente, deposito_s),
        ]


def agv_taller(flujo):
    """Si el flujo lo mueve un AGV de taller: matriz, portapiezas vacíos y aproximaciones vacías."""
    return flujo in des.FLUJOS_TALLER or flujo.startswith(("VAC-", "APROX-"))


def maniobras(flujo):
    """Toma y depósito (s) del vehículo del flujo: sin maniobra en aproximaciones vacías."""
    if flujo.startswith("APROX-"):
        return (0.0, 0.0)
    return (
        (des.RECOGIDA_AGV_S, des.DEPOSITO_AGV_S) if agv_taller(flujo) else (MANIOBRA_S, MANIOBRA_S)
    )


def parada_carril_s(velocidad=VELOCIDAD):
    """Parada de un AGV de taller que deja un vacío en el carril de OP-IN: depósito y entrada y salida."""
    return des.DEPOSITO_AGV_S + 2 * man.marcha_agv_s(op_in.entrada_media_carril_m(), velocidad)


def flujos():
    """Flujos de taller y residuales, vacíos de portapiezas y la cota de W-03B."""
    intra = datos.load(INTRA)
    medidos = {f["id"]: f for f in intra["desglose_cargas_y_flujos"]["flujos_od_medidos"]}
    lista = [
        (
            fid,
            grupo,
            medidos[fid]["origen"],
            medidos[fid]["destino"],
            int(medidos[fid]["viajes_anuales"]),
        )
        for grupo, ids in GRUPOS.items()
        for fid in sorted(ids)
    ]
    vacios = intra["desglose_cargas_y_flujos"]["analisis_corredores_y_opcion_op_in"][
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
        "activos": {s["id"]: s["activos_base"] for s in intra["subflotas_agv_amr"]}
        | {"RESIDUAL": datos.load(CONDUCTORES, pointer="/decision/conductores_turno")},
        "apertura_h": intra["parametros_base"]["apertura_h_anuales"],
    }


def modo_tramo(pasillo, ancho_m, modo):
    """paralelo_2 | alterno | exclusivo según el ancho útil y el modo ensayado."""
    if pasillo is None:
        return "exclusivo"
    if modo == "paralelo" or ancho_m - BANDA_PEATONAL_M - ANCHO_DOS_VEHICULOS_M > 1e-9:
        return "paralelo_2"
    return "alterno" if modo == "alterno" else "exclusivo"


def conflicto(lista, a, b, d, tipo):
    """Fin del intervalo incompatible con [a, b] en sentido ``d``, o 0 si está libre."""
    fin = 0.0
    eventos = []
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
        elif tipo == "paralelo_2":
            if sentido == d and abs(ia - a) < PASO_NODO_S:
                fin = max(fin, ia + PASO_NODO_S)
            if solape:
                eventos.append((ia, 1))
                eventos.append((ib, -1))
    if eventos:
        occ = 0
        saturado = False
        for t, delta in sorted(eventos):
            occ += delta
            if occ >= 2:
                saturado = True
            elif saturado:
                fin = max(fin, t)
                break
    return fin


def ventanas_ruta(red, tramos, modo, flujo, velocidad=VELOCIDAD, *, sin_maniobra=False):
    """Ventanas (recurso, tipo, sentido, desde, hasta) respecto a la salida y duración del ciclo con la toma.

    Cada tramo empieza y acaba parado: los AGV de taller arrancan y frenan con la aceleración de su ficha.
    """
    items, t = [(("n", tramos[0][0][0]), "exclusivo", 0, -PASO_NODO_S / 2, PASO_NODO_S / 2)], 0.0
    agv = agv_taller(flujo)
    for nodos, parada_s in tramos:
        longitud = sum(math.dist(a, b) for a, b in pairwise(nodos))
        inicio, recorrido = t, 0.0
        for a, b in pairwise(nodos):
            recorrido += math.dist(a, b)
            fin = inicio + (
                man.recorrido_agv_s(recorrido, longitud, velocidad)
                if agv
                else recorrido / velocidad
            )
            clave = (a, b) if a <= b else (b, a)
            pasillo = red.pasillo(*clave)
            tipo = modo_tramo(pasillo, red.ancho.get(pasillo), modo)
            items.append((("e", clave), tipo, 1 if (a, b) == clave else -1, t, fin))
            items.append((("n", b), "exclusivo", 0, fin - PASO_NODO_S / 2, fin + PASO_NODO_S / 2))
            t = fin
        if nodos[-1] == red.acceso["vacios"]:
            # El giro de entrada al carril corta el troncal; el resto de la parada es dentro de OP-IN.
            items.append((("n", nodos[-1]), "exclusivo", 0, t, t + MANIOBRA_S))
        t += parada_s
    return items, t + (0.0 if sin_maniobra else maniobras(flujo)[0])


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
    elemento = {e["id"]: e for e in distribucion_elegida.cargar()["layout"]["elementos"]}[
        TRONCAL_CRUCE
    ]
    y_norte = elemento["y_m"] + elemento["alto_m"]
    puestos = datos.load(planta.RECORRIDOS_A_PIE, pointer="/puestos")
    personas, paseos = 0, []
    for g in rel.calcular()["grupos"].values():
        norte = 0
        for fila in g["secuencia_min_desde_inicio"]:
            zona = rel.RECURSOS_ZONA.get(fila["puesto"].rsplit("-", 1)[0].upper())
            if zona and media([p["y_m"] for p in puestos if p["recurso"] in zona]) > y_norte:
                norte += 1
                paseos += [r[f] for r in fila["rondas"] for f in ("ida_titular", "vuelta_titular")]
        if norte:
            personas += norte + g["relevistas_por_turno"]
            paseos += [
                p[f] for rel_ in g["pausas_relevista"] for p in rel_ for f in ("ida", "vuelta")
            ]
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
        for tramos in rutas.values()
        for nodos, _ in tramos
        for a, b in pairwise(nodos)
        if min(a[0], b[0]) - 3 <= cx <= max(a[0], b[0]) + 3
        and min(a[1], b[1]) - 3 <= cy <= max(a[1], b[1]) + 3
    }


def simular(red, rutas, grupos, tabla, activos, *, modo, peatones, prioridad=True, sin_maniobra=()):
    """Una réplica: colas de vehículo por subflota y reserva de ruta con espera en origen."""
    reservas = defaultdict(list)
    for tramo in tramos_cruce(red, rutas):
        reservas[("e", tramo)] += [(a, b, 0) for a, b in peatones]
    sin_man = set(sin_maniobra)
    ventanas = {
        fid: ventanas_ruta(red, tramos, modo, fid, sin_maniobra=fid in sin_man)
        for fid, tramos in rutas.items()
    }
    ev = [(t, 1, fid) for t, fid in tabla]
    heapq.heapify(ev)
    colas = defaultdict(list)
    libres = dict(activos)
    espera = defaultdict(list)
    retencion = defaultdict(list)
    trabajo = defaultdict(float)
    ocupacion = defaultdict(float)
    atendidos = 0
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
            recogida_s = 0.0 if fid in sin_man else maniobras(fid)[0]
            salida = t + recogida_s
            while True:
                retraso = max(
                    (
                        conflicto(reservas[c], salida + a, salida + b, d, k) - (salida + a)
                        for c, k, d, a, b in items
                    ),
                    default=0.0,
                )
                if retraso <= TOLERANCIA_S:
                    break
                salida += retraso
            for c, _, d, a, b in items:
                reservas[c].append((salida + a, salida + b, d))
                if c[0] == "e":
                    ocupacion[red.pasillo(*c[1]) or "enlaces_y_puertas"] += b - a
            libres[sub] -= 1
            espera[fid].append(t - ta)
            retencion[fid].append(salida - t - recogida_s)
            trabajo[sub] += salida - t + ciclo - recogida_s
            heapq.heappush(ev, (salida + ciclo - recogida_s, 0, sub))
        atendidos += 1
        if atendidos % EVENTOS_ENTRE_PURGAS == 0:
            # Ninguna misión posterior reserva antes de t - PASO_NODO_S / 2.
            for lista in reservas.values():
                lista[:] = [x for x in lista if x[1] > t - 2 * PASO_NODO_S]
    return espera, retencion, trabajo, ocupacion


def resumir(replicas, grupos, activos):
    """Media de réplicas por subflota, retención por flujo y los mayores tiempos de retención por pasillo."""
    salida = {
        "subflotas": {},
        "ocupacion_pasillos_pct": {},
        "flujos_mas_retenidos": {},
        "retencion_en_origen_por_flujo": {},
    }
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
            "espera_vehiculo_p95_s": round(p95(esp), 2),
            "espera_vehiculo_max_s": round(max(esp), 2),
            "retencion_en_origen_media_s": round(sum(ret) / len(ret), 3),
            "retencion_en_origen_p95_s": round(p95(ret), 2),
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
        key=lambda f: -p95([x for r in replicas for x in r[1][f]]),
    )[:5]
    salida["flujos_mas_retenidos"] = {
        f: {
            "p95_s": round(p95([x for r in replicas for x in r[1][f]]), 2),
            "max_s": round(max((x for r in replicas for x in r[1][f]), default=0.0), 2),
        }
        for f in mas
    }
    for f in sorted(grupos):
        ret = [x for r in replicas for x in r[1][f]]
        n = len(ret)
        salida["retencion_en_origen_por_flujo"][f] = {
            "media_s": round(sum(ret) / n, 3) if n else 0.0,
            "p95_s": round(p95(ret), 2),
            "max_s": round(max(ret, default=0.0), 2),
            "misiones_por_replica": round(n / len(replicas)),
            "misiones_retenidas_pct": round(100 * sum(x > 0 for x in ret) / n, 2) if n else 0.0,
        }
    return salida


def rutas_de(red, lista, *, vacios=False, encadenar=False, velocidad=VELOCIDAD):
    return {
        fid: red.mision(o, d, fid, vacios=vacios, encadenar=encadenar, velocidad=velocidad)
        for fid, _, o, d, _ in lista
        if not (encadenar and fid == ENCADENADO)
    }


def rutas_vacio_extra(red, flujos_extra):
    """Rutas de un solo sentido sin retorno ni maniobra para ``(fid, grupo, origen, destino, viajes)``."""
    rutas = {}
    for fid, _, origen, destino, _ in flujos_extra:
        nodos = (
            red.camino(origen, destino)
            if isinstance(origen, tuple)
            else red.ruta(origen, destino, fid)
        )
        rutas[fid] = [(nodos, 0.0)]
    return rutas


def carga_con_vacios(red, f, llenos=1.0):
    """Carga equivalente de las subflotas de taller con el retorno de vacíos y activos que pide el criterio de flota.

    ``llenos`` multiplica las entradas de preforma (recogida y ubicación) durante una recuperación. Los
    traslados de más no tienen un vacío con el que encadenarse. ``carga_vacios_eq`` es lo que añade el retorno
    sin encadenar a la carga de los flujos. Los casos a 1,4 m/s rehacen la marcha de todos los viajes de taller
    con la velocidad máxima del AGILOX.
    """
    medidos = datos.load(INTRA, pointer="/desglose_cargas_y_flujos/flujos_od_medidos")
    viajes = {fid: v for fid, *_, v in f["base"] + f["portapiezas"]}
    segundos = f["apertura_h"] * 3600
    subflotas = {"TALLER_AL_HORIZ": des.FLUJOS_AL_TALLER, "TALLER_FE_HORIZ": des.FLUJOS_FE_TALLER}

    def flujos_eq(velocidad):
        """Carga de los flujos de la matriz de cada subflota (Rjeb) a ``velocidad``."""
        return {
            sub: sum(
                m["viajes_anuales"]
                * des.ciclo_taller_s(m["distancia_ida_m"], m["distancia_retorno_m"], velocidad)
                for m in medidos
                if m["id"] in ids
            )
            / segundos
            for sub, ids in subflotas.items()
        }

    def cargas(velocidad, portapiezas=False, **opciones):
        lista = f["base"] + (f["portapiezas"] if portapiezas else [])
        carga = defaultdict(float)
        rutas = rutas_de(red, lista, velocidad=velocidad, **opciones)
        sueltas = rutas_de(red, lista, vacios=True, velocidad=velocidad)
        for fid, g, *_ in lista:
            extra = (llenos - 1) * viajes[fid] if opciones and fid in ENTRADA_PREFORMA else 0.0
            normales = viajes[fid] if fid in rutas else 0
            for n, tramos in ((normales, rutas.get(fid)), (extra, sueltas[fid])):
                if n:
                    carga[SUBFLOTA[g]] += (
                        n * ventanas_ruta(red, tramos, "alterno", fid, velocidad)[1] / segundos
                    )
        return carga

    factor = des._factor_capacidad(des.OPORTUNIDAD_CARGA_BASE, des.DISPONIBILIDAD_TEC_BASE)
    salida = {"limite_eq": {sub: round(f["activos"][sub] * factor, 4) for sub in subflotas}}
    for nombre, velocidad, opciones in (
        ("sin_encadenar", VELOCIDAD, {}),
        ("encadenado", VELOCIDAD, {"encadenar": True}),
        ("portapiezas", VELOCIDAD, {"portapiezas": True}),
        ("sin_encadenar_1_4_m_s", VELOCIDAD_AGILOX_M_S, {}),
        ("portapiezas_1_4_m_s", VELOCIDAD_AGILOX_M_S, {"portapiezas": True}),
    ):
        referencia, nuevas = cargas(velocidad), cargas(velocidad, vacios=True, **opciones)
        flujos_v = flujos_eq(velocidad)
        salida[nombre] = {}
        for sub in subflotas:
            delta = nuevas[sub] - referencia[sub]
            eq = flujos_v[sub] + delta
            if nombre == "sin_encadenar":
                salida.setdefault("carga_vacios_eq", {})[sub] = round(delta, 4)
            salida[nombre][sub] = {
                "carga_eq": round(eq, 4),
                "activos_necesarios": des._activos_por_formula(
                    eq, des.OPORTUNIDAD_CARGA_BASE, des.DISPONIBILIDAD_TEC_BASE
                ),
            }
    return salida


def escenario(
    red,
    f,
    *,
    modo,
    portapiezas=False,
    relevos=False,
    w03b=False,
    prioridad=True,
    vacios=False,
    encadenar=False,
    flujos_extra=(),
):
    lista = f["base"] + (f["portapiezas"] if portapiezas else []) + (f["w03b"] if w03b else [])
    activos = f["activos"]
    rutas = rutas_de(red, lista, vacios=vacios, encadenar=encadenar)
    extra = [x for x in flujos_extra if x[4] > 0]
    if extra:
        rutas.update(rutas_vacio_extra(red, extra))
        lista = lista + extra
    sin_maniobra = {x[0] for x in extra}
    lista = [x for x in lista if x[0] in rutas]
    grupos = {fid: g for fid, g, *_ in lista}
    replicas = []
    for semilla in SEMILLAS:
        tabla = llegadas(lista, semilla, f["apertura_h"])
        peatones = ventanas_peatonales(red, semilla) if relevos else []
        replicas.append(
            simular(
                red,
                rutas,
                grupos,
                sorted(tabla),
                activos,
                modo=modo,
                peatones=peatones,
                prioridad=prioridad,
                sin_maniobra=sin_maniobra,
            )
        )
    return resumir(replicas, grupos, activos)


def calcular():
    red = Red()
    f = flujos()
    margen = {
        p: round(red.ancho[p] - BANDA_PEATONAL_M - ANCHO_DOS_VEHICULOS_M, 2)
        for p in sorted(red.points)
    }
    completo = {"portapiezas": True, "relevos": True, "w03b": True}
    casos = (
        {f"{modo}_od": {"modo": modo} for modo in ("paralelo", "alterno", "exclusivo")}
        | {
            "alterno_portapiezas": {"modo": "alterno", "portapiezas": True},
        }
        | {
            f"{modo}_completo": {"modo": modo, **completo}
            for modo in ("paralelo", "alterno", "exclusivo")
        }
        | {
            "alterno_completo_sin_prioridad": {"modo": "alterno", "prioridad": False, **completo},
            "alterno_vacios": {"modo": "alterno", "vacios": True},
            "alterno_vacios_encadenados": {"modo": "alterno", "vacios": True, "encadenar": True},
            "alterno_vacios_completo": {"modo": "alterno", "vacios": True, **completo},
        }
    )
    personas, paseos, _ = peatones_cruce(red)
    return {
        "hipotesis": {
            "horizonte_h": HORIZONTE_H,
            "semillas": list(SEMILLAS),
            "velocidad_m_s": VELOCIDAD,
            "aceleracion_agv_taller_m_s2": man.ACELERACION_AGV_M_S2,
            "maniobra_carga_descarga_s": {
                "recogida_agv_taller": des.RECOGIDA_AGV_S,
                "deposito_agv_taller": des.DEPOSITO_AGV_S,
                "resto": MANIOBRA_S,
            },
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
        "retorno_vacios_preforma": carga_con_vacios(red, f),
        "escenarios": {nombre: escenario(red, f, **o) for nombre, o in casos.items()},
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(
        json.dumps(
            {
                k: {s: v["retencion_en_origen_p95_s"] for s, v in e["subflotas"].items()}
                for k, e in resultado["escenarios"].items()
            }
        )
    )
