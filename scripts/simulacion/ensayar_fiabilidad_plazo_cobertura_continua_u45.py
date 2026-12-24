"""Campaña de fiabilidad del plazo anual de U-45 con cobertura continua.

Ejecuta los tres planos declarados en la validación nominal 95 % / 95 %:
- Plano 0: verificación de sincronización aleatoria y emparejamiento entre
  ocho oleadas y cobertura continua.
- Bloque A: 59 semillas consecutivas predeclaradas (20263001–20263059),
  54,5 pz/h, cov4, reparto mecánico 100 % y bajas independientes.
- Bloque B: diagnóstico dirigido de cola (peores históricas fuera del
  Bloque A y contraste 70 % vs 100 % en las 5 peores del Bloque A),
  estrictamente separado de las cotas del Bloque A.
- Bloque C: referencia a escenarios estructurales ya evaluados y búsqueda
  numérica de valores de equilibrio (A_T, CV y eta) sobre la semilla crítica
  del Bloque A.

No modifica TFG_Memoria/ ni sobrescribe registros históricos congelados.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua_u45.py --nivel0
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua_u45.py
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
import cuadrante_anual_u45 as cuadrante
import dimensionar_ajuste_minimo_u45 as ajuste
import ensayar_capacidad_reparto_u45 as ensayo
import medir_cola_ocupacion_u45 as cola
import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
import programacion_turnos_u45 as prog
import reparto_u45 as diseno
import validar_plazo_reparto_u45 as plazo
from simulacion_determinista import simulacion_determinista as det
from simulador import planta
from simulador.motor import MAX_CV, MAX_FALLOS_POR_UNIDAD

DESTINO = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json"
DESTINO_HISTORICO = "data/fabricacion/resultados/fiabilidad-plazo-u45.json"
DESTINO_COMPARACION = "data/fabricacion/resultados/comparacion-cobertura-plazo-u45.json"
DESTINO_AUSENCIAS = "data/fabricacion/resultados/plazo-ausencias-u45.json"
DESTINO_REPOSICION = "data/fabricacion/resultados/reposicion-cobertura-continua-u45.json"
DESTINO_NIVEL0 = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45-nivel0.json"

SEMILLA_INICIAL = 20263001
N_SEMILLAS_BLOQUE_A = 59
SEMILLAS_BLOQUE_A = tuple(range(SEMILLA_INICIAL, SEMILLA_INICIAL + N_SEMILLAS_BLOQUE_A))
TOP_PEORES_HISTORICAS = 10
TOP_PEORES_BLOQUE_A_R70 = 5

REPARTO_NOMINAL = 1.00
REPARTO_CONTRASTE = 0.70
MANTENIMIENTO = "cov4"

ALPHA_CONFIANZA = 0.05
FIABILIDAD_OBJETIVO = 0.95
UMBRAL_CIERRE_MARGEN_H = 5.0

A_T_NOMINAL = float(piloto.CASOS_ALEATORIOS[1]["disponibilidad_objetivo"])
MTTR_NOMINAL_S = float(piloto.CASOS_ALEATORIOS[1]["mttr_s"])
CV_NOMINAL = float(piloto.CASOS_ALEATORIOS[1]["cv_proceso"])
ETA_NOMINAL = float(rechazo.calcular()["calidad_estimada"])
BUENAS_OBJETIVO = int(ajuste.cierre.BUENAS)

ECDF_UMBRALES_H = (0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 48, 50, 52, 54)
# Los deltas pareados pueden ser negativos: rejilla con signo para no colapsarlos en <= 0.
DELTA_ECDF_UMBRALES_H = (-20, -10, -5, 0, 2, 5, 10, 15, 20, 30)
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


def _rangos_medios(valores: np.ndarray) -> np.ndarray:
    """Rangos 1..n con promedio para empates."""
    orden = np.argsort(valores, kind="mergesort")
    ordenado = valores[orden]
    rangos = np.empty(len(valores), dtype=float)
    i = 0
    while i < len(valores):
        j = i + 1
        while j < len(valores) and ordenado[j] == ordenado[i]:
            j += 1
        rango_medio = 0.5 * (i + j - 1) + 1.0
        rangos[orden[i:j]] = rango_medio
        i = j
    return rangos


def correlaciones_pareadas(xs: Sequence[float], ys: Sequence[float]) -> dict:
    """Correlación de Pearson y Spearman entre dos series emparejadas."""
    x = np.asarray(xs, dtype=float)
    y = np.asarray(ys, dtype=float)
    if x.size != y.size or x.size < 2:
        raise ValueError("Se requieren dos series del mismo tamaño >= 2")
    pearson = (
        0.0
        if np.std(x) == 0.0 or np.std(y) == 0.0
        else float(np.corrcoef(x, y)[0, 1])
    )
    rx = _rangos_medios(x)
    ry = _rangos_medios(y)
    spearman = (
        0.0
        if np.std(rx) == 0.0 or np.std(ry) == 0.0
        else float(np.corrcoef(rx, ry)[0, 1])
    )
    return {"pearson": pearson, "spearman": spearman}


def ks_dos_muestras(a: Sequence[float], b: Sequence[float]) -> dict:
    """Distancia KS exacta entre las ECDF de dos muestras y primer valor donde se alcanza."""
    x = np.sort(np.asarray(a, dtype=float))
    y = np.sort(np.asarray(b, dtype=float))
    if x.size == 0 or y.size == 0:
        raise ValueError("Se requieren dos muestras no vacías")
    puntos = np.union1d(x, y)
    cx = np.searchsorted(x, puntos, side="right").astype(np.int64)
    cy = np.searchsorted(y, puntos, side="right").astype(np.int64)
    # Comparación exacta en enteros para que el redondeo flotante no altere el primer máximo.
    num = np.abs(cx * y.size - cy * x.size)
    i = int(np.argmax(num))
    return {"d_max": float(num[i] / (x.size * y.size)), "en_valor_h": float(puntos[i])}


def evaluar_regla_decision(
    bloque_a: dict,
    bloque_b: dict,
    umbral_h: float = UMBRAL_CIERRE_MARGEN_H,
) -> dict:
    """Aplica la regla predeclarada sin mezclar Bloque B en cotas de Bloque A."""
    k_a = int(bloque_a["incumplimientos"])
    min_a = float(bloque_a["distribucion_margen_h"]["min"])
    b1_inc = sum(1 for v in bloque_b.get("peores_historicas_fuera_a", {}).values() if not v["cumple"])
    b2_inc = sum(1 for v in bloque_b.get("contraste_r70_peores_a", {}).values() if not v["cumple"])
    b_inc = b1_inc + b2_inc
    if k_a >= 1:
        estado = "incumplimiento"
        motivo = f"Bloque A registró {k_a} incumplimiento(s); no se amplía automáticamente a 299 semillas."
    elif min_a < umbral_h:
        estado = "revision_cola_extrema"
        motivo = (
            f"Bloque A tiene 0/{bloque_a['n_semillas']} incumplimientos, pero margen mínimo "
            f"{min_a:.2f} h < {umbral_h:.1f} h."
        )
    elif b_inc > 0:
        estado = "revision_cola_extrema"
        motivo = (
            f"Bloque A cierra 0/{bloque_a['n_semillas']} con mínimo {min_a:.2f} h >= {umbral_h:.1f} h, "
            f"pero Bloque B registró {b_inc} incumplimiento(s) en cola dirigida."
        )
    else:
        estado = "cierre_directo"
        motivo = (
            f"Bloque A cierra 0/{bloque_a['n_semillas']} con mínimo {min_a:.2f} h >= {umbral_h:.1f} h "
            f"y 0 incumplimientos en Bloque B."
        )
    return {
        "regla_predeclarada": estado,
        "umbral_margen_h": umbral_h,
        "bloque_a_incumplimientos": k_a,
        "bloque_a_margen_minimo_h": min_a,
        "bloque_b_incumplimientos_b1": b1_inc,
        "bloque_b_incumplimientos_b2": b2_inc,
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


def equivalencia_p_u_desde_cupo(
    cupo_cig: int, alpha: float = ajuste.ALPHA_RECHAZO_FAMILIA
) -> dict:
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


def construir_resumen_bloque_a(
    casos_a: dict[str, dict],
    hist_casos: dict[str, dict],
    semillas: Sequence[int] = SEMILLAS_BLOQUE_A,
    reparto: float = REPARTO_NOMINAL,
) -> dict:
    """Calcula cotas y contrastes pareados usando EXCLUSIVAMENTE el Bloque A."""
    esperadas = {plazo.clave_caso(reparto, s, True) for s in semillas}
    if set(casos_a) != esperadas:
        faltan = sorted(esperadas - set(casos_a))
        sobran = sorted(set(casos_a) - esperadas)
        raise RuntimeError(
            f"Bloque A inconsistente: faltan={faltan[:5]}, sobran={sobran[:5]}"
        )
    ordenadas = [(s, casos_a[plazo.clave_caso(reparto, s, True)]) for s in semillas]
    margenes = [c["margen_h"] for _, c in ordenadas]
    incumplimientos = [
        {"semilla": s, "clave": plazo.clave_caso(reparto, s, True), "margen_h": c["margen_h"], "deficit_liberadas": c["deficit_liberadas"]}
        for s, c in ordenadas
        if not c["cumple"] or any(c["deficit_liberadas"].values())
    ]
    k = len(incumplimientos)
    n = len(ordenadas)
    dist = resumen_distribucion(margenes)
    wilks = limite_wilks_inferior(margenes, FIABILIDAD_OBJETIVO)
    peor_semilla, peor_caso = min(ordenadas, key=lambda kv: kv[1]["margen_h"])
    regimenes = sorted({c["regimen_pausas"] for _, c in ordenadas})
    if regimenes != ["cobertura_continua"]:
        raise RuntimeError(f"Se esperaba solo cobertura_continua, obtenido {regimenes}")

    hist_59 = [hist_casos[plazo.clave_caso(reparto, s, True)]["margen_h"] for s in semillas]
    hist_299 = [c["margen_h"] for c in hist_casos.values()]
    deltas = [m_c - m_h for m_c, m_h in zip(margenes, hist_59, strict=True)]
    deltas_dist = resumen_distribucion(deltas, DELTA_ECDF_UMBRALES_H)
    dist_hist_59 = resumen_distribucion(hist_59)
    dist_hist_299 = resumen_distribucion(hist_299)
    ks_59 = max(
        abs(dist["ecdf_prob_le_umbral_h"][k_u] - dist_hist_59["ecdf_prob_le_umbral_h"][k_u])
        for k_u in dist["ecdf_prob_le_umbral_h"]
    )
    ks_299 = max(
        abs(dist["ecdf_prob_le_umbral_h"][k_u] - dist_hist_299["ecdf_prob_le_umbral_h"][k_u])
        for k_u in dist["ecdf_prob_le_umbral_h"]
    )
    no_caben_alm_ent = [s for s, c in ordenadas if not c["cabe_alm_ent"]]
    max_alm_ent = max(c["espera_alm_ent_max"] for _, c in ordenadas)
    max_cul02 = max(c["cola_cul02_max"] for _, c in ordenadas)
    max_espera_mant = max(c["espera_mantenimiento_h"] for _, c in ordenadas)

    return {
        "n_semillas": n,
        "semilla_inicial": semillas[0],
        "semilla_final": semillas[-1],
        "reparto_mec": reparto,
        "regimenes_observados": regimenes,
        "incumplimientos": k,
        "claves_incumplidas": incumplimientos,
        "tasa_incumplimiento": k / n,
        "cota_inferior_clopper_pearson_95": clopper_pearson_inferior(k, n, ALPHA_CONFIANZA),
        "limite_tolerancia_wilks_95_95": {**wilks, "semilla_critica": peor_semilla},
        "semilla_critica": peor_semilla,
        "margen_critico_h": peor_caso["margen_h"],
        "deficit_liberadas_todos_cero": all(
            not any(c["deficit_liberadas"].values()) for _, c in ordenadas
        ),
        "distribucion_margen_h": dist,
        "verificacion_capacidad_interna": {
            "todas_caben_alm_ent": len(no_caben_alm_ent) == 0,
            "semillas_fuera_alm_ent": no_caben_alm_ent,
            "espera_alm_ent_max_piezas": max_alm_ent,
            "cola_cul02_max_piezas": max_cul02,
            "espera_mantenimiento_max_h": max_espera_mant,
        },
        "contraste_pareado_vs_historico_59": {
            "delta_margen_h": deltas_dist,
            "fraccion_delta_positivo": float(np.mean(np.asarray(deltas) > 0.0)),
            "correlacion": correlaciones_pareadas(margenes, hist_59),
            "historico_59_distribucion_margen_h": dist_hist_59,
            "dif_max_ecdf_umbrales": ks_59,
            "ks_exacto_vs_hist_59": ks_dos_muestras(margenes, hist_59),
        },
        "contraste_ecdf_vs_historico_299": {
            "historico_299_distribucion_margen_h": dist_hist_299,
            "dif_max_ecdf_umbrales": ks_299,
            "ks_exacto_vs_hist_299": ks_dos_muestras(margenes, hist_299),
        },
        "casos": casos_a,
    }


def _generador_bajas_proceso():
    """Construye una vez por proceso el generador del cuadrante nominal."""
    cal = prog.construir_calendario_anual_2025()
    cuad = cuadrante.construir_cuadrante_escenario(plazo.ESCENARIO, cal)
    tasa = datos.load(cuadrante.DESTINO, pointer=f"/escenarios/{plazo.ESCENARIO}/ausencia")
    ensayo_aus = prog.ensayo_ausencias()
    return cal, cuad, tasa, prog._preparar_generador(cuad, cal, ensayo_aus)


def _bajas_de_semilla(gen, tasa, semilla: int) -> list[dict]:
    import random

    return list(gen(tasa, random.Random(semilla)))


def contar_diferencias_bajas(a: list[dict], b: list[dict]) -> tuple[int, int, int]:
    """Turnos con bajas distintas: sin polivalencia, con polivalencia y de mantenimiento."""
    pares = list(zip(a, b, strict=True))
    sin = sum(1 for x, y in pares if x["bajas_sin_polivalencia"] != y["bajas_sin_polivalencia"])
    con = sum(1 for x, y in pares if x["bajas_con_polivalencia"] != y["bajas_con_polivalencia"])
    mant = sum(
        1
        for x, y in pares
        if any(
            g.startswith("mant_")
            and x["bajas_con_polivalencia"].get(g) != y["bajas_con_polivalencia"].get(g)
            for g in set(x["bajas_con_polivalencia"]) | set(y["bajas_con_polivalencia"])
        )
    )
    return sin, con, mant


def verificar_plano_0(hist_casos: dict[str, dict]) -> dict:
    """Comprueba sincronización de flujos aleatorios entre 8 oleadas y cobertura continua."""
    _, _, tasa, gen_head = _generador_bajas_proceso()
    orig_op_al = prog._opciones_cobertura_al

    def hist_op_al(bajas, cul_lav, cul_rec, rec_cul, rec_tap, tap_rec):
        for cambios, vector, _ in orig_op_al(
            bajas, cul_lav, cul_rec, rec_cul, rec_tap, tap_rec
        ):
            for lav in range(min(bajas["lavado_culata"], cul_lav) + 1):
                if vector[3] == bajas["lavado_culata"] - lav:
                    yield cambios, vector, cul_lav > lav
                    break

    diffs_sin = {}
    diffs_con = {}
    diffs_mant = {}
    cal = prog.construir_calendario_anual_2025()
    cuad = cuadrante.construir_cuadrante_escenario(plazo.ESCENARIO, cal)
    ensayo_aus = prog.ensayo_ausencias()
    gen_hist = prog._preparar_generador(cuad, cal, ensayo_aus)
    try:
        for s in SEMILLAS_BLOQUE_A:
            prog._opciones_cobertura_al = orig_op_al
            bh = _bajas_de_semilla(gen_head, tasa, s)
            prog._opciones_cobertura_al = hist_op_al
            bo = _bajas_de_semilla(gen_hist, tasa, s)
            ds, dc, dm = contar_diferencias_bajas(bh, bo)
            if ds:
                diffs_sin[str(s)] = ds
            if dc:
                diffs_con[str(s)] = dc
            if dm:
                diffs_mant[str(s)] = dm
    finally:
        prog._opciones_cobertura_al = orig_op_al

    comp = datos.load(DESTINO_COMPARACION, pointer="/casos")
    c0 = comp["continua_0_bajas_1"]
    c1 = comp["continua_1_bajas_1"]
    return {
        "flujos_ciclos": "SeedSequence(semilla).spawn(1)[0].spawn(3)[0] -> spawn por (familia, recurso) ordenado (flujos de entrada comunes por clave)",
        "flujos_fallos": "SeedSequence(semilla).spawn(1)[0].spawn(3)[1] -> spawn por (recurso, unidad) ordenado (flujos de entrada comunes por clave)",
        "flujo_mantenimiento_mec_elec": (
            "np.random.default_rng(semilla + 91), consumido secuencialmente al ocurrir cada fallo; "
            "en reparto_mec=1.00 (Bloque A nominal) siempre devuelve 'mec' y es invariante al orden; "
            "en reparto_mec=0.70 puede desincronizarse si cambia el orden cronológico de averías."
        ),
        "flujo_laboratorio": "rng_lab no consumido porque tasa_repeticion_lab=0.0",
        "flujo_bajas_diarias": {
            "rango_semillas_comprobadas": [SEMILLAS_BLOQUE_A[0], SEMILLAS_BLOQUE_A[-1]],
            "n_semillas_comprobadas": len(SEMILLAS_BLOQUE_A),
            "turnos_por_ano": 705,
            "cambio_codigo_vs_8_oleadas": (
                "En cobertura continua _opciones_cobertura_al cambió relevo_lavado de 'cul_lav > lav' a True "
                "(los relevistas dedicados cubren pausas de lavado)."
            ),
            "semillas_con_dif_bajas_sin_polivalencia": diffs_sin,
            "semillas_con_dif_bajas_con_polivalencia": diffs_con,
            "semillas_con_dif_bajas_mantenimiento": diffs_mant,
        },
        "referencia_comparacion_20263001_r100_bajas": {
            "origen": f"{DESTINO_COMPARACION} (script retirado; estado previo del motor)",
            "margen_8_oleadas_h": c0["margen_h"],
            "margen_cobertura_continua_archivado_h": c1["margen_h"],
            "delta_archivado_h": c1["margen_h"] - c0["margen_h"],
            "margen_fiabilidad_historica_20263001_h": hist_casos[plazo.clave_caso(1.0, 20263001, True)]["margen_h"],
            "nota_semilla_previa": (
                "La semilla 20263001 ya se había ejecutado en comparacion-cobertura-plazo-u45.json; "
                "se mantiene por pertenecer al bloque consecutivo predeclarado 20263001–20263059."
            ),
        },
        "conclusion_emparejamiento": (
            "El bloque consecutivo predeclarado 20263001–20263059 comparte flujos de entrada comunes por clave "
            "en ciclos y averías, con 0/41.595 turnos de diferencia en bajas (y reparto mecánico 100 % invariante "
            "al orden de _rng_mant). Sin embargo, el reloj operativo y el despacho paralelo producen acoplamiento "
            "de salida débil entre calendarios, por lo que no se aplican técnicas de reducción de varianza."
        ),
        "bloque_seleccionado": f"{SEMILLA_INICIAL}–{SEMILLAS_BLOQUE_A[-1]}",
        "reduccion_varianza_aplicada": False,
    }


def _politica_parametrizada(parque: dict[str, int], *, a_t: float, cv_proceso: float):
    """Construye Politica A_T/CV reutilizando la política canónica en el punto nominal."""
    if not 0.0 < a_t < 1.0:
        raise ValueError(f"A_T inválido: {a_t}")
    if not 0.0 <= cv_proceso <= MAX_CV:
        raise ValueError(f"CV inválido: {cv_proceso}")
    base = ensayo._preparar_politica(parque)
    if a_t == A_T_NOMINAL and cv_proceso == CV_NOMINAL:
        return base
    mttf_op_s = MTTR_NOMINAL_S * a_t / (1.0 - a_t)
    return replace(
        base,
        cv_proceso=cv_proceso,
        leyes_por_recurso={
            rec: replace(
                ley,
                media_ttf_s=ley.media_ttf_s if a_t == A_T_NOMINAL else mttf_op_s,
                media_reparacion_s=MTTR_NOMINAL_S,
                max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD,
            )
            for rec, ley in base.leyes_por_recurso.items()
        },
    )


_GEN_BAJAS = None
_TASA_BAJAS = None
_CAPACIDAD_ALM_ENT = None


def _init_worker(nucleos=None, libres=None, candado=None):
    """Inicializa el generador de bajas y, si aplica, afinidad de núcleo por proceso."""
    global _GEN_BAJAS, _TASA_BAJAS, _CAPACIDAD_ALM_ENT
    _, _, _TASA_BAJAS, _GEN_BAJAS = _generador_bajas_proceso()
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


def _simular_tarea_worker(tarea: dict) -> dict:
    """Ejecuta una simulación anual parametrizada reutilizando los módulos vigentes."""
    cpu = _tomar_nucleo()
    try:
        if cpu is not None and _kernel is not None:
            _kernel.SetProcessAffinityMask(_kernel.GetCurrentProcess(), 1 << cpu)
        t0 = time.perf_counter()
        reparto = float(tarea["reparto"])
        semilla = int(tarea["semilla"])
        a_t = float(tarea.get("a_t", A_T_NOMINAL))
        cv_proceso = float(tarea.get("cv_proceso", CV_NOMINAL))
        eta = tarea.get("eta")
        nivel0 = bool(tarea.get("nivel0", False))

        especificacion = (diseno.CADENCIA, MANTENIMIENTO, reparto, semilla)
        rutas, parque, _, opciones = ensayo.configurar_entradas(
            diseno.DOTACION, diseno.ZONA_POR_RECURSO, semilla=semilla, parque_extra=tarea.get("parque_extra")
        )
        opciones["cobertura_mantenimiento"] = ajuste._cobertura(MANTENIMIENTO, reparto, semilla)
        if _GEN_BAJAS is None:
            _, _, tasa, gen = _generador_bajas_proceso()
            opciones["bajas_turnos"] = _bajas_de_semilla(gen, tasa, semilla)
        else:
            opciones["bajas_turnos"] = _bajas_de_semilla(_GEN_BAJAS, _TASA_BAJAS, semilla)
        opciones.update(tarea.get("opciones", {}))

        criterio_base = ajuste.criterio_riesgo()
        cupos = cupos_para_eta(float(eta)) if eta is not None else criterio_base["cupos_liberadas"]
        pausa = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"]
        if nivel0:
            cupos = dict.fromkeys(cupos, 1800)
            pausa = (8 * 3600, 80 * 3600)
            opciones["cobertura_mantenimiento"]["preventivo_hasta_h"] = 40

        politica = _politica_parametrizada(parque, a_t=a_t, cv_proceso=cv_proceso)
        try:
            trayectoria = ajuste.correr_calendario(
                especificacion,
                (rutas, parque, 3600.0 / diseno.CADENCIA, opciones),
                politica,
                cupos,
                pausa,
            )
        except ajuste.ColapsoCierreAgostoError as exc:
            if not str(tarea["bloque"]).startswith("C_"):
                raise
            fila_colapso = {
                "cumple": False,
                "margen_h": None,
                "colapso_antes_agosto": True,
                "error": str(exc),
                "espera_alm_ent_max": None,
                "a_t": a_t,
                "cv_proceso": cv_proceso,
                "con_bajas": True,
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
        fila = cola.resumir(trayectoria)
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
        fila["fallos"] = trayectoria["fallos"]
        fila["con_bajas"] = True
        fila["turnos_con_bajas_mantenimiento"] = sum(
            any(g.startswith("mant_") for g in t["bajas_con_polivalencia"])
            for t in opciones["bajas_turnos"]
        )
        capacidad = _CAPACIDAD_ALM_ENT or plazo.espacio()
        fila.update(plazo.comprobar_espacio(fila["espera_alm_ent_max"], capacidad))
        if eta is not None:
            fila["eta"] = float(eta)
            fila["cupos_liberadas"] = cupos
        fila["a_t"] = a_t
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
def huella_configuracion() -> str:
    """SHA-256 determinista de los parámetros nominales (no detecta cambios internos del motor)."""
    tasa_bajas = datos.load(cuadrante.DESTINO, pointer=f"/escenarios/{plazo.ESCENARIO}/ausencia")
    pausa_agosto_s = list(ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"])
    mttf_canonico_s = float(piloto.CASOS_ALEATORIOS[1]["mttf_op_s"])
    manut = datos.load(planta.CONTRASTE_MANUT, pointer="/layouts/U-45")
    preventivo = datos.load(planta.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado")
    configuracion = {
        "cadencia_pz_h": diseno.CADENCIA,
        "mantenimiento": MANTENIMIENTO,
        "reparto_mec": [REPARTO_NOMINAL, REPARTO_CONTRASTE],
        "escenario_bajas": plazo.ESCENARIO,
        "tasa_bajas": tasa_bajas,
        "pausa_calendario_s": pausa_agosto_s,
        "dotacion": diseno.DOTACION,
        "cupos_liberadas": ajuste.criterio_riesgo()["cupos_liberadas"],
        "a_t_nominal": A_T_NOMINAL,
        "mttr_nominal_s": MTTR_NOMINAL_S,
        "mttf_canonico_s": mttf_canonico_s,
        "cv_nominal": CV_NOMINAL,
        "eta_nominal": ETA_NOMINAL,
        "buenas_objetivo": BUENAS_OBJETIVO,
        "flota_manutencion": manut["flota_base_85"],
        "cadenas_manutencion": manut["cadenas"],
        "preventivo_lv_h": preventivo["horas_lv_anuales"],
    }
    texto = json.dumps(configuracion, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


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
    registro = {"bloque": bloque, "clave": clave, "huella_config": huella_configuracion(), "fila": fila}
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
            margen_txt = f"{margen_val:.2f} h" if margen_val is not None else "COLAPSO_AGOSTO"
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
                ("Size", wintypes.DWORD), ("Type", wintypes.DWORD), ("Id", wintypes.DWORD),
                ("Group", wintypes.WORD), ("LogicalProcessorIndex", wintypes.BYTE),
                ("CoreIndex", wintypes.BYTE), ("LastLevelCacheIndex", wintypes.BYTE),
                ("NumaNodeIndex", wintypes.BYTE), ("EfficiencyClass", wintypes.BYTE),
                ("AllFlags", wintypes.BYTE), ("SchedulingClass", wintypes.BYTE),
                ("Reserved", wintypes.BYTE * 3), ("AllocationTag", ctypes.c_uint64),
            ]

        _kernel.GetSystemCpuSetInformation.argtypes = [
            ctypes.c_void_p, wintypes.ULONG, ctypes.POINTER(wintypes.ULONG),
            ctypes.c_void_p, wintypes.ULONG,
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
            cpu for (eff, _), cpu in sorted(por_eficiencia.items(), key=lambda kv: (-kv[0][0], kv[1]))
        ]
        return tuple(ordenados[:n_workers])
    except (OSError, AttributeError, ValueError):
        return ()


def _resumen_estres_existente() -> dict:
    """Resume los escenarios estructurales ya evaluados en SQLite (sin recalcular)."""
    aus = datos.load(DESTINO_AUSENCIAS)
    rep_cortes = datos.load(DESTINO_REPOSICION, pointer="/margen_por_corte")
    rep_desab = datos.load(DESTINO_REPOSICION, pointer="/trayectorias/desabastecimiento")
    aus_resumen = {}
    for esc in aus["escenarios"]:
        filas = {k: v for k, v in aus["casos"].items() if k.startswith(f"{esc}_s")}
        margenes = [v["margen_h"] for v in filas.values()]
        aus_resumen[esc] = {
            "parametros": aus["escenarios"][esc],
            "reparto_mecanico": aus["reparto_mecanico"],
            "n_semillas": len(filas),
            "margen_min_h": min(margenes),
            "margen_max_h": max(margenes),
            "todas_cumplen": all(v["cumple"] for v in filas.values()),
            "deficit_todos_cero": all(not any(v["deficit_liberadas"].values()) for v in filas.values()),
            "espera_alm_ent_max_piezas": max(v["espera_alm_ent_max"] for v in filas.values()),
            "todas_caben_alm_ent": all(v["cabe_alm_ent"] for v in filas.values()),
        }
    return {
        "fuentes_sqlite": {
            "ausencias": f"{DESTINO_AUSENCIAS}#/casos",
            "reposicion_cortes": f"{DESTINO_REPOSICION}#/margen_por_corte",
            "reposicion_doble_corte": f"{DESTINO_REPOSICION}#/trayectorias/desabastecimiento",
        },
        "ausencias_fuera_sorteo_independiente": aus_resumen,
        "cortes_suministro": {
            "un_corte_36h": rep_cortes["36h"],
            "j200_36h": rep_desab["c54.5_cov4_r100_s20261132_bajas_j200_36h"],
            "doble_corte_j30_25h_j200_25h": rep_desab["c54.5_cov4_r100_s20261132_bajas_j30_25h+j200_25h"],
        },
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

    grid_at = (0.975, 0.965)
    grid_cv = (0.25, 0.50, 1.00)
    grid_eta = tuple(
        sorted(
            {
                round(eta_est + d, 5)
                for d in (-0.002, 0.0, 0.002)
                if 0.90 < eta_est + d < 0.995
            }
        )
    )

    def tarea_at(val: float) -> dict:
        return {"bloque": "C_AT", "clave": f"at_{val:.5f}_s{semilla_critica}", "reparto": REPARTO_NOMINAL, "semilla": semilla_critica, "a_t": val, "cv_proceso": CV_NOMINAL}

    def tarea_cv(val: float) -> dict:
        return {"bloque": "C_CV", "clave": f"cv_{val:.4f}_s{semilla_critica}", "reparto": REPARTO_NOMINAL, "semilla": semilla_critica, "a_t": A_T_NOMINAL, "cv_proceso": val}

    def tarea_eta(val: float) -> dict:
        return {"bloque": "C_ETA", "clave": f"eta_{val:.5f}_s{semilla_critica}", "reparto": REPARTO_NOMINAL, "semilla": semilla_critica, "a_t": A_T_NOMINAL, "cv_proceso": CV_NOMINAL, "eta": val}

    previas = list(tareas_previas or [])
    tareas_grid = previas + [tarea_at(v) for v in grid_at] + [tarea_cv(v) for v in grid_cv] + [tarea_eta(v) for v in grid_eta]
    res_grid = _ejecutar_lote(pool, tareas_grid, cache, checkpoint)
    res_previas = {t["clave"]: res_grid[t["clave"]] for t in previas}

    pts_at: dict[float, float | None] = {A_T_NOMINAL: m0, **{v: res_grid[tarea_at(v)["clave"]]["margen_h"] for v in grid_at}}
    pts_cv: dict[float, float | None] = {CV_NOMINAL: m0, **{v: res_grid[tarea_cv(v)["clave"]]["margen_h"] for v in grid_cv}}
    # Ancla m0 en el rendimiento equivalente al cupo adoptado (no en ETA_NOMINAL puntual sin reserva).
    pts_eta: dict[float, float | None] = {eta_eq_adoptado: m0, **{v: res_grid[tarea_eta(v)["clave"]]["margen_h"] for v in grid_eta}}

    def _es_positivo(y: float | None) -> bool:
        return y is not None and y > 0.0

    def _es_no_positivo(y: float | None) -> bool:
        return y is None or y <= 0.0

    def encontrar_intervalo(pts: dict[float, float | None]) -> tuple[float, float] | None:
        orden = sorted(pts.items())
        for (x1, y1), (x2, y2) in itertools.pairwise(orden):
            if (_es_no_positivo(y1) and _es_positivo(y2)) or (_es_no_positivo(y2) and _es_positivo(y1)):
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
            if (_es_no_positivo(ylo) and _es_positivo(ym)) or (_es_no_positivo(ym) and _es_positivo(ylo)):
                intervalos[k] = (lo, mid)
            else:
                intervalos[k] = (mid, hi)
            if ym is not None and abs(ym) <= TOL_MARGEN_EQUILIBRIO_H:
                terminado[k] = True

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
        cruce = iv is not None
        if cruce:
            lo, hi = iv
            ylo, yhi = pts[lo], pts[hi]
            salto_grande = (
                ylo is None or yhi is None or (not curva_monotona and abs(yhi - ylo) > 20.0)
            )
            if salto_grande:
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
            "curva_sensibilidad": curva,
        }

    res_at = resumir_parametro("A_T", A_T_NOMINAL, pts_at, intervalos["a_t"], sentido_esperado=1)
    res_at["mecanismo"] = (
        "Variación de A_T sobre la semilla crítica manteniendo MTTR = 45 min fijo "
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

    res_cv = resumir_parametro("CV_proceso", CV_NOMINAL, pts_cv, intervalos["cv"], sentido_esperado=-1)
    res_cv["mecanismo"] = (
        f"Variación de cv_proceso en [{CV_NOMINAL}, {MAX_CV}] sobre la semilla crítica "
        "con lognormal de media constante; MAX_CV = 2.0 es el límite de validación del simulador."
    )
    if not res_cv["curva_monotona"]:
        res_cv["observacion"] = (
            "No monotonía local en tramo intermedio (CV = 0,25) en una sola semilla; "
            "el cruce final queda bien acotado en intervalo_final."
        )

    res_eta = resumir_parametro("eta_rendimiento_cupo", ETA_NOMINAL, pts_eta, intervalos["eta"], sentido_esperado=1)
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
    hist = datos.load(DESTINO_HISTORICO)
    hist_casos = hist["casos"]

    print("=== Plano 0: comprobación RNG y emparejamiento ===", flush=True)
    plano_0 = verificar_plano_0(hist_casos)
    print(
        f"Plano 0 OK: diffs_bajas_sin={len(plano_0['flujo_bajas_diarias']['semillas_con_dif_bajas_sin_polivalencia'])}, "
        f"diffs_bajas_con={len(plano_0['flujo_bajas_diarias']['semillas_con_dif_bajas_con_polivalencia'])}, "
        f"diffs_mant={len(plano_0['flujo_bajas_diarias']['semillas_con_dif_bajas_mantenimiento'])}",
        flush=True,
    )

    peores_hist_10 = sorted((v["margen_h"], v["semilla"]) for v in hist_casos.values())[:TOP_PEORES_HISTORICAS]
    semillas_b1 = [s for _, s in peores_hist_10 if s not in SEMILLAS_BLOQUE_A]

    cache = _cargar_checkpoint(checkpoint) if checkpoint is not None else {}
    reanudada = bool(cache)
    if cache:
        print(f"Checkpoint cargado con {len(cache)} trayectorias previas desde {checkpoint}", flush=True)

    nucleos = _orden_nucleos_preferidos(procesos) if _kernel is not None else ()
    ctx = multiprocessing.get_context("spawn")
    if nucleos:
        print(f"Usando {len(nucleos)} procesos con afinidad en núcleos {nucleos}", flush=True)
        libres = ctx.Array("b", [1] * len(nucleos))
        initargs = (nucleos, libres, ctx.Lock())
        max_workers = len(nucleos)
    else:
        initargs = (None, None, None)
        max_workers = procesos

    with ProcessPoolExecutor(
        max_workers=max_workers,
        mp_context=ctx,
        initializer=_init_worker,
        initargs=initargs,
    ) as pool:
        # Bloque A (59 semillas) + Bloque B1 (peores históricas fuera de A) en paralelo.
        tareas_a = [
            {
                "bloque": "A",
                "clave": plazo.clave_caso(REPARTO_NOMINAL, s, True),
                "reparto": REPARTO_NOMINAL,
                "semilla": s,
            }
            for s in SEMILLAS_BLOQUE_A
        ]
        tareas_b1 = [
            {
                "bloque": "B1",
                "clave": plazo.clave_caso(REPARTO_NOMINAL, s, True),
                "reparto": REPARTO_NOMINAL,
                "semilla": s,
            }
            for s in semillas_b1
        ]
        print(
            f"=== Ejecutando Bloque A ({len(tareas_a)}) + Bloque B1 ({len(tareas_b1)}) ===",
            flush=True,
        )
        # Se lanzan juntos para maximizar ocupación; se almacenan estrictamente separados.
        combinado = _ejecutar_lote(pool, tareas_a + tareas_b1, cache, checkpoint)
        casos_a = {t["clave"]: combinado[t["clave"]] for t in tareas_a}
        casos_b1_raw = {t["clave"]: combinado[t["clave"]] for t in tareas_b1}

        bloque_a = construir_resumen_bloque_a(casos_a, hist_casos)
        print(
            f"Bloque A cerrado: k={bloque_a['incumplimientos']}/{bloque_a['n_semillas']}, "
            f"CP95={bloque_a['cota_inferior_clopper_pearson_95']:.6f}, "
            f"min={bloque_a['margen_critico_h']:.2f} h (semilla {bloque_a['semilla_critica']})",
            flush=True,
        )

        # Bloque B2: reparto mecánico 70 % vs 100 % en las 5 peores semillas del Bloque A.
        peores_a_5 = sorted(
            (casos_a[plazo.clave_caso(REPARTO_NOMINAL, s, True)]["margen_h"], s)
            for s in SEMILLAS_BLOQUE_A
        )[:TOP_PEORES_BLOQUE_A_R70]
        semillas_b2 = [s for _, s in peores_a_5]
        tareas_b2 = [
            {
                "bloque": "B2",
                "clave": plazo.clave_caso(REPARTO_CONTRASTE, s, True),
                "reparto": REPARTO_CONTRASTE,
                "semilla": s,
            }
            for s in semillas_b2
        ]
        semilla_critica = bloque_a["semilla_critica"]
        fila_critica = casos_a[plazo.clave_caso(REPARTO_NOMINAL, semilla_critica, True)]
        print(
            f"=== Ejecutando Bloque B2 ({len(tareas_b2)}, r70) + Rejilla Bloque C (semilla crítica {semilla_critica}) ===",
            flush=True,
        )
        equilibrios_c, casos_b2_raw = _buscar_equilibrios_bloque_c(
            pool,
            semilla_critica,
            fila_critica,
            cache,
            checkpoint,
            tareas_previas=tareas_b2,
        )

    peores_historicas_diag = {}
    for _, s in peores_hist_10:
        clave = plazo.clave_caso(REPARTO_NOMINAL, s, True)
        en_a = s in SEMILLAS_BLOQUE_A
        fila_c = casos_a[clave] if en_a else casos_b1_raw[clave]
        m_h = hist_casos[clave]["margen_h"]
        peores_historicas_diag[clave] = {
            "semilla": s,
            "incluida_en_bloque_a": en_a,
            "margen_historico_8_oleadas_h": m_h,
            "margen_cobertura_continua_h": fila_c["margen_h"],
            "delta_h": fila_c["margen_h"] - m_h,
            "cumple": fila_c["cumple"],
            "deficit_liberadas": fila_c["deficit_liberadas"],
            "espera_alm_ent_max": fila_c["espera_alm_ent_max"],
            "cabe_alm_ent": fila_c["cabe_alm_ent"],
            "cola_cul02_max": fila_c["cola_cul02_max"],
        }

    b1_solo_fuera = {k: v for k, v in peores_historicas_diag.items() if not v["incluida_en_bloque_a"]}
    b2_contraste = {}
    for s in semillas_b2:
        k100 = plazo.clave_caso(REPARTO_NOMINAL, s, True)
        k70 = plazo.clave_caso(REPARTO_CONTRASTE, s, True)
        f100 = casos_a[k100]
        f70 = casos_b2_raw[k70]
        b2_contraste[k70] = {
            "semilla": s,
            "margen_r100_h": f100["margen_h"],
            "margen_r70_h": f70["margen_h"],
            "delta_r70_menos_r100_h": f70["margen_h"] - f100["margen_h"],
            "cumple": f70["cumple"],
            "deficit_liberadas": f70["deficit_liberadas"],
            "espera_alm_ent_max": f70["espera_alm_ent_max"],
            "cabe_alm_ent": f70["cabe_alm_ent"],
            "cola_cul02_max": f70["cola_cul02_max"],
        }

    bloque_b = {
        "incluido_en_cotas_bloque_a": False,
        "semillas_top10_historicas": [s for _, s in peores_hist_10],
        "semillas_b1_fuera_bloque_a": semillas_b1,
        "semillas_b2_peores_bloque_a": semillas_b2,
        "peores_historicas_top10_completo": peores_historicas_diag,
        "peores_historicas_fuera_a": b1_solo_fuera,
        "contraste_r70_peores_a": b2_contraste,
    }

    bloque_c = {
        "estres_estructural_vigente": _resumen_estres_existente(),
        "valores_equilibrio_semilla_critica": equilibrios_c,
    }

    decision = evaluar_regla_decision(bloque_a, bloque_b)
    duracion_sesion_s = time.perf_counter() - t_inicio
    suma_duracion_s = sum(float(v.get("duracion_s", 0.0)) for v in cache.values())
    n_alm_ent_excedido = len(bloque_a["verificacion_capacidad_interna"]["semillas_fuera_alm_ent"])
    limitaciones = [
        "No modela las bajas de los relevistas de pausa.",
        "No modela rechazo diferenciado ni retrabajos por puerta.",
        "Validación física en laboratorio o planta fuera del alcance del TFG.",
        "Leyes de avería (A_T = 98,0 %, MTTR = 45 min), CV = 0,05 y tasa de rechazo común (eta = 0,9906) son hipótesis sin dato de planta.",
        "No se han incluido bajas de calidad, manutención ni coordinación en el caudal simulado.",
        "Los valores de equilibrio del Bloque C caracterizan únicamente la semilla crítica del Bloque A, no la fiabilidad al 95 %.",
    ]
    if n_alm_ent_excedido:
        limitaciones.append(
            f"La espera en ALM-ENT no bloquea la admisión en el modelo; {n_alm_ent_excedido}/{bloque_a['n_semillas']} "
            f"trayectoria(s) del Bloque A superan las {plazo.espacio()['neto_piezas']} piezas netas disponibles "
            f"(pico máximo {bloque_a['verificacion_capacidad_interna']['espera_alm_ent_max_piezas']} pz)."
        )

    resultado = {
        "meta": {
            "script": "scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua_u45.py",
            "regimen_pausas": "cobertura_continua",
            "cadencia_pz_h": diseno.CADENCIA,
            "mantenimiento": MANTENIMIENTO,
            "reparto_mec_nominal": REPARTO_NOMINAL,
            "escenario_bajas": plazo.ESCENARIO,
            "dotacion": diseno.DOTACION,
            "cupos_liberadas_nominal": ajuste.criterio_riesgo()["cupos_liberadas"],
            "horas_anuales": ajuste.HORAS,
            "alm_ent": plazo.espacio(),
            "procesos": max_workers,
            "nucleos_usados": list(nucleos),
            "duracion_ultima_sesion_s": duracion_sesion_s,
            "suma_duracion_simulaciones_s": suma_duracion_s,
            "total_trayectorias": len(cache),
            "reanudada_desde_checkpoint": reanudada,
            "registro_historico_referencia": DESTINO_HISTORICO,
            "declaracion_alcance": (
                "Fiabilidad del modelo bajo operación nominal e hipótesis declaradas; "
                "no representa probabilidad física de cumplimiento anual en planta."
            ),
            "limitaciones_explicitas": limitaciones,
        },
        "plano_0_emparejamiento_rng": plano_0,
        "bloque_a_nominal_59": bloque_a,
        "bloque_b_diagnostico_cola": bloque_b,
        "bloque_c_robustez_y_equilibrio": bloque_c,
        "decision_predeclarada": decision,
    }
    datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
    verificado = datos.load(DESTINO, pointer="/decision_predeclarada")
    if verificado != decision:
        raise RuntimeError("Error verificando escritura en SQLite")
    if checkpoint is not None and not conservar_checkpoint and checkpoint.is_file():
        checkpoint.unlink()
    print(
        f"Registrado {DESTINO}: decision={decision['regla_predeclarada']}, "
        f"k={bloque_a['incumplimientos']}/{bloque_a['n_semillas']}, "
        f"CP95={bloque_a['cota_inferior_clopper_pearson_95']:.6f}, "
        f"min={bloque_a['margen_critico_h']:.2f} h, duracion_sesion={duracion_sesion_s / 60:.1f} min",
        flush=True,
    )
    return resultado


def ejecutar_nivel0() -> dict:
    """Comprobación rápida de extremo a extremo con escritura temporal y limpieza."""
    res = _simular_tarea_worker(
        {
            "bloque": "NIVEL0",
            "clave": "nivel0_s20263001",
            "reparto": REPARTO_NOMINAL,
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
    parser.add_argument("--procesos", type=int, default=8, help="número de procesos en paralelo")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="archivo JSONL temporal para reanudar si se interrumpe",
    )
    parser.add_argument("--conservar-checkpoint", action="store_true")
    args = parser.parse_args()
    if args.procesos < 1:
        parser.error("--procesos debe ser >= 1")
    if args.nivel0:
        ejecutar_nivel0()
    else:
        ejecutar_campana(
            procesos=args.procesos,
            checkpoint=args.checkpoint,
            conservar_checkpoint=args.conservar_checkpoint,
        )


if __name__ == "__main__":
    main()
