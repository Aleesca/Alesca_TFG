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
from dataclasses import asdict
from itertools import pairwise
from types import SimpleNamespace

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


def percentil(valores: list[float], p: float) -> float:
    """Calcula un percentil lineal sobre una secuencia no vacía."""
    ordenados = sorted(valores)
    pos = (len(ordenados) - 1) * p
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return ordenados[lo]
    return ordenados[lo] + (ordenados[hi] - ordenados[lo]) * (pos - lo)


def _por_familia(campo: str, ini, fin) -> dict[str, int]:
    """Diferencia por familia de un recuento entre dos cortes."""
    antes, despues = getattr(ini, campo), getattr(fin, campo)
    return {fam: despues[fam] - antes[fam] for fam in det.FAMILIAS}


def _averias(ini, fin) -> dict:
    """Fallos, reparación y espera de mantenimiento acumulados entre dos cortes."""
    return {
        "fallos": fin.fallos - ini.fallos,
        "reparacion_h": (fin.reparacion_s - ini.reparacion_s) / 3600.0,
        "espera_mantenimiento_h": (
            fin.espera_mantenimiento_s - ini.espera_mantenimiento_s
        )
        / 3600.0,
    }


def _resumir_estaciones_ventana(
    ini,
    fin,
    parque: dict[str, int],
    duracion_s: float,
    *,
    recursos_manuales: frozenset[str],
    calidad_eta: float | None,
) -> dict[str, dict]:
    """Calcula indicadores por estación por diferencia exacta de acumulados."""

    def dif(campo, recurso, nulo=0.0):
        antes, despues = getattr(ini, campo), getattr(fin, campo)
        return despues.get(recurso, nulo) - antes.get(recurso, nulo)

    estaciones = {}
    for recurso, uds in parque.items():
        proceso = dif("proceso_s", recurso)
        preparacion = dif("preparacion_s", recurso)
        reparacion = dif("reparacion_por_recurso_s", recurso)
        espera = dif("espera_mantenimiento_por_recurso_s", recurso)
        operativo, averia = proceso + preparacion, reparacion + espera
        disponibilidad = (
            operativo / (operativo + averia) if operativo + averia > 0 else 1.0
        )
        estaciones[recurso] = {
            "unidades": uds,
            "es_maquina": recurso not in recursos_manuales,
            "utilizacion_reloj": operativo / (uds * duracion_s),
            "proceso_s": proceso,
            "preparacion_s": preparacion,
            "bloqueo_s": dif("bloqueo_s", recurso),
            "reparacion_s": reparacion,
            "espera_mantenimiento_s": espera,
            "disponibilidad_realizada_vdi3423": disponibilidad,
            "eficiencia_tecnica_iso22400": (
                proceso / (proceso + averia) if proceso + averia > 0 else 1.0
            ),
            "fallos": dif("fallos_por_recurso", recurso),
            "espera_personal_s": dif("espera_personal_s", recurso),
            "reserva_personal_h_persona": dif("reserva_personal_s", recurso) / 3600.0,
            "peticiones_demoradas": dif("peticiones_demoradas", recurso, 0),
        }
        if calidad_eta is not None:
            estaciones[recurso]["oee_diagnostico_calidad_diseno"] = (
                disponibilidad * calidad_eta
            )
    return estaciones


def _cortes_verificados(resultado, intervalo_s: float, piezas: int) -> dict:
    """Indexa los cortes por intervalo y concilia entradas, salidas y WIP en cada uno."""
    ceros = dict.fromkeys(det.FAMILIAS, 0)
    por_corte = {
        0: SimpleNamespace(
            entradas_por_familia=ceros,
            terminadas_por_familia=ceros,
            wip_por_familia=ceros,
            fallos=0,
            reparacion_s=0.0,
            espera_mantenimiento_s=0.0,
            espera_personal_s={},
        )
    }
    for snap in resultado.instantaneas_cortes:
        idx = round(snap.instante_s / intervalo_s)
        if not math.isclose(snap.instante_s, idx * intervalo_s, rel_tol=0.0, abs_tol=1e-6):
            raise ValueError(f"Corte fuera de rejilla nominal: {snap.instante_s}")
        for fam in det.FAMILIAS:
            entradas = snap.entradas_por_familia[fam]
            if snap.wip_por_familia[fam] != entradas - snap.terminadas_por_familia[fam]:
                raise ValueError(f"Descuadre WIP en corte {idx} ({fam})")
            if 1 <= idx <= piezas and entradas != idx:
                raise ValueError(f"Entradas en corte {idx} ({fam}): {entradas} != {idx}")
        por_corte[idx] = snap
    return por_corte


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
    esperadas = dict.fromkeys(det.FAMILIAS, piezas_por_familia)
    if resultado.base.en_curso != 0 or resultado.base.terminadas != esperadas:
        raise ValueError("La replica no vacia exactamente las piezas esperadas")
    if piezas_por_familia % bloque:
        raise ValueError("piezas_por_familia debe ser multiplo de bloque")
    por_corte = _cortes_verificados(resultado, intervalo_s, piezas_por_familia)
    for corte in (corte_ciclo2, piezas_por_familia):
        if corte not in por_corte:
            raise ValueError(f"Falta el corte {corte}")

    def flujo(desde, hasta):
        """Salidas y caudal por familia entre dos cortes."""
        salidas = _por_familia("terminadas_por_familia", por_corte[desde], por_corte[hasta])
        duracion_s = (hasta - desde) * intervalo_s
        return salidas, {fam: n * 3600.0 / duracion_s for fam, n in salidas.items()}

    serie_bloques = []
    for desde, hasta in pairwise(range(0, piezas_por_familia + 1, bloque)):
        ini, fin = por_corte[desde], por_corte[hasta]
        salidas, caudal = flujo(desde, hasta)
        serie_bloques.append(
            {
                "desde_intervalo": desde,
                "hasta_intervalo": hasta,
                "salidas_por_familia": salidas,
                "caudal_por_familia_pzh": caudal,
                "wip_fin_por_familia": dict(fin.wip_por_familia),
                "fallos_bloque": fin.fallos - ini.fallos,
                "reparacion_bloque_s": fin.reparacion_s - ini.reparacion_s,
                "espera_mantenimiento_bloque_s": (
                    fin.espera_mantenimiento_s - ini.espera_mantenimiento_s
                ),
                "en_reparacion_fin": fin.en_reparacion,
                "en_espera_mantenimiento_fin": fin.en_espera_mantenimiento,
                "espera_personal_bloque_s": math.fsum(fin.espera_personal_s.values())
                - math.fsum(ini.espera_personal_s.values()),
            }
        )

    # Contraste de llenado en 1.080 si está disponible.
    snap_c2, snap_fin = por_corte[corte_ciclo2], por_corte[piezas_por_familia]
    corte_1080 = None
    if CORTE_CONTINUIDAD in por_corte:
        s_1080 = por_corte[CORTE_CONTINUIDAD]
        salidas, caudal = flujo(0, CORTE_CONTINUIDAD)
        corte_1080 = {
            "intervalo_corte": CORTE_CONTINUIDAD,
            "instante_s": s_1080.instante_s,
            "por_familia": {
                fam: {
                    "entradas": s_1080.entradas_por_familia[fam],
                    "salidas": salidas[fam],
                    "wip_en_1080": s_1080.wip_por_familia[fam],
                    "caudal_llenado_pzh": caudal[fam],
                }
                for fam in det.FAMILIAS
            },
        }
        if corte_ciclo2 > CORTE_CONTINUIDAD:
            salidas, caudal = flujo(CORTE_CONTINUIDAD, corte_ciclo2)
            delta_wip = _por_familia("wip_por_familia", s_1080, snap_c2)
            corte_1080["tramo_1080_a_inicio_ciclo2"] = {
                fam: {
                    "salidas": salidas[fam],
                    "delta_wip": delta_wip[fam],
                    "caudal_pzh": caudal[fam],
                }
                for fam in det.FAMILIAS
            }

    # Ventana [9.000, 18.000), segundo ciclo de preparaciones.
    salidas_c2, caudal_c2 = flujo(corte_ciclo2, piezas_por_familia)
    entradas_c2 = _por_familia("entradas_por_familia", snap_c2, snap_fin)
    delta_c2 = _por_familia("wip_por_familia", snap_c2, snap_fin)
    c2_familias = {}
    for fam in det.FAMILIAS:
        cohorte = [
            fin_s - llegada_s
            for idx, llegada_s, fin_s in resultado.salidas_piezas.get(fam, ())
            if corte_ciclo2 <= idx < piezas_por_familia
        ]
        if len(cohorte) != piezas_por_familia - corte_ciclo2:
            raise ValueError(f"Cohorte incompleta en {fam}: {len(cohorte)}")
        c2_familias[fam] = {
            "entradas": entradas_c2[fam],
            "salidas": salidas_c2[fam],
            "wip_inicio": snap_c2.wip_por_familia[fam],
            "wip_fin": snap_fin.wip_por_familia[fam],
            "delta_wip": delta_c2[fam],
            "caudal_medio_pzh": caudal_c2[fam],
            "estancia_cohorte_media_s": statistics.fmean(cohorte),
            "estancia_cohorte_p95_s": percentil(cohorte, 0.95),
        }

    # Diagnóstico de estabilidad por mitades de esa misma ventana.
    medio = (corte_ciclo2 + piezas_por_familia) // 2
    mitades_c2 = None
    if medio in por_corte and corte_ciclo2 < medio < piezas_por_familia:
        mitades_c2 = {
            nombre: {
                "caudal_pzh": flujo(desde, hasta)[1],
                "delta_wip": _por_familia(
                    "wip_por_familia", por_corte[desde], por_corte[hasta]
                ),
                **_averias(por_corte[desde], por_corte[hasta]),
            }
            for nombre, desde, hasta in (
                ("primera_mitad", corte_ciclo2, medio),
                ("segunda_mitad", medio, piezas_por_familia),
            )
        }

    fin_llegadas_s = piezas_por_familia * intervalo_s
    tiempo_vaciado_s = resultado.base.makespan_s - fin_llegadas_s
    if tiempo_vaciado_s < -1e-6:
        raise ValueError("El makespan no puede ser menor que el fin de llegadas")
    salidas, caudal = flujo(0, piezas_por_familia)
    duracion_c2_s = (piezas_por_familia - corte_ciclo2) * intervalo_s
    espera_c2 = math.fsum(snap_c2.espera_personal_s.values())
    espera_fin = math.fsum(snap_fin.espera_personal_s.values())
    reserva_c2 = math.fsum(snap_c2.reserva_personal_s.values())
    reserva_fin = math.fsum(snap_fin.reserva_personal_s.values())
    return {
        "ventana_completa_0_18000": {
            "duracion_s": fin_llegadas_s,
            "por_familia": {
                fam: {
                    "entradas": snap_fin.entradas_por_familia[fam],
                    "salidas": salidas[fam],
                    "wip_al_corte": snap_fin.wip_por_familia[fam],
                    "deficit_frente_nominal": piezas_por_familia - salidas[fam],
                    "caudal_medio_pzh": caudal[fam],
                }
                for fam in det.FAMILIAS
            },
            **_averias(por_corte[0], snap_fin),
            "en_reparacion_al_corte": snap_fin.en_reparacion,
            "en_espera_mantenimiento_al_corte": snap_fin.en_espera_mantenimiento,
            "espera_personal_total_s": espera_fin,
            "reserva_personal_total_h_persona": reserva_fin / 3600.0,
            "corte_1080": corte_1080,
            "serie_bloques": serie_bloques,
        },
        "segundo_ciclo_9000_18000": {
            "corte_inicio": corte_ciclo2,
            "corte_fin": piezas_por_familia,
            "duracion_s": duracion_c2_s,
            "por_familia": c2_familias,
            "mitades_estabilidad": mitades_c2,
            **_averias(snap_c2, snap_fin),
            "en_reparacion_inicio": snap_c2.en_reparacion,
            "en_reparacion_fin": snap_fin.en_reparacion,
            "en_espera_mantenimiento_inicio": snap_c2.en_espera_mantenimiento,
            "en_espera_mantenimiento_fin": snap_fin.en_espera_mantenimiento,
            "espera_personal_total_s": espera_fin - espera_c2,
            "reserva_personal_total_h_persona": (reserva_fin - reserva_c2) / 3600.0,
            "peticiones_demoradas_total": sum(snap_fin.peticiones_demoradas.values())
            - sum(snap_c2.peticiones_demoradas.values()),
            "estaciones": _resumir_estaciones_ventana(
                snap_c2,
                snap_fin,
                parque,
                duracion_c2_s,
                recursos_manuales=recursos_manuales,
                calidad_eta=calidad_eta,
            ),
        },
        "vaciado": {
            "fin_llegadas_s": fin_llegadas_s,
            "tiempo_vaciado_s": max(0.0, tiempo_vaciado_s),
            "duracion_total_campana_s": resultado.base.makespan_s,
            "terminadas_final": dict(resultado.base.terminadas),
            "en_curso_final": resultado.base.en_curso,
            "wip_al_corte": dict(snap_fin.wip_por_familia),
            "salidas_durante_vaciado": {
                fam: n - salidas[fam] for fam, n in resultado.base.terminadas.items()
            },
        },
        "telemetria": {
            "eventos_procesados": resultado.eventos_procesados,
            "max_fallos_por_unidad_observado": resultado.max_fallos_por_unidad_observado,
            "tope_fallos_alcanzado": resultado.tope_fallos_alcanzado,
            "unidades_en_tope_fallos_por_recurso": dict(
                resultado.unidades_en_tope_fallos_por_recurso
            ),
        },
    }


def _dict_estimacion(est: Estimacion) -> dict:
    """Serializa una ``Estimacion`` con su semiamplitud absoluta y relativa."""
    semi = relativa = None
    if est.ic95_inf is not None:
        semi = (est.ic95_sup - est.ic95_inf) / 2.0
        relativa = semi / est.media if est.media > 0 else None
    return {**asdict(est), "semiamplitud": semi, "semiamplitud_relativa": relativa}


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
    completas = [r["ventana_completa_0_18000"] for r in resumenes]
    ciclos = [r["segundo_ciclo_9000_18000"] for r in resumenes]
    def _est(valores: list[float]) -> dict:
        return _dict_estimacion(estimar(valores))

    def _agregar_campos(registros: list[dict], campos: tuple[str, ...]) -> dict:
        return {
            campo: _est([registro[campo] for registro in registros]) for campo in campos
        }

    v0_fam = {
        fam: _agregar_campos(
            [r["por_familia"][fam] for r in completas],
            ("salidas", "caudal_medio_pzh", "deficit_frente_nominal", "wip_al_corte"),
        )
        for fam in familias
    }
    c2_fam = {
        fam: _agregar_campos(
            [r["por_familia"][fam] for r in ciclos],
            (
                "salidas",
                "caudal_medio_pzh",
                "wip_inicio",
                "wip_fin",
                "delta_wip",
                "estancia_cohorte_media_s",
                "estancia_cohorte_p95_s",
            ),
        )
        for fam in familias
    }

    campos_estacion = (
        "utilizacion_reloj",
        "bloqueo_s",
        "reparacion_s",
        "espera_mantenimiento_s",
        "disponibilidad_realizada_vdi3423",
        "eficiencia_tecnica_iso22400",
        "fallos",
        "espera_personal_s",
        "reserva_personal_h_persona",
        "peticiones_demoradas",
    )
    estaciones = ciclos[0]["estaciones"]
    if "oee_diagnostico_calidad_diseno" in next(iter(estaciones.values())):
        campos_estacion += ("oee_diagnostico_calidad_diseno",)
    estaciones_agg = {}
    for rec in estaciones:
        registros = [r["estaciones"][rec] for r in ciclos]
        estaciones_agg[rec] = {
            "unidades": registros[0]["unidades"],
            "es_maquina": registros[0]["es_maquina"],
            **_agregar_campos(registros, campos_estacion),
        }
    cuello = max(
        estaciones_agg.items(),
        key=lambda kv: kv[1]["utilizacion_reloj"]["media"],
    )

    # Serie media por bloques de 180 intervalos
    serie_bloques_media = []
    for bloque in zip(*(r["serie_bloques"] for r in completas), strict=True):
        medias = {
            "desde_intervalo": bloque[0]["desde_intervalo"],
            "hasta_intervalo": bloque[0]["hasta_intervalo"],
        }
        for campo in (
            "salidas_por_familia",
            "caudal_por_familia_pzh",
            "wip_fin_por_familia",
        ):
            medias[f"{campo}_media"] = {
                fam: statistics.fmean(b[campo][fam] for b in bloque) for fam in familias
            }
        for campo in (
            "fallos_bloque",
            "reparacion_bloque_s",
            "espera_mantenimiento_bloque_s",
            "en_reparacion_fin",
            "en_espera_mantenimiento_fin",
            "espera_personal_bloque_s",
        ):
            medias[f"{campo}_media"] = statistics.fmean(b[campo] for b in bloque)
        serie_bloques_media.append(medias)

    mitades = [r["mitades_estabilidad"] for r in ciclos]
    m1_caudal = m2_caudal = m1_esp_h = m2_esp_h = None
    deriva, regimen = False, "sin_corte_intermedio"
    if None not in mitades:

        def medias_mitad(nombre):
            datos = [m[nombre] for m in mitades]
            return statistics.fmean(m["espera_mantenimiento_h"] for m in datos), {
                fam: statistics.fmean(m["caudal_pzh"][fam] for m in datos)
                for fam in familias
            }

        m1_esp_h, m1_caudal = medias_mitad("primera_mitad")
        m2_esp_h, m2_caudal = medias_mitad("segunda_mitad")
        caida_caudal = any(
            m1_caudal[fam] > 0
            and (m1_caudal[fam] - m2_caudal[fam]) / m1_caudal[fam] > 0.01
            for fam in familias
        )
        crece_wip = any(c2_fam[fam]["delta_wip"]["media"] > 5.0 for fam in familias)
        crece_espera_mant = m2_esp_h > max(1.0, 1.5 * m1_esp_h) and (
            statistics.fmean(r["en_espera_mantenimiento_fin"] for r in ciclos)
            > statistics.fmean(r["en_espera_mantenimiento_inicio"] for r in ciclos)
            + 0.5
        )
        deriva = bool(caida_caudal or crece_wip or crece_espera_mant)
        regimen = "estres_horizonte_finito_con_deriva" if deriva else "regimen_estable"
    diagnostico_estabilidad = {
        "mitad1_caudal_pzh_media": m1_caudal,
        "mitad2_caudal_pzh_media": m2_caudal,
        "mitad1_espera_mantenimiento_h_media": m1_esp_h,
        "mitad2_espera_mantenimiento_h_media": m2_esp_h,
        "deriva_detectada": deriva,
        "clasificacion_regimen": regimen,
    }

    duracion_campana = _est(
        [r["vaciado"]["duracion_total_campana_s"] for r in resumenes]
    )

    def _evaluar_precision(cantidad: int) -> dict:
        if cantidad < 2:
            return {"n": cantidad, "aplicable": False}
        medias_principales = {}
        for fam in familias:
            for indicador, campo in (
                ("caudal", "caudal_medio_pzh"),
                ("estancia_media", "estancia_cohorte_media_s"),
                ("estancia_p95", "estancia_cohorte_p95_s"),
            ):
                medias_principales[f"ciclo2_{indicador}_{fam}"] = (
                    c2_fam[fam][campo]
                    if cantidad == n
                    else _est([r["por_familia"][fam][campo] for r in ciclos[:cantidad]])
                )
        medias_principales["duracion_total_campana_s"] = (
            duracion_campana
            if cantidad == n
            else _est(
                [r["vaciado"]["duracion_total_campana_s"] for r in resumenes[:cantidad]]
            )
        )
        rels = {
            k: v["semiamplitud_relativa"]
            for k, v in medias_principales.items()
            if v["semiamplitud_relativa"] is not None
        }
        max_clave = max(rels, key=rels.get)
        return {
            "n": cantidad,
            "aplicable": True,
            "objetivo_semiamplitud_relativa": fraccion_precision,
            "precision_5pct_alcanzada": rels[max_clave] <= fraccion_precision,
            "indicador_cuello": max_clave,
            "semiamplitud_relativa_max": rels[max_clave],
            "semiamplitudes_relativas": rels,
        }

    precision_final = _evaluar_precision(n)
    precision_piloto = _evaluar_precision(piloto_n) if n >= piloto_n else None

    corte_1080_agg = None
    if completas[0]["corte_1080"] is not None:
        cortes = [r["corte_1080"] for r in completas]
        corte_1080_agg = {
            "intervalo_corte": CORTE_CONTINUIDAD,
            "por_familia": {
                fam: _agregar_campos(
                    [c["por_familia"][fam] for c in cortes],
                    ("salidas", "wip_en_1080", "caudal_llenado_pzh"),
                )
                for fam in familias
            },
        }
        tramo = "tramo_1080_a_inicio_ciclo2"
        if tramo in cortes[0]:
            corte_1080_agg[tramo] = {
                fam: _agregar_campos(
                    [c[tramo][fam] for c in cortes],
                    ("salidas", "delta_wip", "caudal_pzh"),
                )
                for fam in familias
            }

    averias = ("fallos", "reparacion_h", "espera_mantenimiento_h")
    personal = ("espera_personal_total_s", "reserva_personal_total_h_persona")
    return {
        "replicas": n,
        "ventana_completa_0_18000": {
            "duracion_s": completas[0]["duracion_s"],
            "por_familia": v0_fam,
            **_agregar_campos(
                completas,
                (
                    *averias,
                    "en_reparacion_al_corte",
                    "en_espera_mantenimiento_al_corte",
                    *personal,
                ),
            ),
            "corte_1080": corte_1080_agg,
            "serie_bloques_media": serie_bloques_media,
        },
        "segundo_ciclo_9000_18000": {
            "corte_inicio": ciclos[0]["corte_inicio"],
            "corte_fin": ciclos[0]["corte_fin"],
            "duracion_s": ciclos[0]["duracion_s"],
            "por_familia": c2_fam,
            **_agregar_campos(
                ciclos,
                (
                    *averias,
                    "en_reparacion_inicio",
                    "en_reparacion_fin",
                    "en_espera_mantenimiento_inicio",
                    "en_espera_mantenimiento_fin",
                    *personal,
                    "peticiones_demoradas_total",
                ),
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
            "duracion_total_campana_s": duracion_campana,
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
