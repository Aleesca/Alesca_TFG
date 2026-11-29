"""Cortes por tiempo sobre el takt nominal y resúmenes por ventanas y bloques.

Permite resumir réplicas largas (18.000 entradas por familia) en memoria
streaming antes de liberar la traza, separando ``[0, 18.000)``, el segundo
ciclo de preparaciones ``[9.000, 18.000)`` y el vaciado posterior al cierre de
llegadas, con series por bloques de 180 intervalos y verificación de
conservación en cada corte.
"""

from __future__ import annotations

import math
import statistics
from itertools import pairwise

from simulacion_determinista import simulacion_determinista as det

from .resultados import Estimacion, estimar

PIEZAS_CAMPANA_LARGA = 18_000
CICLO_PREPARACION = 9_000
BLOQUE_INTERVALOS = 180
CORTE_CONTINUIDAD = 1_080


def cortes_campana(
    piezas_por_familia: int,
    intervalo_s: float,
    bloque: int = BLOQUE_INTERVALOS,
    extra_cortes: tuple[int, ...] = (),
) -> tuple[list[int], list[float]]:
    """Genera los cortes enteros de intervalo y sus instantes en el takt nominal."""
    if piezas_por_familia < 1 or bloque < 1 or intervalo_s <= 0:
        raise ValueError("parametros de cortes invalidos")
    cortes_int = set(range(bloque, piezas_por_familia + 1, bloque))
    cortes_int.add(piezas_por_familia)
    for corte in extra_cortes:
        if 1 <= corte <= piezas_por_familia:
            cortes_int.add(corte)
    ordenados = sorted(cortes_int)
    return ordenados, [corte * intervalo_s for corte in ordenados]


def _percentil_lineal(valores: list[float], p: float) -> float:
    """Calcula un percentil lineal sobre una secuencia no vacía."""
    if not valores:
        return 0.0
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return ordenados[0]
    pos = (len(ordenados) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return ordenados[lo]
    return ordenados[lo] + (ordenados[hi] - ordenados[lo]) * (pos - lo)


def _corte_cero(familias: tuple[str, ...], parque: dict[str, int]):
    """Construye el estado inicial nulo equivalente al instante 0."""
    from .motor import InstantaneaCorte

    ceros_fam = dict.fromkeys(familias, 0)
    ceros_rec_f = dict.fromkeys(parque, 0.0)
    ceros_rec_i = dict.fromkeys(parque, 0)
    return InstantaneaCorte(
        instante_s=0.0,
        entradas_por_familia=dict(ceros_fam),
        terminadas_por_familia=dict(ceros_fam),
        wip_por_familia=dict(ceros_fam),
        fallos=0,
        reparacion_s=0.0,
        espera_mantenimiento_s=0.0,
        en_reparacion=0,
        en_espera_mantenimiento=0,
        proceso_s=dict(ceros_rec_f),
        preparacion_s=dict(ceros_rec_f),
        bloqueo_s=dict(ceros_rec_f),
        reparacion_por_recurso_s=dict(ceros_rec_f),
        espera_mantenimiento_por_recurso_s=dict(ceros_rec_f),
        fallos_por_recurso=dict(ceros_rec_i),
        espera_personal_s=dict(ceros_rec_f),
        reserva_personal_s=dict(ceros_rec_f),
        peticiones_demoradas=dict(ceros_rec_i),
    )


def _resumir_estaciones_ventana(
    snap_ini,
    snap_fin,
    parque: dict[str, int],
    duracion_s: float,
    *,
    recursos_manuales: frozenset[str],
    calidad_eta: float | None,
) -> dict[str, dict]:
    """Calcula indicadores por estación por diferencia exacta de acumulados."""
    if not duracion_s > 0:
        raise ValueError("duracion_s debe ser positiva")
    estaciones = {}
    for recurso, uds in parque.items():
        apt = snap_fin.proceso_s[recurso] - snap_ini.proceso_s[recurso]
        aust = snap_fin.preparacion_s[recurso] - snap_ini.preparacion_s[recurso]
        t_op = apt + aust
        bloqueo = snap_fin.bloqueo_s[recurso] - snap_ini.bloqueo_s[recurso]
        t_rep = (
            snap_fin.reparacion_por_recurso_s[recurso]
            - snap_ini.reparacion_por_recurso_s[recurso]
        )
        t_esp = (
            snap_fin.espera_mantenimiento_por_recurso_s[recurso]
            - snap_ini.espera_mantenimiento_por_recurso_s[recurso]
        )
        t_av = t_rep + t_esp
        util = t_op / (uds * duracion_s)
        disp_vdi = t_op / (t_op + t_av) if (t_op + t_av) > 0 else 1.0
        ef_iso = apt / (apt + t_av) if (apt + t_av) > 0 else 1.0
        entrada = {
            "unidades": uds,
            "es_maquina": recurso not in recursos_manuales,
            "utilizacion_reloj": util,
            "proceso_s": apt,
            "preparacion_s": aust,
            "bloqueo_s": bloqueo,
            "reparacion_s": t_rep,
            "espera_mantenimiento_s": t_esp,
            "disponibilidad_realizada_vdi3423": disp_vdi,
            "eficiencia_tecnica_iso22400": ef_iso,
            "fallos": (
                snap_fin.fallos_por_recurso[recurso]
                - snap_ini.fallos_por_recurso[recurso]
            ),
            "espera_personal_s": (
                snap_fin.espera_personal_s.get(recurso, 0.0)
                - snap_ini.espera_personal_s.get(recurso, 0.0)
            ),
            "reserva_personal_h_persona": (
                (
                    snap_fin.reserva_personal_s.get(recurso, 0.0)
                    - snap_ini.reserva_personal_s.get(recurso, 0.0)
                )
                / 3600.0
            ),
            "peticiones_demoradas": (
                snap_fin.peticiones_demoradas.get(recurso, 0)
                - snap_ini.peticiones_demoradas.get(recurso, 0)
            ),
        }
        if calidad_eta is not None:
            entrada["oee_diagnostico_calidad_diseno"] = disp_vdi * calidad_eta
        estaciones[recurso] = entrada
    return estaciones


def resumir_replica_ventanas(
    resultado,
    parque: dict[str, int],
    *,
    intervalo_s: float,
    piezas_por_familia: int,
    bloque: int = BLOQUE_INTERVALOS,
    corte_ciclo2: int = CICLO_PREPARACION,
    recursos_manuales: frozenset[str] = frozenset(),
    calidad_eta: float | None = None,
) -> dict:
    """Resume una réplica en las tres ventanas y verifica conservación en cortes."""
    familias = det.FAMILIAS
    esperadas = dict.fromkeys(familias, piezas_por_familia)
    if resultado.base.en_curso != 0 or resultado.base.terminadas != esperadas:
        raise ValueError("La replica no vacia exactamente las piezas esperadas")

    por_corte: dict[int, object] = {0: _corte_cero(familias, parque)}
    for snap in resultado.instantaneas_cortes:
        idx = round(snap.instante_s / intervalo_s)
        if not math.isclose(snap.instante_s, idx * intervalo_s, rel_tol=0.0, abs_tol=1e-6):
            raise ValueError(f"Corte fuera de rejilla nominal: {snap.instante_s}")
        for fam in familias:
            wip_esp = snap.entradas_por_familia[fam] - snap.terminadas_por_familia[fam]
            if snap.wip_por_familia[fam] != wip_esp:
                raise ValueError(f"Descuadre WIP en corte {idx} ({fam})")
            if 1 <= idx <= piezas_por_familia and snap.entradas_por_familia[fam] != idx:
                raise ValueError(
                    f"Entradas en corte {idx} ({fam}): {snap.entradas_por_familia[fam]} != {idx}"
                )
        por_corte[idx] = snap

    if piezas_por_familia not in por_corte:
        raise ValueError(f"Falta corte final en {piezas_por_familia}")
    if corte_ciclo2 not in por_corte:
        raise ValueError(f"Falta corte de inicio de ciclo 2 en {corte_ciclo2}")

    # Verificación de conciliación por bloque consecutivo de 180 intervalos.
    cortes_bloques = list(range(0, piezas_por_familia + 1, bloque))
    if cortes_bloques[-1] != piezas_por_familia:
        raise ValueError("piezas_por_familia debe ser multiplo de bloque")

    serie_bloques = []
    for c_prev, c_curr in pairwise(cortes_bloques):
        s_prev = por_corte[c_prev]
        s_curr = por_corte[c_curr]
        dur_b_s = (c_curr - c_prev) * intervalo_s
        salidas_b = {}
        caudal_b = {}
        wip_b = {}
        for fam in familias:
            d_ent = s_curr.entradas_por_familia[fam] - s_prev.entradas_por_familia[fam]
            d_sal = (
                s_curr.terminadas_por_familia[fam] - s_prev.terminadas_por_familia[fam]
            )
            d_wip = s_curr.wip_por_familia[fam] - s_prev.wip_por_familia[fam]
            if d_wip != d_ent - d_sal:
                raise ValueError(f"Inconciliacion bloque [{c_prev}, {c_curr}) en {fam}")
            salidas_b[fam] = d_sal
            caudal_b[fam] = d_sal * 3600.0 / dur_b_s
            wip_b[fam] = s_curr.wip_por_familia[fam]
        serie_bloques.append(
            {
                "desde_intervalo": c_prev,
                "hasta_intervalo": c_curr,
                "salidas_por_familia": salidas_b,
                "caudal_por_familia_pzh": caudal_b,
                "wip_fin_por_familia": wip_b,
                "fallos_bloque": s_curr.fallos - s_prev.fallos,
                "reparacion_bloque_s": s_curr.reparacion_s - s_prev.reparacion_s,
                "espera_mantenimiento_bloque_s": (
                    s_curr.espera_mantenimiento_s - s_prev.espera_mantenimiento_s
                ),
                "en_reparacion_fin": s_curr.en_reparacion,
                "en_espera_mantenimiento_fin": s_curr.en_espera_mantenimiento,
                "espera_personal_bloque_s": float(
                    math.fsum(s_curr.espera_personal_s.values())
                    - math.fsum(s_prev.espera_personal_s.values())
                ),
            }
        )

    # Ventana [0, 18.000)
    snap_0 = por_corte[0]
    snap_fin = por_corte[piezas_por_familia]
    dur_total_llegadas_s = piezas_por_familia * intervalo_s
    v0_familias = {}
    for fam in familias:
        sal = snap_fin.terminadas_por_familia[fam]
        wip = snap_fin.wip_por_familia[fam]
        v0_familias[fam] = {
            "entradas": snap_fin.entradas_por_familia[fam],
            "salidas": sal,
            "wip_al_corte": wip,
            "deficit_frente_nominal": piezas_por_familia - sal,
            "caudal_medio_pzh": sal * 3600.0 / dur_total_llegadas_s,
        }

    # Contraste de llenado en 1.080 si está disponible.
    corte_1080 = None
    if CORTE_CONTINUIDAD in por_corte:
        s_1080 = por_corte[CORTE_CONTINUIDAD]
        dur_1080_s = CORTE_CONTINUIDAD * intervalo_s
        corte_1080 = {
            "intervalo_corte": CORTE_CONTINUIDAD,
            "instante_s": s_1080.instante_s,
            "por_familia": {
                fam: {
                    "entradas": s_1080.entradas_por_familia[fam],
                    "salidas": s_1080.terminadas_por_familia[fam],
                    "wip_en_1080": s_1080.wip_por_familia[fam],
                    "caudal_llenado_pzh": (
                        s_1080.terminadas_por_familia[fam] * 3600.0 / dur_1080_s
                    ),
                }
                for fam in familias
            },
        }
        if corte_ciclo2 > CORTE_CONTINUIDAD:
            s_c2 = por_corte[corte_ciclo2]
            dur_post_s = (corte_ciclo2 - CORTE_CONTINUIDAD) * intervalo_s
            corte_1080["tramo_1080_a_inicio_ciclo2"] = {
                fam: {
                    "salidas": (
                        s_c2.terminadas_por_familia[fam]
                        - s_1080.terminadas_por_familia[fam]
                    ),
                    "delta_wip": (
                        s_c2.wip_por_familia[fam] - s_1080.wip_por_familia[fam]
                    ),
                    "caudal_pzh": (
                        (
                            s_c2.terminadas_por_familia[fam]
                            - s_1080.terminadas_por_familia[fam]
                        )
                        * 3600.0
                        / dur_post_s
                    ),
                }
                for fam in familias
            }

    # Ventana [9.000, 18.000) — segundo ciclo de preparaciones
    snap_c2 = por_corte[corte_ciclo2]
    dur_c2_s = (piezas_por_familia - corte_ciclo2) * intervalo_s
    c2_familias = {}
    for fam in familias:
        sal_c2 = (
            snap_fin.terminadas_por_familia[fam] - snap_c2.terminadas_por_familia[fam]
        )
        ent_c2 = (
            snap_fin.entradas_por_familia[fam] - snap_c2.entradas_por_familia[fam]
        )
        wip_ini = snap_c2.wip_por_familia[fam]
        wip_fin = snap_fin.wip_por_familia[fam]
        cohorte = [
            fin_s - llegada_s
            for idx, llegada_s, fin_s in resultado.salidas_piezas.get(fam, ())
            if corte_ciclo2 <= idx < piezas_por_familia
        ]
        esperado_cohorte = piezas_por_familia - corte_ciclo2
        if len(cohorte) != esperado_cohorte:
            raise ValueError(
                f"Cohorte incompleta en {fam}: {len(cohorte)} != {esperado_cohorte}"
            )
        c2_familias[fam] = {
            "entradas": ent_c2,
            "salidas": sal_c2,
            "wip_inicio": wip_ini,
            "wip_fin": wip_fin,
            "delta_wip": wip_fin - wip_ini,
            "caudal_medio_pzh": sal_c2 * 3600.0 / dur_c2_s,
            "estancia_cohorte_media_s": statistics.fmean(cohorte),
            "estancia_cohorte_p95_s": _percentil_lineal(cohorte, 0.95),
        }

    # Diagnóstico de estabilidad por mitades dentro de [corte_ciclo2, piezas_por_familia)
    medio = (corte_ciclo2 + piezas_por_familia) // 2
    mitades_c2 = None
    if medio in por_corte and corte_ciclo2 < medio < piezas_por_familia:
        s_mid = por_corte[medio]
        dur_m1_s = (medio - corte_ciclo2) * intervalo_s
        dur_m2_s = (piezas_por_familia - medio) * intervalo_s
        mitades_c2 = {
            "corte_medio_intervalo": medio,
            "primera_mitad": {
                "caudal_pzh": {
                    fam: (
                        s_mid.terminadas_por_familia[fam]
                        - snap_c2.terminadas_por_familia[fam]
                    )
                    * 3600.0
                    / dur_m1_s
                    for fam in familias
                },
                "delta_wip": {
                    fam: s_mid.wip_por_familia[fam] - snap_c2.wip_por_familia[fam]
                    for fam in familias
                },
                "espera_mantenimiento_h": (
                    s_mid.espera_mantenimiento_s - snap_c2.espera_mantenimiento_s
                )
                / 3600.0,
                "reparacion_h": (s_mid.reparacion_s - snap_c2.reparacion_s) / 3600.0,
                "fallos": s_mid.fallos - snap_c2.fallos,
            },
            "segunda_mitad": {
                "caudal_pzh": {
                    fam: (
                        snap_fin.terminadas_por_familia[fam]
                        - s_mid.terminadas_por_familia[fam]
                    )
                    * 3600.0
                    / dur_m2_s
                    for fam in familias
                },
                "delta_wip": {
                    fam: snap_fin.wip_por_familia[fam] - s_mid.wip_por_familia[fam]
                    for fam in familias
                },
                "espera_mantenimiento_h": (
                    snap_fin.espera_mantenimiento_s - s_mid.espera_mantenimiento_s
                )
                / 3600.0,
                "reparacion_h": (snap_fin.reparacion_s - s_mid.reparacion_s) / 3600.0,
                "fallos": snap_fin.fallos - s_mid.fallos,
            },
        }

    estaciones_c2 = _resumir_estaciones_ventana(
        snap_c2,
        snap_fin,
        parque,
        dur_c2_s,
        recursos_manuales=recursos_manuales,
        calidad_eta=calidad_eta,
    )

    # Ventana de vaciado posterior al fin de llegadas
    tiempo_vaciado_s = resultado.base.makespan_s - dur_total_llegadas_s
    if tiempo_vaciado_s < -1e-6:
        raise ValueError("El makespan no puede ser menor que el fin de llegadas")

    return {
        "ventana_completa_0_18000": {
            "duracion_s": dur_total_llegadas_s,
            "por_familia": v0_familias,
            "fallos": snap_fin.fallos - snap_0.fallos,
            "reparacion_h": (snap_fin.reparacion_s - snap_0.reparacion_s) / 3600.0,
            "espera_mantenimiento_h": (
                (snap_fin.espera_mantenimiento_s - snap_0.espera_mantenimiento_s)
                / 3600.0
            ),
            "en_reparacion_al_corte": snap_fin.en_reparacion,
            "en_espera_mantenimiento_al_corte": snap_fin.en_espera_mantenimiento,
            "espera_personal_total_s": float(
                math.fsum(snap_fin.espera_personal_s.values())
            ),
            "reserva_personal_total_h_persona": float(
                math.fsum(snap_fin.reserva_personal_s.values()) / 3600.0
            ),
            "corte_1080": corte_1080,
            "serie_bloques": serie_bloques,
        },
        "segundo_ciclo_9000_18000": {
            "corte_inicio": corte_ciclo2,
            "corte_fin": piezas_por_familia,
            "duracion_s": dur_c2_s,
            "por_familia": c2_familias,
            "mitades_estabilidad": mitades_c2,
            "fallos": snap_fin.fallos - snap_c2.fallos,
            "reparacion_h": (snap_fin.reparacion_s - snap_c2.reparacion_s) / 3600.0,
            "espera_mantenimiento_h": (
                (snap_fin.espera_mantenimiento_s - snap_c2.espera_mantenimiento_s)
                / 3600.0
            ),
            "en_reparacion_inicio": snap_c2.en_reparacion,
            "en_reparacion_fin": snap_fin.en_reparacion,
            "en_espera_mantenimiento_inicio": snap_c2.en_espera_mantenimiento,
            "en_espera_mantenimiento_fin": snap_fin.en_espera_mantenimiento,
            "espera_personal_total_s": float(
                math.fsum(snap_fin.espera_personal_s.values())
                - math.fsum(snap_c2.espera_personal_s.values())
            ),
            "reserva_personal_total_h_persona": float(
                (
                    math.fsum(snap_fin.reserva_personal_s.values())
                    - math.fsum(snap_c2.reserva_personal_s.values())
                )
                / 3600.0
            ),
            "peticiones_demoradas_total": int(
                sum(snap_fin.peticiones_demoradas.values())
                - sum(snap_c2.peticiones_demoradas.values())
            ),
            "estaciones": estaciones_c2,
        },
        "vaciado": {
            "fin_llegadas_s": dur_total_llegadas_s,
            "tiempo_vaciado_s": max(0.0, tiempo_vaciado_s),
            "duracion_total_campana_s": resultado.base.makespan_s,
            "terminadas_final": dict(resultado.base.terminadas),
            "en_curso_final": int(resultado.base.en_curso),
            "wip_al_corte": dict(snap_fin.wip_por_familia),
            "salidas_durante_vaciado": {
                fam: resultado.base.terminadas[fam]
                - snap_fin.terminadas_por_familia[fam]
                for fam in familias
            },
        },
        "telemetria": {
            "eventos_procesados": int(resultado.eventos_procesados),
            "max_fallos_por_unidad_observado": int(
                resultado.max_fallos_por_unidad_observado
            ),
            "tope_fallos_alcanzado": bool(resultado.tope_fallos_alcanzado),
            "unidades_en_tope_fallos_por_recurso": dict(
                resultado.unidades_en_tope_fallos_por_recurso
            ),
        },
    }


def _dict_estimacion(est: Estimacion) -> dict:
    """Serializa una ``Estimacion`` con su semiamplitud absoluta y relativa."""
    if est.ic95_inf is not None and est.ic95_sup is not None:
        semi = (est.ic95_sup - est.ic95_inf) / 2.0
        semi_rel = semi / est.media if est.media > 0 else None
    else:
        semi = None
        semi_rel = None
    return {
        "media": float(est.media),
        "n": int(est.n),
        "desviacion": float(est.desviacion),
        "ic95_inf": None if est.ic95_inf is None else float(est.ic95_inf),
        "ic95_sup": None if est.ic95_sup is None else float(est.ic95_sup),
        "semiamplitud": None if semi is None else float(semi),
        "semiamplitud_relativa": None if semi_rel is None else float(semi_rel),
    }


def agregar_replicas_ventanas(
    resumenes: list[dict],
    *,
    piloto_n: int = 8,
    fraccion_precision: float = 0.05,
) -> dict:
    """Agrega las réplicas resumidas calculando medias, IC95, precisión y deriva."""
    if not resumenes:
        raise ValueError("sin resumenes para agregar")
    n = len(resumenes)
    familias = det.FAMILIAS
    estaciones_keys = tuple(resumenes[0]["segundo_ciclo_9000_18000"]["estaciones"])
    tiene_oee = (
        "oee_diagnostico_calidad_diseno"
        in resumenes[0]["segundo_ciclo_9000_18000"]["estaciones"][estaciones_keys[0]]
    )

    def _est(valores: list[float]) -> dict:
        return _dict_estimacion(estimar(valores))

    # [0, 18.000)
    v0_fam = {
        fam: {
            "salidas": _est(
                [r["ventana_completa_0_18000"]["por_familia"][fam]["salidas"] for r in resumenes]
            ),
            "caudal_medio_pzh": _est(
                [
                    r["ventana_completa_0_18000"]["por_familia"][fam]["caudal_medio_pzh"]
                    for r in resumenes
                ]
            ),
            "deficit_frente_nominal": _est(
                [
                    r["ventana_completa_0_18000"]["por_familia"][fam][
                        "deficit_frente_nominal"
                    ]
                    for r in resumenes
                ]
            ),
            "wip_al_corte": _est(
                [
                    r["ventana_completa_0_18000"]["por_familia"][fam]["wip_al_corte"]
                    for r in resumenes
                ]
            ),
        }
        for fam in familias
    }

    # [9.000, 18.000)
    c2_fam = {
        fam: {
            "salidas": _est(
                [r["segundo_ciclo_9000_18000"]["por_familia"][fam]["salidas"] for r in resumenes]
            ),
            "caudal_medio_pzh": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam]["caudal_medio_pzh"]
                    for r in resumenes
                ]
            ),
            "wip_inicio": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam]["wip_inicio"]
                    for r in resumenes
                ]
            ),
            "wip_fin": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam]["wip_fin"]
                    for r in resumenes
                ]
            ),
            "delta_wip": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam]["delta_wip"]
                    for r in resumenes
                ]
            ),
            "estancia_cohorte_media_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "estancia_cohorte_media_s"
                    ]
                    for r in resumenes
                ]
            ),
            "estancia_cohorte_p95_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["por_familia"][fam][
                        "estancia_cohorte_p95_s"
                    ]
                    for r in resumenes
                ]
            ),
        }
        for fam in familias
    }

    estaciones_agg = {}
    for rec in estaciones_keys:
        base_rec = resumenes[0]["segundo_ciclo_9000_18000"]["estaciones"][rec]
        entry = {
            "unidades": base_rec["unidades"],
            "es_maquina": base_rec["es_maquina"],
            "utilizacion_reloj": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec]["utilizacion_reloj"]
                    for r in resumenes
                ]
            ),
            "bloqueo_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec]["bloqueo_s"]
                    for r in resumenes
                ]
            ),
            "reparacion_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec]["reparacion_s"]
                    for r in resumenes
                ]
            ),
            "espera_mantenimiento_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "espera_mantenimiento_s"
                    ]
                    for r in resumenes
                ]
            ),
            "disponibilidad_realizada_vdi3423": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "disponibilidad_realizada_vdi3423"
                    ]
                    for r in resumenes
                ]
            ),
            "eficiencia_tecnica_iso22400": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "eficiencia_tecnica_iso22400"
                    ]
                    for r in resumenes
                ]
            ),
            "fallos": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec]["fallos"]
                    for r in resumenes
                ]
            ),
            "espera_personal_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec]["espera_personal_s"]
                    for r in resumenes
                ]
            ),
            "reserva_personal_h_persona": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "reserva_personal_h_persona"
                    ]
                    for r in resumenes
                ]
            ),
            "peticiones_demoradas": _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "peticiones_demoradas"
                    ]
                    for r in resumenes
                ]
            ),
        }
        if tiene_oee:
            entry["oee_diagnostico_calidad_diseno"] = _est(
                [
                    r["segundo_ciclo_9000_18000"]["estaciones"][rec][
                        "oee_diagnostico_calidad_diseno"
                    ]
                    for r in resumenes
                ]
            )
        estaciones_agg[rec] = entry

    cuello = max(
        estaciones_agg.items(),
        key=lambda kv: kv[1]["utilizacion_reloj"]["media"],
    )

    # Serie media por bloques de 180 intervalos
    num_bloques = len(resumenes[0]["ventana_completa_0_18000"]["serie_bloques"])
    serie_bloques_media = []
    for b_idx in range(num_bloques):
        b0 = resumenes[0]["ventana_completa_0_18000"]["serie_bloques"][b_idx]
        serie_bloques_media.append(
            {
                "desde_intervalo": b0["desde_intervalo"],
                "hasta_intervalo": b0["hasta_intervalo"],
                "salidas_por_familia_media": {
                    fam: statistics.fmean(
                        [
                            r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                                "salidas_por_familia"
                            ][fam]
                            for r in resumenes
                        ]
                    )
                    for fam in familias
                },
                "caudal_por_familia_pzh_media": {
                    fam: statistics.fmean(
                        [
                            r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                                "caudal_por_familia_pzh"
                            ][fam]
                            for r in resumenes
                        ]
                    )
                    for fam in familias
                },
                "wip_fin_por_familia_media": {
                    fam: statistics.fmean(
                        [
                            r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                                "wip_fin_por_familia"
                            ][fam]
                            for r in resumenes
                        ]
                    )
                    for fam in familias
                },
                "fallos_bloque_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "fallos_bloque"
                        ]
                        for r in resumenes
                    ]
                ),
                "reparacion_bloque_s_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "reparacion_bloque_s"
                        ]
                        for r in resumenes
                    ]
                ),
                "espera_mantenimiento_bloque_s_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "espera_mantenimiento_bloque_s"
                        ]
                        for r in resumenes
                    ]
                ),
                "en_reparacion_fin_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "en_reparacion_fin"
                        ]
                        for r in resumenes
                    ]
                ),
                "en_espera_mantenimiento_fin_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "en_espera_mantenimiento_fin"
                        ]
                        for r in resumenes
                    ]
                ),
                "espera_personal_bloque_s_media": statistics.fmean(
                    [
                        r["ventana_completa_0_18000"]["serie_bloques"][b_idx][
                            "espera_personal_bloque_s"
                        ]
                        for r in resumenes
                    ]
                ),
            }
        )

    # Estabilidad del segundo ciclo (primera mitad vs segunda mitad)
    con_mitades = [
        r for r in resumenes if r["segundo_ciclo_9000_18000"]["mitades_estabilidad"] is not None
    ]
    if len(con_mitades) == n:
        m1_esp_h = statistics.fmean(
            [
                r["segundo_ciclo_9000_18000"]["mitades_estabilidad"]["primera_mitad"][
                    "espera_mantenimiento_h"
                ]
                for r in con_mitades
            ]
        )
        m2_esp_h = statistics.fmean(
            [
                r["segundo_ciclo_9000_18000"]["mitades_estabilidad"]["segunda_mitad"][
                    "espera_mantenimiento_h"
                ]
                for r in con_mitades
            ]
        )
        m1_caudal = {
            fam: statistics.fmean(
                [
                    r["segundo_ciclo_9000_18000"]["mitades_estabilidad"][
                        "primera_mitad"
                    ]["caudal_pzh"][fam]
                    for r in con_mitades
                ]
            )
            for fam in familias
        }
        m2_caudal = {
            fam: statistics.fmean(
                [
                    r["segundo_ciclo_9000_18000"]["mitades_estabilidad"][
                        "segunda_mitad"
                    ]["caudal_pzh"][fam]
                    for r in con_mitades
                ]
            )
            for fam in familias
        }
        caida_caudal = any(
            m1_caudal[fam] > 0
            and (m1_caudal[fam] - m2_caudal[fam]) / m1_caudal[fam] > 0.01
            for fam in familias
        )
        crece_wip = any(c2_fam[fam]["delta_wip"]["media"] > 5.0 for fam in familias)
        crece_espera_mant = m2_esp_h > max(1.0, 1.5 * m1_esp_h) and (
            statistics.fmean(
                [
                    r["segundo_ciclo_9000_18000"]["en_espera_mantenimiento_fin"]
                    for r in resumenes
                ]
            )
            > statistics.fmean(
                [
                    r["segundo_ciclo_9000_18000"]["en_espera_mantenimiento_inicio"]
                    for r in resumenes
                ]
            )
            + 0.5
        )
        deriva = bool(caida_caudal or crece_wip or crece_espera_mant)
        diagnostico_estabilidad = {
            "mitad1_caudal_pzh_media": m1_caudal,
            "mitad2_caudal_pzh_media": m2_caudal,
            "mitad1_espera_mantenimiento_h_media": m1_esp_h,
            "mitad2_espera_mantenimiento_h_media": m2_esp_h,
            "deriva_detectada": deriva,
            "clasificacion_regimen": (
                "estres_horizonte_finito_con_deriva"
                if deriva
                else "regimen_estable"
            ),
        }
    else:
        diagnostico_estabilidad = {
            "mitad1_caudal_pzh_media": None,
            "mitad2_caudal_pzh_media": None,
            "mitad1_espera_mantenimiento_h_media": None,
            "mitad2_espera_mantenimiento_h_media": None,
            "deriva_detectada": False,
            "clasificacion_regimen": "sin_corte_intermedio",
        }

    # Precisión objetivo del 5 % en medias principales (caudales, estancias, campaña)
    def _evaluar_precision(sub_res: list[dict]) -> dict:
        if len(sub_res) < 2:
            return {"n": len(sub_res), "aplicable": False}
        medias_principales = {}
        for fam in familias:
            medias_principales[f"ciclo2_caudal_{fam}"] = _dict_estimacion(
                estimar(
                    [
                        r["segundo_ciclo_9000_18000"]["por_familia"][fam][
                            "caudal_medio_pzh"
                        ]
                        for r in sub_res
                    ]
                )
            )
            medias_principales[f"ciclo2_estancia_media_{fam}"] = _dict_estimacion(
                estimar(
                    [
                        r["segundo_ciclo_9000_18000"]["por_familia"][fam][
                            "estancia_cohorte_media_s"
                        ]
                        for r in sub_res
                    ]
                )
            )
            medias_principales[f"ciclo2_estancia_p95_{fam}"] = _dict_estimacion(
                estimar(
                    [
                        r["segundo_ciclo_9000_18000"]["por_familia"][fam][
                            "estancia_cohorte_p95_s"
                        ]
                        for r in sub_res
                    ]
                )
            )
        medias_principales["duracion_total_campana_s"] = _dict_estimacion(
            estimar([r["vaciado"]["duracion_total_campana_s"] for r in sub_res])
        )
        rels = {
            k: v["semiamplitud_relativa"]
            for k, v in medias_principales.items()
            if v["semiamplitud_relativa"] is not None
        }
        max_clave = max(rels, key=rels.get)
        return {
            "n": len(sub_res),
            "aplicable": True,
            "objetivo_semiamplitud_relativa": fraccion_precision,
            "precision_5pct_alcanzada": rels[max_clave] <= fraccion_precision,
            "indicador_cuello": max_clave,
            "semiamplitud_relativa_max": rels[max_clave],
            "semiamplitudes_relativas": rels,
        }

    precision_piloto = (
        _evaluar_precision(resumenes[:piloto_n]) if n >= piloto_n else None
    )
    precision_final = _evaluar_precision(resumenes)

    # Corte 1080 agregado si existe
    corte_1080_agg = None
    if resumenes[0]["ventana_completa_0_18000"]["corte_1080"] is not None:
        corte_1080_agg = {
            "intervalo_corte": CORTE_CONTINUIDAD,
            "por_familia": {
                fam: {
                    "salidas": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"]["por_familia"][
                                fam
                            ]["salidas"]
                            for r in resumenes
                        ]
                    ),
                    "wip_en_1080": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"]["por_familia"][
                                fam
                            ]["wip_en_1080"]
                            for r in resumenes
                        ]
                    ),
                    "caudal_llenado_pzh": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"]["por_familia"][
                                fam
                            ]["caudal_llenado_pzh"]
                            for r in resumenes
                        ]
                    ),
                }
                for fam in familias
            },
        }
        if "tramo_1080_a_inicio_ciclo2" in resumenes[0]["ventana_completa_0_18000"]["corte_1080"]:
            corte_1080_agg["tramo_1080_a_inicio_ciclo2"] = {
                fam: {
                    "salidas": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"][
                                "tramo_1080_a_inicio_ciclo2"
                            ][fam]["salidas"]
                            for r in resumenes
                        ]
                    ),
                    "delta_wip": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"][
                                "tramo_1080_a_inicio_ciclo2"
                            ][fam]["delta_wip"]
                            for r in resumenes
                        ]
                    ),
                    "caudal_pzh": _est(
                        [
                            r["ventana_completa_0_18000"]["corte_1080"][
                                "tramo_1080_a_inicio_ciclo2"
                            ][fam]["caudal_pzh"]
                            for r in resumenes
                        ]
                    ),
                }
                for fam in familias
            }

    return {
        "replicas": n,
        "ventana_completa_0_18000": {
            "duracion_s": resumenes[0]["ventana_completa_0_18000"]["duracion_s"],
            "por_familia": v0_fam,
            "fallos": _est(
                [r["ventana_completa_0_18000"]["fallos"] for r in resumenes]
            ),
            "reparacion_h": _est(
                [r["ventana_completa_0_18000"]["reparacion_h"] for r in resumenes]
            ),
            "espera_mantenimiento_h": _est(
                [
                    r["ventana_completa_0_18000"]["espera_mantenimiento_h"]
                    for r in resumenes
                ]
            ),
            "en_reparacion_al_corte": _est(
                [
                    r["ventana_completa_0_18000"]["en_reparacion_al_corte"]
                    for r in resumenes
                ]
            ),
            "en_espera_mantenimiento_al_corte": _est(
                [
                    r["ventana_completa_0_18000"]["en_espera_mantenimiento_al_corte"]
                    for r in resumenes
                ]
            ),
            "espera_personal_total_s": _est(
                [
                    r["ventana_completa_0_18000"]["espera_personal_total_s"]
                    for r in resumenes
                ]
            ),
            "reserva_personal_total_h_persona": _est(
                [
                    r["ventana_completa_0_18000"]["reserva_personal_total_h_persona"]
                    for r in resumenes
                ]
            ),
            "corte_1080": corte_1080_agg,
            "serie_bloques_media": serie_bloques_media,
        },
        "segundo_ciclo_9000_18000": {
            "corte_inicio": resumenes[0]["segundo_ciclo_9000_18000"]["corte_inicio"],
            "corte_fin": resumenes[0]["segundo_ciclo_9000_18000"]["corte_fin"],
            "duracion_s": resumenes[0]["segundo_ciclo_9000_18000"]["duracion_s"],
            "por_familia": c2_fam,
            "fallos": _est(
                [r["segundo_ciclo_9000_18000"]["fallos"] for r in resumenes]
            ),
            "reparacion_h": _est(
                [r["segundo_ciclo_9000_18000"]["reparacion_h"] for r in resumenes]
            ),
            "espera_mantenimiento_h": _est(
                [
                    r["segundo_ciclo_9000_18000"]["espera_mantenimiento_h"]
                    for r in resumenes
                ]
            ),
            "en_reparacion_inicio": _est(
                [
                    r["segundo_ciclo_9000_18000"]["en_reparacion_inicio"]
                    for r in resumenes
                ]
            ),
            "en_reparacion_fin": _est(
                [
                    r["segundo_ciclo_9000_18000"]["en_reparacion_fin"]
                    for r in resumenes
                ]
            ),
            "en_espera_mantenimiento_inicio": _est(
                [
                    r["segundo_ciclo_9000_18000"]["en_espera_mantenimiento_inicio"]
                    for r in resumenes
                ]
            ),
            "en_espera_mantenimiento_fin": _est(
                [
                    r["segundo_ciclo_9000_18000"]["en_espera_mantenimiento_fin"]
                    for r in resumenes
                ]
            ),
            "espera_personal_total_s": _est(
                [
                    r["segundo_ciclo_9000_18000"]["espera_personal_total_s"]
                    for r in resumenes
                ]
            ),
            "reserva_personal_total_h_persona": _est(
                [
                    r["segundo_ciclo_9000_18000"]["reserva_personal_total_h_persona"]
                    for r in resumenes
                ]
            ),
            "peticiones_demoradas_total": _est(
                [
                    r["segundo_ciclo_9000_18000"]["peticiones_demoradas_total"]
                    for r in resumenes
                ]
            ),
            "cuello_botella_reloj": {
                "recurso": cuello[0],
                "utilizacion_reloj_media": cuello[1]["utilizacion_reloj"]["media"],
            },
            "estaciones": estaciones_agg,
            "diagnostico_estabilidad": diagnostico_estabilidad,
        },
        "vaciado": {
            "fin_llegadas_s": resumenes[0]["vaciado"]["fin_llegadas_s"],
            "tiempo_vaciado_s": _est(
                [r["vaciado"]["tiempo_vaciado_s"] for r in resumenes]
            ),
            "duracion_total_campana_s": _est(
                [r["vaciado"]["duracion_total_campana_s"] for r in resumenes]
            ),
            "wip_al_corte": {
                fam: _est([r["vaciado"]["wip_al_corte"][fam] for r in resumenes])
                for fam in familias
            },
            "salidas_durante_vaciado": {
                fam: _est(
                    [r["vaciado"]["salidas_durante_vaciado"][fam] for r in resumenes]
                )
                for fam in familias
            },
        },
        "precision": {
            "piloto": precision_piloto,
            "final": precision_final,
        },
        "telemetria": {
            "eventos_procesados_max": max(
                r["telemetria"]["eventos_procesados"] for r in resumenes
            ),
            "eventos_procesados_media": statistics.fmean(
                [r["telemetria"]["eventos_procesados"] for r in resumenes]
            ),
            "max_fallos_por_unidad_observado": max(
                r["telemetria"]["max_fallos_por_unidad_observado"] for r in resumenes
            ),
            "tope_fallos_alcanzado_en_alguna_replica": any(
                r["telemetria"]["tope_fallos_alcanzado"] for r in resumenes
            ),
        },
    }
