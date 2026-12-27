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

Con ``--nivel0`` simula un año corto, sin guardar; con ``--mantenimiento cov3`` repite la campaña con un técnico menos por turno, en un registro
aparte y con las mismas bajas de producción.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
from collections.abc import Sequence
from concurrent.futures import as_completed
from itertools import pairwise

import numpy as np

import almacen_datos as datos
import cuadrante_anual as cuadrante
import dimensionar_ajuste_minimo as ajuste
import dimensionar_relevistas as relevistas
import distribucion_elegida
import modelo_rechazo_produccion as rechazo
import paralelo
import piloto_integrado as piloto
import reparto as diseno
import validar_plazo_reparto as plazo
from programacion_turnos import construir_calendario_anual_2025
from simulacion_determinista import simulacion_determinista as det
from simulador import motor, planta
from simulador.motor import MAX_CV

DESTINO = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua.json"
DESTINO_COV3 = "data/fabricacion/resultados/fiabilidad-plazo-cov3.json"
DESTINO_PARADA_SEMANAL = "data/fabricacion/resultados/parada-semanal.json"

SEMILLA_INICIAL = 20263001
N_SEMILLAS_BLOQUE_A = 59
SEMILLAS_BLOQUE_A = tuple(range(SEMILLA_INICIAL, SEMILLA_INICIAL + N_SEMILLAS_BLOQUE_A))
TOP_PEORES_BLOQUE_A = 5

REPARTO_BASE = 0.70
REPARTO_CONTRASTE = 1.00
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


@functools.cache
def cota_semanal_h() -> float:
    """Pérdida anual máxima de una familia en las paradas de fin de semana y festivos, a la décima."""
    registro = datos.load(DESTINO_PARADA_SEMANAL)
    perdida_min = max(f["perdida_total_min"] for f in registro["familias"].values())
    return round(registro["paradas"]["numero_sin_agosto"] * perdida_min / 60, 1)


def evaluar_regla_decision(
    bloque_a: dict,
    bloque_b: dict,
    umbral_h: float = UMBRAL_MARGEN_NETO_SEMANAL_H,
) -> dict:
    """Aplica la regla predeclarada sobre margen neto (tras reserva semanal) y ALM-PT.

    ``ALM-ENT`` queda marcado explícitamente como pendiente de su balance dinámico sobre
    la configuración adoptada en ``traslado-vacios-alm-pt.json#/reposicion/reserva_adoptada_S4``.
    """
    k_a = int(bloque_a["incumplimientos"])
    dist_a = bloque_a["distribucion_margen_h"]
    min_a = None if dist_a is None else float(dist_a["min"])
    b_inc = sum(1 for v in bloque_b["contraste_reparto_peores_a"].values() if not v["cumple"])
    cota = cota_semanal_h()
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
    if any(not c["cabe_alm_pt_325"] for c in filas):
        cabe_alm_pt = False
    else:
        # Un año que no vació no dice si cabría.
        cabe_alm_pt = True if len(filas) == n_total else None
    return {
        "espera_alm_ent_simultanea_max_piezas": max(
            (c["espera_alm_ent_simultanea_max"] for c in filas), default=None
        ),
        "espera_alm_ent_simultanea_max_bastidores": max(
            (c["espera_alm_ent_simultanea_max_bastidores"] for c in filas), default=None
        ),
        "alm_ent_verificacion": "pendiente_balance_dinamico",
        "todas_caben_alm_pt_325": cabe_alm_pt,
        "atraso_alm_pt_max_bastidores_por_familia": {
            f: max(c["stock_inicial_minimo_bastidores"][f] for c in filas) for f in det.FAMILIAS
        }
        if filas
        else None,
    }


def construir_resumen_bloque_a(
    casos_a: dict[str, dict],
    semillas: Sequence[int] = SEMILLAS_BLOQUE_A,
    reparto: float = REPARTO_BASE,
    mantenimiento: str = "cov4",
) -> dict:
    """Calcula las cotas usando EXCLUSIVAMENTE el Bloque A."""
    claves = {s: plazo.clave_caso(reparto, s, True, mantenimiento) for s in semillas}
    if set(casos_a) != set(claves.values()):
        raise RuntimeError(f"Bloque A inconsistente: {sorted(set(casos_a) ^ set(claves.values()))}")
    ordenadas = [(s, casos_a[clave]) for s, clave in claves.items()]
    validas = [(s, c) for s, c in ordenadas if c["margen_h"] is not None]
    margenes = [c["margen_h"] for _, c in validas]
    incumplimientos = [
        {
            "semilla": s,
            "clave": claves[s],
            "margen_h": c["margen_h"],
            "deficit_liberadas": c["deficit_liberadas"],
        }
        for s, c in ordenadas
        if not c["cumple"]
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
        "margen_critico_h": peor_caso["margen_h"],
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
    validos = [c for c in casos.values() if c["margen_h"] is not None]
    margenes = sorted(c["margen_h"] for c in validos)
    n = len(casos)
    return {
        "incluido_en_cotas_bloque_a": False,
        "escenario": dict(escenario) if escenario is not None else None,
        "n_semillas": n,
        "cumplen": sum(bool(c["cumple"]) for c in casos.values()),
        "colapsos": n - len(validos),
        "deficit_liberadas_todos_cero": len(validos) == n
        and all(not any(c["deficit_liberadas"].values()) for c in validos),
        "margen_critico_h": margenes[0] if margenes else None,
        "distribucion_margen_h": resumen_distribucion(margenes) if margenes else None,
        "verificacion_capacidad_interna": _resumir_capacidad_interna(validos, n),
        "casos": casos,
    }


def _trimestres_moviles(res, maquinas, pausa) -> dict:
    """Disponibilidad correctiva y efectiva en las 10 ventanas móviles de 3 meses (ZF §1.5.3.2)."""
    fechas = construir_calendario_anual_2025()["fechas_abiertas"]
    por_instante = {round(s.instante_s): s for s in res.instantaneas_cortes}
    maquinas = tuple(maquinas)

    def acumulados(dias):
        """Horas ocupadas, en reparación y en espera de técnico tras ``dias`` de fábrica abierta."""
        # El cupo se admite antes de acabar el año: diciembre cierra con los totales.
        s = por_instante.get(round(piloto.aplicar_pausa(dias * 86400.0, pausa)), res)
        return (
            sum(s.proceso_s[r] + s.preparacion_s[r] + s.espera_personal_s[r] for r in maquinas),
            sum(s.reparacion_por_recurso_s[r] for r in maquinas),
            sum(s.espera_mantenimiento_por_recurso_s[r] for r in maquinas),
        )

    dias = [sum(int(f[5:7]) <= mes for f in fechas) for mes in range(1, 13)]
    tiempos = [0.0, *(piloto.aplicar_pausa(d * 86400.0, pausa) for d in dias)]
    puntos = [(0.0, 0.0, 0.0), *map(acumulados, dias)]
    preventivos = [
        (fin - dur, fin)
        for r, _, _, fin, dur, es_preventivo in res.paradas_hechas
        if es_preventivo and r in maquinas
    ]
    corr, efec = [], []
    for m in range(3, 13):
        t0, t1 = tiempos[m - 3], tiempos[m]
        expo, rep_tot, esp = (b - a for a, b in zip(puntos[m - 3], puntos[m], strict=True))
        prev = sum(max(0.0, min(fin, t1) - max(ini, t0)) for ini, fin in preventivos)
        rep_corr = max(0.0, rep_tot - prev)
        corr.append(round(100.0 * expo / (expo + rep_corr), 4) if expo > 0 else 100.0)
        efec.append(round(100.0 * expo / (expo + rep_corr + esp), 4) if expo > 0 else 100.0)
    return {"correctiva": corr, "efectiva": efec}


def simular_ano(tarea: dict) -> dict:
    """Simula un año y añade a su resumen las averías supuestas y la huella de la campaña.

    ``escenario`` es el de disponibilidad y ``averias`` cambia alguno de sus valores; ``eta``, el
    rendimiento del que salen los cupos. El resto son argumentos de ``validar_plazo_reparto.simular_ano``.
    Si la línea no vacía, el año cuenta como incumplimiento sin margen.
    """
    tarea = {"mantenimiento": "cov4", **tarea}
    escenario = piloto.escenario_disponibilidad(tarea.pop("escenario", piloto.CASO_BASE["id"]))
    if cambios := tarea.pop("averias", None):
        escenario = {**escenario, "id": None, **cambios}
        a_t = escenario["disponibilidad_objetivo"]
        escenario["mttf_op_s"] = escenario["mttr_s"] * a_t / (1.0 - a_t)
    eta = tarea.pop("eta", None)
    medir_trimestres = tarea.pop("medir_trimestres", False)
    fila = {
        "escenario": escenario["id"],
        "a_t": escenario["disponibilidad_objetivo"],
        **{c: escenario[c] for c in ("mttr_s", "sigma_reparacion", "cv_proceso")},
        "huella_planta": planta.huella(),
        "huella_config": huella_configuracion(tarea["mantenimiento"]),
        "version_metricas": VERSION_METRICAS,
    }
    if eta is not None:
        tarea["cupos"] = cupos_para_eta(eta)
        fila |= {"eta": eta, "cupos_liberadas": tarea["cupos"]}
    try:
        with piloto.capturar() as captura:
            fila = plazo.simular_ano(**tarea, averias=escenario) | fila
    except (ajuste.ColapsoCierreAgostoError, piloto.LineaSinVaciarError) as exc:
        return fila | {
            "cumple": False,
            "margen_h": None,
            "deficit_liberadas": None,
            "colapso_antes_agosto": isinstance(exc, ajuste.ColapsoCierreAgostoError),
            "error": str(exc),
        }
    if medir_trimestres:
        fila["trimestres_disponibilidad_pct"] = _trimestres_moviles(
            captura["resultado"], captura["politica"].leyes_por_recurso, captura["pausa"]
        )
    return fila


@functools.cache
def huella_configuracion(mantenimiento: str = "cov4") -> str:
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


def _simular_lote(pool, nombre: str, tareas: dict[str, dict]) -> dict[str, dict]:
    """Simula en paralelo las tareas, cada una con su clave, y avisa según acaban."""
    futuros = {pool.submit(simular_ano, tarea): clave for clave, tarea in tareas.items()}
    filas = {}
    for hechos, futuro in enumerate(as_completed(futuros), start=1):
        clave = futuros[futuro]
        filas[clave] = fila = futuro.result()
        margen = "colapso" if fila["margen_h"] is None else f"{fila['margen_h']:.2f} h"
        print(f"[{nombre} {hechos}/{len(tareas)}] {clave} margen={margen}", flush=True)
    return {clave: filas[clave] for clave in tareas}


BARRIDO_MTTR_4H_AT = (0.996, 0.990, 0.985, 0.980)


def barrer_disponibilidad_reparaciones_largas(pool, semilla: int, mantenimiento: str) -> dict:
    """Margen de una semilla al bajar la disponibilidad con reparaciones de 4 h de media."""
    largas = {c: piloto.CASO_AVERIAS_LARGAS[c] for c in ("mttr_s", "sigma_reparacion")}
    mttr_h = largas["mttr_s"] / 3600
    filas = _simular_lote(
        pool,
        "C_MTTR4H",
        {
            a_t: {
                "reparto": REPARTO_BASE,
                "semilla": semilla,
                "mantenimiento": mantenimiento,
                "averias": {"disponibilidad_objetivo": a_t, **largas},
            }
            for a_t in BARRIDO_MTTR_4H_AT
        },
    )
    return {
        "semilla_critica": semilla,
        "mttr_h": mttr_h,
        "sigma_reparacion": largas["sigma_reparacion"],
        "cota_semanal_h": cota_semanal_h(),
        "puntos": [
            {
                "a_t": a_t,
                "mttf_op_h": round(mttr_h * a_t / (1.0 - a_t), 2),
                "margen_neto_semanal_h": None
                if fila["margen_h"] is None
                else round(fila["margen_h"] - cota_semanal_h(), 4),
                **{
                    c: fila.get(c)
                    for c in (
                        "cumple",
                        "margen_h",
                        "espera_alm_ent_simultanea_max_bastidores",
                        "cabe_alm_pt_325",
                        "disponibilidad_correctiva_pct",
                        "disponibilidad_efectiva_pct",
                    )
                },
                "colapso_antes_agosto": fila.get("colapso_antes_agosto", False),
            }
            for a_t, fila in filas.items()
        ],
    }


def _cruce(puntos: dict[float, float | None], umbral_h: float, sentido: int) -> dict:
    """Primer tramo de la curva en que el margen cruza ``umbral_h`` y el valor interpolado en él.

    ``sentido`` es 1 si el margen debe crecer con el parámetro y -1 si debe bajar. Sin margen en un
    extremo, porque la línea no vació, o con una curva que no es monótona no se interpola.
    """

    def supera(margen):
        return margen is not None and margen > umbral_h

    curva = sorted(puntos.items())
    margenes = [y for _, y in curva if y is not None]
    monotona = all((b - a) * sentido >= 0.0 for a, b in pairwise(margenes))
    tramo = next((t for t in pairwise(curva) if supera(t[0][1]) != supera(t[1][1])), None)
    valor = None
    if tramo is not None and monotona:
        (x1, y1), (x2, y2) = tramo
        if None not in (y1, y2):
            valor = x1 + (umbral_h - y1) * (x2 - x1) / (y2 - y1)
    return {
        "umbral_h": umbral_h,
        "cruce_en_rango_valido": tramo is not None,
        "curva_monotona": monotona,
        "intervalo_final": tramo and [x for x, _ in tramo],
        "margen_en_intervalo_h": tramo and [y for _, y in tramo],
        "valor_equilibrio_estimado": valor,
    }


def buscar_equilibrios(pool, semilla: int, margen_nominal_h: float, mantenimiento: str) -> dict:
    """Disponibilidad, variabilidad y rendimiento con los que una semilla se queda sin margen.

    De cada parámetro simula unos valores de partida, los amplía si ninguno cruza el margen nulo y
    parte en dos el tramo del cruce hasta la tolerancia.
    """
    cupos = ajuste.criterio_riesgo()["cupos_liberadas"]
    # Rendimiento que agotaría el margen si las horas sobrantes se dedicaran a cigüeñales.
    cupo_cig = cupos["CIG"] + max(0.0, margen_nominal_h) * diseno.CADENCIA
    destructivas = piloto.muestras_destructivas("CIG", round(cupo_cig))
    eta = round(max(0.92, min(0.99, (BUENAS_OBJETIVO + destructivas) / cupo_cig)), 4)
    valores_eta = [round(eta + d, 5) for d in (-0.002, 0.0, 0.002)]
    # Parámetro: nominal, valores de partida, ampliación si todos cumplen o si ninguno, tolerancia y
    # sentido en que crece el margen. El rendimiento nominal es el que equivale al cupo adoptado.
    parametros = {
        "A_T": (A_T_NOMINAL, (0.98, 0.96), (0.94, 0.92, 0.90), (), 0.0005, 1),
        "CV": (CV_NOMINAL, (0.25, 0.50, 1.00), (1.50, MAX_CV), (), 0.02, -1),
        "eta": (
            BUENAS_OBJETIVO / cupos["CUL"],
            valores_eta,
            [round(valores_eta[0] - d, 5) for d in (0.004, 0.008)],
            [v for d in (0.004, 0.008) if (v := round(valores_eta[-1] + d, 5)) < 0.999],
            0.0001,
            1,
        ),
    }
    cambio = {
        "A_T": lambda valor: {"averias": {"disponibilidad_objetivo": valor}},
        "CV": lambda valor: {"averias": {"cv_proceso": valor}},
        "eta": lambda valor: {"eta": valor},
    }
    puntos = {nombre: {nominal: margen_nominal_h} for nombre, (nominal, *_) in parametros.items()}

    def medir(valores):
        """Simula los valores pedidos de cada parámetro y añade su margen a la curva."""
        base = {"reparto": REPARTO_BASE, "semilla": semilla, "mantenimiento": mantenimiento}
        tareas = {(p, v): {**base, **cambio[p](v)} for p, vs in valores.items() for v in vs}
        for (p, v), fila in _simular_lote(pool, "C", tareas).items():
            puntos[p][v] = fila["margen_h"]

    medir({p: partida for p, (_, partida, *_) in parametros.items()})
    medir(
        {
            p: si_cumplen if margen_nominal_h > 0.0 else si_no
            for p, (_, _, si_cumplen, si_no, *_) in parametros.items()
            if _cruce(puntos[p], 0.0, 1)["intervalo_final"] is None
        }
    )

    abiertos = dict.fromkeys(parametros)
    for _ in range(MAX_ITER_BISECCION):
        for p in list(abiertos):
            tramo = _cruce(puntos[p], 0.0, 1)["intervalo_final"]
            margen = puntos[p].get(abiertos[p])
            ajustado = margen is not None and abs(margen) <= TOL_MARGEN_EQUILIBRIO_H
            if tramo is None or ajustado or tramo[1] - tramo[0] <= parametros[p][4]:
                del abiertos[p]
            else:
                abiertos[p] = 0.5 * sum(tramo)
        medir({p: [medio] for p, medio in abiertos.items()})

    resultado = {"semilla_critica": semilla, "margen_nominal_h": margen_nominal_h}
    for p, (nominal, *_, sentido) in parametros.items():
        resultado[p] = {
            "nominal": nominal,
            **_cruce(puntos[p], 0.0, sentido),
            "corte_neto_semanal": _cruce(puntos[p], cota_semanal_h(), sentido),
            "curva_sensibilidad": [
                {"valor": x, "margen_h": y} for x, y in sorted(puntos[p].items())
            ],
        }
    if (eta := resultado["eta"]["valor_equilibrio_estimado"]) is not None:
        cupos = cupos_para_eta(eta)
        resultado["eta"] |= {
            "cupos_equilibrio_esperados": cupos,
            "rechazo_equilibrio_pct": 100.0 * (1.0 - eta),
            "equivalencia_estadistica_p_u": equivalencia_p_u_desde_cupo(cupos["CIG"]),
        }
    return resultado


def ejecutar_campana(mantenimiento: str) -> dict:
    """Simula todos los bloques y devuelve el registro de la campaña."""
    escenario_e, escenario_d = piloto.CASO_AVERIAS_LARGAS, piloto.CASO_EXIGENTE

    def tareas(semillas, reparto=REPARTO_BASE, escenario=piloto.CASO_BASE):
        return {
            plazo.clave_caso(reparto, s, True, mantenimiento): {
                "reparto": reparto,
                "semilla": s,
                "mantenimiento": mantenimiento,
                "escenario": escenario["id"],
            }
            for s in semillas
        }

    with paralelo.abrir() as pool:
        casos_a = _simular_lote(pool, "A", tareas(SEMILLAS_BLOQUE_A))
        bloque_a = construir_resumen_bloque_a(casos_a, mantenimiento=mantenimiento)
        # Todas las averías mecánicas en las peores semillas del Bloque A.
        margen_a = {
            s: -math.inf if fila["margen_h"] is None else fila["margen_h"]
            for s, fila in zip(SEMILLAS_BLOQUE_A, casos_a.values(), strict=True)
        }
        semillas_b = sorted(margen_a, key=margen_a.get)[:TOP_PEORES_BLOQUE_A]
        casos_b = _simular_lote(pool, "B", tareas(semillas_b, REPARTO_CONTRASTE))
        critica = bloque_a["semilla_critica"]
        equilibrios = barrido = None
        if math.isfinite(margen_a[critica]):
            equilibrios = buscar_equilibrios(pool, critica, margen_a[critica], mantenimiento)
            barrido = barrer_disponibilidad_reparaciones_largas(pool, critica, mantenimiento)
        casos_e = _simular_lote(pool, "E", tareas(SEMILLAS_BLOQUE_A, escenario=escenario_e))
        casos_d = _simular_lote(pool, "D", tareas(SEMILLAS_BLOQUE_A, escenario=escenario_d))

    campos = (
        "margen_h",
        "cumple",
        "deficit_liberadas",
        "espera_alm_ent_max",
        "cabe_culata_alm_ent",
        "cola_cul02_max",
    )
    bloque_b = {
        "incluido_en_cotas_bloque_a": False,
        "reparto_mec": REPARTO_CONTRASTE,
        "contraste_reparto_peores_a": {
            clave: {
                "semilla": s,
                "margen_base_h": margen_a[s],
                "delta_menos_base_h": None
                if fila["margen_h"] is None or not math.isfinite(margen_a[s])
                else fila["margen_h"] - margen_a[s],
                **{c: fila.get(c) for c in campos},
            }
            for s, (clave, fila) in zip(semillas_b, casos_b.items(), strict=True)
        },
    }
    return {
        "meta": {
            "script": "scripts/simulacion/ensayar_fiabilidad_plazo_cobertura_continua.py",
            "huella_planta": planta.huella(),
            "huella_config": huella_configuracion(mantenimiento),
            "version_metricas": VERSION_METRICAS,
            "regimen_pausas": "cobertura_continua",
            "cadencia_pz_h": diseno.CADENCIA,
            "mantenimiento": mantenimiento,
            "disponibilidad": A_T_NOMINAL,
            "reparto_mec": REPARTO_BASE,
            "escenario_bajas": plazo.ESCENARIOS[mantenimiento],
            "dotacion": diseno.DOTACION,
            "cupos_liberadas_nominal": ajuste.criterio_riesgo()["cupos_liberadas"],
            "horas_anuales": ajuste.HORAS,
            "alm_ent": plazo.espacio(),
        },
        "bloque_a_nominal_59": bloque_a,
        "bloque_b_diagnostico_cola": bloque_b,
        "bloque_c_robustez_y_equilibrio": {
            "valores_equilibrio_semilla_critica": equilibrios,
            "barrido_mttr_4h": barrido,
        },
        "bloque_averias_largas_59": resumir_bloque_escenario(casos_e, escenario_e),
        "bloque_d_caso_exigente": resumir_bloque_escenario(casos_d, escenario_d),
        "decision_predeclarada": evaluar_regla_decision(bloque_a, bloque_b),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true", help="un año corto, sin guardar")
    parser.add_argument("--mantenimiento", choices=sorted(plazo.ESCENARIOS), default="cov4")
    parser.add_argument(
        "--sensibilidad-mttr-4h",
        action="store_true",
        help="repite solo el barrido de reparaciones largas sobre la semilla crítica guardada",
    )
    args = parser.parse_args()
    destino = DESTINO if args.mantenimiento == "cov4" else DESTINO_COV3
    if args.nivel0:
        tarea = {"reparto": REPARTO_BASE, "semilla": SEMILLA_INICIAL, "nivel0": True}
        print(simular_ano({**tarea, "mantenimiento": args.mantenimiento}))
        return
    if args.sensibilidad_mttr_4h:
        registro = datos.load(destino)
        with paralelo.abrir() as pool:
            registro["bloque_c_robustez_y_equilibrio"]["barrido_mttr_4h"] = (
                barrer_disponibilidad_reparaciones_largas(
                    pool, registro["bloque_a_nominal_59"]["semilla_critica"], args.mantenimiento
                )
            )
    else:
        registro = ejecutar_campana(args.mantenimiento)
        print(registro["decision_predeclarada"])
    datos.save(destino, registro, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
