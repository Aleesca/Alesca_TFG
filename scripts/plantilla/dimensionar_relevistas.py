"""Secuencia de relevos de pausa y cuadrante adicional por competencia."""

import math
import random
from collections import Counter
from datetime import date
from functools import cache, partial
from itertools import accumulate, pairwise

import almacen_datos as datos
import calcular_costes_laboral as costes
import cuadrante_anual as cuad
import distribucion_elegida
import programacion_turnos as prog
import reparto as diseno
import simular_cobertura_turno as sim
import validar_sup08 as sup

DESTINO = "data/fabricacion/resultados/relevistas-pausa.json"
PAUSAS = sim.PAUSAS_TURNO_MIN
ALTERNATIVA = (20, 20)
PAUSA_TOTAL = sum(PAUSAS)
# Hipótesis de estudio: tope de turnos con algún hueco por grupo (95 % sin hueco).
OBJETIVO_PCT = 5.0
TURNO = 480
FRANJA_SIN_PAUSA = 40
VIAJE = 2
VIAJE_TITULAR = 4
ENTREGA = 2
FIJO = 2 * (VIAJE + ENTREGA + VIAJE_TITULAR)
# Lo que un titular falta de su puesto por turno: sus pausas y el camino de ida y vuelta.
AUSENCIA_PAUSA_MIN = PAUSA_TOTAL + len(PAUSAS) * 2 * VIAJE_TITULAR
DESFASES_RELEVISTAS = (-56, -48, -40, 40, 48, 56)
REPLICAS = 100
SEMILLA = 202604


def desfase(indice):
    """Entrada del relevista respecto del cambio de turno de los titulares."""
    return DESFASES_RELEVISTAS[indice % len(DESFASES_RELEVISTAS)] if DESFASES_RELEVISTAS else 0


def desfases_turno(cantidades):
    """Desfases de los relevistas del turno, repartidos cíclicamente entre todos los grupos."""
    return [desfase(i) for i in range(sum(cantidades))] if DESFASES_RELEVISTAS else []


def ventana(indice=None):
    """Franja de rondas: sin pausas en los 40 min extremos de titulares ni del propio relevista."""
    d = desfase(indice) if indice is not None else max(map(abs, DESFASES_RELEVISTAS), default=0)
    return FRANJA_SIN_PAUSA + max(0, d), TURNO - FRANJA_SIN_PAUSA + min(0, d)


def libre(indice=None):
    inicio, fin = ventana(indice)
    return fin - inicio


def duracion(n, pausas):
    """Minutos de un relevista con n titulares: sus bloques más su propia pausa por ronda."""
    return sum(n * (FIJO + p) + 2 * VIAJE_TITULAR + p for p in pausas)


def capacidad(pausas):
    """Mayor número de titulares por relevista que cabe en la franja con pausas íntegras."""
    n = 1
    while duracion(n + 1, pausas) <= libre():
        n += 1
    return n


def holgura_por_bloque(disponible, ocupado, bloques):
    """Minutos enteros de holgura por bloque; el resto queda al final de la franja."""
    return (disponible - ocupado) // bloques


def holgura(pausas, n=None, indice=None):
    """Holgura por bloque de un relevista con n titulares."""
    n = capacidad(pausas) if n is None else n
    return holgura_por_bloque(libre(indice), duracion(n, pausas), n * len(pausas))


# Zonas de cigüeñal contiguas, de tres puestos en total, que comparten relevista.
RELEVO_COMUN_CIG = ("CIG_OP30_50", "CIG_OP90_100")
ZONAS_ALMACEN = {"almacen_ent": ("ENT",), "almacen_pt": ("PT",), "almacen_ent_pt": ("ENT", "PT")}
RECURSOS_ZONA = {
    "ALM_ENT": ("almacen_ent",),
    "ALM_PT": ("almacen_pt",),
    "CUL": ("centro_culata", "banco_culata", "metrologia_culata"),
    "LAV": ("lavadora_culata",),
    "REC": ("recepcion",),
    "RECEPCION_AL": ("recepcion",),
    "TAPA": ("centro_tapa", "banco_tapa", "lavadora_tapa", "control_tapa"),
    "TERMICO_OP70_80": ("celda_induccion_OP70", "horno_revenido_OP80"),
    **{z: r for z, (_, r) in diseno.ZONAS_CIG.items()},
}


def puesto_almacen(grupo, i, n):
    """Puesto i de n titulares de un grupo de almacén: reparte ENT y PT en orden."""
    zonas = ZONAS_ALMACEN[grupo]
    return f"ALM_{zonas[(i - 1) * len(zonas) // n]}-{i:02d}"


def _centro(e):
    return e["x_m"] + e["ancho_m"] / 2, e["y_m"] + e["alto_m"] / 2


def _almacenes_y_sup08():
    """Bloques ALM-ENT y ALM-PT y centroide medio de los bloques de SUP-08."""
    elementos = distribucion_elegida.cargar()["layout"]["elementos"]
    por_id = {e["id"]: e for e in elementos}
    sup08 = [_centro(e) for e in elementos if e["id"].startswith("SUP-08")]
    return (
        {"almacen_ent": por_id["ALM-ENT"], "almacen_pt": por_id["ALM-PT"]},
        tuple(sum(c) / len(sup08) for c in zip(*sup08, strict=True)),
    )


@cache
def distancias_m():
    """Manhattan completa entre centroides (sin factor de subzona contigua).

    Incluye los almacenes: entre centroides y, dentro de uno, su diagonal Manhattan.
    """
    centroides = sim._extraer_centroides(datos.load(sim.ENCAJE_COMERCIAL))
    d = sim._matriz_desplazamientos_s(
        centroides, dict.fromkeys(sim.MAPEO_BLOQUE, 1), factor_subzona=1.0
    )["distancias_entre_recursos_m"]
    almacenes, _ = _almacenes_y_sup08()
    centros = {k: c for k, c in centroides.items() if k in d} | {
        k: _centro(e) for k, e in almacenes.items()
    }
    for a, (xa, ya) in centros.items():
        d.setdefault(a, {})
        for b, (xb, yb) in centros.items():
            if a in almacenes or b in almacenes:
                d[a][b] = round(abs(xa - xb) + abs(ya - yb), 2)
        if a in almacenes:
            d[a][a] = round(almacenes[a]["ancho_m"] + almacenes[a]["alto_m"], 2)
    return d


def recorridos(titulares, holguras):
    """Mayor trayecto entre titulares consecutivos de cada relevista (cíclico) frente a lo reservado.

    Peor caso: mayor distancia entre cualquier recurso de la zona de un puesto y de la siguiente.
    """
    d = distancias_m()
    zonas = {}
    for f in titulares:
        z = RECURSOS_ZONA.get(f["puesto"].rsplit("-", 1)[0].upper())
        if z is None:
            return None
        zonas.setdefault(f["relevista"], []).append(z)
    recorrido = [
        round(
            max(
                (d[a][b] for x, y in zip(z, z[1:] + z[:1], strict=True) for a in x for b in y),
                default=0,
            )
            / sim.VELOCIDAD_PEATON_M_S,
            1,
        )
        if len(z) > 1
        else 0.0
        for z in zonas.values()
    ]
    reservado = [60 * (2 * VIAJE + h) for h in holguras]
    return {
        "recorrido_max_s": max(recorrido),
        "reservado_min_s": min(reservado),
        "recorrido_relevista_s": recorrido,
        "reservado_relevista_s": reservado,
        "cabe": all(a <= b for a, b in zip(recorrido, reservado, strict=True)),
    }


def grupo_relevo(zona):
    """Grupo de relevistas que cubre una zona de cigüeñal."""
    return "cig_op30_50_90_100" if zona in RELEVO_COMUN_CIG else zona.lower()


def cubrir_puestos_ciguenal(turnos, tolerancia, ausencia, rng):
    """Al empezar el turno, los relevistas presentes de cada zona ocupan los puestos que le faltan.

    Solo entran si las bajas que quedan tras las reservas y las cesiones superan la ``tolerancia`` de
    la zona: por debajo, la línea aguanta y se conservan los relevos. Las pausas de los presentes a
    quienes no llegan los relevistas restantes se toman por turnos, sin nadie en el puesto. Se
    supone que quien releva falta con la misma tasa ``ausencia`` y que no acude su reserva.
    """
    grupos = {}
    for zona in diseno.ZONAS_CIG:
        grupos.setdefault(grupo_relevo(zona), []).append(zona)
    # En el grupo común va antes la zona de una sola persona, que sin ella se para.
    grupos = [sorted(zonas, key=diseno.DOTACION.get) for zonas in grupos.values()]
    cap = capacidad(PAUSAS)
    for turno in turnos:
        bajas, pausas = dict(turno["bajas_con_polivalencia"]), {}
        for zonas in grupos:
            plantilla = math.ceil(sum(diseno.DOTACION[z] for z in zonas) / cap)
            presentes = libres = sum(rng.random() >= ausencia for _ in range(plantilla))
            for z in zonas:
                ocupados = min(libres, max(0, bajas.get(z, 0) - tolerancia[z]))
                if ocupados:
                    bajas[z] -= ocupados
                    libres -= ocupados
            if libres == presentes:
                continue
            relevados = cap * libres
            for z in zonas:
                personas = diseno.DOTACION[z] - bajas.get(z, 0)
                pausas[z] = max(0, personas - relevados)
                relevados = max(0, relevados - personas)
        yield {
            **turno,
            "bajas_con_polivalencia": {g: n for g, n in bajas.items() if n},
            "pausas_sin_relevo": {z: n for z, n in pausas.items() if n},
        }


def grupos_base(roles):
    """Puestos vigentes; las competencias cruzadas son hipótesis por acreditar."""
    d = diseno.DOTACION
    n = lambda r: roles[r]["puestos_turno"]
    ciguenal = Counter()
    for g, (cantidad, _) in diseno.ZONAS_CIG.items():
        ciguenal[grupo_relevo(g)] += cantidad
    return {
        "recepcion_al": (d["recepcion_comun"], "culata"),
        "culata_lavado": (d["CUL"] + d["lavado_culata"], "culata"),
        "tapa": (d["TAP"], "tapa"),
        **{g: (cantidad, "ciguenal") for g, cantidad in ciguenal.items()},
        "conductores": (n("manutencion"), "manutencion"),
        "mantenimiento_multiespecialidad": (
            sum(n(r) for r in prog.ROLES_MANTENIMIENTO),
            "mant_polivalente",
        ),
        "calidad_laboratorio_verificador": (
            n("calidad_lab_sup03") + n("calidad_verificador"),
            "calidad_lab_sup03",
        ),
        "utillaje_coordinacion": (
            n("utillaje_sup04") + n("coordinador_turno"),
            "coordinador_turno",
        ),
    }


def secuencia(n, pausas=PAUSAS, primero=0):
    """Rondas por pausa: cada relevista releva a sus titulares y luego toma la suya."""
    cap = capacidad(pausas)
    titulares = [{"titular": i + 1, "relevista": i // cap + 1, "rondas": []} for i in range(n)]
    relevistas = []
    for i, ini in enumerate(range(0, n, cap)):
        indice = primero + i
        t, propias = ventana(indice)[0], []
        resto = holgura(pausas, len(titulares[ini : ini + cap]), indice)
        for p in pausas:
            for fila in titulares[ini : ini + cap]:
                ronda = {}
                for fase, d in (
                    ("viaje_ida", VIAJE),
                    ("entrega_entrada", ENTREGA),
                    ("ida_titular", VIAJE_TITULAR),
                    ("pausa_titular", p),
                    ("vuelta_titular", VIAJE_TITULAR),
                    ("entrega_salida", ENTREGA),
                    ("viaje_retorno", VIAJE),
                    ("holgura", resto),
                ):
                    ronda[fase] = [t, t + d]
                    t += d
                fila["rondas"].append(ronda)
            propia = {}
            for fase, d in (("ida", VIAJE_TITULAR), ("pausa", p), ("vuelta", VIAJE_TITULAR)):
                propia[fase] = [t, t + d]
                t += d
            propias.append(propia)
        relevistas.append(propias)
    return {"titulares": titulares, "relevistas": relevistas}


def intervalos_titular(fila):
    """Mayor intervalo entre pausas consecutivas y, aparte, contando inicio y fin del turno."""
    pausas = [r["pausa_titular"] for r in fila["rondas"]]
    entre = [b[0] - a[1] for a, b in pairwise(pausas)]
    return max(entre), max(entre + [pausas[0][0], TURNO - pausas[-1][1]])


def punta_pausas(grupos, pausas=PAUSAS):
    """Máximo de personas en pausa a la vez (titulares y relevistas) y solo en la pausa larga."""
    en_pausa, en_larga = [0] * TURNO, [0] * TURNO
    for g in grupos.values():
        intervalos = [
            r["pausa_titular"] for f in g["secuencia_min_desde_inicio"] for r in f["rondas"]
        ]
        intervalos += [p["pausa"] for rel in g["pausas_relevista"] for p in rel]
        for ini, fin in intervalos:
            for t in range(ini, fin):
                en_pausa[t] += 1
                en_larga[t] += fin - ini == max(pausas)
    return {
        "personas": max(en_pausa),
        "minuto_desde_inicio": en_pausa.index(max(en_pausa)),
        "personas_pausa_larga": max(en_larga),
        "aforo_comparado": sup.COMEDOR_PLAZAS_SENTADA,
        "clave_aforo": f"{sup.DESTINO}#/aforos_y_recintos_pb/comedor/plazas_por_sentada",
        "cabe": max(en_pausa) <= sup.COMEDOR_PLAZAS_SENTADA,
    }


def calcular(definiciones=None, *, compartir=False, pausas=PAUSAS):
    laboral = datos.load(cuad.COSTES_LABORAL)
    sup08 = datos.load(cuad.VALIDACION_SUP08)
    escenarios, _ = cuad._calcular_escenarios(laboral, sup08)
    base = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]
    definiciones = grupos_base(base["roles"]) if definiciones is None else definiciones
    if compartir:
        definiciones = {
            k: v
            for k, v in definiciones.items()
            if not k.startswith("cig_") and k not in ("recepcion_al", "culata_lavado")
        }
        definiciones["cig_todas_zonas"] = (
            sum(x[0] for x in diseno.ZONAS_CIG.values()),
            "ciguenal",
        )
        definiciones["culata_lavado_recepcion"] = (
            diseno.DOTACION["CUL"]
            + diseno.DOTACION["lavado_culata"]
            + diseno.DOTACION["recepcion_comun"],
            "culata",
        )
    cal = prog.construir_calendario_anual_2025()
    apertura = laboral["parametros_internos_nivel_1"]["apertura_h_anuales"]
    jornada = laboral["sensibilidades"][cuad.ESCENARIOS_AUSENCIA[0]]["parametros"]["jornada_h"]
    ausencia = escenarios[cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])]["ausencia"]
    unitarios = laboral["coste_unitario_por_grupo_2026"]
    # Encuadre central empleado en el cálculo laboral existente.
    categoria = {rol: grupos[1] for rol, grupos in costes.ENCUADRE.items()}
    grupos, primero = {}, 0
    for grupo, (n, rol) in definiciones.items():
        puestos = math.ceil(n / capacidad(pausas))
        sec = secuencia(n, pausas, primero)
        for fila in sec["titulares"]:
            i = fila["titular"]
            if grupo.startswith("culata_lavado"):
                cul, lav = diseno.DOTACION["CUL"], diseno.DOTACION["lavado_culata"]
                prefijo, indice = (
                    ("CUL", i)
                    if i <= cul
                    else (("LAV", i - cul) if i <= cul + lav else ("REC", i - cul - lav))
                )
                fila["puesto"] = f"{prefijo}-{indice:02d}"
            elif grupo in ZONAS_ALMACEN:
                fila["puesto"] = puesto_almacen(grupo, i, n)
            elif grupo == "mantenimiento_multiespecialidad":
                fila["puesto"] = (
                    "mecanico",
                    "electrico_cnc",
                    "polivalente_1",
                    "polivalente_2",
                )[i - 1]
            elif grupo == "calidad_laboratorio_verificador":
                fila["puesto"] = ("laboratorio", "verificador")[i - 1]
            elif grupo == "utillaje_coordinacion":
                fila["puesto"] = ("utillaje", "coordinador")[i - 1]
            else:
                fila["puesto"] = f"{grupo}-{i:02d}"
            if grupo == "cig_op70_80" and i == 1:
                fila["puesto"] = "termico_OP70_80"
            if grupo in ("cig_todas_zonas", grupo_relevo(RELEVO_COMUN_CIG[0])):
                acumulado = 0
                for zona, (cantidad, _) in diseno.ZONAS_CIG.items():
                    if zona not in SERVIDOS[grupo]:
                        continue
                    if i <= acumulado + cantidad:
                        fila["puesto"] = (
                            "termico_OP70_80"
                            if zona == "CIG_OP70_80" and i == acumulado + 1
                            else f"{zona}-{i - acumulado:02d}"
                        )
                        break
                    acumulado += cantidad
        nominal = cuad.nomina_rol(puestos, 0, apertura, jornada)
        reserva = cuad.nomina_rol(puestos, 0, apertura, jornada, ausencia)
        verificaciones = {}
        # Se reutiliza el programador anual con sus puestos adicionales explícitos.
        etiqueta = "rel_" + grupo
        for nombre, caso in (
            ("sin_ausencias", nominal),
            ("reserva_ausencias", reserva),
        ):
            filas, personas = prog._programar_rol(
                etiqueta,
                puestos,
                caso["personas_nomina"],
                cal,
                subpuestos=[(f"{etiqueta}_{i}", False, etiqueta) for i in range(puestos)],
                competencias=[frozenset({etiqueta})] * caso["personas_nomina"],
            )
            conteos = Counter((x["fecha"], x["turno"]) for x in filas)
            verificaciones[nombre] = {
                "turnos_incompletos": sum(v != puestos for v in conteos.values())
                + 3 * len(cal["fechas_abiertas"])
                - len(conteos),
                "max_horas": max(p["horas_efectivas_h"] for p in personas.values()),
                "min_descanso_diario_h": min(
                    p["descanso_min_entre_jornadas_h"] for p in personas.values()
                ),
                "min_descanso_semanal_h": min(
                    p["descanso_semanal_min_h"] for p in personas.values()
                ),
                "min_vacaciones_dias": min(p["dias_vacaciones_totales"] for p in personas.values()),
                "personas_fuera_limites": sum(
                    p["horas_efectivas_h"] > prog.JORNADA_MAX_H
                    or p["descanso_min_entre_jornadas_h"] < prog.DESCANSO_DIARIO_MIN_H
                    or p["descanso_semanal_min_h"] < prog.DESCANSO_SEMANAL_MIN_H
                    or p["dias_vacaciones_totales"] < prog.VACACIONES_MIN_DIAS
                    for p in personas.values()
                ),
            }
        cat = categoria[rol]
        unit = unitarios[cat]["coste_empresa_anual"]
        holguras = [
            holgura(pausas, sum(f["relevista"] == r + 1 for f in sec["titulares"]), primero + r)
            for r in range(puestos)
        ]
        grupos[grupo] = {
            "titulares_por_turno": n,
            "rol_reserva": rol,
            "relevistas_por_turno": puestos,
            "secuencia_min_desde_inicio": sec["titulares"],
            "pausas_relevista": sec["relevistas"],
            "holgura_por_bloque_relevista_min": holguras,
            "recorridos": recorridos(sec["titulares"], holguras),
            "intervalo_max_entre_pausas_min": max(
                intervalos_titular(f)[0] for f in sec["titulares"]
            ),
            "intervalo_max_con_extremos_min": max(
                intervalos_titular(f)[1] for f in sec["titulares"]
            ),
            "nomina_sin_ausencias": nominal,
            "nomina_reserva_ausencias": reserva,
            "cuadrante_adicional": verificaciones,
            "grupo_coste_central": cat,
            "coste_unitario_eur": unit,
            "incremento_nomina_reserva_eur": round(unit * reserva["personas_nomina"], 2),
        }
        primero += puestos
    coste_base = round(
        sum(
            v["personas_nomina"] * unitarios[categoria[k]]["coste_empresa_anual"]
            for k, v in base["roles"].items()
        ),
        2,
    )
    coste_extra = round(sum(g["incremento_nomina_reserva_eur"] for g in grupos.values()), 2)
    return {
        "hipotesis": {
            "puestos_directos": sum(diseno.DOTACION.values()),
            "puestos_indirectos_cov4": sum(
                v["puestos_turno"]
                for k, v in base["roles"].items()
                if k not in diseno.PUESTOS_DIRECTOS
            ),
            "conductores_provisionales": base["roles"]["manutencion"]["puestos_turno"],
            "pausas_min": list(pausas),
            "turno_min": TURNO,
            "franja_pausas_titulares_min": [FRANJA_SIN_PAUSA, TURNO - FRANJA_SIN_PAUSA],
            "franja_relevista_peor_caso_min": libre(),
            "desfases_relevistas_min": list(DESFASES_RELEVISTAS),
            "capacidad_titulares_por_relevista": capacidad(pausas),
            "holgura_por_bloque_min": holgura(pausas),
            "holgura_final_min": libre()
            - duracion(capacidad(pausas), pausas)
            - holgura(pausas) * capacidad(pausas) * len(pausas),
            "viaje_por_sentido_min": VIAJE,
            "viaje_titular_por_sentido_min": VIAJE_TITULAR,
            "entrega_por_sentido_min": ENTREGA,
            "ausencia_tasa_reserva": ausencia,
            "jornada_anual_h": jornada,
            "horas_turno_incluida_pausa": 8,
            "limite": "Competencias cruzadas, clasificación profesional y tiempos de viaje supuestos; P05 pendiente. Reserva estadística no garantiza cobertura de bajas simultáneas. El cuadrante previo conserva sus reservas y relevos de cambio de turno; no se usan como sustitutos de pausa. El programador computa días no trabajados como disponibles para vacaciones: no prueba la concesión nominativa real.",
        },
        "grupos": grupos,
        "punta_sup08": punta_pausas(grupos, pausas),
        "base_nomina": {
            "clave": f"{cuad.DESTINO}#/escenarios/{cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1])}",
            "personas": base["total"]["personas_nomina"],
            "coste_anual_central_eur": coste_base,
        },
        "totales": {
            "relevistas_por_turno": sum(g["relevistas_por_turno"] for g in grupos.values()),
            "personas_nomina_sin_ausencias": sum(
                g["nomina_sin_ausencias"]["personas_nomina"] for g in grupos.values()
            ),
            "personas_nomina_reserva_ausencias": sum(
                g["nomina_reserva_ausencias"]["personas_nomina"] for g in grupos.values()
            ),
            "personas_nomina_total_reserva": base["total"]["personas_nomina"]
            + sum(g["nomina_reserva_ausencias"]["personas_nomina"] for g in grupos.values()),
            "intervalo_max_entre_pausas_min": max(
                g["intervalo_max_entre_pausas_min"] for g in grupos.values()
            ),
            "intervalo_max_con_extremos_min": max(
                g["intervalo_max_con_extremos_min"] for g in grupos.values()
            ),
            "incremento_coste_anual_reserva_eur": coste_extra,
            "coste_total_anual_central_eur": round(coste_base + coste_extra, 2),
        },
    }


def relevo_almacenes():
    """Relevo de las retráctiles de ENT y PT: pool de 4 titulares frente a un grupo por almacén."""
    almacenes, sup08 = _almacenes_y_sup08()
    d = distancias_m()
    velocidad = sim.VELOCIDAD_PEATON_M_S
    esquinas = lambda e: [
        (x, y)
        for x in (e["x_m"], e["x_m"] + e["ancho_m"])
        for y in (e["y_m"], e["y_m"] + e["alto_m"])
    ]
    peor_esquinas_m = max(
        abs(xa - xb) + abs(ya - yb)
        for (xa, ya) in esquinas(almacenes["almacen_ent"])
        for (xb, yb) in esquinas(almacenes["almacen_pt"])
    )
    casos = {
        "compartido": {"almacen_ent_pt": (4, "manutencion")},
        "independientes": {
            "almacen_ent": (2, "manutencion"),
            "almacen_pt": (2, "manutencion"),
        },
    }
    resultado = {}
    for nombre, definiciones in casos.items():
        grupos = calcular(definiciones)["grupos"]
        resultado[nombre] = {
            g: {
                "relevistas_por_turno": v["relevistas_por_turno"],
                "nomina_relevistas": v["nomina_reserva_ausencias"]["personas_nomina"],
                "holgura_por_bloque_relevista_min": v["holgura_por_bloque_relevista_min"],
                "recorridos": v["recorridos"],
                "intervalo_max_entre_pausas_min": v["intervalo_max_entre_pausas_min"],
            }
            for g, v in grupos.items()
        }
        resultado[nombre]["nomina_relevistas_total"] = sum(
            g["nomina_relevistas"] for g in resultado[nombre].values()
        )
    return {
        "relevista_unico_para_cuatro": {
            "duracion_min": duracion(4, PAUSAS),
            "franja_min": libre(),
            "cabe": duracion(4, PAUSAS) <= libre(),
            "capacidad_titulares_por_relevista": capacidad(PAUSAS),
        },
        "trayecto_ent_pt": {
            "centroides_m": d["almacen_ent"]["almacen_pt"],
            "centroides_s": round(d["almacen_ent"]["almacen_pt"] / velocidad, 1),
            "esquinas_peor_caso_m": peor_esquinas_m,
            "esquinas_peor_caso_s": round(peor_esquinas_m / velocidad, 1),
            "diagonal_dentro_ent_m": d["almacen_ent"]["almacen_ent"],
            "diagonal_dentro_pt_m": d["almacen_pt"]["almacen_pt"],
            "reservado_minimo_s": 60 * 2 * VIAJE,
        },
        "marcha_titular_a_sup08_s": {
            z: round((abs(_centro(e)[0] - sup08[0]) + abs(_centro(e)[1] - sup08[1])) / velocidad, 1)
            for z, e in almacenes.items()
        }
        | {"reservada_s": 60 * VIAJE_TITULAR},
        **resultado,
    }


# Puestos titulares directos que sirve cada grupo de relevistas; el resto sirve su propio rol.
SERVIDOS = {
    "recepcion_al": {"recepcion_comun"},
    "tapa": {"TAP"},
    "culata_lavado": {"CUL", "lavado_culata"},
    "culata_lavado_recepcion": {"CUL", "lavado_culata", "recepcion_comun"},
    "cig_todas_zonas": set(diseno.ZONAS_CIG),
    grupo_relevo(RELEVO_COMUN_CIG[0]): set(RELEVO_COMUN_CIG),
}


def turno_a_cubrir(ultima, dia, persona, primero, ultimo, huecos):
    """Turno con más ``huecos`` que la reserva puede hacer ese día, o ``False``; lo anota en ``ultima``.

    Si trabajó el día anterior no pasa a un turno más temprano, porque el descanso bajaría de 12 h.
    """
    dia_ant, turno_ant = ultima.get(persona, (0, 0))
    if dia_ant == dia - 1:
        primero = max(primero, turno_ant)
    posibles = [i for i in range(primero, ultimo + 1) if huecos[i]]
    if not posibles:
        return False
    i = max(posibles, key=huecos.__getitem__)
    ultima[persona] = (dia, i)
    return i


def cubrir_con_libres(libres, grupo, falta, cubrir, habilidades):
    """Las reservas de titulares sin baja que cubrir cubren huecos del grupo mientras queden; devuelve cuántos."""
    cubiertos = 0
    for libre_tit in list(libres):
        rol, persona, primero, ultimo = libre_tit
        if rol == grupo["rol"] and grupo["requeridas"] <= habilidades[persona]:
            i = cubrir(persona, primero, ultimo, falta)
            if i is not False:
                falta[i] -= 1
                libres.remove(libre_tit)
                cubiertos += 1
    return cubiertos


def bajas_relevistas(
    caso, *, extra=None, cruces=None, observador=None, cesiones=None, titulares=None, **escenario
):
    """Huecos de relevista tras cubrirlos el grupo, la reserva de titulares y las habilitaciones cruzadas.

    Sorteo conjunto de titulares y relevistas: la reserva de titulares cubre antes las bajas de titulares
    y solo la que sobra puede cubrir a un relevista. Cada población (titulares y cada grupo de relevistas)
    tiene su propio generador con semilla fija, de modo que ``extra`` o ``cruces`` no desplazan el sorteo
    de las demás (números aleatorios comunes); los días de causa común son los mismos en todas.
    ``extra`` suma personas a la nómina de cada grupo; ``cruces`` ``{(origen, destino): n}`` habilita
    a ``n`` personas de la nómina del origen para cubrir huecos del destino con su día libre
    sobrante; ``escenario`` pasa bajas largas o de causa común a ``programacion_turnos.Ausencias``.
    Cada turno se completa con las cesiones entre grupos de titulares de ``programacion_turnos``
    (``cesiones`` sustituye a las del reparto vigente y ``titulares``, a su cuadrante nominativo).
    ``observador(dia, turno, caidos, huecos, fila)`` recibe en cada turno los puestos caídos y los huecos
    finales de cada grupo y el resultado de las cesiones.
    """
    extra, cruces = extra or {}, cruces or {}
    cal = prog.construir_calendario_anual_2025()
    ausencia = caso["hipotesis"]["ausencia_tasa_reserva"]
    cap = caso["hipotesis"]["capacidad_titulares_por_relevista"]
    tit = titulares or cuad.construir_cuadrante_escenario(
        cuad.escenario_cov4(cuad.ESCENARIOS_AUSENCIA[-1]), cal
    )
    reservas_tit = prog._reservas_por_rol_dia(tit, cal)
    habilidades = {p: frozenset(m["competencias"]) for p, m in tit["personas"].items()}
    cesiones = cesiones or prog.preparar_cesiones(prog.ensayo_ausencias())
    puestos_dia = {}
    competencias = {}
    for f in tit["asignaciones"]:
        puestos_dia.setdefault((f["fecha"], prog.TURNOS.index(f["turno"])), []).append(
            (f["rol"], prog._grupo_baja(f), f["competencia"], f["persona"])
        )
        competencias.setdefault((f["rol"], prog._grupo_baja(f)), set()).add(f["competencia"])

    grupos, personas_rel = {}, {}
    for nombre, g in caso["grupos"].items():
        rol, puestos = g["rol_reserva"], g["relevistas_por_turno"]
        n = g["titulares_por_turno"]
        etiqueta = "rel_" + nombre
        nomina = g["nomina_reserva_ausencias"]["personas_nomina"] + extra.get(nombre, 0)
        filas, personas = prog._programar_rol(
            etiqueta,
            puestos,
            nomina,
            cal,
            subpuestos=[(f"{etiqueta}_{i}", False, etiqueta) for i in range(puestos)],
            competencias=[frozenset({etiqueta})] * nomina,
        )
        for f in filas:
            personas_rel.setdefault((nombre, f["fecha"], prog.TURNOS.index(f["turno"])), []).append(
                (f["puesto"], f["persona"])
            )
        servidos = SERVIDOS.get(nombre, {nombre.upper()})
        requeridas = set().union(
            *(
                c
                for (r, gb), c in competencias.items()
                if r == rol and (gb in servidos or rol not in diseno.PUESTOS_DIRECTOS)
            )
        )
        grupos[nombre] = {
            "rol": rol,
            "puestos": puestos,
            # Titulares sin pausa según cuántos relevistas falten, empezando por los que atienden a más.
            "sin_pausa": list(
                accumulate(
                    sorted((min(cap, n - cap * i) for i in range(puestos)), reverse=True), initial=0
                )
            ),
            "requeridas": requeridas,
            "propias": prog._reservas_por_rol_dia(
                {"asignaciones": filas, "personas": personas}, cal
            ),
            "etiqueta": etiqueta,
            "personas": personas,
            "habilitadas": sum(
                1
                for p, m in tit["personas"].items()
                if m["rol"] == rol and requeridas <= habilidades[p]
            ),
        }

    etapas = ("solo_grupo", "con_reserva_titulares", *(("con_cruces",) if cruces else ()))
    poblaciones = {"titulares": tit["personas"], **{n: g["personas"] for n, g in grupos.items()}}
    generadores = {
        k: prog.Ausencias(
            ausencia,
            random.Random(f"{SEMILLA}:{k}"),
            rng_evento=random.Random(f"{SEMILLA}:evento"),
            **escenario,
        )
        for k in poblaciones
    }
    cuenta = {(n, v): [0, []] for n in grupos for v in etapas}
    huecos = Counter()
    cubiertos = Counter()
    cruzados = Counter()
    turnos_planta = 0

    def anotar(etapa, pausas, falta_rel):
        """Suma los turnos con hueco y las pausas de titular afectadas tras una etapa de cobertura."""
        for n, falta in falta_rel.items():
            if any(falta):
                cuenta[n, etapa][0] += sum(k > 0 for k in falta)
                pausas[n, etapa] += sum(grupos[n]["sin_pausa"][k] for k in falta) * len(PAUSAS)

    cesion = Counter()
    puestos_rol = Counter(rol for rol, *_ in puestos_dia[cal["fechas_abiertas"][0], 0])
    for _ in range(REPLICAS):
        pausas = {k: 0 for k in cuenta}
        ultima = {}
        for k, g in generadores.items():
            g.replica(poblaciones[k], len(cal["fechas_abiertas"]))
        ausentes = generadores["titulares"]
        for i_dia, fecha in enumerate(cal["fechas_abiertas"]):
            dia = date.fromisoformat(fecha).toordinal()
            faltan = {}
            presentes = [[] for _ in prog.TURNOS]
            for i in range(len(prog.TURNOS)):
                for rol, grupo, comp, persona in puestos_dia[fecha, i]:
                    if ausentes(persona, i_dia):
                        faltan.setdefault((rol, i), []).append((grupo, comp))
                    else:
                        presentes[i].append((grupo, habilidades[persona]))
            caidos = {
                n: [
                    [puesto for puesto, p in personas_rel[n, fecha, i] if generadores[n](p, i_dia)]
                    for i in range(len(prog.TURNOS))
                ]
                for n in grupos
            }
            falta_rel = {n: [len(k) for k in caidos[n]] for n in grupos}
            for n, k in falta_rel.items():
                huecos[n] += sum(k)

            cubrir = partial(turno_a_cubrir, ultima, dia)
            libres = []
            for rol in prog.DESGLOSE_PUESTOS_ROL:
                for persona, primero, ultimo in reservas_tit[rol, fecha]:
                    if ausentes(persona, i_dia):
                        continue
                    huecos_rol = [
                        sum(c in habilidades[persona] for _, c in faltan.get((rol, i), ()))
                        for i in range(len(prog.TURNOS))
                    ]
                    i = cubrir(persona, primero, ultimo, huecos_rol)
                    if i is False:
                        libres.append((rol, persona, primero, ultimo))
                    else:
                        cubierto = next(x for x in faltan[rol, i] if x[1] in habilidades[persona])
                        faltan[rol, i].remove(cubierto)
                        presentes[i].append((cubierto[0], habilidades[persona]))
            sobrantes = []
            for n, g in grupos.items():
                for persona, primero, ultimo in g["propias"][g["etiqueta"], fecha]:
                    if generadores[n](persona, i_dia):
                        continue
                    i = cubrir(persona, primero, ultimo, falta_rel[n])
                    if i is not False:
                        falta_rel[n][i] -= 1
                    else:
                        sobrantes.append((n, persona, primero, ultimo))
            anotar("solo_grupo", pausas, falta_rel)
            for n, g in grupos.items():
                cubiertos[n] += cubrir_con_libres(libres, g, falta_rel[n], cubrir, habilidades)
            anotar("con_reserva_titulares", pausas, falta_rel)
            if cruces:
                for origen, persona, primero, ultimo in sobrantes:
                    habilitada = int(persona.rsplit("_", 1)[1])
                    for (o, destino), m in cruces.items():
                        if o == origen and habilitada <= m:
                            i = cubrir(persona, primero, ultimo, falta_rel[destino])
                            if i is not False:
                                falta_rel[destino][i] -= 1
                                cruzados[destino] += 1
                                break
                anotar("con_cruces", pausas, falta_rel)
            for i in range(len(prog.TURNOS)):
                hueco = any(falta_rel[n][i] for n in grupos)
                sin = Counter(
                    g for rol in prog.DESGLOSE_PUESTOS_ROL for g, _ in faltan.get((rol, i), ())
                )
                fila = cesiones(presentes[i], sin)
                # Grupos cuyo número de bajas cambia al aplicar las cesiones (ceden o reciben personas).
                implicados = {
                    g
                    for g in sin.keys() | fila["bajas_con_polivalencia"].keys()
                    if sin[g] != fila["bajas_con_polivalencia"].get(g, 0)
                }
                afectados = any(
                    falta_rel[n][i] and SERVIDOS.get(n, {n.upper()}) & implicados for n in grupos
                )
                sostiene = fila["sostiene_admision_con_polivalencia"]
                turnos_planta += hueco
                cesion["turnos_con_cesion"] += bool(implicados)
                cesion["cesion_con_hueco_en_grupo_implicado"] += afectados
                cesion["sin_admision"] += not sostiene
                cesion["sin_admision_o_hueco"] += hueco or not sostiene
                bajas = fila["bajas_con_polivalencia"]
                calidad = bajas.get("calidad_lab_sup03", 0) + bajas.get("calidad_verificador", 0)
                man = bajas.get("manutencion", 0)
                coord = bajas.get("coordinador_turno", 0) + bajas.get("utillaje_sup04", 0)
                cesion["servicio_calidad_sin_cubrir"] += calidad > 0
                cesion["servicio_manutencion_sin_cubrir"] += man > 0
                cesion["servicio_coordinacion_sin_cubrir"] += coord > 0
                # Mismos tres servicios que los contadores individuales (mantenimiento va en bloqueo_indirectos).
                cesion["servicios_dos_o_mas_sin_cubrir"] += (calidad > 0) + (man > 0) + (
                    coord > 0
                ) >= 2
                cesion["bloqueo_calidad"] += calidad > 1
                cesion["bloqueo_manutencion"] += man > 1
                cesion["bloqueo_coordinacion"] += coord > 1
                cesion["bloqueo_indirectos"] += not prog._indirectos_ok(
                    bajas, puestos_rol, con_polivalencia=True
                )
                if observador:
                    observador(
                        i_dia,
                        i,
                        {n: caidos[n][i] for n in grupos},
                        {n: falta_rel[n][i] for n in grupos},
                        fila,
                    )
        for k, v in pausas.items():
            cuenta[k][1].append(v)
    turnos = REPLICAS * cal["turnos_anuales"]
    resultado = {}
    for n, g in grupos.items():
        resumen = {
            v: {
                "turnos_con_hueco_pct": round(100 * cuenta[n, v][0] / turnos, 3),
                "pausas_titular_afectadas_ano_media": round(sum(cuenta[n, v][1]) / REPLICAS, 2),
                "pausas_titular_afectadas_ano_max": max(cuenta[n, v][1]),
                "replicas_con_hueco": sum(x > 0 for x in cuenta[n, v][1]),
            }
            for v in etapas
        }
        resultado[n] = {
            "huecos_relevista_ano_media": round(huecos[n] / REPLICAS, 2),
            "cubiertos_por_reserva_titulares_ano_media": round(cubiertos[n] / REPLICAS, 2),
            **(
                {"cubiertos_por_cruces_ano_media": round(cruzados[n] / REPLICAS, 2)}
                if cruces
                else {}
            ),
            "reserva_titulares_habilitadas": g["habilitadas"],
            "competencias_exigidas": sorted(g["requeridas"]),
            **resumen,
        }
    return {
        "replicas": REPLICAS,
        "semilla": SEMILLA,
        "grupos": resultado,
        "totales": {
            "grupos_con_residuo": sum(
                r[etapas[-1]]["replicas_con_hueco"] > 0 for r in resultado.values()
            ),
            "turnos_con_hueco_algun_grupo_pct": round(100 * turnos_planta / turnos, 3),
            **{f"{k}_pct": round(100 * v / turnos, 3) for k, v in cesion.items()},
        },
    }


if __name__ == "__main__":
    import json

    resultado = {}
    for nombre, compartir in (("zonas_separadas", False), ("polivalencia_ampliada", True)):
        caso = calcular(compartir=compartir)
        caso["bajas_relevistas"] = bajas_relevistas(caso)
        resultado[nombre] = caso
    resultado["relevo_almacenes"] = relevo_almacenes()
    resultado["alternativa_2x20"] = {}
    for nombre, compartir in (("zonas_separadas", False), ("polivalencia_ampliada", True)):
        alt = calcular(compartir=compartir, pausas=ALTERNATIVA)
        resultado["alternativa_2x20"][nombre] = {
            "hipotesis": {
                k: alt["hipotesis"][k]
                for k in (
                    "pausas_min",
                    "capacidad_titulares_por_relevista",
                    "holgura_por_bloque_min",
                )
            },
            "totales": alt["totales"],
            "punta_sup08": alt["punta_sup08"],
        }
    datos.save(DESTINO, resultado, ensure_ascii=False)
    print(json.dumps(resultado["alternativa_2x20"], ensure_ascii=False))
