"""DES de las retráctiles tripuladas de ENT y PT con pausas, relevos, averías, prioridades y buffer P&D."""

import heapq
import json
import math
import random

import almacen_datos as datos
import dimensionar_intralogistica as des
import dimensionar_relevistas as rel
import paralelo
import servicio_manutencion as servicio
from _comun import p95

DESTINO = "data/fabricacion/resultados/colas-manutencion.json"
TURNO_S = rel.TURNO * 60
HORIZONTE_H = 720.0
SEMILLAS = (20261209, 20261210, 20261211)
FACTORES = (1.0, 1.25, 1.5)
CV_CICLO = 0.18
CV_LLEGADA = 0.15
MTTR_S = 1500.0
# Primer relevista del grupo de almacén en el cuadrante de relevistas: el de muelles ocupa el índice 0.
PRIMER_RELEVISTA = 1
ZONAS = ("ent", "pt")


def _mezcla(alm):
    """Fracción y ciclo de la misión prioritaria de cada zona; el resto conserva el ciclo ponderado.

    Prioridad: retirada hacia taller en ENT y expedición S-01 en PT, como la salida lista de CR-U-COM-01.
    """
    ent, pt = alm["alm_ent"], alm["alm_pt"]
    alta = {
        "ent": (
            ent["ciclos_preformas_ano"] / 2 / ent["ciclos_efectivos_ano"],
            ent["ciclo_simple_este_taller_s"],
        ),
        "pt": (0.5, pt["ciclo_simple_muelle_s"]),
    }
    mezcla = {}
    for zona, (p, ciclo_alta) in alta.items():
        ponderado = alm[f"alm_{zona}"]["ciclo_ponderado_s"]
        mezcla[zona] = {
            "ciclo_s": ponderado,
            "p_alta": p,
            "ciclo_alta_s": ciclo_alta,
            "ciclo_baja_s": (ponderado - p * ciclo_alta) / (1 - p),
        }
    return mezcla


def entradas():
    intra = datos.load(servicio.INTRA)
    alm = intra["desglose_cargas_y_flujos"]["almacenes_5n"]
    parametros = intra["parametros_base"]
    return {
        "apertura_h": parametros["apertura_h_anuales"],
        "umbral": parametros["tope_utilizacion_operativa_pct"] / 100,
        "disponibilidad": des.DISPONIBILIDAD_TEC_BASE,
        "viajes": {z: alm[f"alm_{z}"]["ciclos_efectivos_ano"] for z in ZONAS},
        "mezcla": _mezcla(alm),
        "pd_huecos": {z: alm[f"alm_{z}"]["huecos_nivel_1_pd_propuestos"] for z in ZONAS},
        "traslado_entre_zonas_s": des.RETARDO_ACTIVACION_5N_110M_S,
        "activacion_reserva_s": des.RETARDO_ACTIVACION_5N_110M_S,
    }


def misiones(e, semilla, distribucion="gauss"):
    """Llegadas, clase, ciclo y avería por misión; se reutilizan en todas las configuraciones."""
    horizonte_s = HORIZONTE_H * 3600
    resultado = []
    for k, z in enumerate(ZONAS):
        # Semillas independientes por zona para evitar correlación artificial entre ENT y PT.
        rng = random.Random(semilla + k)
        rng_clase = random.Random(semilla + 2_000_000 + k)
        rng_ciclo = random.Random(semilla + 1_000_000 + k)
        dt = e["apertura_h"] * 3600 / e["viajes"][z]
        m = e["mezcla"][z]
        t = 0.0
        while True:
            if distribucion == "poisson":
                t += rng.expovariate(1 / dt)
            else:
                t += max(1.0, rng.gauss(dt, CV_LLEGADA * dt))
            if t >= horizonte_s:
                break
            alta = rng_clase.random() < m["p_alta"]
            base = m["ciclo_alta_s"] if alta else m["ciclo_baja_s"]
            resultado.append(
                (
                    t,
                    z,
                    0 if alta else 1,
                    base,
                    max(0.05, rng_ciclo.gauss(1, CV_CICLO)),
                    rng_ciclo.random(),
                    rng_ciclo.expovariate(1 / MTTR_S),
                )
            )
    resultado.sort()
    return resultado


def ventanas(n, relevo, pausas=rel.PAUSAS):
    """Intervalos (s desde inicio de turno) sin inicio de misión por puesto, según haya o no relevista."""
    filas = rel.secuencia(n, pausas, PRIMER_RELEVISTA)["titulares"]
    por_puesto = []
    for fila in filas:
        v = []
        for r in fila["rondas"]:
            if relevo:
                v += [r["entrega_entrada"], r["entrega_salida"]]
            else:
                v.append([r["ida_titular"][0], r["vuelta_titular"][1]])
        por_puesto.append(sorted((a * 60, b * 60) for a, b in v))
    return por_puesto


def _repetir(tramos, horizonte_s):
    """Tramos del turno repetidos en todos los turnos y recortados al horizonte."""
    bases = range(0, math.ceil(horizonte_s), int(TURNO_S))
    return [
        (max(0.0, k + a), min(horizonte_s, k + b))
        for k in bases
        for a, b in tramos
        if k + a < horizonte_s
    ]


def _duracion(tramos, fuera=()):
    """Tiempo cubierto por ``tramos``, sin contar dos veces los solapes ni lo que cae en ``fuera``."""
    cambios = sorted(
        (x, clase, s)
        for clase, v in enumerate((tramos, fuera))
        for a, b in v
        for x, s in ((a, 1), (b, -1))
    )
    abiertos, total, previo = [0, 0], 0.0, 0.0
    for t, clase, s in cambios:
        if abiertos[0] and not abiertos[1]:
            total += t - previo
        abiertos[clase] += s
        previo = t
    return total


def simular(
    e,
    tabla,
    factor,
    ent,
    pt,
    *,
    pool=False,
    relevo=True,
    pausas=True,
    averias=True,
    prioridad=True,
    reserva=True,
    pd=True,
    respaldo=False,
    apoyo=(),
):
    """Una réplica: ``ent`` + ``pt`` puestos con su retráctil; ``pool`` permite servir ambas zonas.

    Con ``respaldo``, si ENT se queda sin retráctil y la reserva está ocupada, el primer puesto libre de
    PT atiende ENT hasta que acaba la reparación. ``apoyo`` da los tramos ``(desde, hasta)`` del turno, en
    segundos, en que el último puesto de PT trabaja en ENT. Mientras él la atiende no se cede otro.
    """
    n = ent + pt
    zona_de = ["ent"] * ent + ["pt"] * pt
    win = ventanas(n, relevo) if pausas else [[] for _ in range(n)]
    p_fallo = {
        z: (1 - e["disponibilidad"])
        * e["mezcla"][z]["ciclo_s"]
        * factor
        / (e["disponibilidad"] * MTTR_S)
        for z in ZONAS
    }
    horizonte_s = HORIZONTE_H * 3600
    # Tipos de evento: 0 liberación tras avería, 1 llegada, 2 fin de pausa, 3 fin de misión.
    ev = [(m[0], 1, i) for i, m in enumerate(tabla)]
    if pausas:
        for k in range(int(horizonte_s // TURNO_S) + 1):
            base = k * TURNO_S
            ev += [
                (base + b, 2, p) for p, v in enumerate(win) for _, b in v if base + b <= horizonte_s
            ]
    for k in range(int(horizonte_s // TURNO_S) + 1):
        ev += [(k * TURNO_S + x, 2, n - 1) for tramo in apoyo for x in tramo]
    heapq.heapify(ev)
    libre_en = [0.0] * n
    ocupado_puesto = [False] * n
    posicion = list(zona_de)
    reserva_libre_en = 0.0
    espera = {z: [] for z in ZONAS}
    fuera = {z: [] for z in ZONAS}
    capacidad = {z: e["pd_huecos"][z] if pd else 10**9 for z in ZONAS}
    ocupado = {z: 0.0 for z in ZONAS}
    trabajo_ofrecido = {z: 0.0 for z in ZONAS}
    trabajo_en_horizonte = {z: 0.0 for z in ZONAS}
    llegadas = {z: 0 for z in ZONAS}
    terminadas = {z: 0 for z in ZONAS}
    perdido_averias = [0.0] * n
    for m in tabla:
        _, z, _, base, ruido, _, _ = m
        llegadas[z] += 1
        trabajo_ofrecido[z] += max(5.0, base * factor * ruido)
    registro = {z: {0: [], 1: []} for z in ZONAS}
    bloqueadas = {z: [] for z in ZONAS}
    cola_max = {z: 0 for z in ZONAS}
    reserva_usada = averias_n = respaldos = 0
    cesion_hasta, cedido = 0.0, None
    cesiones, paradas = [], [[] for _ in range(n)]

    otra = dict(zip(ZONAS, reversed(ZONAS), strict=True))

    def en_ventana(p, t):
        tm = t % TURNO_S
        for a, b in win[p]:
            if a <= tm < b:
                return True
        return False

    def en_apoyo(p, t):
        return p == n - 1 and any(a <= t % TURNO_S < b for a, b in apoyo)

    def terminar_cesion(t):
        nonlocal cedido
        if cedido is not None:
            cesiones[-1][2] = min(cesiones[-1][2], t)
            cedido = None

    def admitir(z, t):
        while fuera[z] and len(espera[z]) < capacidad[z]:
            _, ta, i = heapq.heappop(fuera[z])
            heapq.heappush(espera[z], (tabla[i][2] if prioridad else 0, ta, i))
            bloqueadas[z].append(t - ta)

    def despachar(t):
        nonlocal cedido, respaldos
        ceder = t < cesion_hasta and not (en_apoyo(n - 1, t) and libre_en[n - 1] <= t)
        if not ceder:
            terminar_cesion(t)
        if not any(espera.values()):
            return
        for p in range(n):
            if ocupado_puesto[p] or libre_en[p] > t or en_ventana(p, t):
                continue
            if ceder and cedido is None and zona_de[p] == "pt" and espera["ent"]:
                cedido = p
                cesiones.append([p, t, min(cesion_hasta, horizonte_s)])
                respaldos += 1
            propia = "ent" if p == cedido or en_apoyo(p, t) else zona_de[p]
            z = propia
            if not espera[z]:
                z = otra[z]
                if not pool or not espera[z]:
                    continue
            _, ta, i = heapq.heappop(espera[z])
            admitir(z, t)
            _, _, clase, base, ruido, u_fallo, reparacion = tabla[i]
            traslado = e["traslado_entre_zonas_s"] if posicion[p] != z else 0.0
            posicion[p] = z
            dur = max(5.0, base * factor * ruido)
            fin = t + traslado + dur
            ocupado[z] += max(0.0, min(fin, horizonte_s) - t)
            # Trabajo de misión (sin traslado) completado dentro del horizonte para calcular pendiente exacto.
            ini_mision = t + traslado
            if ini_mision < horizonte_s:
                trabajo_en_horizonte[z] += max(0.0, min(fin, horizonte_s) - ini_mision)
            registro[z][clase].append(t - ta)
            ocupado_puesto[p] = True
            falla = bool(averias and u_fallo < p_fallo[z])
            heapq.heappush(ev, (fin, 3, (p, z, falla, reparacion)))

    while ev:
        t, tipo, v = heapq.heappop(ev)
        if t > horizonte_s:
            break
        if tipo == 1:
            z = tabla[v][1]
            clase = tabla[v][2] if prioridad else 0
            destino = espera if len(espera[z]) < capacidad[z] else fuera
            heapq.heappush(destino[z], (clase, t, v))
            cola_max[z] = max(cola_max[z], len(espera[z]) + len(fuera[z]))
        elif tipo == 3:
            p, z, falla, reparacion = v
            terminadas[z] += 1
            ocupado_puesto[p] = False
            # La reserva física se asigna cronológicamente al ocurrir la avería (en fin = t).
            if falla:
                averias_n += 1
                if reserva and reserva_libre_en <= t and e["activacion_reserva_s"] < reparacion:
                    bloqueo = e["activacion_reserva_s"]
                    reserva_libre_en = t + reparacion
                    reserva_usada += 1
                else:
                    bloqueo = reparacion
                perdido_averias[p] += max(0.0, min(t + bloqueo, horizonte_s) - t)
                paradas[p].append((t, min(t + bloqueo, horizonte_s)))
                if p == cedido:
                    # Otro puesto de PT puede tomar el relevo; el averiado deja de contar como cedido.
                    terminar_cesion(t)
                libre_en[p] = t + bloqueo
                if libre_en[p] <= horizonte_s:
                    heapq.heappush(ev, (libre_en[p], 0, p))
                sin_ent = all(libre_en[q] > t for q in range(ent))
                if respaldo and p < ent and sin_ent and bloqueo > e["traslado_entre_zonas_s"]:
                    cesion_hasta = min(libre_en[q] for q in range(ent))
            else:
                libre_en[p] = t
        despachar(t)

    pausas_de = [_repetir(v, horizonte_s) for v in win]
    perdido_por_puesto = [a + _duracion(v) for a, v in zip(perdido_averias, pausas_de, strict=True)]
    # Solo se cede el tiempo en que el puesto podía trabajar: ni en pausa ni averiado.
    capacidad_cedida = 0.0
    for p in range(ent, n):
        en_ent = [(a, b) for q, a, b in cesiones if q == p] + (
            _repetir(apoyo, horizonte_s) if p == n - 1 else []
        )
        capacidad_cedida += _duracion(en_ent, pausas_de[p] + paradas[p])
    pendientes = {z: llegadas[z] - terminadas[z] for z in ZONAS}
    trabajo_pendiente = {z: max(0.0, trabajo_ofrecido[z] - trabajo_en_horizonte[z]) for z in ZONAS}
    cola_final = {z: len(espera[z]) + len(fuera[z]) for z in ZONAS}
    return {
        "registro": registro,
        "ocupado": ocupado,
        "trabajo_ofrecido": trabajo_ofrecido,
        "trabajo_pendiente": trabajo_pendiente,
        "llegadas": llegadas,
        "terminadas": terminadas,
        "pendientes": pendientes,
        "cola_final": cola_final,
        "capacidad_perdida_por_puesto_s": perdido_por_puesto,
        "capacidad_perdida_s": sum(perdido_por_puesto),
        "puestos": n,
        "zona_de": zona_de,
        "bloqueadas": bloqueadas,
        "cola_max": cola_max,
        "averias": averias_n,
        "reserva_usada": reserva_usada,
        "respaldos": respaldos,
        "capacidad_cedida_s": capacidad_cedida,
    }


def resumir(e, replicas, ent, pt, pool):
    horizonte_s = HORIZONTE_H * 3600
    n = replicas[0]["puestos"]
    zona_de = replicas[0]["zona_de"]
    salida = {"puestos": {"ent": ent, "pt": pt}, "pool": pool}
    zonas = {}
    for z in ZONAS:
        todas = [x for r in replicas for c in (0, 1) for x in r["registro"][z][c]]
        alta = [x for r in replicas for x in r["registro"][z][0]]
        baja = [x for r in replicas for x in r["registro"][z][1]]
        lleg = sum(r["llegadas"][z] for r in replicas) / len(replicas)
        term = sum(r["terminadas"][z] for r in replicas) / len(replicas)
        pend = sum(r["pendientes"][z] for r in replicas) / len(replicas)
        trab_pend = sum(r["trabajo_pendiente"][z] for r in replicas) / len(replicas)
        zonas[z] = {
            "espera_media_s": round(sum(todas) / len(todas), 2) if todas else 0.0,
            "espera_p95_s": round(p95(todas), 2),
            "espera_p95_alta_s": round(p95(alta), 2),
            "espera_p95_baja_s": round(p95(baja), 2),
            "espera_max_s": round(max(todas), 2) if todas else 0.0,
            "cola_max_misiones": max(r["cola_max"][z] for r in replicas),
            "cola_final_max_misiones": max(r["cola_final"][z] for r in replicas),
            "llegadas_medias": round(lleg, 1),
            "terminadas_medias": round(term, 1),
            "pendientes_medias": round(pend, 1),
            "trabajo_pendiente_h": round(trab_pend / 3600, 2),
            "misiones_fuera_de_pd_pct": round(
                100 * sum(len(r["bloqueadas"][z]) for r in replicas) / len(todas), 3
            )
            if todas
            else 0.0,
            "espera_fuera_de_pd_max_s": round(
                max((x for r in replicas for x in r["bloqueadas"][z]), default=0.0), 2
            ),
            "trabajo_s": sum(r["ocupado"][z] for r in replicas) / len(replicas),
            "ofrecido_s": sum(r["trabajo_ofrecido"][z] for r in replicas) / len(replicas),
        }
    perdida = sum(r["capacidad_perdida_s"] for r in replicas) / len(replicas)
    perdida_por_puesto = [
        sum(r["capacidad_perdida_por_puesto_s"][p] for r in replicas) / len(replicas)
        for p in range(n)
    ]
    cedida = sum(r["capacidad_cedida_s"] for r in replicas) / len(replicas)
    trabajo = sum(z["trabajo_s"] for z in zonas.values())
    ofrecido_total = sum(z["ofrecido_s"] for z in zonas.values())
    if pool:
        cap_neta = n * horizonte_s - perdida
        ocupacion = {"conjunto": trabajo / cap_neta}
        ocupacion_ofrecida = {"conjunto": ofrecido_total / cap_neta}
    else:
        ocupacion = {}
        ocupacion_ofrecida = {}
        for z in ZONAS:
            idx = [p for p, zp in enumerate(zona_de) if zp == z]
            if idx:
                cap_z = len(idx) * horizonte_s - sum(perdida_por_puesto[p] for p in idx)
                cap_z += cedida if z == "ent" else -cedida
                ocupacion[z] = zonas[z]["trabajo_s"] / cap_z
                ocupacion_ofrecida[z] = zonas[z]["ofrecido_s"] / cap_z
    for zona in zonas.values():
        del zona["trabajo_s"], zona["ofrecido_s"]
    salida["zonas"] = zonas
    salida["ocupacion_sobre_capacidad_pct"] = {k: round(100 * v, 2) for k, v in ocupacion.items()}
    salida["ocupacion_ofrecida_pct"] = {k: round(100 * v, 2) for k, v in ocupacion_ofrecida.items()}
    salida["capacidad_perdida_pct"] = round(100 * perdida / (n * horizonte_s), 2)
    salida["cumple_umbral"] = all(v <= e["umbral"] for v in ocupacion.values()) and all(
        v <= e["umbral"] for v in ocupacion_ofrecida.values()
    )
    salida["averias_medias_720h"] = round(sum(r["averias"] for r in replicas) / len(replicas), 1)
    salida["reserva_usada_media_720h"] = round(
        sum(r["reserva_usada"] for r in replicas) / len(replicas), 1
    )
    salida["respaldos_media_720h"] = round(sum(r["respaldos"] for r in replicas) / len(replicas), 1)
    return salida


def ejecutar(e, tablas, factor, ent, pt, **opciones):
    replicas = [simular(e, t, factor, ent, pt, **opciones) for t in tablas]
    return resumir(e, replicas, ent, pt, opciones.get("pool", False))


def _busqueda(procesos, e, tablas):
    dotaciones = {f"{ent}+{pt}": (ent, pt, False) for ent in (1, 2, 3) for pt in (1, 2, 3)}
    dotaciones |= {f"pool_{n}": (n - n // 2, n // 2, True) for n in (3, 4)}
    futuros = {
        f: {
            k: procesos.submit(ejecutar, e, tablas, f, ent, pt, pool=pool)
            for k, (ent, pt, pool) in dotaciones.items()
        }
        for f in FACTORES
    }
    busqueda = {}
    for f in FACTORES:
        filas = {k: futuro.result() for k, futuro in futuros[f].items()}
        minima = min(
            (k for k, r in filas.items() if r["cumple_umbral"]),
            key=lambda k: (sum(filas[k]["puestos"].values()), k),
            default=None,
        )
        busqueda[str(f)] = {"dotaciones": filas, "minima_que_cumple": minima}
    return busqueda


def calcular():
    e = entradas()
    tablas = [misiones(e, s, "gauss") for s in SEMILLAS]
    tablas_poisson = [misiones(e, s, "poisson") for s in SEMILLAS]
    with paralelo.abrir() as procesos:
        busqueda = _busqueda(procesos, e, tablas)
        sensibilidad_poisson = _busqueda(procesos, e, tablas_poisson)
    ablacion = {
        nombre: ejecutar(e, tablas, 1.0, 2, 2, **o)
        for nombre, o in {
            "completo": {},
            "sin_pausas_ni_averias": {"pausas": False, "averias": False},
            "sin_relevistas": {"relevo": False},
            "sin_averias": {"averias": False},
            "sin_reserva_fisica": {"reserva": False},
            "sin_prioridad": {"prioridad": False},
            "sin_limite_pd": {"pd": False},
        }.items()
    }
    ablacion_pt1 = {
        nombre: ejecutar(e, tablas, 1.0, 2, 1, **o)
        for nombre, o in {"completo": {}, "sin_relevistas": {"relevo": False}}.items()
    }
    return {
        "hipotesis": {
            "horizonte_h": HORIZONTE_H,
            "semillas": list(SEMILLAS),
            "semillas_por_zona": "semilla + k (independientes entre ENT y PT)",
            "distribucion_llegadas_base": f"gaussiana truncada >= 1 s con CV = {CV_LLEGADA}",
            "distribucion_llegadas_sensibilidad": "exponencial / Poisson",
            "umbral_ocupacion": e["umbral"],
            "disponibilidad_tecnica": e["disponibilidad"],
            "mttr_s": MTTR_S,
            "pd_huecos": e["pd_huecos"],
            "traslado_entre_zonas_s": e["traslado_entre_zonas_s"],
            "mezcla_por_prioridad": e["mezcla"],
            "pausas_min": list(rel.PAUSAS),
            "entrega_relevo_min": rel.ENTREGA,
            "factores_tiempo_humano": list(FACTORES),
        },
        "busqueda": busqueda,
        "sensibilidad_poisson": sensibilidad_poisson,
        "ablacion_2_2_factor_1": ablacion,
        "ablacion_2_1_factor_1": ablacion_pt1,
    }


if __name__ == "__main__":
    resultado = calcular()
    datos.save(DESTINO, resultado)
    print(json.dumps({f: b["minima_que_cumple"] for f, b in resultado["busqueda"].items()}))
