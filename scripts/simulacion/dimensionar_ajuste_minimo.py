"""Configuración de menor refuerzo que entrega dentro de las 5.640 h.

Sin argumentos rehace el análisis sobre las trayectorias anuales guardadas y simula
solo las que falten (unos 10 minutos por trayectoria, hasta ocho en paralelo).

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/dimensionar_ajuste_minimo.py
"""

from __future__ import annotations

import argparse
import bisect
import math
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from functools import cache

import almacen_datos as datos
import cerrar_capacidad as cierre
import cuadrante_anual as cuadrante
import modelo_rechazo_produccion as rechazo
import piloto_integrado as piloto
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos
from simulador import planta
from simulador.motor import MAX_FALLOS_POR_UNIDAD

DESTINO = "data/fabricacion/resultados/ajuste-minimo.json"
PROCESOS_MAX = 8
# Reserva de terminado adoptada para el cliente en ALM-PT, en bastidores por familia.
RESERVA_CLIENTE = 325


class ColapsoCierreAgostoError(RuntimeError):
    """La línea no vació antes de terminar el cierre de agosto."""

# Reparto del 5 %: el 2,5 % de estimar p_U no cambia; el otro 2,5 % se divide
# entre rechazo (tres familias) y plazo (conjunto).
ALPHA_RECHAZO_FAMILIA = 0.005
ALPHA_PLAZO = 0.010
# Retraso de flujo que solo supera esa fracción de las piezas, por familia.
CUANTIL_PLAZO = 1 - ALPHA_PLAZO / len(det.FAMILIAS)

# El año productivo termina aquí: no hay horas añadidas.
HORAS = float(piloto.HORAS_ANUALES)
# Sensibilidad común a todas las alternativas: semillas y reparto de averías
# mecánicas (el resto, eléctricas).
SEMILLAS = tuple(piloto.SEMILLA + i for i in range(3))
REPARTOS_MEC = (0.70, 1.00)

# Trayectorias anuales del barrido: cadencia, mantenimiento, reparto y semilla.
CRIBADO = tuple(
    (cadencia, mant, reparto, SEMILLAS[0])
    for cadencia, mant in ((54.1, "cov3"), (54.0, "cov3_vent"), (54.1, "cov3_vent"))
    for reparto in REPARTOS_MEC
) + ((54.2, "cov3", 1.00, SEMILLAS[0]), (54.0, "cov4", 1.00, SEMILLAS[0]))
# Réplicas de la candidata con refuerzo y, con averías 70/30, de la opción que no
# añade plantilla.
REPLICAS = tuple(
    (54.1, "cov4", reparto, semilla) for reparto in REPARTOS_MEC for semilla in SEMILLAS
) + tuple((54.1, "cov3_vent", REPARTOS_MEC[0], semilla) for semilla in SEMILLAS[1:])
ESPECIFICACIONES = CRIBADO + REPLICAS


def clave_de(especificacion):
    """Identificador de una trayectoria: alternativa, reparto y semilla."""
    cadencia, mantenimiento, reparto, semilla = especificacion
    return f"c{cadencia:.1f}_{mantenimiento}_r{round(100 * reparto)}_s{semilla}"


def probabilidad_insuficiente(familia, liberadas, p, buenas=cierre.BUENAS):
    """P(no llegar a las buenas exigidas) habiendo liberado ``liberadas`` piezas."""
    holgura = liberadas - buenas - piloto.muestras_destructivas(familia, liberadas)
    return 1.0 - rechazo.binomial_cdf(holgura, liberadas, p)


def cupo_minimo(familia, alpha, p, buenas=cierre.BUENAS):
    """Menor número de piezas liberadas cuyo riesgo de rechazo no supera ``alpha``."""
    bajo, alto = buenas, math.ceil(buenas / (1 - p)) + 10_000
    while bajo < alto:
        medio = (bajo + alto) // 2
        if probabilidad_insuficiente(familia, medio, p, buenas) <= alpha:
            alto = medio
        else:
            bajo = medio + 1
    return bajo


def criterio_riesgo():
    """Cupos y presupuesto de riesgo conjunto sin consumir dos veces el 5 %."""
    calidad = rechazo.calcular()
    p_u = calidad["rechazo_limite_superior"]
    previos = {
        f: cupo_minimo(f, calidad["alpha_produccion_por_familia"], p_u)
        for f in det.FAMILIAS
    }
    cupos = {f: cupo_minimo(f, ALPHA_RECHAZO_FAMILIA, p_u) for f in det.FAMILIAS}
    q = {f: probabilidad_insuficiente(f, cupos[f], p_u) for f in det.FAMILIAS}
    total = calidad["alpha_estimacion"] + math.fsum(q.values()) + ALPHA_PLAZO
    return {
        "p_U": p_u,
        "alpha_total": calidad["riesgo_conjunto_acotado"],
        "alpha_estimacion_p_U": calidad["alpha_estimacion"],
        "alpha_rechazo_por_familia": ALPHA_RECHAZO_FAMILIA,
        "alpha_plazo_conjunto": ALPHA_PLAZO,
        "cupos_liberadas": cupos,
        "cupos_sin_reserva_de_plazo": previos,
        "preformas_adicionales_por_reserva_de_plazo": {
            f: cupos[f] - previos[f] for f in det.FAMILIAS
        },
        "riesgo_rechazo_en_cupo": q,
        "riesgo_conjunto_acotado": total,
        "probabilidad_conjunta_objetivo": 1 - total,
    }


def horas_de_presencia(t_s, pausa_s, vaciado_agosto_h):
    """Horas de planta atendida: el vaciado de agosto cuenta; el cierre, no."""
    inicio, fin = pausa_s
    vaciado_s = vaciado_agosto_h * 3600.0
    if t_s < fin:
        return min(t_s, inicio + vaciado_s) / 3600.0
    return (t_s - (fin - inicio) + vaciado_s) / 3600.0


def resumir_familia(piezas, pausa_s, vaciado_agosto_h, cupo):
    """Condensa una familia: entradas, liberaciones por hora y retraso de flujo.

    ``piezas`` da ``(identificador, llegada_s, fin_s)``: el retraso de cada pieza va de su propia
    llegada real (con cortes y pausa) a su propio fin, aunque otras la adelanten.
    """
    llegadas = [horas_de_presencia(a, pausa_s, vaciado_agosto_h) for _, a, _ in piezas]
    fines = [horas_de_presencia(z, pausa_s, vaciado_agosto_h) for _, _, z in piezas]
    retrasos = sorted(z - a for a, z in zip(llegadas, fines, strict=True))
    entradas, salidas = sorted(llegadas), sorted(fines)
    n = len(retrasos)
    return {
        "entradas_admitidas": n,
        "h_ultima_entrada": entradas[cupo - 1],
        "h_liberacion_cupo": salidas[cupo - 1],
        "entradas_hasta_corte": bisect.bisect_right(entradas, HORAS),
        "liberadas_hasta_corte": bisect.bisect_right(salidas, HORAS),
        "retraso_flujo_h": {
            "p50": retrasos[n // 2],
            "p99": retrasos[int(0.99 * (n - 1))],
            "plazo": retrasos[math.ceil(CUANTIL_PLAZO * n) - 1],
            "max": retrasos[-1],
        },
    }


def _desglose_disponibilidad(rutas, cupos, maquinas, mantenimiento):
    """Separa exposición ocupada, reparación correctiva, preventivo fijado y espera técnica."""
    if "proceso_por_recurso_h" in mantenimiento:
        exposicion_h = math.fsum(
            mantenimiento["proceso_por_recurso_h"].get(r, 0.0)
            + mantenimiento.get("preparacion_por_recurso_h", {}).get(r, 0.0)
            + mantenimiento.get("espera_personal_total_por_recurso_h", {}).get(r, 0.0)
            for r in maquinas
        )
    else:
        exposicion_h = 0.0
        for f, ruta in rutas.items():
            for recurso, carga in det._cargas_modelo({f: ruta}).items():
                if recurso in maquinas:
                    exposicion_h += carga * cupos[f] / 3600.0
    rep_total_h = math.fsum(
        mantenimiento["reparacion_por_recurso_h"].get(r, 0.0) for r in maquinas
    )
    prev_fijado_h = math.fsum(
        mantenimiento.get("preventivo_fijado_por_recurso_h", {}).get(r, 0.0)
        for r in maquinas
    )
    correctivo_h = max(0.0, rep_total_h - prev_fijado_h)
    espera_h = math.fsum(
        mantenimiento["espera_mant_por_recurso_h"].get(r, 0.0) for r in maquinas
    )
    return {
        "exposicion_maquinas_h": exposicion_h,
        "reparacion_correctiva_h": correctivo_h,
        "preventivo_fijado_h": prev_fijado_h,
        "espera_mantenimiento_maquinas_h": espera_h,
        "disponibilidad_correctiva_pct": 100.0 * exposicion_h / (exposicion_h + correctivo_h),
        "disponibilidad_efectiva_pct": 100.0
        * exposicion_h
        / (exposicion_h + correctivo_h + espera_h),
    }


def _disponibilidad_anual(rutas, cupos, maquinas, mantenimiento):
    """Disponibilidad técnica efectiva sobre exposición ocupada, excluyendo el preventivo fijado."""
    return _desglose_disponibilidad(rutas, cupos, maquinas, mantenimiento)[
        "disponibilidad_efectiva_pct"
    ]


def politica_nominal(parque):
    """Disponibilidad base en las máquinas y averías bastantes para una campaña anual."""
    politica = piloto._politica_disponibilidad(parque, piloto.CASO_BASE)
    return replace(
        politica,
        leyes_por_recurso={
            r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
            for r, ley in politica.leyes_por_recurso.items()
        },
    )


def simular_anual(especificacion):
    """Simula el año completo de una trayectoria con los cupos del criterio."""
    cadencia, mantenimiento, reparto, semilla = especificacion
    rutas, parque, takt, opciones = planta.entradas(
        cadencia=cadencia, mantenimiento=mantenimiento, reparto_mec=reparto, semilla=semilla
    )
    politica = politica_nominal(parque)
    cupos = criterio_riesgo()["cupos_liberadas"]
    pausa_s = cierre._calendario_anual()["pausa_calendario_s"]
    return correr_calendario(especificacion, (rutas, parque, takt, opciones), politica, cupos, pausa_s)


def _clave_alm_ent(cadenas, familia: str) -> str:
    """Clave de cola de preformas en ALM-ENT (tramo 1 si incluye frontera OP-IN, si no 0)."""
    tramo = 1 if len(cadenas.get((familia, 0), ())) > 1 else 0
    return f"{familia}/0/{tramo}"


def _serie_alm_ent(cola_horaria, familia: str) -> dict:
    """Devuelve la serie horaria de ALM-ENT de ``familia`` (tramo 1 si incluye frontera OP-IN, si no 0)."""
    if not cola_horaria:
        return {}
    if (familia, 0, 1) in cola_horaria:
        return cola_horaria[(familia, 0, 1)]
    return cola_horaria.get((familia, 0, 0), {})


def espera_alm_ent_simultanea_max(cola_horaria) -> int:
    """Cota horaria de piezas en espera en ALM-ENT sumando máximos horarios por familia."""
    por_hora: dict[int, int] = {}
    for f in det.FAMILIAS:
        for h, piezas in _serie_alm_ent(cola_horaria, f).items():
            por_hora[h] = por_hora.get(h, 0) + int(piezas)
    return max(por_hora.values(), default=0)


def espera_alm_ent_simultanea_max_bastidores(
    cola_horaria, piezas_por_bastidor: int
) -> int:
    """Cota horaria de bastidores en espera en ALM-ENT redondeando al alza por familia."""
    por_hora: dict[int, int] = {}
    for f in det.FAMILIAS:
        for h, piezas in _serie_alm_ent(cola_horaria, f).items():
            por_hora[h] = por_hora.get(h, 0) + math.ceil(int(piezas) / piezas_por_bastidor)
    return max(por_hora.values(), default=0)


@cache
def _piezas_por_bastidor_preformas() -> int:
    import dimensionar_intralogistica as logistica

    return int(
        datos.load(
            logistica.ALMACENAMIENTO_PRELIM,
            pointer="/politica_entrada_y_retornables/piezas_por_bastidor_preformas",
        )
    )


@cache
def _calendarios_entregas():
    """Calendarios 2025 de fábrica y cliente Valladolid y rendimiento puntual, cacheados."""
    import comprobar_entregas_cliente as entregas

    fabrica = tuple(entregas.construir_calendario_anual_2025()["fechas_abiertas"])
    calendarios = {
        "fabrica_235": fabrica,
        "cliente_valladolid_235": tuple(entregas.dias_cliente()),
    }
    eta = rechazo.calcular()["calidad_estimada"]
    return entregas, fabrica, calendarios, eta


def evaluar_entregas_alm_pt(
    salidas_piezas, pausa_s, vaciado_agosto_h, *, limite_bastidores: int = RESERVA_CLIENTE
):
    """Peor atraso intranual por familia (en bastidores) frente a las citas de 2025.

    Evalúa ``fabrica_235`` y ``cliente_valladolid_235`` sobre la serie real de liberadas y
    conserva el mayor ``stock_inicial_minimo_bastidores`` por familia.
    """
    entregas, fabrica, calendarios, eta = _calendarios_entregas()
    por_familia = {}
    for f in det.FAMILIAS:
        fichas = salidas_piezas.get(f, ())
        fines_s = [z for _, _, z in fichas]
        if not fines_s:
            return None
        serie = entregas.serie_desde_fines(fines_s, pausa_s, vaciado_agosto_h)
        por_familia[f] = max(
            entregas.comprobar_entregas(
                f, serie, entregas.citas_anuales(f, dias, fabrica, vaciado_agosto_h), eta
            )["stock_inicial_minimo_bastidores"]
            for dias in calendarios.values()
        )
    return {
        "stock_inicial_minimo_bastidores": por_familia,
        "cabe_alm_pt_325": all(v <= limite_bastidores for v in por_familia.values()),
    }


def correr_calendario(especificacion, entradas, politica, cupos, pausa_s):
    """Ejecuta y resume el calendario con las entradas del reparto ensayado."""
    cadencia, mantenimiento, reparto, semilla = especificacion
    rutas, parque, takt, opciones = entradas
    resultado, _, res = piloto._correr(
        (rutas, parque, takt, opciones),
        cupos,
        politica,
        next(flujos(semilla, 1)),
        pausa_calendario=pausa_s,
    )
    agosto = resultado["transicion_agosto"]["duracion_vaciado_agosto_h"]
    if agosto is None:
        raise ColapsoCierreAgostoError("La línea no vació antes de terminar el cierre de agosto")
    detalle = resultado["mantenimiento_detalle"]
    disp = _desglose_disponibilidad(rutas, cupos, politica.leyes_por_recurso, detalle)
    return {
        "regimen_pausas": resultado["regimen_pausas"],
        "cadencia_pz_h": cadencia,
        "mantenimiento": mantenimiento,
        "reparto_mec": reparto,
        "semilla": semilla,
        "vaciado_agosto_h": agosto,
        "disponibilidad_efectiva_pct": disp["disponibilidad_efectiva_pct"],
        "disponibilidad_correctiva_pct": disp["disponibilidad_correctiva_pct"],
        "disponibilidad_desglose": disp,
        "preventivo_ejecutado_h": detalle["preventivo_ejecutado_h"],
        "fallos": resultado["fallos_antes_corte"],
        "fallos_incluido_vaciado": resultado["fallos_incluido_vaciado"],
        "espera_mantenimiento_h": resultado["espera_mantenimiento_total_h"],
        "fallos_por_tipo": detalle["fallos_por_tipo"],
        "averias_por_flota": detalle["averias_por_flota"],
        "ocupado_por_recurso_h": detalle["ocupado_por_recurso_h"],
        "wip_maximo": resultado["picos"]["wip_familia_piezas"],
        "personal_por_grupo": resultado["personal_por_grupo"],
        "cola_cul02_max": resultado["picos"]["cola_recurso_piezas"].get(
            "banco_culata", 0
        ),
        "wip_cul_1_max": resultado["manutencion"]["pico_reservado"]["WIP-CUL-1"],
        "salida_cul01_cierres_max": resultado["picos"]["cola_transporte_piezas"].get(
            "CUL/4/0", 0
        ),
        "picos_plazas": resultado["manutencion"]["pico_reservado"],
        "picos_nodos_culata": resultado["picos"]["nodos_culata_piezas"],
        # Preformas que esperan en ALM-ENT, sin límite en el modelo, a que recepción las llame.
        "espera_alm_ent_max": resultado["picos"]["cola_transporte_piezas"].get(
            _clave_alm_ent(opciones["cadenas"], "CUL"), 0
        ),
        "espera_alm_ent_max_por_familia": {
            f: resultado["picos"]["cola_transporte_piezas"].get(
                _clave_alm_ent(opciones["cadenas"], f), 0
            )
            for f in det.FAMILIAS
        },
        "espera_alm_ent_simultanea_max": espera_alm_ent_simultanea_max(
            getattr(res, "cola_horaria", None)
        ),
        "espera_alm_ent_simultanea_max_bastidores": espera_alm_ent_simultanea_max_bastidores(
            getattr(res, "cola_horaria", None), _piezas_por_bastidor_preformas()
        ),
        "entregas_alm_pt": evaluar_entregas_alm_pt(res.salidas_piezas, pausa_s, agosto),
        "detalle_culata_h": {
            rec: {k: detalle[f"{k}_por_recurso_h"].get(rec, 0) for k in (
                "bloqueo", "espera_personal", "reparacion", "espera_mant"
            )}
            for rec in ("banco_culata", "lavadora_culata")
        },
        "bloqueo_cul01_a_h": detalle["bloqueo_por_recurso_h"]["CUL-01-A"],
        "bloqueo_cul01_bruto_h": detalle["bloqueo_por_recurso_h"]["CUL-01-BRUTO"],
        "bloqueo_cul01_cierres_h": detalle["bloqueo_por_recurso_h"]["CUL-01-CIERRES"],
        "familias": {
            f: resumir_familia(res.salidas_piezas[f], pausa_s, agosto, cupos[f])
            for f in det.FAMILIAS
        },
    }


def evaluar(trayectoria, criterio):
    """Entregas en plazo, existencias y riesgo de una trayectoria a 5.640 h."""
    p_u = criterio["p_U"]
    estimado = rechazo.calcular()["rechazo_estimado"]
    familias = {}
    for f, fila in trayectoria["familias"].items():
        cupo = criterio["cupos_liberadas"][f]
        entradas = fila["entradas_hasta_corte"]
        liberadas = fila["liberadas_hasta_corte"]
        muestras = piloto.muestras_destructivas(f, liberadas)
        en_curso = entradas - liberadas
        deficit = max(0, cupo - liberadas)
        familias[f] = {
            "existencias_iniciales": 0,
            "entradas": entradas,
            "liberadas_en_plazo": liberadas,
            "en_curso_al_corte": en_curso,
            "preformas_sin_admitir": fila["entradas_admitidas"] - entradas,
            "muestras_destructivas": muestras,
            "conformes_esperadas": math.floor(liberadas * (1 - estimado)) - muestras,
            "deficit_liberadas": deficit,
            # Con existencias finales iguales a las iniciales cuentan las entradas.
            "deficit_con_existencias_repuestas": max(0, cupo - entradas),
            "riesgo_rechazo": probabilidad_insuficiente(f, liberadas, p_u),
            "margen_plazo_h": HORAS - fila["h_liberacion_cupo"],
        }
    completa = all(x["deficit_liberadas"] == 0 for x in familias.values())
    holgura_max = min(
        HORAS - x["h_ultima_entrada"] - x["retraso_flujo_h"]["max"]
        for x in trayectoria["familias"].values()
    )
    margen_criterio_h = HORAS - horas_necesarias(trayectoria)
    rechazo_total = math.fsum(x["riesgo_rechazo"] for x in familias.values())
    cumple = completa and margen_criterio_h >= 0
    return {
        "cupo_completo": completa,
        "cumple": cumple,
        "margen_criterio_h": margen_criterio_h,
        "holgura_sobre_retraso_maximo_h": holgura_max,
        "probabilidad_conjunta_condicionada_a_terminar": max(
            0.0, 1 - criterio["alpha_estimacion_p_U"] - rechazo_total
        ),
        "probabilidad_conjunta_objetivo": (
            criterio["probabilidad_conjunta_objetivo"] if cumple else None
        ),
        "por_familia": familias,
    }


def horas_necesarias(trayectoria):
    """Primera hora de presencia en que las tres familias han liberado su cupo."""
    return max(f["h_liberacion_cupo"] for f in trayectoria["familias"].values())


def ocupacion(por_grupo, horas):
    """Reparte las horas de puesto en manual, marcha y resto disponible bajo cobertura continua."""
    grupos = {
        g: {
            "puestos_por_turno": x["dotacion"],
            "puesto_abierto_h": x["dotacion"] * horas,
            "manual_h": x["manual_h"],
            "marcha_h": x["marcha_h"],
            "pausa_h": 0.0,
        }
        for g, x in por_grupo.items()
    }
    grupos["total_directos"] = {
        k: math.fsum(x[k] for x in grupos.values())
        for k in next(iter(grupos.values()))
    }
    for x in grupos.values():
        x["disponible_h"] = x["puesto_abierto_h"] - (
            x["manual_h"] + x["marcha_h"] + x["pausa_h"]
        )
        for k in ("manual", "marcha", "pausa", "disponible"):
            x[f"{k}_pct"] = 100.0 * x[f"{k}_h"] / x["puesto_abierto_h"]
    return grupos


def resumir_trayectoria(trayectoria):
    """Entrega, cola de CUL-02 y ocupación de una trayectoria."""
    evaluacion = evaluar(trayectoria, criterio_riesgo())
    resumen = {
        **{
            k: trayectoria[k]
            for k in (
                "reparto_mec",
                "regimen_pausas",
                "semilla",
                "cola_cul02_max",
                "wip_cul_1_max",
                "salida_cul01_cierres_max",
                "bloqueo_cul01_cierres_h",
                "bloqueo_cul01_a_h",
                "bloqueo_cul01_bruto_h",
                "espera_alm_ent_max",
                "espera_alm_ent_max_por_familia",
                "picos_plazas",
                "picos_nodos_culata",
                "detalle_culata_h",
                "vaciado_agosto_h",
            )
        },
        "cumple": evaluacion["cumple"],
        "margen_h": evaluacion["margen_criterio_h"],
        "h_liberacion_cupo": horas_necesarias(trayectoria),
        "deficit_liberadas": {
            f: x["deficit_liberadas"] for f, x in evaluacion["por_familia"].items()
        },
        "ocupacion": ocupacion(trayectoria["personal_por_grupo"], HORAS),
    }
    if "espera_alm_ent_simultanea_max" in trayectoria:
        resumen["espera_alm_ent_simultanea_max"] = trayectoria[
            "espera_alm_ent_simultanea_max"
        ]
    if "espera_alm_ent_simultanea_max_bastidores" in trayectoria:
        resumen["espera_alm_ent_simultanea_max_bastidores"] = trayectoria[
            "espera_alm_ent_simultanea_max_bastidores"
        ]
    alm_pt = trayectoria.get("entregas_alm_pt")
    if alm_pt is not None:
        resumen["stock_inicial_minimo_bastidores"] = alm_pt[
            "stock_inicial_minimo_bastidores"
        ]
        resumen["cabe_alm_pt_325"] = alm_pt["cabe_alm_pt_325"]
    return resumen


def seleccionar(trayectorias, criterio):
    """Ordena las alternativas de menor a mayor refuerzo y elige la que cumple.

    Refuerzo: primero técnicos añadidos, después preventivo trasladado y por
    último cadencia. Solo es elegible la que cumple en las tres semillas y los
    dos repartos.
    """
    grupos = {}
    for t in trayectorias.values():
        grupos.setdefault((t["cadencia_pz_h"], t["mantenimiento"]), []).append(t)
    exigidas = {(r, s) for r in REPARTOS_MEC for s in SEMILLAS}
    filas = []
    for (cadencia, mantenimiento), casos in grupos.items():
        evaluados = []
        for t in sorted(casos, key=lambda t: (t["reparto_mec"], t["semilla"])):
            e = evaluar(t, criterio)
            evaluados.append(
                {
                    "reparto_mec": t["reparto_mec"],
                    "semilla": t["semilla"],
                    "margen_h": e["margen_criterio_h"],
                    "deficit_liberadas": {
                        f: x["deficit_liberadas"] for f, x in e["por_familia"].items()
                    },
                    "cumple": e["cumple"],
                }
            )
        filas.append(
            {
                "cadencia_pz_h": cadencia,
                "mantenimiento": mantenimiento,
                **planta.MANTENIMIENTOS[mantenimiento],
                "casos": evaluados,
                "margen_minimo_h": min(x["margen_h"] for x in evaluados),
                "completa": exigidas
                <= {(x["reparto_mec"], x["semilla"]) for x in evaluados},
                "cumple": all(x["cumple"] for x in evaluados),
            }
        )
    filas.sort(
        key=lambda f: (
            f["tecnicos_adicionales"],
            f["preventivo_trasladado"],
            f["cadencia_pz_h"],
        )
    )
    return {
        "alternativas": filas,
        "equilibrada": next((f for f in filas if f["cumple"] and f["completa"]), None),
    }


def ventanas_sin_produccion():
    """Días sin producción como sitio para el preventivo que sale del turno."""
    mant = datos.load(planta.COBERTURA_TURNO, pointer="/mantenimiento")
    conciliacion = mant["conciliacion_y_refuerzo_disponibilidad"][
        "conciliacion_calendario_y_cargas"
    ]
    horas = conciliacion["horas_calendario_no_productivas_h"]
    previsto = conciliacion["preventivo_fuera_turno_bloque_4_4_h"]
    trasladado = conciliacion["preventivo_interno_lv_h"]
    return {
        "horas_calendario": horas,
        "preventivo_ya_previsto_h": previsto,
        "preventivo_trasladable_h": trasladado,
        "mantenedores_simultaneos_equivalentes": (previsto + trasladado) / horas,
        # El cuadrante interno no tiene margen para estas horas.
        "cobertura": "Servicio externo de mantenimiento (Bloque 4.4).",
    }


def personas_adicionales():
    """Personas de cuadrante que añade cada refuerzo al puesto de polivalente."""
    calendario = datos.load(cuadrante.DESTINO, pointer="/calendario")

    def nomina(puestos):
        return cuadrante.nomina_rol(
            puestos,
            0.0,
            calendario["apertura_h_anuales"],
            calendario["jornada_efectiva_h"],
        )["personas_nomina"]

    return {
        nombre: nomina(1 + opcion["tecnicos_adicionales"]) - nomina(1)
        for nombre, opcion in planta.MANTENIMIENTOS.items()
    }


def analizar(trayectorias):
    """Construye el resultado completo a partir de las trayectorias anuales."""
    criterio = criterio_riesgo()
    estatica = datos.load(cierre.DESTINO, pointer="/capacidad_estatica")
    cul04 = next(
        r for r in estatica["restricciones"] if r["nombre"] == "metrologia_culata"
    )["capacidad_pz_h"]["A980_ZF"]
    salida = {
        "criterio_riesgo": criterio,
        "horas_anuales": HORAS,
        "ventanas_sin_produccion": ventanas_sin_produccion(),
        "personas_adicionales": personas_adicionales(),
        "cota_cul04": {
            "capacidad_pz_h": cul04,
            "holgura_pct": {
                f"{c:.1f}": 100.0 * (cul04 / c - 1)
                for c in sorted({e[0] for e in ESPECIFICACIONES})
            },
        },
        "des_anual": trayectorias,
        "evaluacion": {
            k: evaluar(t, criterio) for k, t in sorted(trayectorias.items())
        },
    }
    if trayectorias:
        salida["seleccion"] = seleccionar(trayectorias, criterio)
        salida["limites"] = [
            (
                "Tres semillas y dos repartos son una sensibilidad, no una "
                "acreditación: el 1 % de riesgo de plazo es un presupuesto "
                "contrastado con el cuantil del retraso dentro de cada año."
            ),
            (
                "Arranque en vacío el primer día y vaciado previo a agosto "
                "contado como hora de presencia."
            ),
            (
                "El preventivo de máquina en turno para la máquina; trasladarlo "
                "libera máquinas y técnicos."
            ),
            (
                "El preventivo se programa hasta 5.640 h sin contar la pausa de "
                "agosto, pero el vaciado previo cuenta como presencia: la parte "
                "que corresponde a esas horas cae después del corte. El sesgo es "
                "ligeramente favorable y pequeño frente al margen."
            ),
            (
                "Las frecuencias de fallo y reparación son hipótesis del piloto; "
                "retornos, laboratorio y suministro quedan como sensibilidades."
            ),
        ]
    return salida


def main():
    """Simula las trayectorias que falten en cobertura continua sin sobrescribir el registro histórico."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--procesos", default=PROCESOS_MAX, type=int)
    p.add_argument("--rehacer-des", action="store_true")
    p.add_argument("--destino", required=True, help="clave SQLite distinta del registro histórico")
    a = p.parse_args()
    if not 1 <= a.procesos <= PROCESOS_MAX:
        p.error(f"--procesos admite de 1 a {PROCESOS_MAX}")
    if a.destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite sobrescritura con cobertura continua"
        )

    claves = {clave_de(e) for e in ESPECIFICACIONES}
    trayectorias = {}
    if not a.rehacer_des and datos.exists(a.destino):
        guardadas = datos.load(a.destino, pointer="/des_anual")
        trayectorias = {k: t for k, t in guardadas.items() if k in claves}
    pendientes = [e for e in ESPECIFICACIONES if clave_de(e) not in trayectorias]
    if pendientes:
        with ProcessPoolExecutor(max_workers=a.procesos) as ejecutor:
            tareas = {
                ejecutor.submit(simular_anual, e): e
                for e in pendientes
            }
            for tarea in as_completed(tareas):
                clave = clave_de(tareas[tarea])
                trayectorias[clave] = tarea.result()
                datos.save(a.destino, analizar(trayectorias), ensure_ascii=False)
                print(
                    f"{clave}: {horas_necesarias(trayectorias[clave]):.2f} h",
                    flush=True,
                )
    informe = analizar(trayectorias)
    datos.save(a.destino, informe, ensure_ascii=False, indent=2)
    print(informe.get("seleccion"))


if __name__ == "__main__":
    main()
