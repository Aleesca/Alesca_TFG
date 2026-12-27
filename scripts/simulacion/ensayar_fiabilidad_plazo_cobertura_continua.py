"""Campaña de fiabilidad del plazo anual con cobertura continua.

Ejecuta los bloques de la validación nominal 95 % / 95 % y sus sensibilidades:
- Bloque A: 59 semillas consecutivas predeclaradas (20263001–20263059),
  54,5 pz/h, cov4, disponibilidad base, averías 70/30 y bajas independientes.
- Bloque B: diagnóstico dirigido de cola (las 5 peores del Bloque A con
  todas las averías mecánicas), estrictamente separado de las cotas del
  Bloque A.
- Bloque C: referencia a escenarios estructurales ya evaluados y búsqueda
  numérica de valores de equilibrio (A_T, CV y eta) sobre la semilla crítica
  del Bloque A.
- Bloque D: las 59 semillas del Bloque A en el caso exigente, solo como sensibilidad.
- Bloque E: averías largas (``A996_largas``), solo como sensibilidad.

Con ``--mantenimiento cov3`` repite la campaña con un técnico menos por turno, en un registro
aparte y con las mismas bajas de producción.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py --nivel0
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py
"""

from __future__ import annotations

import argparse
import ctypes
import functools
import hashlib
import itertools
import json
import math
import multiprocessing
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from ctypes import wintypes
from dataclasses import replace
from pathlib import Path

import numpy as np

import almacen_datos as datos
import cuadrante_anual as cuadrante
import dimensionar_ajuste_minimo as ajuste
import dimensionar_relevistas as relevistas
import distribucion_elegida
import modelo_rechazo_produccion as rechazo
import piloto_integrado as piloto
import reparto as diseno
import validar_plazo_reparto as plazo
from contrastar_disponibilidad_estocastica import opciones_por_tipo
from simulacion_determinista import simulacion_determinista as det
from simulador import motor, planta
from simulador.motor import MAX_CV, MAX_FALLOS_POR_UNIDAD

DESTINO = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua.json"
DESTINO_COV3 = "data/fabricacion/resultados/fiabilidad-plazo-cov3.json"
DESTINO_AUSENCIAS = "data/fabricacion/resultados/plazo-ausencias.json"
DESTINO_REPOSICION = "data/fabricacion/resultados/reposicion-consumo-real.json"
DESTINO_PARADA_SEMANAL = "data/fabricacion/resultados/parada-semanal.json"
DESTINO_TRASLADO = "data/fabricacion/resultados/traslado-vacios-alm-pt.json"
DESTINO_NIVEL0 = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-nivel0.json"

SEMILLA_INICIAL = 20263001
N_SEMILLAS_BLOQUE_A = 59
SEMILLAS_BLOQUE_A = tuple(range(SEMILLA_INICIAL, SEMILLA_INICIAL + N_SEMILLAS_BLOQUE_A))
TOP_PEORES_BLOQUE_A = 5

REPARTO_BASE = 0.70
REPARTO_CONTRASTE = 1.00
MANTENIMIENTO = "cov4"  # Equipo de la campaña; ``main`` y ``_init_worker`` lo cambian.
VERSION_METRICAS = 2  # v2: preventivo aplazado separado, huella_planta y ALM-ENT en bastidores.

ALPHA_CONFIANZA = 0.05
FIABILIDAD_OBJETIVO = 0.95
UMBRAL_MARGEN_NETO_SEMANAL_H = 8.0

A_T_NOMINAL = float(piloto.CASO_BASE["disponibilidad_objetivo"])
MTTR_NOMINAL_S = float(piloto.CASO_BASE["mttr_s"])
SIGMA_NOMINAL = float(piloto.CASO_BASE["sigma_reparacion"])
CV_NOMINAL = float(piloto.CASO_BASE["cv_proceso"])
ETA_NOMINAL = float(rechazo.calcular()["calidad_estimada"])
BUENAS_OBJETIVO = int(ajuste.cierre.BUENAS)

ECDF_UMBRALES_H = (0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 48, 50, 52, 54)
TOL_MARGEN_EQUILIBRIO_H = 0.5
TOL_AT_EQUILIBRIO = 0.0005
TOL_CV_EQUILIBRIO = 0.02
TOL_ETA_EQUILIBRIO = 0.0001
MAX_ITER_BISECCION = 12


def clopper_pearson_inferior(k: int, n: int, alpha: float = ALPHA_CONFIANZA) -> float:
    """Cota inferior exacta unilateral (1 - alpha) para la fiabilidad R = 1 - q."""
    if isinstance(k, bool) or isinstance(n, bool) or n < 1 or not 0 <= k <= n:
        raise ValueError(f"Parámetros binomiales inválidos: k={k}, n={n}")
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"alpha inválido: {alpha}")
    if k == 0:
        return alpha ** (1.0 / n)
    if k == n:
        return 0.0
    return 1.0 - rechazo.limite_superior(k, n, alpha)


def limite_wilks_inferior(
    valores: Sequence[float], fiabilidad: float = FIABILIDAD_OBJETIVO
) -> dict:
    """Límite de tolerancia inferior no paramétrico de Wilks (orden estadístico 1)."""
    if not valores:
        raise ValueError("Se requiere al menos una observación para Wilks")
    if not 0.0 < fiabilidad < 1.0:
        raise ValueError(f"Fiabilidad inválida: {fiabilidad}")
    n = len(valores)
    return {
        "metodo": "orden_estadistico_1_minimo_sin_supuestos_parametricos",
        "n": n,
        "fiabilidad_objetivo": fiabilidad,
        "confianza_alcanzada": 1.0 - fiabilidad**n,
        "limite_inferior_margen_h": float(min(valores)),
    }


def resumen_distribucion(
    valores: Sequence[float], umbrales: Sequence[float] = ECDF_UMBRALES_H
) -> dict:
    """Estadísticos empíricos y ECDF sin asumir normalidad."""
    arr = np.asarray(valores, dtype=float)
    if arr.size == 0:
        raise ValueError("Lista vacía en resumen_distribucion")
    media = float(np.mean(arr))
    m2 = float(np.mean((arr - media) ** 2))
    m3 = float(np.mean((arr - media) ** 3))
    asimetria = 0.0 if m2 == 0.0 else m3 / (m2**1.5)
    std = float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
    ecdf = {str(u): float(np.mean(arr <= u)) for u in umbrales}
    return {
        "n": int(arr.size),
        "min": float(np.min(arr)),
        "p05": float(np.percentile(arr, 5)),
        "p10": float(np.percentile(arr, 10)),
        "p25": float(np.percentile(arr, 25)),
        "mediana": float(np.median(arr)),
        "p75": float(np.percentile(arr, 75)),
        "p90": float(np.percentile(arr, 90)),
        "p95": float(np.percentile(arr, 95)),
        "max": float(np.max(arr)),
        "media": media,
        "desv_tipica_muestral": std,
        "asimetria_fisher_pearson": float(asimetria),
        "ecdf_prob_le_umbral_h": ecdf,
    }


def _configuracion_alm_ent_adoptada() -> dict:
    """Lee de SQLite los huecos netos y niveles adoptados de ALM-ENT tras el traslado de vacíos."""
    rep = datos.load(DESTINO_TRASLADO, pointer="/reposicion")
    base = rep["hipotesis"]["niveles_actuales"]
    adicional = rep["reserva_adoptada_S4"]["adicional_por_familia"]
    return {
        "fuente": f"{DESTINO_TRASLADO}#/reposicion/reserva_adoptada_S4",
        "huecos_preformas": int(rep["hipotesis"]["huecos_preformas_tras_traslado"]),
        "niveles_base": base,
        "adicional_adoptado": adicional,
        "niveles_adoptados": {f: int(base[f]) + int(adicional[f]) for f in base},
    }


def _cota_semanal_h() -> float:
    """Pérdida anual máxima de paradas semanales (h) leída del registro de paradas."""
    registro = datos.load(DESTINO_PARADA_SEMANAL)
    perdida_min = max(f["perdida_total_min"] for f in registro["familias"].values())
    return round(registro["paradas"]["numero_sin_agosto"] * perdida_min / 60, 1)


def evaluar_regla_decision(
    bloque_a: dict,
    bloque_b: dict,
    umbral_h: float = UMBRAL_MARGEN_NETO_SEMANAL_H,
    *,
    cota_semanal_h: float | None = None,
) -> dict:
    """Aplica la regla predeclarada sobre margen neto (tras reserva semanal) y ALM-PT.

    ``ALM-ENT`` queda marcado explícitamente como pendiente de su balance dinámico sobre
    la configuración adoptada en ``traslado-vacios-alm-pt.json#/reposicion/reserva_adoptada_S4``.
    """
    k_a = int(bloque_a["incumplimientos"])
    dist_a = bloque_a["distribucion_margen_h"]
    min_a = None if dist_a is None else float(dist_a["min"])
    b_inc = sum(1 for v in bloque_b["contraste_reparto_peores_a"].values() if not v["cumple"])
    cota = _cota_semanal_h() if cota_semanal_h is None else float(cota_semanal_h)
    margen_neto = None if min_a is None else min_a - cota
    cap_a = bloque_a.get("verificacion_capacidad_interna") or {}
    alm_pt_ok = cap_a.get("todas_caben_alm_pt_325")
    cumple_neto = k_a == 0 and margen_neto is not None and margen_neto >= umbral_h
    if k_a >= 1:
        estado = "incumplimiento"
        motivo = f"Bloque A registró {k_a} incumplimiento(s); no se amplía automáticamente a 299 semillas."
    elif alm_pt_ok is False:
        estado = "incumplimiento"
        motivo = "Bloque A supera la reserva intranual de 325 bastidores/familia en ALM-PT."
    elif margen_neto is None or margen_neto < umbral_h:
        estado = "revision_cola_extrema"
        motivo = (
            f"Bloque A tiene 0/{bloque_a['n_semillas']} incumplimientos, pero margen neto "
            f"{margen_neto:.2f} h < {umbral_h:.1f} h sobre cota semanal ({cota:.1f} h)."
        )
    elif b_inc > 0:
        estado = "revision_cola_extrema"
        motivo = (
            f"Bloque A cierra 0/{bloque_a['n_semillas']} con margen neto {margen_neto:.2f} h >= {umbral_h:.1f} h, "
            f"pero Bloque B registró {b_inc} incumplimiento(s) en cola dirigida."
        )
    else:
        estado = "cierre_plazo_y_alm_pt_pendiente_alm_ent"
        motivo = (
            f"Bloque A cierra 0/{bloque_a['n_semillas']} con mínimo {min_a:.2f} h "
            f"(margen neto {margen_neto:.2f} h >= {umbral_h:.1f} h sobre {cota:.1f} h), "
            "ALM-PT en cota y 0 incumplimientos en Bloque B; falta acreditar ALM-ENT por balance dinámico."
        )
    return {
        "regla_predeclarada": estado,
        "umbral_margen_neto_semanal_h": umbral_h,
        "bloque_a_incumplimientos": k_a,
        "bloque_a_margen_minimo_h": min_a,
        "bloque_b_incumplimientos": b_inc,
        "cota_semanal_h": cota,
        "margen_neto_critico_h": margen_neto,
        "cumple_margen_8h_sobre_semanal": cumple_neto,
        "alm_pt_325_ok": alm_pt_ok,
        "alm_ent_verificacion": "pendiente_balance_dinamico",
        "motivo": motivo,
    }


def cupos_para_eta(eta: float, buenas: int = BUENAS_OBJETIVO) -> dict[str, int]:
    """Menor cupo de liberadas por familia tal que floor(n * eta) - destructivas >= buenas."""
    if not 0.0 < eta <= 1.0:
        raise ValueError(f"eta fuera de rango (0, 1]: {eta}")
    cupos = {}
    for f in det.FAMILIAS:
        n = max(buenas, math.ceil(buenas / eta))
        while math.floor(n * eta) - piloto.muestras_destructivas(f, n) < buenas:
            n += 1
        while (
            n > buenas
            and math.floor((n - 1) * eta) - piloto.muestras_destructivas(f, n - 1) >= buenas
        ):
            n -= 1
        cupos[f] = n
    return cupos


def equivalencia_p_u_desde_cupo(cupo_cig: int, alpha: float = ajuste.ALPHA_RECHAZO_FAMILIA) -> dict:
    """Invierte ajuste.cupo_minimo('CIG', alpha, p_u) para hallar el p_U equivalente."""
    lo, hi = 0.0, 0.20
    if ajuste.cupo_minimo("CIG", alpha, hi) < cupo_cig:
        raise ValueError(f"Cupo CIG {cupo_cig} supera cota superior p_U={hi}")
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if ajuste.cupo_minimo("CIG", alpha, mid) < cupo_cig:
            lo = mid
        else:
            hi = mid
    return {
        "cupo_cig_referencia": cupo_cig,
        "alpha_rechazo_familia": alpha,
        "p_u_equivalente": hi,
        "rendimiento_cota_equivalente": 1.0 - hi,
    }


def _resumir_capacidad_interna(filas: Sequence[dict], n_total: int) -> dict:
    """Resume colas simultáneas en ALM-ENT y atraso intranual en ALM-PT sobre ``filas``.

    La suficiencia de ALM-ENT en la configuración adoptada (``traslado-vacios-alm-pt.json``)
    se acredita con el balance dinámico de reposición, no frente al sobrante estático de 300 pz.
    """
    con_simultanea = [c for c in filas if c.get("espera_alm_ent_simultanea_max") is not None]
    espera_simultanea_max = (
        max(c["espera_alm_ent_simultanea_max"] for c in con_simultanea) if con_simultanea else None
    )
    con_bast = [
        c
        for c in filas
        if c.get("espera_alm_ent_simultanea_bastidores") is not None
        or c.get("espera_alm_ent_simultanea_max_bastidores") is not None
    ]
    espera_simultanea_bast_max = (
        max(
            c.get(
                "espera_alm_ent_simultanea_bastidores",
                c.get("espera_alm_ent_simultanea_max_bastidores"),
            )
            for c in con_bast
        )
        if con_bast
        else None
    )
    con_alm_pt = [c for c in filas if c.get("stock_inicial_minimo_bastidores") is not None]
    atraso_alm_pt_max = (
        {f: max(c["stock_inicial_minimo_bastidores"][f] for c in con_alm_pt) for f in det.FAMILIAS}
        if con_alm_pt
        else None
    )
    con_cabe_alm_pt = [c for c in filas if c.get("cabe_alm_pt_325") is not None]
    if any(not c["cabe_alm_pt_325"] for c in con_cabe_alm_pt):
        todas_caben_alm_pt_325 = False
    elif len(con_cabe_alm_pt) == n_total:
        todas_caben_alm_pt_325 = True
    else:
        todas_caben_alm_pt_325 = None
    return {
        "espera_alm_ent_simultanea_max_piezas": espera_simultanea_max,
        "espera_alm_ent_simultanea_max_bastidores": espera_simultanea_bast_max,
        "alm_ent_verificacion": "pendiente_balance_dinamico",
        "todas_caben_alm_pt_325": todas_caben_alm_pt_325,
        "atraso_alm_pt_max_bastidores_por_familia": atraso_alm_pt_max,
    }


def construir_resumen_bloque_a(
    casos_a: dict[str, dict],
    semillas: Sequence[int] = SEMILLAS_BLOQUE_A,
    reparto: float = REPARTO_BASE,
) -> dict:
    """Calcula las cotas usando EXCLUSIVAMENTE el Bloque A."""
    esperadas = {plazo.clave_caso(reparto, s, True, MANTENIMIENTO) for s in semillas}
    if set(casos_a) != esperadas:
        faltan = sorted(esperadas - set(casos_a))
        sobran = sorted(set(casos_a) - esperadas)
        raise RuntimeError(f"Bloque A inconsistente: faltan={faltan[:5]}, sobran={sobran[:5]}")
    ordenadas = [(s, casos_a[plazo.clave_caso(reparto, s, True, MANTENIMIENTO)]) for s in semillas]
    validas = [(s, c) for s, c in ordenadas if c.get("margen_h") is not None]
    margenes = [c["margen_h"] for _, c in validas]
    incumplimientos = [
        {
            "semilla": s,
            "clave": plazo.clave_caso(reparto, s, True, MANTENIMIENTO),
            "margen_h": c.get("margen_h"),
            "deficit_liberadas": c.get("deficit_liberadas"),
        }
        for s, c in ordenadas
        if not c["cumple"]
        or c.get("margen_h") is None
        or any((c.get("deficit_liberadas") or {}).values())
    ]
    k = len(incumplimientos)
    n = len(ordenadas)
    dist = resumen_distribucion(margenes) if margenes else None
    wilks = limite_wilks_inferior(margenes, FIABILIDAD_OBJETIVO) if len(margenes) == n else None
    peor_semilla, peor_caso = (
        min(validas, key=lambda kv: kv[1]["margen_h"]) if validas else ordenadas[0]
    )
    regimenes = sorted({c["regimen_pausas"] for _, c in validas})
    if validas and regimenes != ["cobertura_continua"]:
        raise RuntimeError(f"Se esperaba solo cobertura_continua, obtenido {regimenes}")

    no_caben_alm_ent = [s for s, c in validas if not c["cabe_culata_alm_ent"]]
    max_alm_ent = max((c["espera_alm_ent_max"] for _, c in validas), default=None)
    max_cul02 = max((c["cola_cul02_max"] for _, c in validas), default=None)
    max_espera_mant = max((c["espera_mantenimiento_h"] for _, c in validas), default=None)
    cap_interna = _resumir_capacidad_interna([c for _, c in validas], n)

    return {
        "n_semillas": n,
        "semilla_inicial": semillas[0],
        "semilla_final": semillas[-1],
        "reparto_mec": reparto,
        "regimenes_observados": regimenes,
        "incumplimientos": k,
        "colapsos": n - len(validas),
        "claves_incumplidas": incumplimientos,
        "tasa_incumplimiento": k / n,
        "cota_inferior_clopper_pearson_95": clopper_pearson_inferior(k, n, ALPHA_CONFIANZA),
        "limite_tolerancia_wilks_95_95": (
            {**wilks, "semilla_critica": peor_semilla} if wilks is not None else None
        ),
        "semilla_critica": peor_semilla,
        "margen_critico_h": peor_caso.get("margen_h"),
        "deficit_liberadas_todos_cero": len(validas) == n
        and all(not any(c["deficit_liberadas"].values()) for _, c in validas),
        "distribucion_margen_h": dist,
        "verificacion_capacidad_interna": {
            "todas_caben_culata_alm_ent": len(validas) == n and len(no_caben_alm_ent) == 0,
            "semillas_fuera_culata_alm_ent": no_caben_alm_ent,
            "espera_alm_ent_max_piezas": max_alm_ent,
            **cap_interna,
            "cola_cul02_max_piezas": max_cul02,
            "espera_mantenimiento_max_h": max_espera_mant,
        },
        "casos": casos_a,
    }


def resumir_bloque_escenario(casos: dict[str, dict], escenario: dict | None = None) -> dict:
    """Resume una campaña de 59 semillas de un escenario de ``ESCENARIOS_DISPONIBILIDAD``."""
    validos = [c for c in casos.values() if c.get("margen_h") is not None]
    margenes = sorted(c["margen_h"] for c in validos)
    n = len(casos)
    return {
        "incluido_en_cotas_bloque_a": False,
        "escenario": dict(escenario) if escenario is not None else None,
        "n_semillas": n,
        "cumplen": sum(bool(c["cumple"]) for c in casos.values()),
        "colapsos": n - len(validos),
        "deficit_liberadas_todos_cero": len(validos) == n
        and all(not any((c.get("deficit_liberadas") or {}).values()) for c in validos),
        "margen_critico_h": margenes[0] if margenes else None,
        "distribucion_margen_h": resumen_distribucion(margenes) if margenes else None,
        "verificacion_capacidad_interna": _resumir_capacidad_interna(validos, n),
        "casos": casos,
    }


def resumir_bloque_d(casos: dict[str, dict]) -> dict:
    """Años que cumplen en la planta peor (A980_ZF); en los colapsos la línea no vació."""
    return resumir_bloque_escenario(casos, piloto.CASO_EXIGENTE)


def _politica_parametrizada(
    parque: dict[str, int],
    *,
    a_t: float = A_T_NOMINAL,
    cv_proceso: float = CV_NOMINAL,
    escenario: dict | str | None = None,
    mttr_s: float | None = None,
    sigma_reparacion: float | None = None,
):
    """Construye Politica desde ``ESCENARIOS_DISPONIBILIDAD`` o variando A_T/CV/MTTR sobre la base."""
    if not 0.0 <= cv_proceso <= MAX_CV:
        raise ValueError(f"CV inválido: {cv_proceso}")
    if escenario is not None:
        esc = (
            piloto.escenario_disponibilidad(escenario) if isinstance(escenario, str) else escenario
        )
        base = piloto._politica_disponibilidad(parque, esc)
        return replace(
            base,
            cv_proceso=cv_proceso,
            leyes_por_recurso={
                rec: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
                for rec, ley in (base.leyes_por_recurso or {}).items()
            },
        )
    if not 0.0 < a_t < 1.0:
        raise ValueError(f"A_T inválido: {a_t}")
    mttr = MTTR_NOMINAL_S if mttr_s is None else float(mttr_s)
    sigma = SIGMA_NOMINAL if sigma_reparacion is None else sigma_reparacion
    base = ajuste.politica_nominal(parque)
    if (
        a_t == A_T_NOMINAL
        and cv_proceso == CV_NOMINAL
        and mttr == MTTR_NOMINAL_S
        and sigma == SIGMA_NOMINAL
    ):
        return base
    mttf_op_s = mttr * a_t / (1.0 - a_t)
    return replace(
        base,
        cv_proceso=cv_proceso,
        leyes_por_recurso={
            rec: replace(
                ley,
                media_ttf_s=mttf_op_s,
                media_reparacion_s=mttr,
                sigma_reparacion=sigma,
                max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD,
            )
            for rec, ley in base.leyes_por_recurso.items()
        },
    )


_CAPACIDAD_ALM_ENT = None


def _init_worker(nucleos=None, libres=None, candado=None, mantenimiento="cov4"):
    """Prepara el equipo de mantenimiento, la capacidad del almacén y la afinidad de cada proceso."""
    global _CAPACIDAD_ALM_ENT, MANTENIMIENTO
    MANTENIMIENTO = mantenimiento
    _CAPACIDAD_ALM_ENT = plazo.espacio()
    if nucleos is not None:
        _fijar_afinidad_worker(nucleos, libres, candado)


_LIBRES_LOCAL = None
_NUCLEOS_LOCAL = None
_CANDADO_LOCAL = None


def _fijar_afinidad_worker(nucleos, libres, candado):
    global _LIBRES_LOCAL, _NUCLEOS_LOCAL, _CANDADO_LOCAL
    _NUCLEOS_LOCAL = nucleos
    _LIBRES_LOCAL = libres
    _CANDADO_LOCAL = candado


_kernel = ctypes.WinDLL("kernel32", use_last_error=True) if hasattr(ctypes, "WinDLL") else None
if _kernel is not None:
    _kernel.GetCurrentProcess.restype = wintypes.HANDLE
    _kernel.SetProcessAffinityMask.argtypes = [wintypes.HANDLE, ctypes.c_size_t]
    _kernel.SetProcessAffinityMask.restype = wintypes.BOOL


def _tomar_nucleo():
    if _NUCLEOS_LOCAL is None:
        return None
    while True:
        with _CANDADO_LOCAL:
            for i, libre in enumerate(_LIBRES_LOCAL):
                if libre:
                    _LIBRES_LOCAL[i] = 0
                    return _NUCLEOS_LOCAL[i]
        time.sleep(0.01)


def _soltar_nucleo(cpu):
    if cpu is None or _NUCLEOS_LOCAL is None:
        return
    with _CANDADO_LOCAL:
        _LIBRES_LOCAL[_NUCLEOS_LOCAL.index(cpu)] = 1


def _trimestres_moviles(res, maquinas, pausa) -> dict:
    """Disponibilidad correctiva y efectiva en las 10 ventanas móviles de 3 meses (ZF §1.5.3.2)."""
    from programacion_turnos import construir_calendario_anual_2025
    from simulador.motor import aplicar_pausa

    fechas = construir_calendario_anual_2025()["fechas_abiertas"]
    dias_mes = []
    acum = 0
    for mes in range(1, 13):
        acum += sum(1 for f in fechas if int(f[5:7]) == mes)
        dias_mes.append(acum)
    cortes_mes_s = [aplicar_pausa(d * 86400.0, pausa) for d in dias_mes]
    maqs = tuple(maquinas)
    maqs_set = frozenset(maqs)
    por_instante = {round(s.instante_s): s for s in res.instantaneas_cortes}
    ultimo_corte_s = res.instantaneas_cortes[-1].instante_s if res.instantaneas_cortes else 0.0

    def acumulados_en(t_s: float) -> tuple[float, float, float]:
        if t_s <= 0.0:
            return (0.0, 0.0, 0.0)
        s = por_instante.get(round(t_s))
        if s is None and t_s <= ultimo_corte_s + 1.0:
            s = min(res.instantaneas_cortes, key=lambda x: abs(x.instante_s - t_s))
        if s is not None:
            expo = sum(s.proceso_s[r] + s.preparacion_s[r] + s.espera_personal_s[r] for r in maqs)
            rep = sum(s.reparacion_por_recurso_s[r] for r in maqs)
            esp = sum(s.espera_mantenimiento_por_recurso_s[r] for r in maqs)
            return (expo, rep, esp)
        expo = sum(res.proceso_s[r] + res.preparacion_s[r] + res.espera_personal_s[r] for r in maqs)
        rep = sum(res.reparacion_por_recurso_s[r] for r in maqs)
        esp = sum(res.espera_mantenimiento_por_recurso_s[r] for r in maqs)
        return (expo, rep, esp)

    tiempos = [0.0, *cortes_mes_s]
    puntos = [acumulados_en(t) for t in tiempos]
    paradas_prev = [
        (fin - dur, fin)
        for r, _, _, fin, dur, es_prev in res.paradas_hechas
        if es_prev and r in maqs_set
    ]
    corr, efec = [], []
    for m in range(3, 13):
        t0, t1 = tiempos[m - 3], tiempos[m]
        expo = puntos[m][0] - puntos[m - 3][0]
        rep_tot = puntos[m][1] - puntos[m - 3][1]
        esp = puntos[m][2] - puntos[m - 3][2]
        prev = sum(max(0.0, min(fin, t1) - max(ini, t0)) for ini, fin in paradas_prev)
        rep_corr = max(0.0, rep_tot - prev)
        corr.append(round(100.0 * expo / (expo + rep_corr), 4) if expo > 0 else 100.0)
        efec.append(round(100.0 * expo / (expo + rep_corr + esp), 4) if expo > 0 else 100.0)
    return {"correctiva": corr, "efectiva": efec}


def _simular_tarea_worker(tarea: dict) -> dict:
    """Ejecuta una simulación anual parametrizada reutilizando los módulos vigentes."""
    cpu = _tomar_nucleo()
    try:
        if cpu is not None and _kernel is not None:
            _kernel.SetProcessAffinityMask(_kernel.GetCurrentProcess(), 1 << cpu)
        t0 = time.perf_counter()
        reparto = float(tarea["reparto"])
        semilla = int(tarea["semilla"])
        esc_id = tarea.get("escenario")
        esc = piloto.escenario_disponibilidad(esc_id) if esc_id is not None else None
        a_t = (
            esc["disponibilidad_objetivo"]
            if esc is not None
            else float(tarea.get("a_t", A_T_NOMINAL))
        )
        mttr_s = esc["mttr_s"] if esc is not None else float(tarea.get("mttr_s", MTTR_NOMINAL_S))
        sigma_rep = (
            esc["sigma_reparacion"]
            if esc is not None
            else tarea.get("sigma_reparacion", SIGMA_NOMINAL)
        )
        cv_proceso = float(
            tarea["cv_proceso"]
            if "cv_proceso" in tarea
            else (esc["cv_proceso"] if esc is not None else CV_NOMINAL)
        )
        eta = tarea.get("eta")
        nivel0 = bool(tarea.get("nivel0", False))

        especificacion = (diseno.CADENCIA, MANTENIMIENTO, reparto, semilla)
        rutas, parque, takt, opciones = planta.entradas(
            mantenimiento=MANTENIMIENTO,
            reparto_mec=reparto,
            semilla=semilla,
            **tarea.get("cambios", {}),
        )
        propias = tarea.get("opciones", {})
        if "bajas_turnos" not in propias:
            opciones["bajas_turnos"] = plazo.bajas_turnos(semilla, MANTENIMIENTO)
        opciones.update(propias)
        por_tipo = esc is not None and esc.get("por_tipo", False)
        con_flota = por_tipo or bool(tarea.get("con_flota_por_tipo"))
        if con_flota:
            opciones.update(
                opciones_por_tipo(opciones["flota"], opciones.get("respaldos")) | propias
            )

        criterio_base = ajuste.criterio_riesgo()
        cupos = cupos_para_eta(float(eta)) if eta is not None else criterio_base["cupos_liberadas"]
        pausa = ajuste.cierre._calendario_anual()["pausa_calendario_s"]
        if nivel0:
            cupos = dict.fromkeys(cupos, 1800)
            pausa = (24 * 3600, 96 * 3600)
            opciones["cobertura_mantenimiento"]["preventivo_hasta_h"] = 40

        politica = _politica_parametrizada(
            parque,
            a_t=a_t,
            cv_proceso=cv_proceso,
            escenario=esc,
            mttr_s=mttr_s,
            sigma_reparacion=sigma_rep,
        )
        escenario_etiqueta = (
            esc["id"]
            if esc is not None
            else (piloto.CASO_BASE["id"] if a_t == A_T_NOMINAL else None)
        )
        medir_trimestres = bool(tarea.get("medir_trimestres"))
        captura = None
        try:
            if medir_trimestres:
                with piloto.capturar() as captura:
                    trayectoria = ajuste.correr_calendario(
                        especificacion,
                        (rutas, parque, takt, opciones),
                        politica,
                        cupos,
                        pausa,
                    )
            else:
                trayectoria = ajuste.correr_calendario(
                    especificacion,
                    (rutas, parque, takt, opciones),
                    politica,
                    cupos,
                    pausa,
                )
        except (ajuste.ColapsoCierreAgostoError, piloto.LineaSinVaciarError) as exc:
            if not (str(tarea["bloque"]).startswith(("C_", "D", "E")) or MANTENIMIENTO != "cov4"):
                raise
            fila_colapso = {
                "cumple": False,
                "margen_h": None,
                "colapso_antes_agosto": isinstance(exc, ajuste.ColapsoCierreAgostoError),
                "error": str(exc),
                "espera_alm_ent_max": None,
                "espera_alm_ent_simultanea_max": None,
                "escenario": escenario_etiqueta,
                "a_t": a_t,
                "mttr_s": mttr_s,
                "sigma_reparacion": sigma_rep,
                "cv_proceso": cv_proceso,
                "con_bajas": True,
                "huella_planta": planta.huella(),
                "huella_config": huella_configuracion(MANTENIMIENTO),
                "version_metricas": VERSION_METRICAS,
                "duracion_s": time.perf_counter() - t0,
            }
            if eta is not None:
                fila_colapso["eta"] = float(eta)
                fila_colapso["cupos_liberadas"] = cupos
            return {
                "bloque": tarea["bloque"],
                "clave": tarea["clave"],
                "fila": fila_colapso,
            }
        criterio_eval = {**criterio_base, "cupos_liberadas": cupos}
        ev = ajuste.evaluar(trayectoria, criterio_eval)
        fila = ajuste.resumir_trayectoria(trayectoria)
        del fila["ocupacion"]
        # Sobrescribe con evaluación respecto al cupo real (imprescindible para búsqueda de eta).
        fila["cumple"] = ev["cumple"]
        fila["margen_h"] = ev["margen_criterio_h"]
        fila["h_liberacion_cupo"] = ajuste.horas_necesarias(trayectoria)
        fila["deficit_liberadas"] = {
            f: x["deficit_liberadas"] for f, x in ev["por_familia"].items()
        }
        fila["holgura_sobre_retraso_maximo_h"] = ev["holgura_sobre_retraso_maximo_h"]
        fila["preventivo_ejecutado_h"] = trayectoria["preventivo_ejecutado_h"]
        fila["espera_mantenimiento_h"] = trayectoria["espera_mantenimiento_h"]
        fila["disponibilidad_efectiva_pct"] = trayectoria["disponibilidad_efectiva_pct"]
        fila["disponibilidad_correctiva_pct"] = trayectoria["disponibilidad_correctiva_pct"]
        fila["disponibilidad_desglose"] = trayectoria["disponibilidad_desglose"]
        fila["fallos"] = trayectoria["fallos"]
        fila["fallos_incluido_vaciado"] = trayectoria["fallos_incluido_vaciado"]
        if con_flota:
            fila["fallos_por_tipo"] = trayectoria["fallos_por_tipo"]
            fila["averias_por_flota"] = trayectoria["averias_por_flota"]
        if medir_trimestres and captura is not None:
            fila["trimestres_disponibilidad_pct"] = _trimestres_moviles(
                captura["resultado"], politica.leyes_por_recurso, pausa
            )
        fila["huella_planta"] = planta.huella()
        fila["huella_config"] = huella_configuracion(MANTENIMIENTO)
        fila["version_metricas"] = VERSION_METRICAS
        fila["con_bajas"] = True
        fila["turnos_con_bajas_mantenimiento"] = sum(
            any(g.startswith("mant_") for g in t["bajas_con_polivalencia"])
            for t in opciones["bajas_turnos"]
        )
        capacidad = _CAPACIDAD_ALM_ENT or plazo.espacio()
        fila.update(
            plazo.comprobar_espacio(
                fila["espera_alm_ent_max"],
                capacidad,
                fila.get("espera_alm_ent_simultanea_max"),
                fila.get("espera_alm_ent_simultanea_max_bastidores"),
            )
        )
        if eta is not None:
            fila["eta"] = float(eta)
            fila["cupos_liberadas"] = cupos
        fila["escenario"] = escenario_etiqueta
        fila["a_t"] = a_t
        fila["mttr_s"] = mttr_s
        fila["sigma_reparacion"] = sigma_rep
        fila["cv_proceso"] = cv_proceso
        fila["duracion_s"] = time.perf_counter() - t0
        return {
            "bloque": tarea["bloque"],
            "clave": tarea["clave"],
            "fila": fila,
        }
    finally:
        _soltar_nucleo(cpu)


@functools.cache
def _huella_configuracion_para(mantenimiento: str) -> str:
    """SHA-256 determinista de los parámetros nominales para ``mantenimiento``."""
    tasa_bajas = datos.load(
        cuadrante.DESTINO, pointer=f"/escenarios/{plazo.ESCENARIOS[mantenimiento]}/ausencia"
    )
    pausa_agosto_s = list(ajuste.cierre._calendario_anual()["pausa_calendario_s"])
    mttf_canonico_s = float(piloto.CASO_BASE["mttf_op_s"])
    manut = datos.load(
        planta.CONTRASTE_MANUT, pointer=f"/layouts/{distribucion_elegida.identificador()}"
    )
    preventivo = datos.load(
        planta.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado"
    )
    configuracion = {
        "planta": planta.huella(),
        "version_formato_motor": motor._VERSION_FORMATO,
        "version_metricas": VERSION_METRICAS,
        "cadencia_pz_h": diseno.CADENCIA,
        "mantenimiento": mantenimiento,
        "reparto_mec": [REPARTO_BASE, REPARTO_CONTRASTE],
        "escenario_bajas": plazo.ESCENARIOS[mantenimiento],
        "tasa_bajas": tasa_bajas,
        "tolerancia_bajas": plazo.tolerancia_bajas(),
        "pausa_sin_relevo_min": relevistas.AUSENCIA_PAUSA_MIN,
        "pausa_calendario_s": pausa_agosto_s,
        "dotacion": diseno.DOTACION,
        "cupos_liberadas": ajuste.criterio_riesgo()["cupos_liberadas"],
        "a_t_nominal": A_T_NOMINAL,
        "mttr_nominal_s": MTTR_NOMINAL_S,
        "sigma_nominal": SIGMA_NOMINAL,
        "mttf_canonico_s": mttf_canonico_s,
        "escenarios_disponibilidad": [
            piloto.CASO_BASE,
            piloto.CASO_AVERIAS_LARGAS,
            piloto.CASO_EXIGENTE,
        ],
        "cv_nominal": CV_NOMINAL,
        "eta_nominal": ETA_NOMINAL,
        "buenas_objetivo": BUENAS_OBJETIVO,
        "flota_manutencion": planta.flota_adoptada(),
        "cadenas_manutencion": manut["cadenas"],
        "preventivo_lv_h": preventivo["horas_lv_anuales"],
    }
    texto = json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def huella_configuracion(mantenimiento: str | None = None) -> str:
    """SHA-256 determinista de los parámetros nominales (por defecto, el ``MANTENIMIENTO`` activo)."""
    return _huella_configuracion_para(MANTENIMIENTO if mantenimiento is None else mantenimiento)


huella_configuracion.cache_clear = _huella_configuracion_para.cache_clear


def _cargar_checkpoint(ruta: Path) -> dict[tuple[str, str], dict]:
    registros = {}
    if not ruta.is_file():
        return registros
    esperada = huella_configuracion()
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea:
            continue
        item = json.loads(linea)
        if item.get("huella_config") != esperada:
            raise ValueError(
                f"Checkpoint {ruta} con huella de configuración ausente o distinta "
                f"({item.get('huella_config')!r} != {esperada!r}); bórrelo o use otro."
            )
        registros[(item["bloque"], item["clave"])] = item["fila"]
    return registros


def _anexar_checkpoint(ruta: Path, bloque: str, clave: str, fila: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    registro = {
        "bloque": bloque,
        "clave": clave,
        "huella_config": huella_configuracion(),
        "fila": fila,
    }
    with ruta.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
        fh.flush()


def _ejecutar_lote(
    pool: ProcessPoolExecutor,
    tareas: list[dict],
    cache: dict[tuple[str, str], dict],
    checkpoint: Path | None,
) -> dict[str, dict]:
    """Ejecuta en paralelo solo las tareas no cacheadas y vuelca cada resultado al checkpoint."""
    salida = {}
    pendientes = []
    for t in tareas:
        llave = (t["bloque"], t["clave"])
        if llave in cache:
            salida[t["clave"]] = cache[llave]
        else:
            pendientes.append(t)
    if pendientes:
        futuros = {pool.submit(_simular_tarea_worker, t): t for t in pendientes}
        total = len(pendientes)
        for hechos, fut in enumerate(as_completed(futuros), start=1):
            res = fut.result()
            llave = (res["bloque"], res["clave"])
            cache[llave] = res["fila"]
            salida[res["clave"]] = res["fila"]
            if checkpoint is not None:
                _anexar_checkpoint(checkpoint, res["bloque"], res["clave"], res["fila"])
            margen_val = res["fila"]["margen_h"]
            margen_txt = f"{margen_val:.2f} h" if margen_val is not None else "COLAPSO"
            print(
                f"[{res['bloque']} {hechos}/{total}] {res['clave']} "
                f"margen={margen_txt} cumple={res['fila']['cumple']} "
                f"alm_ent={res['fila']['espera_alm_ent_max']} dur={res['fila']['duracion_s']:.1f}s",
                flush=True,
            )
    return salida


def _orden_nucleos_preferidos(n_workers: int) -> tuple[int, ...]:
    """Prioriza P-cores y luego E-cores (un hilo por núcleo físico)."""
    try:

        class _ConjuntoCpu(ctypes.Structure):
            _fields_ = [
                ("Size", wintypes.DWORD),
                ("Type", wintypes.DWORD),
                ("Id", wintypes.DWORD),
                ("Group", wintypes.WORD),
                ("LogicalProcessorIndex", wintypes.BYTE),
                ("CoreIndex", wintypes.BYTE),
                ("LastLevelCacheIndex", wintypes.BYTE),
                ("NumaNodeIndex", wintypes.BYTE),
                ("EfficiencyClass", wintypes.BYTE),
                ("AllFlags", wintypes.BYTE),
                ("SchedulingClass", wintypes.BYTE),
                ("Reserved", wintypes.BYTE * 3),
                ("AllocationTag", ctypes.c_uint64),
            ]

        _kernel.GetSystemCpuSetInformation.argtypes = [
            ctypes.c_void_p,
            wintypes.ULONG,
            ctypes.POINTER(wintypes.ULONG),
            ctypes.c_void_p,
            wintypes.ULONG,
        ]
        _kernel.GetSystemCpuSetInformation.restype = wintypes.BOOL
        need = wintypes.ULONG(0)
        _kernel.GetSystemCpuSetInformation(None, 0, ctypes.byref(need), None, 0)
        buf = ctypes.create_string_buffer(need.value)
        if not _kernel.GetSystemCpuSetInformation(buf, need, ctypes.byref(need), None, 0):
            return ()
        rec_size = ctypes.sizeof(_ConjuntoCpu)
        por_eficiencia: dict[tuple[int, int], int] = {}
        off = 0
        while off < need.value:
            size = int.from_bytes(buf.raw[off : off + 4], "little")
            rec = _ConjuntoCpu.from_buffer_copy(buf.raw[off : off + rec_size])
            clave = (rec.EfficiencyClass, rec.CoreIndex)
            if clave not in por_eficiencia or rec.LogicalProcessorIndex < por_eficiencia[clave]:
                por_eficiencia[clave] = rec.LogicalProcessorIndex
            off += size
        ordenados = [
            cpu
            for (eff, _), cpu in sorted(por_eficiencia.items(), key=lambda kv: (-kv[0][0], kv[1]))
        ]
        return tuple(ordenados[:n_workers])
    except OSError, AttributeError, ValueError:
        return ()


def _referencias_estres_estructural() -> dict:
    """Referencias a los registros independientes de estrés (no copia resultados previos)."""
    return {
        "fuentes_sqlite": {
            "ausencias": f"{DESTINO_AUSENCIAS}#/casos",
            "reposicion_cortes": f"{DESTINO_REPOSICION}#/margen_por_corte",
            "reposicion_doble_corte": f"{DESTINO_REPOSICION}#/trayectorias/desabastecimiento",
        },
        "nota": "Ensayos independientes; se regeneran en su propio paso y no se incrustan aquí para evitar mezclar leyes de avería.",
    }


BARRIDO_MTTR_4H_AT = (0.996, 0.990, 0.985, 0.980)
MTTR_LARGO_S = 14400.0
SIGMA_LARGO = 1.0


def ejecutar_barrido_mttr_4h(
    pool: ProcessPoolExecutor,
    semilla_critica: int,
    cache: dict[tuple[str, str], dict],
    checkpoint: Path | None,
) -> dict:
    """Barrido de A_T en {99,6 %, 99,0 %, 98,5 %, 98,0 %} con MTTR = 4 h (sigma = 1,0)."""
    cota = _cota_semanal_h()
    tareas = [
        {
            "bloque": "C_MTTR4H",
            "clave": f"mttr4h_at_{a_t:.4f}_s{semilla_critica}",
            "reparto": REPARTO_BASE,
            "semilla": semilla_critica,
            "a_t": a_t,
            "mttr_s": MTTR_LARGO_S,
            "sigma_reparacion": SIGMA_LARGO,
            "cv_proceso": CV_NOMINAL,
        }
        for a_t in BARRIDO_MTTR_4H_AT
    ]
    res = _ejecutar_lote(pool, tareas, cache, checkpoint)
    puntos = []
    for t in tareas:
        fila = res[t["clave"]]
        m = fila.get("margen_h")
        puntos.append(
            {
                "a_t": t["a_t"],
                "mttf_op_h": round((MTTR_LARGO_S * t["a_t"] / (1.0 - t["a_t"])) / 3600.0, 2),
                "cumple": fila["cumple"],
                "margen_h": m,
                "margen_neto_semanal_h": None if m is None else round(m - cota, 4),
                "espera_alm_ent_simultanea_max_bastidores": fila.get(
                    "espera_alm_ent_simultanea_max_bastidores",
                    fila.get("espera_alm_ent_simultanea_bastidores"),
                ),
                "cabe_alm_pt_325": fila.get("cabe_alm_pt_325"),
                "disponibilidad_correctiva_pct": fila.get("disponibilidad_correctiva_pct"),
                "disponibilidad_efectiva_pct": fila.get("disponibilidad_efectiva_pct"),
                "colapso_antes_agosto": fila.get("colapso_antes_agosto", False),
            }
        )
    return {
        "semilla_critica": semilla_critica,
        "mttr_h": MTTR_LARGO_S / 3600.0,
        "sigma_reparacion": SIGMA_LARGO,
        "cota_semanal_h": cota,
        "puntos": puntos,
    }


def _buscar_equilibrios_bloque_c(
    pool: ProcessPoolExecutor,
    semilla_critica: int,
    fila_nominal: dict,
    cache: dict[tuple[str, str], dict],
    checkpoint: Path | None,
    tareas_previas: list[dict] | None = None,
) -> tuple[dict, dict[str, dict]]:
    """Busca los valores de equilibrio (margen_h = 0) para A_T, CV y eta en paralelo."""
    m0 = float(fila_nominal["margen_h"])
    criterio_nom = ajuste.criterio_riesgo()
    cupos_nom = criterio_nom["cupos_liberadas"]
    eta_eq_adoptado = BUENAS_OBJETIVO / cupos_nom["CUL"]
    # Estimación lineal del cupo límite de cigüeñal y del rendimiento equivalente.
    cupo_est_cig = cupos_nom["CIG"] + max(0.0, m0) * diseno.CADENCIA
    dest_est = piloto.muestras_destructivas("CIG", round(cupo_est_cig))
    eta_est = max(0.92, min(0.99, (BUENAS_OBJETIVO + dest_est) / cupo_est_cig))
    eta_est = round(eta_est, 4)

    grid_at = (0.98, 0.96)
    grid_cv = (0.25, 0.50, 1.00)
    grid_eta = tuple(
        sorted({round(eta_est + d, 5) for d in (-0.002, 0.0, 0.002) if 0.90 < eta_est + d < 0.995})
    )

    def tarea_at(val: float) -> dict:
        return {
            "bloque": "C_AT",
            "clave": f"at_{val:.5f}_s{semilla_critica}",
            "reparto": REPARTO_BASE,
            "semilla": semilla_critica,
            "a_t": val,
            "cv_proceso": CV_NOMINAL,
        }

    def tarea_cv(val: float) -> dict:
        return {
            "bloque": "C_CV",
            "clave": f"cv_{val:.4f}_s{semilla_critica}",
            "reparto": REPARTO_BASE,
            "semilla": semilla_critica,
            "a_t": A_T_NOMINAL,
            "cv_proceso": val,
        }

    def tarea_eta(val: float) -> dict:
        return {
            "bloque": "C_ETA",
            "clave": f"eta_{val:.5f}_s{semilla_critica}",
            "reparto": REPARTO_BASE,
            "semilla": semilla_critica,
            "a_t": A_T_NOMINAL,
            "cv_proceso": CV_NOMINAL,
            "eta": val,
        }

    previas = list(tareas_previas or [])
    tareas_grid = (
        previas
        + [tarea_at(v) for v in grid_at]
        + [tarea_cv(v) for v in grid_cv]
        + [tarea_eta(v) for v in grid_eta]
    )
    res_grid = _ejecutar_lote(pool, tareas_grid, cache, checkpoint)
    res_previas = {t["clave"]: res_grid[t["clave"]] for t in previas}

    pts_at: dict[float, float | None] = {
        A_T_NOMINAL: m0,
        **{v: res_grid[tarea_at(v)["clave"]]["margen_h"] for v in grid_at},
    }
    pts_cv: dict[float, float | None] = {
        CV_NOMINAL: m0,
        **{v: res_grid[tarea_cv(v)["clave"]]["margen_h"] for v in grid_cv},
    }
    # Ancla m0 en el rendimiento equivalente al cupo adoptado (no en ETA_NOMINAL puntual sin reserva).
    pts_eta: dict[float, float | None] = {
        eta_eq_adoptado: m0,
        **{v: res_grid[tarea_eta(v)["clave"]]["margen_h"] for v in grid_eta},
    }

    def _es_positivo(y: float | None) -> bool:
        return y is not None and y > 0.0

    def _es_no_positivo(y: float | None) -> bool:
        return y is None or y <= 0.0

    def encontrar_intervalo(pts: dict[float, float | None]) -> tuple[float, float] | None:
        orden = sorted(pts.items())
        for (x1, y1), (x2, y2) in itertools.pairwise(orden):
            if (_es_no_positivo(y1) and _es_positivo(y2)) or (
                _es_no_positivo(y2) and _es_positivo(y1)
            ):
                return (x1, x2)
        return None

    intervalos = {
        "a_t": encontrar_intervalo(pts_at),
        "cv": encontrar_intervalo(pts_cv),
        "eta": encontrar_intervalo(pts_eta),
    }

    # Si alguno aún no cruza 0 y tiene margen > 0, ampliamos una vez más donde proceda.
    extra = []
    if intervalos["a_t"] is None and all(_es_positivo(y) for y in pts_at.values()):
        for v in (0.94, 0.92, 0.90):
            extra.append(tarea_at(v))
    if intervalos["cv"] is None and all(_es_positivo(y) for y in pts_cv.values()):
        for v in (1.50, MAX_CV):
            extra.append(tarea_cv(v))
    if intervalos["eta"] is None:
        if all(_es_positivo(y) for y in pts_eta.values()):
            base_lo = min(grid_eta)
            for d in (0.004, 0.008):
                extra.append(tarea_eta(round(base_lo - d, 5)))
        elif all(_es_no_positivo(pts_eta[v]) for v in grid_eta):
            base_hi = max(grid_eta)
            for d in (0.004, 0.008):
                val = round(base_hi + d, 5)
                if val < 0.999:
                    extra.append(tarea_eta(val))
    if extra:
        res_extra = _ejecutar_lote(pool, extra, cache, checkpoint)
        for t in extra:
            if t["bloque"] == "C_AT":
                pts_at[t["a_t"]] = res_extra[t["clave"]]["margen_h"]
            elif t["bloque"] == "C_CV":
                pts_cv[t["cv_proceso"]] = res_extra[t["clave"]]["margen_h"]
            elif t["bloque"] == "C_ETA":
                pts_eta[t["eta"]] = res_extra[t["clave"]]["margen_h"]
        intervalos["a_t"] = encontrar_intervalo(pts_at)
        intervalos["cv"] = encontrar_intervalo(pts_cv)
        intervalos["eta"] = encontrar_intervalo(pts_eta)

    # 2. Bisección simultánea de los parámetros con cruce.
    puntos = {"a_t": pts_at, "cv": pts_cv, "eta": pts_eta}
    tolerancias = {"a_t": TOL_AT_EQUILIBRIO, "cv": TOL_CV_EQUILIBRIO, "eta": TOL_ETA_EQUILIBRIO}
    constructores = {"a_t": tarea_at, "cv": tarea_cv, "eta": tarea_eta}
    terminado = {k: (intervalos[k] is None) for k in ("a_t", "cv", "eta")}

    for _ in range(MAX_ITER_BISECCION):
        lote = []
        mids = {}
        for k in ("a_t", "cv", "eta"):
            if terminado[k]:
                continue
            lo, hi = intervalos[k]
            if hi - lo <= tolerancias[k]:
                terminado[k] = True
                continue
            mid = 0.5 * (lo + hi)
            mids[k] = mid
            lote.append(constructores[k](mid))
        if not lote:
            break
        res_bis = _ejecutar_lote(pool, lote, cache, checkpoint)
        for k, mid in mids.items():
            t = constructores[k](mid)
            ym = res_bis[t["clave"]]["margen_h"]
            puntos[k][mid] = ym
            lo, hi = intervalos[k]
            ylo = puntos[k][lo]
            # Siempre conserva el intervalo real con cambio de signo antes de cerrar.
            if (_es_no_positivo(ylo) and _es_positivo(ym)) or (
                _es_no_positivo(ym) and _es_positivo(ylo)
            ):
                intervalos[k] = (lo, mid)
            else:
                intervalos[k] = (mid, hi)
            if ym is not None and abs(ym) <= TOL_MARGEN_EQUILIBRIO_H:
                terminado[k] = True

    cota_semanal = _cota_semanal_h()

    def _corte_umbral(pts: dict[float, float | None], umbral: float, curva_monotona: bool) -> dict:
        orden = sorted(pts.items())
        iv_u = None
        for (x1, y1), (x2, y2) in itertools.pairwise(orden):
            b1 = y1 is not None and y1 > umbral
            b2 = y2 is not None and y2 > umbral
            if b1 != b2:
                iv_u = (x1, x2)
                break
        if iv_u is None:
            return {
                "umbral_h": umbral,
                "cruce_en_rango_valido": False,
                "intervalo_final": None,
                "margen_en_intervalo_h": None,
                "valor_equilibrio_estimado": None,
            }
        lo_u, hi_u = iv_u
        ylo_u, yhi_u = pts[lo_u], pts[hi_u]
        if ylo_u is None or yhi_u is None or not curva_monotona:
            eq_u = None
        elif lo_u != hi_u and yhi_u != ylo_u:
            eq_u = lo_u + (umbral - ylo_u) * (hi_u - lo_u) / (yhi_u - ylo_u)
        else:
            eq_u = 0.5 * (lo_u + hi_u)
        return {
            "umbral_h": umbral,
            "cruce_en_rango_valido": True,
            "intervalo_final": [lo_u, hi_u],
            "margen_en_intervalo_h": [ylo_u, yhi_u],
            "valor_equilibrio_estimado": eq_u,
        }

    def resumir_parametro(
        nombre: str,
        nominal: float,
        pts: dict[float, float | None],
        iv: tuple[float, float] | None,
        *,
        sentido_esperado: int,
    ) -> dict:
        curva = [{"valor": x, "margen_h": y} for x, y in sorted(pts.items())]
        finitos = [p["margen_h"] for p in curva if p["margen_h"] is not None]
        curva_monotona = all(
            (b - a) * sentido_esperado >= 0.0 for a, b in itertools.pairwise(finitos)
        )
        corte_neto = _corte_umbral(pts, cota_semanal, curva_monotona)
        cruce = iv is not None
        if cruce:
            lo, hi = iv
            ylo, yhi = pts[lo], pts[hi]
            # Si la curva no es monótona o falta un extremo finito, se informa solo la banda sin raíz puntual.
            if ylo is None or yhi is None or not curva_monotona:
                eq = None
            elif lo != hi and yhi != ylo:
                eq = lo + (0.0 - ylo) * (hi - lo) / (yhi - ylo)
            else:
                eq = 0.5 * (lo + hi)
            return {
                "parametro": nombre,
                "nominal": nominal,
                "cruce_en_rango_valido": True,
                "curva_monotona": curva_monotona,
                "intervalo_final": [lo, hi],
                "margen_en_intervalo_h": [ylo, yhi],
                "valor_equilibrio_estimado": eq,
                "corte_neto_semanal": corte_neto,
                "curva_sensibilidad": curva,
            }
        return {
            "parametro": nombre,
            "nominal": nominal,
            "cruce_en_rango_valido": False,
            "curva_monotona": curva_monotona,
            "intervalo_final": None,
            "margen_en_intervalo_h": None,
            "valor_equilibrio_estimado": None,
            "corte_neto_semanal": corte_neto,
            "curva_sensibilidad": curva,
        }

    res_at = resumir_parametro("A_T", A_T_NOMINAL, pts_at, intervalos["a_t"], sentido_esperado=1)
    res_at["mecanismo"] = (
        "Variación de A_T sobre la semilla crítica manteniendo "
        f"MTTR = {MTTR_NOMINAL_S / 60:g} min (lognormal, sigma = {SIGMA_NOMINAL:g}) fijo "
        "(MTTF_op = MTTR * A_T / (1 - A_T)) y CV = 0,05."
    )
    if not res_at["curva_monotona"]:
        res_at["observacion"] = (
            "Respuesta localmente no monótona en una sola semilla por bifurcación discreta de eventos; "
            "se informa la banda de cambio de signo sin interpolar una raíz puntual."
        )
    elif res_at["valor_equilibrio_estimado"] is not None:
        eq_at = res_at["valor_equilibrio_estimado"]
        res_at["mttf_op_equilibrio_h"] = (MTTR_NOMINAL_S * eq_at / (1.0 - eq_at)) / 3600.0

    res_cv = resumir_parametro(
        "CV_proceso", CV_NOMINAL, pts_cv, intervalos["cv"], sentido_esperado=-1
    )
    res_cv["mecanismo"] = (
        f"Variación de cv_proceso en [{CV_NOMINAL}, {MAX_CV}] sobre la semilla crítica "
        "con lognormal de media constante; MAX_CV = 2.0 es el límite de validación del simulador."
    )
    if not res_cv["curva_monotona"]:
        res_cv["observacion"] = (
            "No monotonía local en tramo intermedio (CV = 0,25) en una sola semilla; "
            "el cruce final queda bien acotado en intervalo_final."
        )

    res_eta = resumir_parametro(
        "eta_rendimiento_cupo", ETA_NOMINAL, pts_eta, intervalos["eta"], sentido_esperado=1
    )
    res_eta["mecanismo"] = (
        "Cupo anual exacto por familia Q(eta) = min n con floor(n * eta) - destructivas(n) >= 300.000 "
        "a cadencia fija 54,5 pz/h y sin añadir reserva estadística adicional; el punto nominal se ancla en "
        "eta_equivalente_cupo_adoptado y se informa p_U equivalente invirtiendo cupo_minimo(CIG, alpha=0,005, p_U). "
        "No modela retrabajo físico por puerta."
    )
    res_eta["eta_equivalente_cupo_adoptado"] = eta_eq_adoptado
    res_eta["p_u_nominal"] = criterio_nom["p_U"]
    if res_eta["valor_equilibrio_estimado"] is not None:
        eq_eta = res_eta["valor_equilibrio_estimado"]
        cupos_eq = cupos_para_eta(eq_eta)
        res_eta["cupos_equilibrio_esperados"] = cupos_eq
        res_eta["rechazo_equilibrio_pct"] = 100.0 * (1.0 - eq_eta)
        res_eta["sobrecarga_piezas_equivalente_pct"] = 100.0 * (1.0 / eq_eta - 1.0)
        res_eta["equivalencia_estadistica_p_u"] = equivalencia_p_u_desde_cupo(cupos_eq["CIG"])

    return (
        {
            "semilla_critica": semilla_critica,
            "margen_nominal_h": m0,
            "A_T": res_at,
            "CV": res_cv,
            "eta": res_eta,
        },
        res_previas,
    )


def ejecutar_campana(
    *,
    procesos: int,
    checkpoint: Path | None,
    conservar_checkpoint: bool = False,
) -> dict:
    t_inicio = time.perf_counter()
    cache = _cargar_checkpoint(checkpoint) if checkpoint is not None else {}
    reanudada = bool(cache)
    if cache:
        print(
            f"Checkpoint cargado con {len(cache)} trayectorias previas desde {checkpoint}",
            flush=True,
        )

    nucleos = _orden_nucleos_preferidos(procesos) if _kernel is not None else ()
    ctx = multiprocessing.get_context("spawn")
    if nucleos:
        print(f"Usando {len(nucleos)} procesos con afinidad en núcleos {nucleos}", flush=True)
        libres = ctx.Array("b", [1] * len(nucleos))
        initargs = (nucleos, libres, ctx.Lock(), MANTENIMIENTO)
        max_workers = len(nucleos)
    else:
        initargs = (None, None, None, MANTENIMIENTO)
        max_workers = procesos

    with ProcessPoolExecutor(
        max_workers=max_workers,
        mp_context=ctx,
        initializer=_init_worker,
        initargs=initargs,
    ) as pool:
        tareas_a = [
            {
                "bloque": "A",
                "clave": plazo.clave_caso(REPARTO_BASE, s, True, MANTENIMIENTO),
                "reparto": REPARTO_BASE,
                "semilla": s,
                "escenario": piloto.CASO_BASE["id"],
            }
            for s in SEMILLAS_BLOQUE_A
        ]
        print(f"=== Ejecutando Bloque A ({len(tareas_a)}) ===", flush=True)
        casos_a = _ejecutar_lote(pool, tareas_a, cache, checkpoint)

        bloque_a = construir_resumen_bloque_a(casos_a)
        min_a_txt = (
            f"{bloque_a['margen_critico_h']:.2f} h"
            if bloque_a["margen_critico_h"] is not None
            else "COLAPSO"
        )
        print(
            f"Bloque A cerrado: k={bloque_a['incumplimientos']}/{bloque_a['n_semillas']}, "
            f"CP95={bloque_a['cota_inferior_clopper_pearson_95']:.6f}, "
            f"min={min_a_txt} (semilla {bloque_a['semilla_critica']})",
            flush=True,
        )

        # Bloque B: todas las averías mecánicas en las 5 peores semillas del Bloque A.
        peores_a_5 = sorted(
            (
                (
                    float("-inf")
                    if casos_a[plazo.clave_caso(REPARTO_BASE, s, True, MANTENIMIENTO)].get(
                        "margen_h"
                    )
                    is None
                    else casos_a[plazo.clave_caso(REPARTO_BASE, s, True, MANTENIMIENTO)]["margen_h"]
                ),
                s,
            )
            for s in SEMILLAS_BLOQUE_A
        )[:TOP_PEORES_BLOQUE_A]
        semillas_b = [s for _, s in peores_a_5]
        tareas_b = [
            {
                "bloque": "B",
                "clave": plazo.clave_caso(REPARTO_CONTRASTE, s, True, MANTENIMIENTO),
                "reparto": REPARTO_CONTRASTE,
                "semilla": s,
                "escenario": piloto.CASO_BASE["id"],
            }
            for s in semillas_b
        ]
        semilla_critica = bloque_a["semilla_critica"]
        fila_critica = casos_a[plazo.clave_caso(REPARTO_BASE, semilla_critica, True, MANTENIMIENTO)]
        if fila_critica.get("margen_h") is not None:
            print(
                f"=== Ejecutando Bloque B ({len(tareas_b)}) + Rejilla Bloque C (semilla crítica {semilla_critica}) ===",
                flush=True,
            )
            equilibrios_c, casos_b = _buscar_equilibrios_bloque_c(
                pool,
                semilla_critica,
                fila_critica,
                cache,
                checkpoint,
                tareas_previas=tareas_b,
            )
            barrido_mttr4h = ejecutar_barrido_mttr_4h(pool, semilla_critica, cache, checkpoint)
        else:
            print(
                f"=== Ejecutando Bloque B ({len(tareas_b)}); Bloque C omitido por colapso en Bloque A ===",
                flush=True,
            )
            casos_b = _ejecutar_lote(pool, tareas_b, cache, checkpoint)
            equilibrios_c = None
            barrido_mttr4h = None

        print("=== Ejecutando Bloque E (averías largas: A996_largas) ===", flush=True)
        tareas_e = [
            {**t, "bloque": "E", "escenario": piloto.CASO_AVERIAS_LARGAS["id"]} for t in tareas_a
        ]
        casos_e = _ejecutar_lote(pool, tareas_e, cache, checkpoint)

        print("=== Ejecutando Bloque D (planta peor: A980_ZF) ===", flush=True)
        tareas_d = [{**t, "bloque": "D", "escenario": piloto.CASO_EXIGENTE["id"]} for t in tareas_a]
        casos_d = _ejecutar_lote(pool, tareas_d, cache, checkpoint)

    contraste = {}
    for s in semillas_b:
        base = casos_a[plazo.clave_caso(REPARTO_BASE, s, True, MANTENIMIENTO)]
        clave = plazo.clave_caso(REPARTO_CONTRASTE, s, True, MANTENIMIENTO)
        fila = casos_b[clave]
        m_base, m_fila = base.get("margen_h"), fila.get("margen_h")
        contraste[clave] = {
            "semilla": s,
            "margen_base_h": m_base,
            "delta_menos_base_h": (None if m_base is None or m_fila is None else m_fila - m_base),
            **{
                k: fila.get(k)
                for k in (
                    "margen_h",
                    "cumple",
                    "deficit_liberadas",
                    "espera_alm_ent_max",
                    "cabe_culata_alm_ent",
                    "cola_cul02_max",
                )
            },
        }

    bloque_b = {
        "incluido_en_cotas_bloque_a": False,
        "reparto_mec": REPARTO_CONTRASTE,
        "contraste_reparto_peores_a": contraste,
    }

    bloque_c = {
        "referencias_estres_estructural": _referencias_estres_estructural(),
        "valores_equilibrio_semilla_critica": equilibrios_c,
        "barrido_mttr_4h": barrido_mttr4h,
    }

    decision = evaluar_regla_decision(bloque_a, bloque_b)
    alm_ent_adoptado = _configuracion_alm_ent_adoptada()
    duracion_sesion_s = time.perf_counter() - t_inicio
    suma_duracion_s = sum(float(v.get("duracion_s", 0.0)) for v in cache.values())
    limitaciones = [
        "Las bajas de los relevistas solo cuentan cuando tendrían que ocupar un puesto.",
        "La tasa de rechazo es común a todas las puertas; el retrabajo repite la misma en cada una.",
        "Validación física en laboratorio o planta fuera del alcance del TFG.",
        (
            f"Leyes de avería lognormales (A_T = {100 * A_T_NOMINAL:g} %, "
            f"MTTR = {MTTR_NOMINAL_S / 60:g} min, sigma = {SIGMA_NOMINAL:g}), "
            f"CV = {CV_NOMINAL:g} y tasa de rechazo común (eta = {ETA_NOMINAL:.4f}) "
            "son hipótesis sin dato de planta."
        ),
        "No se han incluido bajas de calidad, manutención ni coordinación en el caudal simulado.",
        "Los valores de equilibrio del Bloque C caracterizan únicamente la semilla crítica del Bloque A, no la fiabilidad al 95 %.",
        (
            f"La espera en ALM-ENT no bloquea la admisión en el motor; su suficiencia en la planta adoptada ({alm_ent_adoptado['huecos_preformas']} huecos, niveles "
            f"{'/'.join(str(alm_ent_adoptado['niveles_adoptados'][f]) for f in ('culata', 'tapa', 'cigüeñal'))}) "
            "se comprueba aparte en el balance dinámico de reposición."
        ),
    ]

    resultado = {
        "meta": {
            "script": "scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py",
            "huella_planta": planta.huella(),
            "huella_config": huella_configuracion(MANTENIMIENTO),
            "version_metricas": VERSION_METRICAS,
            "regimen_pausas": "cobertura_continua",
            "cadencia_pz_h": diseno.CADENCIA,
            "mantenimiento": MANTENIMIENTO,
            "disponibilidad": A_T_NOMINAL,
            "reparto_mec": REPARTO_BASE,
            "escenario_bajas": plazo.ESCENARIOS[MANTENIMIENTO],
            "dotacion": diseno.DOTACION,
            "cupos_liberadas_nominal": ajuste.criterio_riesgo()["cupos_liberadas"],
            "horas_anuales": ajuste.HORAS,
            "alm_ent": plazo.espacio(),
            "alm_ent_adoptado": alm_ent_adoptado,
            "procesos": max_workers,
            "nucleos_usados": list(nucleos),
            "duracion_ultima_sesion_s": duracion_sesion_s,
            "suma_duracion_simulaciones_s": suma_duracion_s,
            "total_trayectorias": len(cache),
            "reanudada_desde_checkpoint": reanudada,
            "declaracion_alcance": (
                "Fiabilidad del modelo bajo operación nominal e hipótesis declaradas; "
                "no representa probabilidad física de cumplimiento anual en planta."
            ),
            "limitaciones_explicitas": limitaciones,
        },
        "bloque_a_nominal_59": bloque_a,
        "bloque_b_diagnostico_cola": bloque_b,
        "bloque_c_robustez_y_equilibrio": bloque_c,
        "bloque_averias_largas_59": resumir_bloque_escenario(casos_e, piloto.CASO_AVERIAS_LARGAS),
        "bloque_d_caso_exigente": resumir_bloque_d(casos_d),
        "decision_predeclarada": decision,
    }
    destino = DESTINO if MANTENIMIENTO == "cov4" else DESTINO_COV3
    datos.save(destino, resultado, ensure_ascii=False, indent=2)
    verificado = datos.load(destino, pointer="/decision_predeclarada")
    if verificado != decision:
        raise RuntimeError("Error verificando escritura en SQLite")
    if checkpoint is not None and not conservar_checkpoint and checkpoint.is_file():
        checkpoint.unlink()
    print(
        f"Registrado {destino}: decision={decision['regla_predeclarada']}, "
        f"k={bloque_a['incumplimientos']}/{bloque_a['n_semillas']}, "
        f"CP95={bloque_a['cota_inferior_clopper_pearson_95']:.6f}, "
        f"min={min_a_txt}, duracion_sesion={duracion_sesion_s / 60:.1f} min",
        flush=True,
    )
    return resultado


def ejecutar_nivel0() -> dict:
    """Comprobación rápida de extremo a extremo con escritura temporal y limpieza."""
    res = _simular_tarea_worker(
        {
            "bloque": "NIVEL0",
            "clave": "nivel0_s20263001",
            "reparto": REPARTO_BASE,
            "semilla": SEMILLA_INICIAL,
            "nivel0": True,
        }
    )
    fila = res["fila"]
    if fila["regimen_pausas"] != "cobertura_continua":
        raise RuntimeError(f"Régimen inesperado en nivel0: {fila['regimen_pausas']}")
    informe = {
        "nivel0": True,
        "fila": fila,
        "clopper_pearson_0_59": clopper_pearson_inferior(0, 59),
        "cupos_eta_nominal": cupos_para_eta(ETA_NOMINAL),
    }
    datos.save(DESTINO_NIVEL0, informe, ensure_ascii=False, indent=2)
    assert datos.load(DESTINO_NIVEL0) == informe
    datos.unlink(DESTINO_NIVEL0)
    print(
        f"Nivel 0 OK: regimen={fila['regimen_pausas']}, margen_h={fila['margen_h']:.2f}, "
        f"dur={fila['duracion_s']:.2f}s",
        flush=True,
    )
    return informe


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true", help="prueba rápida de extremo a extremo")
    parser.add_argument("--mantenimiento", choices=sorted(plazo.ESCENARIOS), default="cov4")
    parser.add_argument("--procesos", type=int, default=8, help="número de procesos en paralelo")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="archivo JSONL temporal para reanudar si se interrumpe",
    )
    parser.add_argument("--conservar-checkpoint", action="store_true")
    parser.add_argument(
        "--sensibilidad-mttr-4h",
        action="store_true",
        help="ejecuta solo el barrido MTTR=4 h sobre la semilla crítica guardada y actualiza Bloque C",
    )
    args = parser.parse_args()
    if args.procesos < 1:
        parser.error("--procesos debe ser >= 1")
    global MANTENIMIENTO
    MANTENIMIENTO = args.mantenimiento
    if args.nivel0:
        ejecutar_nivel0()
    elif args.sensibilidad_mttr_4h:
        destino = DESTINO if MANTENIMIENTO == "cov4" else DESTINO_COV3
        registro = datos.load(destino)
        semilla_critica = int(registro["bloque_a_nominal_59"]["semilla_critica"])
        nucleos = _orden_nucleos_preferidos(min(args.procesos, len(BARRIDO_MTTR_4H_AT)))
        contexto = multiprocessing.get_context("spawn")
        afinidad = (
            (nucleos, contexto.Array("b", [1] * len(nucleos)), contexto.Lock())
            if nucleos
            else (None, None, None)
        )
        with ProcessPoolExecutor(
            max_workers=len(nucleos) or min(args.procesos, len(BARRIDO_MTTR_4H_AT)),
            mp_context=contexto,
            initializer=_init_worker,
            initargs=(*afinidad, MANTENIMIENTO),
        ) as pool:
            barrido = ejecutar_barrido_mttr_4h(pool, semilla_critica, {}, None)
        registro["bloque_c_robustez_y_equilibrio"]["barrido_mttr_4h"] = barrido
        datos.save(destino, registro, ensure_ascii=False, indent=2)
        print(json.dumps(barrido, ensure_ascii=False, indent=2), flush=True)
    else:
        ejecutar_campana(
            procesos=args.procesos,
            checkpoint=args.checkpoint,
            conservar_checkpoint=args.conservar_checkpoint,
        )


if __name__ == "__main__":
    main()
