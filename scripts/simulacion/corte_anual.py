"""Corte anual de la planta: cupos por familia, margen de plazo y resumen de cada año.

Reparte el riesgo entre rechazo y plazo, corre el calendario con el cierre de agosto y mide la
entrega, las existencias y la ocupación a las 5.640 h.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import replace
from functools import cache
from operator import itemgetter

import numpy as np

import almacen_datos as datos
import cerrar_capacidad as cierre
import modelo_rechazo_produccion as rechazo
import piloto_integrado as piloto
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.muestreo import flujos
from simulador.motor import MAX_FALLOS_POR_UNIDAD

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
        f: cupo_minimo(f, calidad["alpha_produccion_por_familia"], p_u) for f in det.FAMILIAS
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
    if isinstance(t_s, np.ndarray):
        return (
            np.where(
                t_s < fin, np.minimum(t_s, inicio + vaciado_s), t_s - (fin - inicio) + vaciado_s
            )
            / 3600.0
        )
    if t_s < fin:
        return min(t_s, inicio + vaciado_s) / 3600.0
    return (t_s - (fin - inicio) + vaciado_s) / 3600.0


def resumir_familia(piezas, pausa_s, vaciado_agosto_h, cupo):
    """Condensa una familia: entradas, liberaciones por hora y retraso de flujo.

    ``piezas`` da ``(identificador, llegada_s, fin_s)``: el retraso de cada pieza va de su propia
    llegada real (con cortes y pausa) a su propio fin, aunque otras la adelanten.
    """
    entradas, salidas = (
        horas_de_presencia(
            np.fromiter(map(itemgetter(i), piezas), float, count=len(piezas)),
            pausa_s,
            vaciado_agosto_h,
        )
        for i in (1, 2)
    )
    retrasos = salidas - entradas
    n = len(retrasos)
    indices = {
        "p50": n // 2,
        "p99": int(0.99 * (n - 1)),
        "plazo": math.ceil(CUANTIL_PLAZO * n) - 1,
        "max": n - 1,
    }
    retrasos.partition(list(indices.values()))
    entradas.partition(cupo - 1)
    salidas.partition(cupo - 1)
    return {
        "entradas_admitidas": n,
        "h_ultima_entrada": float(entradas[cupo - 1]),
        "h_liberacion_cupo": float(salidas[cupo - 1]),
        "entradas_hasta_corte": int(np.count_nonzero(entradas <= HORAS)),
        "liberadas_hasta_corte": int(np.count_nonzero(salidas <= HORAS)),
        "retraso_flujo_h": {k: float(retrasos[i]) for k, i in indices.items()},
    }


def _desglose_disponibilidad(maquinas, mantenimiento):
    """Separa exposición ocupada, reparación correctiva, preventivo fijado y espera técnica."""
    exposicion_h = math.fsum(
        mantenimiento["proceso_por_recurso_h"][r]
        + mantenimiento["preparacion_por_recurso_h"][r]
        + mantenimiento["espera_personal_total_por_recurso_h"][r]
        for r in maquinas
    )
    rep_total_h = math.fsum(mantenimiento["reparacion_por_recurso_h"].get(r, 0.0) for r in maquinas)
    prev_fijado_h = math.fsum(
        mantenimiento.get("preventivo_fijado_por_recurso_h", {}).get(r, 0.0) for r in maquinas
    )
    correctivo_h = max(0.0, rep_total_h - prev_fijado_h)
    espera_h = math.fsum(mantenimiento["espera_mant_por_recurso_h"].get(r, 0.0) for r in maquinas)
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


def politica_nominal(parque, averias=piloto.CASO_BASE):
    """Averías de un escenario, por defecto el base, con tope bastante para una campaña anual."""
    politica = piloto._politica_disponibilidad(parque, averias)
    return replace(
        politica,
        leyes_por_recurso={
            r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
            for r, ley in politica.leyes_por_recurso.items()
        },
    )


def _clave_alm_ent(cadenas, familia: str) -> str:
    """Clave de cola de preformas en ALM-ENT (tramo 1 si incluye frontera OP-IN, si no 0)."""
    tramo = 1 if len(cadenas.get((familia, 0), ())) > 1 else 0
    return f"{familia}/0/{tramo}"


def serie_alm_ent(cola_horaria, familia: str) -> dict:
    """Serie horaria de ALM-ENT de ``familia`` (tramo 1 si incluye frontera OP-IN, si no 0)."""
    return cola_horaria.get((familia, 0, 1)) or cola_horaria.get((familia, 0, 0), {})


def espera_alm_ent_simultanea_max(cola_horaria, piezas_por_bastidor=1) -> int:
    """Cota horaria de la espera en ALM-ENT, en bastidores enteros de cada familia o en piezas."""
    por_hora = Counter()
    for f in det.FAMILIAS:
        for h, piezas in serie_alm_ent(cola_horaria, f).items():
            por_hora[h] += math.ceil(piezas / piezas_por_bastidor)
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
        fines_s = map(itemgetter(2), salidas_piezas[f])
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
    disp = _desglose_disponibilidad(politica.leyes_por_recurso, detalle)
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
        "cola_cul02_max": resultado["picos"]["cola_recurso_piezas"].get("banco_culata", 0),
        "wip_cul_1_max": resultado["manutencion"]["pico_reservado"]["WIP-CUL-1"],
        "salida_cul01_cierres_max": resultado["picos"]["cola_transporte_piezas"].get("CUL/4/0", 0),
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
        "espera_alm_ent_simultanea_max": espera_alm_ent_simultanea_max(res.cola_horaria),
        "espera_alm_ent_simultanea_max_bastidores": espera_alm_ent_simultanea_max(
            res.cola_horaria, _piezas_por_bastidor_preformas()
        ),
        **evaluar_entregas_alm_pt(res.salidas_piezas, pausa_s, agosto),
        "detalle_culata_h": {
            rec: {
                k: detalle[f"{k}_por_recurso_h"].get(rec, 0)
                for k in ("bloqueo", "espera_personal", "reparacion", "espera_mant")
            }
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
        k: math.fsum(x[k] for x in grupos.values()) for k in next(iter(grupos.values()))
    }
    for x in grupos.values():
        x["disponible_h"] = x["puesto_abierto_h"] - (x["manual_h"] + x["marcha_h"] + x["pausa_h"])
        for k in ("manual", "marcha", "pausa", "disponible"):
            x[f"{k}_pct"] = 100.0 * x[f"{k}_h"] / x["puesto_abierto_h"]
    return grupos


def resumir_trayectoria(trayectoria, criterio):
    """Entrega, colas, averías y ocupación de una trayectoria."""
    evaluacion = evaluar(trayectoria, criterio)
    return {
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
                "espera_alm_ent_simultanea_max",
                "espera_alm_ent_simultanea_max_bastidores",
                "stock_inicial_minimo_bastidores",
                "cabe_alm_pt_325",
                "picos_plazas",
                "picos_nodos_culata",
                "detalle_culata_h",
                "vaciado_agosto_h",
                "preventivo_ejecutado_h",
                "espera_mantenimiento_h",
                "disponibilidad_efectiva_pct",
                "disponibilidad_correctiva_pct",
                "disponibilidad_desglose",
                "fallos",
                "fallos_incluido_vaciado",
            )
        },
        "cumple": evaluacion["cumple"],
        "margen_h": evaluacion["margen_criterio_h"],
        "h_liberacion_cupo": horas_necesarias(trayectoria),
        "holgura_sobre_retraso_maximo_h": evaluacion["holgura_sobre_retraso_maximo_h"],
        "deficit_liberadas": {
            f: x["deficit_liberadas"] for f, x in evaluacion["por_familia"].items()
        },
        "ocupacion": ocupacion(trayectoria["personal_por_grupo"], HORAS),
    }
