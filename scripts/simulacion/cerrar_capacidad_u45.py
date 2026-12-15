"""Cierre de capacidad de U-45-COM: balance anual, capacidad estática y barrido DES.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/cerrar_capacidad_u45.py
"""

from __future__ import annotations

import argparse
import json
import math
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from datetime import date

import almacen_datos as datos
import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
from contrastar_disponibilidad_estocastica import RECURSOS_MANUALES
from programacion_turnos_u45 import construir_calendario_anual_2025
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import MAX_FALLOS_POR_UNIDAD, Politica
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.resultados import estimar

DESTINO = "data/fabricacion/resultados/cierre-capacidad-u45.json"
BUENAS = rechazo.calcular()["buenas_por_familia"]
PIEZAS = 9000
PIEZAS_CIERRE = 18000
PIEZAS_REINICIO = 1800
REPLICAS = 12
REPLICAS_CIERRE = 12
CADENCIA_CIERRE_ALT_A = 53.906
HORAS_ADICIONALES_ALT_B = 10.6
HORAS_CIVILES_ANUALES = 8760.0
MARGENES_NOMINAL = (1.0, 1.02, 1.04, 1.06)
MARGENES_AVERIAS = (1.0, 1.02, 1.04)


muestras_destructivas = piloto.muestras_destructivas


def entradas_requeridas(familia, clave):
    """Entradas que cubren la demanda y las muestras destructivas que ellas generan.

    ``clave`` elige el rendimiento puntual (``entradas_esperadas_por_familia``) o la
    reserva binomial (``entradas_planificadas_por_familia``).
    """
    muestras = 0
    while True:
        entradas = rechazo.calcular(buenas=BUENAS + muestras)[clave]
        siguientes = muestras_destructivas(familia, entradas)
        if siguientes == muestras:
            return entradas, muestras
        muestras = siguientes


def balance_anual(perdidas, takt):
    """Contrasta las brutas del calendario con la demanda, por familia."""
    calidad = rechazo.calcular()
    eta = calidad["calidad_estimada"]
    tasas = {
        "eta_puntual": calidad["rechazo_estimado"],
        "p_U": calidad["rechazo_limite_superior"],
    }
    criterios = {
        "eta_puntual": "entradas_esperadas_por_familia",
        "p_U": "entradas_planificadas_por_familia",
    }
    horas = piloto.HORAS_ANUALES
    familias = {}
    for f in det.FAMILIAS:
        brutas = math.floor(horas * 3600 / takt - perdidas[f])
        muestras = muestras_destructivas(f, brutas)
        buenas = math.floor(brutas * eta)
        requerido = {}
        for nombre, clave in criterios.items():
            entradas, consumo = entradas_requeridas(f, clave)
            requerido[nombre] = {
                "entradas": entradas,
                "muestras_destructivas": consumo,
                "brutas_adicionales": entradas - brutas,
                "cadencia_necesaria_pz_h": (entradas + perdidas[f]) / horas,
                "horas_necesarias_al_takt": (entradas + perdidas[f]) * takt / 3600,
            }
        familias[f] = {
            "perdida_transicion_piezas": perdidas[f],
            "brutas_al_takt": brutas,
            "buenas_esperadas": buenas,
            "muestras_destructivas": muestras,
            "entregables_esperadas": buenas - muestras,
            "margen_entregables": buenas - muestras - BUENAS,
            "probabilidad_cumplir": {
                nombre: rechazo.binomial_cdf(brutas - BUENAS - muestras, brutas, p)
                for nombre, p in tasas.items()
            },
            "requerido": requerido,
        }
    return {
        "rendimiento_puntual": eta,
        "rechazo_cota_superior_p_U": calidad["rechazo_limite_superior"],
        "probabilidad_exigida_por_familia": 1 - calidad["alpha_produccion_por_familia"],
        "por_familia": familias,
    }


def capacidad_estatica(entradas, disponibilidades, fraccion_manual):
    """Cota de cadencia común por familia de cada recurso, sin colas ni acoplamiento.

    Las máquinas descuentan la disponibilidad de cada escenario y los puestos
    manuales la fracción utilizable. El personal descuenta su pausa de turno.
    """
    rutas, parque, takt, opciones = entradas
    grupos = opciones["grupo_por_recurso"]
    cargas = defaultdict(lambda: defaultdict(float))
    for f, ruta in rutas.items():
        for recurso, carga in det._cargas_modelo({f: ruta}).items():
            cargas["puesto", recurso][f] += carga
        for i, paso in enumerate(ruta, 1):
            for sub in paso.suboperaciones:
                manual = sum(
                    fase.duracion_s
                    for fase in opciones["fases"][sub.id]
                    if fase.manual
                )
                cargas["personal", grupos[paso.recurso]][f] += (
                    manual / paso.piezas_ciclo
                    + sub.preparacion_s / sub.lote_preparacion
                )
            for auditoria in opciones["auditorias"].get((f, i), ()):
                cargas["laboratorio", "tecnico"][f] += (
                    auditoria.tecnico_s / auditoria.cada
                )
                cargas["laboratorio", auditoria.equipo][f] += (
                    auditoria.equipo_s / auditoria.cada
                )
            for tramo in opciones["cadenas"].get((f, i), ()):
                cargas["manutencion", tramo.grupo][f] += (
                    tramo.recogida_s
                    + tramo.ida_s
                    + tramo.deposito_s
                    + tramo.retorno_s
                ) / tramo.carga

    objetivo = 3600 / takt
    unidades_por_tipo = {
        "puesto": parque.__getitem__,
        "personal": opciones["dotacion"].__getitem__,
        "laboratorio": lambda _: 1,
        "manutencion": opciones["flota"].__getitem__,
    }
    restricciones = []
    for (tipo, nombre), por_familia in cargas.items():
        total = math.fsum(por_familia.values())
        if not total:
            continue
        unidades = unidades_por_tipo[tipo](nombre)
        capacidad = {}
        capacidad_sin_reserva = {}
        for escenario, disponibilidad in disponibilidades.items():
            if tipo == "puesto":
                factor = (
                    fraccion_manual if nombre in RECURSOS_MANUALES else disponibilidad
                )
                factor_sin_res = (
                    1.0 if nombre in RECURSOS_MANUALES else disponibilidad
                )
            elif tipo == "personal":
                factor = 1 - piloto.PAUSA_S / piloto.TURNO_S
                factor_sin_res = 1.0
            else:
                factor = 1.0
                factor_sin_res = 1.0
            capacidad[escenario] = unidades * 3600 * factor / total
            capacidad_sin_reserva[escenario] = unidades * 3600 * factor_sin_res / total
        restricciones.append(
            {
                "tipo": tipo,
                "nombre": nombre,
                "unidades": unidades,
                "carga_s_por_entrada": dict(por_familia),
                "capacidad_pz_h": capacidad,
                "capacidad_sin_reserva_manual_pz_h": capacidad_sin_reserva,
                "holgura_pct": {
                    e: 100 * (c / objetivo - 1) for e, c in capacidad.items()
                },
            }
        )
    restricciones.sort(key=lambda r: min(r["capacidad_pz_h"].values()))
    cuellos = {
        f: {
            escenario: min(
                (r for r in restricciones if f in r["carga_s_por_entrada"]),
                key=lambda r: r["capacidad_pz_h"][escenario],
            )["nombre"]
            for escenario in disponibilidades
        }
        for f in det.FAMILIAS
    }
    return {"cuello_por_familia": cuellos, "restricciones": restricciones}


def _metricas_ventana(cortes_por_hora, ini_h, med_h, fin_h):
    """Calcula caudal, mitades, balance de WIP y pendiente OLS en [ini_h, fin_h]."""
    ini, med, fin = cortes_por_hora[ini_h], cortes_por_hora[med_h], cortes_por_hora[fin_h]
    cortes_v = [
        cortes_por_hora[h]
        for h in sorted(cortes_por_hora)
        if ini_h <= h <= fin_h
    ]
    horas = [s["hora"] for s in cortes_v]
    n = len(horas)
    sh = math.fsum(horas)
    sh2 = math.fsum(h * h for h in horas)
    denom = n * sh2 - sh * sh
    salida = {}
    for f in det.FAMILIAS:
        w = [s["wip"][f] for s in cortes_v]
        sw = math.fsum(w)
        shw = math.fsum(h * wi for h, wi in zip(horas, w, strict=True))
        pendiente = (n * shw - sh * sw) / denom if (n >= 2 and denom) else 0.0
        salida[f] = {
            "tramos": [
                {
                    "inicio_h": a["hora"],
                    "fin_h": b["hora"],
                    "caudal_pz_h": (b["salidas"][f] - a["salidas"][f])
                    / (b["hora"] - a["hora"]),
                    "wip_inicio": a["wip"][f],
                    "wip_fin": b["wip"][f],
                }
                for a, b in ((ini, med), (med, fin))
            ],
            "caudal_pz_h": (fin["salidas"][f] - ini["salidas"][f])
            / (fin["hora"] - ini["hora"]),
            "wip_inicio": ini["wip"][f],
            "wip_fin": fin["wip"][f],
            "delta_wip": fin["wip"][f] - ini["wip"][f],
            "pendiente_wip_pz_h": pendiente,
        }
    return salida


def _correr_caso(argumentos):
    """Ejecuta una trayectoria y devuelve métricas por etapa, vaciado y transición."""
    if len(argumentos) == 8:
        clave, politica, entradas, piezas, rng, con_estabilidad, corte_eval_s, pausa_cal = argumentos
    else:
        clave, politica, entradas, piezas, rng, con_estabilidad, corte_eval_s = argumentos
        pausa_cal = None
    resultado, _, _ = piloto._correr(
        entradas,
        piezas,
        politica,
        rng,
        corte_eval_s=corte_eval_s,
        pausa_calendario=pausa_cal,
    )
    salida = {
        "arranque_y_vaciado": resultado["arranque_y_vaciado"],
        "picos": resultado["picos"],
        "horas_llegadas": resultado["horas_llegadas"],
        "hora_corte_evaluacion": resultado["hora_corte_evaluacion"],
        "entradas_por_familia": resultado["entradas_por_familia"],
        "salidas_al_corte": resultado["salidas_al_corte"],
        "conformes_al_corte": resultado["conformes_al_corte"],
        "wip_al_corte": resultado["wip_al_corte"],
        "wip_etapas_al_corte": resultado["wip_etapas_al_corte"],
        "transicion_agosto": resultado["transicion_agosto"],
        "retenidas_al_corte": resultado["retenidas_al_corte"],
        "salidas_tras_vaciado": resultado["salidas_tras_vaciado"],
        "horas_hasta_ultima_salida": resultado["horas_hasta_ultima_salida"],
        "horas_hasta_vaciado_operativo": resultado["horas_hasta_vaciado_operativo"],
        "fallos_antes_corte": resultado["fallos_antes_corte"],
        "fallos_incluido_vaciado": resultado["fallos_incluido_vaciado"],
        "espera_mantenimiento_total_h": resultado["espera_mantenimiento_total_h"],
        "espera_personal_h": resultado["espera_personal_h"],
        "mantenimiento_detalle": resultado["mantenimiento_detalle"],
        "regimen_39_2": resultado["regimen_39_2"],
        "laboratorio": resultado["laboratorio"],
    }
    if con_estabilidad:
        cortes_turno = [s for s in resultado["cortes"] if (s["hora"] / 8).is_integer()]
        por_hora = {round(s["hora"]): s for s in cortes_turno}
        if 16 in por_hora and 88 in por_hora and 160 in por_hora:
            salida["estabilidad"] = _metricas_ventana(por_hora, 16, 88, 160)
        else:
            salida["estabilidad"] = piloto._tramos(resultado)
        if 16 in por_hora and 152 in por_hora and 184 in por_hora and 320 in por_hora:
            salida["ventanas_largas"] = {
                "ciclo_1_16_152h": _metricas_ventana(por_hora, 16, 80, 152),
                "ciclo_2_184_320h": _metricas_ventana(por_hora, 184, 248, 320),
                "combinada_16_320h": _metricas_ventana(por_hora, 16, 168, 320),
            }
    return clave, salida


def _colas_mayores(corridas, numero=5):
    """Recursos con mayor pico de cola en cualquiera de las trayectorias."""
    picos = defaultdict(int)
    for corrida in corridas:
        for recurso, cola in corrida["picos"]["cola_recurso_piezas"].items():
            picos[recurso] = max(picos[recurso], cola)
    return dict(sorted(picos.items(), key=lambda kv: (-kv[1], kv[0]))[:numero])


def _resumir_nominal(corrida):
    """Caudal de ventana, deriva del WIP y pico de una trayectoria sin averías."""
    return {
        f: {
            "caudal_pz_h": math.fsum(
                t["caudal_pz_h"] for t in corrida["estabilidad"][f]["tramos"]
            )
            / 2,
            "pendiente_wip_pz_h": corrida["estabilidad"][f]["pendiente_wip_pz_h"],
            "wip_maximo": corrida["picos"]["wip_familia_piezas"][f],
        }
        for f in det.FAMILIAS
    }


def _resumir_averias(corridas):
    """IC entre réplicas y máximos de WIP y colas de un escenario."""
    estadistica = piloto._estadistica_caudal(corridas)
    return {
        "familias": {
            f: {
                "caudal_pz_h": estadistica[f]["ventana"],
                "pendiente_wip_pz_h": estadistica[f]["pendiente_wip_pz_h"],
                "wip_maximo": max(
                    c["picos"]["wip_familia_piezas"][f] for c in corridas
                ),
            }
            for f in det.FAMILIAS
        },
        "cola_mantenimiento_maxima": max(
            c["picos"]["cola_mantenimiento_unidades"] for c in corridas
        ),
        "cola_laboratorio_maxima": max(
            c["picos"]["cola_lab_muestras"] for c in corridas
        ),
        "colas_recurso_maximas": _colas_mayores(corridas),
    }


def _resumir_resolucion_y_sesgo(corridas_por_alt, cupos_info):
    """Separa incertidumbre estadística (IC95) vs sesgo de ventana en las corridas largas (334 h)."""
    margen_critico = cupos_info["margen_cig_pz_h"]
    resumen = {}
    for alt_id, por_esc in corridas_por_alt.items():
        res_alt = {}
        for esc_id in ("A996_base", "A980_ZF"):
            corridas = por_esc[esc_id]
            por_fam = {}
            for f in det.FAMILIAS:
                w1 = [c["ventanas_largas"]["ciclo_1_16_152h"][f]["caudal_pz_h"] for c in corridas]
                w2 = [c["ventanas_largas"]["ciclo_2_184_320h"][f]["caudal_pz_h"] for c in corridas]
                comb = [c["ventanas_largas"]["combinada_16_320h"][f]["caudal_pz_h"] for c in corridas]
                pend = [c["ventanas_largas"]["combinada_16_320h"][f]["pendiente_wip_pz_h"] for c in corridas]
                dwip = [c["ventanas_largas"]["combinada_16_320h"][f]["delta_wip"] for c in corridas]
                est_w1 = estimar(w1)
                est_w2 = estimar(w2)
                est_comb = estimar(comb)
                est_pend = estimar(pend)
                semi_comb = (
                    (est_comb.ic95_sup - est_comb.ic95_inf) / 2.0
                    if est_comb.ic95_inf is not None
                    else 0.0
                )
                n_req = (
                    math.ceil((1.96 * est_comb.desviacion / margen_critico) ** 2)
                    if margen_critico > 0
                    else None
                )
                sesgo_ventana = est_w2.media - est_w1.media
                por_fam[f] = {
                    "ciclo_1_16_152h": asdict(est_w1),
                    "ciclo_2_184_320h": asdict(est_w2),
                    "combinada_16_320h": asdict(est_comb),
                    "sesgo_entre_ventanas_w2_menos_w1_pz_h": round(sesgo_ventana, 4),
                    "incertidumbre_estadistica_semi_ic95_pz_h": round(semi_comb, 4),
                    "pendiente_wip_304h_pz_h": asdict(est_pend),
                    "delta_wip_304h_medio_pz": round(sum(dwip) / len(dwip), 2),
                    "pendiente_positiva_significativa": (
                        est_pend.ic95_inf is not None and est_pend.ic95_inf > 0
                    ),
                    "replicas_necesarias_para_resolver_margen": n_req,
                }
            res_alt[esc_id] = por_fam
        resumen[alt_id] = res_alt
    return resumen


def _resumir_regimen_39_2(corridas):
    """Promedia las métricas de horas y utilización en régimen de 39+2 para Costes."""
    regs = [c["regimen_39_2"] for c in corridas if c.get("regimen_39_2")]
    if not regs:
        return None
    n = len(regs)
    grupos = list(regs[0]["personal"]["por_grupo"])
    flotas = list(regs[0].get("manutencion_flota_utilizacion_pct", {}))
    return {
        "ventana_h": f"{regs[0]['ventana_inicio_h']:.0f}-{regs[0]['ventana_fin_h']:.0f}",
        "duracion_ventana_h": regs[0]["duracion_h"],
        "maquinas": {
            "proceso_total_h": round(sum(r["maquinas"]["proceso_total_h"] for r in regs) / n, 2),
            "preparacion_total_h": round(sum(r["maquinas"]["preparacion_total_h"] for r in regs) / n, 2),
            "bloqueo_total_h": round(sum(r["maquinas"]["bloqueo_total_h"] for r in regs) / n, 2),
            "reparacion_total_h": round(sum(r["maquinas"]["reparacion_total_h"] for r in regs) / n, 2),
            "espera_mantenimiento_total_h": round(sum(r["maquinas"]["espera_mantenimiento_total_h"] for r in regs) / n, 2),
        },
        "personal_39_2": {
            "directos_por_turno": regs[0]["personal"]["directos_por_turno"],
            "horas_reserva_manual_h_persona": round(sum(r["personal"]["horas_reserva_manual_h_persona"] for r in regs) / n, 2),
            "horas_espera_h_persona": round(sum(r["personal"]["horas_espera_h_persona"] for r in regs) / n, 2),
            "horas_desplazamiento_est_h_persona": round(sum(r["personal"]["horas_desplazamiento_est_h_persona"] for r in regs) / n, 2),
            "utilizacion_manual_directos_pct": round(sum(r["personal"]["utilizacion_manual_directos_pct"] for r in regs) / n, 2),
            "utilizacion_con_desplazamiento_pct": round(sum(r["personal"]["utilizacion_con_desplazamiento_pct"] for r in regs) / n, 2),
            "por_grupo": {
                g: {
                    "dotacion": regs[0]["personal"]["por_grupo"][g]["dotacion"],
                    "utilizacion_manual_sobre_turno_pct": round(
                        sum(r["personal"]["por_grupo"][g]["utilizacion_manual_sobre_turno_pct"] for r in regs) / n,
                        2,
                    ),
                }
                for g in grupos
            },
        },
        "manutencion_flota_utilizacion_pct": {
            g: round(sum(r["manutencion_flota_utilizacion_pct"][g] for r in regs) / n, 2)
            for g in flotas
            if regs[0]["manutencion_flota_utilizacion_pct"][g] is not None
        },
    }


def _calendario_anual_u45():
    """Construye los hitos reales del calendario Tarancón 2025 (pre/agosto/post)."""
    cal = construir_calendario_anual_2025()
    dias = [date.fromisoformat(iso) for iso in cal["fechas_abiertas"]]
    pre_agosto = sum(1 for d in dias if d < date(2025, 8, 1))
    post_agosto = sum(1 for d in dias if d >= date(2025, 8, 22))
    dias_agosto = (date(2025, 8, 22) - date(2025, 8, 1)).days
    if pre_agosto + post_agosto != len(dias):
        raise ValueError("El calendario contiene días productivos dentro del cierre de agosto")
    h_pre = float(pre_agosto * 24)
    h_agosto = float(dias_agosto * 24)
    h_post_a = float(post_agosto * 24)
    h_post_b = h_post_a + HORAS_ADICIONALES_ALT_B
    return {
        "dias_productivos_anuales": len(dias),
        "dias_pre_agosto": pre_agosto,
        "dias_cierre_agosto": dias_agosto,
        "dias_post_agosto": post_agosto,
        "horas_pre_agosto": h_pre,
        "horas_cierre_agosto": h_agosto,
        "horas_post_agosto_alt_a": h_post_a,
        "horas_post_agosto_alt_b": h_post_b,
        "corte_civil_alt_a_h": h_pre + h_agosto + h_post_a,
        "corte_civil_alt_b_h": h_pre + h_agosto + h_post_b,
        "pausa_calendario_s": (h_pre * 3600.0, (h_pre + h_agosto) * 3600.0),
    }


def _coberturas_mantenimiento():
    """Carga los escenarios efectivos de cobertura de mantenimiento desde cobertura-turno-u45."""
    mant = datos.load(piloto.COBERTURA_TURNO, pointer="/mantenimiento")
    prev_lv_h = float(mant["plan_preventivo_estimado"]["horas_lv_anuales"])
    refuerzos = mant["conciliacion_y_refuerzo_disponibilidad"]["refuerzo_para_98pct"]
    espec = {"mec": 1, "elec": 1, "poli": 1}
    esp_5 = dict(refuerzos["refuerzo_5_tecnicos_1_1_3_prev_fuera_turno"]["tecnicos_turno"])
    esp_5.pop("total", None)
    esp_6 = dict(refuerzos["refuerzo_6_tecnicos_1_1_4_prev_interno"]["tecnicos_turno"])
    esp_6.pop("total", None)
    return {
        "prev_lv_h": prev_lv_h,
        "cov3_prev_interno": {
            "especialidades": espec,
            "reparto_mec": 0.70,
            "preventivo_lv_h": prev_lv_h,
            "bloques_turno": 4,
        },
        "cov5_prev_fuera_turno": {
            "especialidades": esp_5,
            "reparto_mec": 0.70,
            "preventivo_lv_h": 0.0,
            "bloques_turno": 4,
        },
        "cov6_prev_interno": {
            "especialidades": esp_6,
            "reparto_mec": 0.70,
            "preventivo_lv_h": prev_lv_h,
            "bloques_turno": 4,
        },
    }


def _margen_ventana(entradas, takt, brutas_posibles, cupo):
    """Cuantifica el adelanto de la parada al descartar la última carga parcial."""
    intervalos = PIEZAS_CIERRE - entradas
    return {
        "margen_simulado_h": round(intervalos * takt / 3600, 3),
        "piezas_omitidas_por_redondeo": intervalos - max(0, brutas_posibles - cupo),
    }


def _resumir_corte_anual_exacto(corridas_anuales, cal_info, cupos, calidad):
    """Consolida las corridas anuales exactas (303.461/303.461/303.768) en A y B con CRN."""
    if not corridas_anuales:
        return None
    p_u = calidad["rechazo_limite_superior"]
    exigida = 1 - calidad["alpha_produccion_por_familia"]
    escenarios = (
        "R0_nominal",
        "A996_base",
        "A980_ZF",
        "A980_cov3_prev_interno",
        "A980_cov5_prev_fuera_turno",
        "A980_cov6_prev_interno",
    )
    detalle = {}
    for esc_id in escenarios:
        if ("A", esc_id) not in corridas_anuales or ("B", esc_id) not in corridas_anuales:
            continue
        por_alt = {}
        for alt_id in ("A", "B"):
            c = corridas_anuales[alt_id, esc_id]
            por_fam = {}
            for f in det.FAMILIAS:
                cupo = cupos[f]
                sal_corte = int(c["salidas_al_corte"][f])
                wip_corte = int(c["wip_al_corte"][f])
                # Balance sin WIP inicial (arranque en vacío el 2 de enero y cierre en diciembre).
                p_sin_wip = rechazo.binomial_cdf(
                    max(0, sal_corte - BUENAS - muestras_destructivas(f, sal_corte)),
                    max(1, sal_corte),
                    p_u,
                )
                # Balance cíclico estacionario (WIP_ene = WIP_dic): compensa la pérdida de enero.
                sal_ciclico = min(cupo, sal_corte + wip_corte)
                p_ciclico = rechazo.binomial_cdf(
                    max(0, sal_ciclico - BUENAS - muestras_destructivas(f, sal_ciclico)),
                    max(1, sal_ciclico),
                    p_u,
                )
                etapas = c["wip_etapas_al_corte"][f]
                por_fam[f] = {
                    "cupo_exacto": cupo,
                    "entradas_anuales": int(c["entradas_por_familia"][f]),
                    "salidas_al_corte_diciembre": sal_corte,
                    "wip_al_corte_diciembre": wip_corte,
                    "deficit_vs_cupo_sin_wip_ini": cupo - sal_corte,
                    "salidas_tras_vaciado_final": int(c["salidas_tras_vaciado"][f]),
                    "piezas_omitidas_por_redondeo": 0,
                    "ultima_carga_parcial_transporte_pz": (cupo % 12) if f != "CIG" else 0,
                    "cargas_36_exactas_cig": (cupo // 36) if f == "CIG" else None,
                    "ultimo_lote_tap03_pz": (cupo % 4) if f == "TAP" else None,
                    "vaciado_desde_ultima_entrada_h": round(
                        c["arranque_y_vaciado"][f]["vaciado_desde_corte_h"], 3
                    ),
                    "wip_max_anual_pz": int(c["picos"]["wip_familia_piezas"][f]),
                    "retencion_pico_pz": int(c["picos"]["retencion_auditoria_piezas"][f]),
                    "retencion_pico_bastidores": int(c["picos"]["retencion_auditoria_bastidores"][f]),
                    "bloqueo_retencion_eventos": int(
                        c["picos"]["bloqueo_retencion_eventos"].get(f, 0)
                    ),
                    "bloqueo_retencion_h": float(
                        c["picos"]["bloqueo_retencion_h"].get(f, 0.0)
                    ),
                    "liberadas_directas": int(etapas["liberadas_directas"]),
                    "liberadas_desde_retencion": int(etapas["liberadas_retencion"]),
                    "etapas_al_corte": etapas["etapas"],
                    "cumple_p_U_sin_wip_ini": p_sin_wip >= exigida,
                    "probabilidad_p_U_sin_wip_ini": p_sin_wip,
                    "cumple_p_U_ciclico": p_ciclico >= exigida,
                    "probabilidad_p_U_ciclico": p_ciclico,
                }
            por_alt[f"alternativa_{alt_id}"] = {
                "hora_corte_evaluacion_civil_h": c["hora_corte_evaluacion"],
                "horas_llegadas_civil_h": c["horas_llegadas"],
                "horas_vaciado_total_civil_h": round(c["horas_hasta_vaciado_operativo"], 3),
                "transicion_agosto": c["transicion_agosto"],
                "fallos_antes_corte": int(c["fallos_antes_corte"]),
                "espera_mantenimiento_total_h": round(c["espera_mantenimiento_total_h"], 2),
                "espera_personal_total_h": round(c["espera_personal_h"], 2),
                "mantenimiento_detalle": c["mantenimiento_detalle"],
                "colas_recurso_max_pz": {
                    k: v
                    for k, v in sorted(
                        c["picos"]["cola_recurso_piezas"].items(),
                        key=lambda kv: (-kv[1], kv[0]),
                    )
                    if v > 0
                },
                "por_familia": por_fam,
            }
        delta_b_menos_a = {
            f: {
                "salidas_corte_b_menos_a": (
                    por_alt["alternativa_B"]["por_familia"][f]["salidas_al_corte_diciembre"]
                    - por_alt["alternativa_A"]["por_familia"][f]["salidas_al_corte_diciembre"]
                ),
                "wip_corte_b_menos_a": (
                    por_alt["alternativa_B"]["por_familia"][f]["wip_al_corte_diciembre"]
                    - por_alt["alternativa_A"]["por_familia"][f]["wip_al_corte_diciembre"]
                ),
                "wip_max_b_menos_a": (
                    por_alt["alternativa_B"]["por_familia"][f]["wip_max_anual_pz"]
                    - por_alt["alternativa_A"]["por_familia"][f]["wip_max_anual_pz"]
                ),
            }
            for f in det.FAMILIAS
        }
        detalle[esc_id] = {
            **por_alt,
            "contraste_crn_B_menos_A": {
                "espera_mant_b_menos_a_h": round(
                    por_alt["alternativa_B"]["espera_mantenimiento_total_h"]
                    - por_alt["alternativa_A"]["espera_mantenimiento_total_h"],
                    2,
                ),
                "fallos_b_menos_a": (
                    por_alt["alternativa_B"]["fallos_antes_corte"]
                    - por_alt["alternativa_A"]["fallos_antes_corte"]
                ),
                "por_familia": delta_b_menos_a,
            },
        }
    return {
        "calendario_tarancon_2025": {
            "dias_productivos": cal_info["dias_productivos_anuales"],
            "horas_pre_agosto": cal_info["horas_pre_agosto"],
            "horas_cierre_agosto": cal_info["horas_cierre_agosto"],
            "horas_post_agosto_alt_a": cal_info["horas_post_agosto_alt_a"],
            "horas_post_agosto_alt_b": cal_info["horas_post_agosto_alt_b"],
            "corte_civil_alt_a_h": cal_info["corte_civil_alt_a_h"],
            "corte_civil_alt_b_h": cal_info["corte_civil_alt_b_h"],
        },
        "cupos_exactos": dict(cupos),
        "cargas_finales_parciales_habilitadas": True,
        "semilla_crn": piloto.SEMILLA,
        "escenarios": detalle,
    }


def _verificar_cul02_fisico(corridas_anuales, cap_estatica):
    """Verifica el espacio físico de CUL-02 frente a las colas observadas (riesgo 09)."""
    manut = datos.load(piloto.CONTRASTE_MANUT, pointer="/layouts/U-45")
    enc = datos.load("data/distribucion-planta/resultados/encaje-comercial.json", pointer="/layouts/U-45")
    wip_cul1 = manut["ensayos"]["base"]["capacidad_piezas"]["WIP-CUL-1"]
    cul04_est = next(r for r in cap_estatica["restricciones"] if r["nombre"] == "metrologia_culata")
    cul02_est = next(r for r in cap_estatica["restricciones"] if r["nombre"] == "banco_culata")
    pil_p2 = datos.load(piloto.DESTINO_PILOTO, pointer="/riesgos_p2/riesgo_09_cul02_acotada")
    picos_anuales = {}
    if corridas_anuales:
        for (alt_id, esc_id), c in corridas_anuales.items():
            picos_anuales[f"{alt_id}_{esc_id}"] = {
                "pico_cola_banco_culata_pz": int(
                    c["picos"]["cola_recurso_piezas"].get("banco_culata", 0)
                ),
                "bloqueo_banco_culata_h": c["mantenimiento_detalle"]["bloqueo_por_recurso_h"].get(
                    "banco_culata", 0.0
                ),
            }
    area_wip_cul1 = next(
        b["superficie_m2"] for b in enc["layout"]["elementos"] if b["id"] == "WIP-CUL-1"
    )
    area_cul02 = next(b["superficie_m2"] for b in enc["layout"]["elementos"] if b["id"] == "CUL-02")
    return {
        "wip_cul1_capacidad_pz": wip_cul1,
        "wip_cul1_area_m2": area_wip_cul1,
        "cul02_bancos": 6,
        "cul02_area_m2": area_cul02,
        "cul02_capacidad_local_bancos_pz": 6 * 4,
        "reserva_manual_diseno_vs_des": {
            "cul04_capacidad_estatica_f085_pz_h": round(cul04_est["capacidad_pz_h"]["A980_ZF"], 2),
            "cul04_capacidad_des_f100_pz_h": round(
                cul04_est["capacidad_sin_reserva_manual_pz_h"]["A980_ZF"], 2
            ),
            "cul02_capacidad_des_A980_pz_h": round(cul02_est["capacidad_pz_h"]["A980_ZF"], 2),
        },
        "ensayo_3600_mas4_cola_abierta_vs_acotada_32": pil_p2,
        "picos_anuales_observados": picos_anuales,
    }


def _resumir_sensibilidades_p2():
    """Separa sensibilidades sin frecuencia verificada de planta (riesgos 11, 12, 16, 17)."""
    p2 = datos.load(piloto.DESTINO_PILOTO, pointer="/riesgos_p2")
    return {
        "nota": "Sensibilidades paramétricas mantenidas fuera del balance anual por ausencia de frecuencias empíricas cerradas.",
        "riesgo_06_qtap_5_vs_6_bastidores": p2["riesgo_06_qtap_retencion"],
        "riesgo_10_paradas_multiples": p2["riesgo_10_paradas_multiples"],
        "riesgo_11_interrupciones_suministro": p2["riesgo_11_calendario_y_suministro"],
        "riesgo_12_calidad_retornos_cuarentena": p2["riesgo_12_calidad_retornos"],
        "riesgos_16_17_laboratorio_y_agrupacion": p2["riesgos_16_17_laboratorio_agrupado"],
    }


def _evaluar_alternativa_anual(
    nombre,
    cadencia_pz_h,
    horas_productivas,
    takt_alt,
    perdidas,
    cupos,
    corridas_por_esc,
    calidad,
):
    """Evalúa una alternativa con parada de entradas por cupo y vaciado hasta fecha de corte."""
    eta = calidad["calidad_estimada"]
    p_eta = calidad["rechazo_estimado"]
    p_u = calidad["rechazo_limite_superior"]
    exigida = 1 - calidad["alpha_produccion_por_familia"]

    por_familia = {}
    for f in det.FAMILIAS:
        cupo = cupos[f]
        muestras = muestras_destructivas(f, cupo)
        brutas_posibles = math.floor(horas_productivas * 3600.0 / takt_alt - perdidas[f])
        t_ult_ent_h = (cupo + perdidas[f]) * takt_alt / 3600.0
        margen_corte_h = horas_productivas - t_ult_ent_h

        r0 = corridas_por_esc["R0_nominal"][0]
        wip_corte_r0 = r0["wip_al_corte"][f]
        # En escenario de vaciado completo sin WIP inicial, el WIP retenido al corte falta al cierre.
        entregables_sin_wip_r0 = max(0, cupo - wip_corte_r0)
        muestras_sin_wip = muestras_destructivas(f, entregables_sin_wip_r0)

        des_eval = {}
        for esc_id in ("A996_base", "A980_ZF"):
            cs = corridas_por_esc[esc_id]
            caudales = [c["ventanas_largas"]["combinada_16_320h"][f]["caudal_pz_h"] for c in cs]
            est_c = estimar(caudales)
            cap_des_media = min(cupo, math.floor(est_c.media * horas_productivas - perdidas[f]))
            ic_inf = est_c.media if est_c.ic95_inf is None else est_c.ic95_inf
            cap_des_ic_inf = min(cupo, math.floor(ic_inf * horas_productivas - perdidas[f]))
            mu_m = muestras_destructivas(f, cap_des_media)
            mu_inf = muestras_destructivas(f, cap_des_ic_inf)
            p_pu_media = rechazo.binomial_cdf(cap_des_media - BUENAS - mu_m, cap_des_media, p_u)
            p_pu_inf = rechazo.binomial_cdf(cap_des_ic_inf - BUENAS - mu_inf, cap_des_ic_inf, p_u)
            sal_corte_media = sum(c["salidas_al_corte"][f] for c in cs) / len(cs)
            wip_corte_media = sum(c["wip_al_corte"][f] for c in cs) / len(cs)
            des_eval[esc_id] = {
                "caudal_des_304h_media_pz_h": round(est_c.media, 4),
                "caudal_des_304h_ic95_inf_pz_h": round(ic_inf, 4),
                "salidas_al_corte_sim_18000_media": round(sal_corte_media, 2),
                "wip_al_corte_sim_media_pz": round(wip_corte_media, 2),
                "capacidad_anual_efectiva_media_brutas": cap_des_media,
                "capacidad_anual_efectiva_ic95_inf_brutas": cap_des_ic_inf,
                "deficit_vs_cupo_des_media_pz": max(0, cupo - cap_des_media),
                "probabilidad_p_U_des_media": p_pu_media,
                "probabilidad_p_U_des_ic95_inf": p_pu_inf,
                "cumple_09917_des_media": p_pu_media >= exigida,
                "cumple_09917_des_ic95_inf": p_pu_inf >= exigida,
            }

        prob_ciclico_pu = rechazo.binomial_cdf(cupo - BUENAS - muestras, cupo, p_u)
        prob_sin_wip_pu = rechazo.binomial_cdf(
            entregables_sin_wip_r0 - BUENAS - muestras_sin_wip,
            entregables_sin_wip_r0,
            p_u,
        )
        por_familia[f] = {
            "perdida_transicion_piezas": round(perdidas[f], 3),
            "brutas_calendario_menos_transicion_floor": brutas_posibles,
            "cupo_entradas_parada": cupo,
            "muestras_destructivas": muestras,
            "entregables_esperadas_eta": math.floor(cupo * eta) - muestras,
            "hora_ultima_entrada_h": round(t_ult_ent_h, 3),
            "margen_calendario_antes_corte_h": round(margen_corte_h, 3),
            "cierre_corte_nominal_r0": {
                "entradas_sim_18000": r0["entradas_por_familia"][f],
                "brutas_calendario_floor": brutas_posibles,
                "piezas_omitidas_por_redondeo": 0,
                "ultima_carga_parcial_transporte_pz": (
                    r0["entradas_por_familia"][f] % 12 if f != "CIG" else 0
                ),
                "margen_simulacion_h": round(
                    (brutas_posibles - r0["entradas_por_familia"][f]) * takt_alt / 3600.0,
                    3,
                ),
                "salidas_liberadas_al_corte": r0["salidas_al_corte"][f],
                "wip_al_corte_piezas": wip_corte_r0,
                "cumple_vaciado_antes_de_corte": wip_corte_r0 == 0,
            },
            "criterio_entrega_p_U": {
                "probabilidad_exigida": exigida,
                "balance_ciclico_nominal": {
                    "probabilidad_eta": rechazo.binomial_cdf(
                        cupo - BUENAS - muestras, cupo, p_eta
                    ),
                    "probabilidad_p_U": prob_ciclico_pu,
                    "cumple_09917": prob_ciclico_pu >= exigida,
                },
                "cierre_sin_wip_inicial_al_corte": {
                    "salidas_sin_wip_inicial": entregables_sin_wip_r0,
                    "probabilidad_p_U": prob_sin_wip_pu,
                    "cumple_09917": prob_sin_wip_pu >= exigida,
                },
                "des_integrado": des_eval,
            },
        }

    return {
        "nombre": nombre,
        "cadencia_pz_h": round(cadencia_pz_h, 6),
        "takt_s": round(takt_alt, 6),
        "horas_productivas_anuales": horas_productivas,
        "horas_civiles_anuales": HORAS_CIVILES_ANUALES,
        "por_familia": por_familia,
        "regimen_39_2": {
            "R0_nominal": corridas_por_esc["R0_nominal"][0]["regimen_39_2"],
            "A996_base": _resumir_regimen_39_2(corridas_por_esc["A996_base"]),
            "A980_ZF": _resumir_regimen_39_2(corridas_por_esc["A980_ZF"]),
        },
    }


def _cupos_ventana(cadenas, cupos, horas, takt, perdidas):
    """Redondea a cargas completas, lo que puede ampliar el tiempo de vaciado."""
    cantidades = {}
    for f in det.FAMILIAS:
        carga = math.lcm(
            *(t.carga for (fam, _), tramos in cadenas.items() if fam == f for t in tramos)
        )
        disponibles = math.floor(horas * 3600 / takt - perdidas[f])
        objetivo = PIEZAS_CIERRE - max(0, disponibles - cupos[f])
        cantidades[f] = objetivo // carga * carga
    return cantidades, PIEZAS_CIERRE * takt


def _cupos_sin_descarte(cupos, horas, takt, perdidas):
    """Calcula cupos de ventana proporcionales sin descartar piezas en cargas parciales."""
    escala = PIEZAS_CIERRE / cupos["CIG"]
    cupos_v = {
        f: (PIEZAS_CIERRE if f == "CIG" else round(cupos[f] * escala))
        for f in det.FAMILIAS
    }
    return cupos_v, horas * escala * 3600.0


def calcular(
    *,
    replicas=REPLICAS,
    replicas_cierre=REPLICAS_CIERRE,
    procesos=1,
    incluir_corte_anual=True,
):
    """Reúne balance anual exacto (303.461/303.461/303.768), A vs B con CRN, resolución DES y barrido."""
    entradas = piloto._entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        permitir_ultima_carga_parcial=True,
    )
    rutas, parque, takt_nom, opciones = entradas
    dimensionado = datos.load(det.RECUENTO)
    calidad = rechazo.calcular()
    cal_info = _calendario_anual_u45()
    coberturas = _coberturas_mantenimiento()

    def a_takt(takt_val, cov_mant=None):
        if cov_mant is None:
            return rutas, parque, takt_val, opciones
        return rutas, parque, takt_val, {**opciones, "cobertura_mantenimiento": cov_mant}

    takt_alt_a = 3600.0 / CADENCIA_CIERRE_ALT_A
    takt_alt_b = takt_nom
    margen_alt_a = takt_nom / takt_alt_a

    with ProcessPoolExecutor(max_workers=procesos) as executor:
        corridas = defaultdict(list)

        def correr(tareas):
            for clave, corrida in executor.map(_correr_caso, tareas):
                corridas[clave].append(corrida)

        # 1. Transiciones nominales para Alternativa B (takt nominal) y Alternativa A (53,906 pz/h)
        correr(
            [
                (("reinicio_B", 1.0), Politica(), entradas, PIEZAS_REINICIO, None, False, None),
                (("R0_nominal", 1.0), Politica(), entradas, PIEZAS, None, True, None),
                (("reinicio_A", margen_alt_a), Politica(), a_takt(takt_alt_a), PIEZAS_REINICIO, None, False, None),
                (("R0_nominal", margen_alt_a), Politica(), a_takt(takt_alt_a), PIEZAS, None, True, None),
            ]
        )
        perdidas_b = piloto._perdida_transicion(
            corridas["R0_nominal", 1.0][0], corridas["reinicio_B", 1.0][0], takt_alt_b
        )
        perdidas_a = piloto._perdida_transicion(
            corridas["R0_nominal", margen_alt_a][0],
            corridas["reinicio_A", margen_alt_a][0],
            takt_alt_a,
        )
        balance = balance_anual(perdidas_b, takt_nom)
        cupos = {
            f: balance["por_familia"][f]["requerido"]["p_U"]["entradas"]
            for f in det.FAMILIAS
        }
        requerida = max(
            familia["requerido"]["p_U"]["cadencia_necesaria_pz_h"]
            for familia in balance["por_familia"].values()
        )
        margenes_nominal = sorted({*MARGENES_NOMINAL, margen_alt_a})
        margenes_averias = sorted({*MARGENES_AVERIAS, margen_alt_a})

        cupos_sim_a, corte_sim_a_s = _cupos_sin_descarte(
            cupos, cal_info["horas_pre_agosto"] + cal_info["horas_post_agosto_alt_a"], takt_alt_a, perdidas_a
        )
        cupos_sim_b, corte_sim_b_s = _cupos_sin_descarte(
            cupos, cal_info["horas_pre_agosto"] + cal_info["horas_post_agosto_alt_b"], takt_alt_b, perdidas_b
        )

        # 2. Tareas pesadas primero (corte anual exacto 303k + agosto en CRN) y después 18k/9k
        tareas_anuales = []
        if incluir_corte_anual:
            rng_crn_anual = next(flujos(piloto.SEMILLA, 1))
            pausa_s = cal_info["pausa_calendario_s"]
            corte_a_s = cal_info["corte_civil_alt_a_h"] * 3600.0
            corte_b_s = cal_info["corte_civil_alt_b_h"] * 3600.0
            pol_996_base = piloto._politica_u45_disponibilidad(parque, piloto.CASOS_ALEATORIOS[0])
            pol_980_base = piloto._politica_u45_disponibilidad(parque, piloto.CASOS_ALEATORIOS[1])
            pol_996 = replace(
                pol_996_base,
                leyes_por_recurso={
                    r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
                    for r, ley in pol_996_base.leyes_por_recurso.items()
                },
            )
            pol_980 = replace(
                pol_980_base,
                leyes_por_recurso={
                    r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
                    for r, ley in pol_980_base.leyes_por_recurso.items()
                },
            )
            specs_anual = (
                ("R0_nominal", Politica(), None, None),
                ("A996_base", pol_996, rng_crn_anual, None),
                ("A980_ZF", pol_980, rng_crn_anual, None),
                ("A980_cov3_prev_interno", pol_980, rng_crn_anual, coberturas["cov3_prev_interno"]),
                ("A980_cov5_prev_fuera_turno", pol_980, rng_crn_anual, coberturas["cov5_prev_fuera_turno"]),
                ("A980_cov6_prev_interno", pol_980, rng_crn_anual, coberturas["cov6_prev_interno"]),
            )
            for esc_id, pol_e, rng_e, cov_e in specs_anual:
                tareas_anuales.append(
                    (("anual", "A", esc_id), pol_e, a_takt(takt_alt_a, cov_e), cupos, rng_e, True, corte_a_s, pausa_s)
                )
                tareas_anuales.append(
                    (("anual", "B", esc_id), pol_e, a_takt(takt_alt_b, cov_e), cupos, rng_e, True, corte_b_s, pausa_s)
                )

        tareas = [
            *tareas_anuales,
            *(
                (("R0_nominal", m), Politica(), a_takt(takt_nom / m), PIEZAS, None, True, None)
                for m in margenes_nominal
                if m not in (1.0, margen_alt_a)
            ),
            (("alt_A", "R0_nominal"), Politica(), a_takt(takt_alt_a), cupos_sim_a, None, True, corte_sim_a_s),
            (("alt_B", "R0_nominal"), Politica(), a_takt(takt_alt_b), cupos_sim_b, None, True, corte_sim_b_s),
            *(
                (
                    (esc["id"], m),
                    piloto._politica_u45_disponibilidad(parque, esc),
                    a_takt(takt_nom / m),
                    PIEZAS,
                    rng,
                    True,
                    None,
                )
                for esc in piloto.CASOS_ALEATORIOS
                for m in margenes_averias
                if m not in (1.0, margen_alt_a)
                for rng in flujos(piloto.SEMILLA, replicas)
            ),
            *(
                (
                    ("alt_A", esc["id"]),
                    piloto._politica_u45_disponibilidad(parque, esc),
                    a_takt(takt_alt_a),
                    cupos_sim_a,
                    rng,
                    True,
                    corte_sim_a_s,
                )
                for esc in piloto.CASOS_ALEATORIOS
                for rng in flujos(piloto.SEMILLA, replicas_cierre)
            ),
            *(
                (
                    ("alt_B", esc["id"]),
                    piloto._politica_u45_disponibilidad(parque, esc),
                    a_takt(takt_alt_b),
                    cupos_sim_b,
                    rng,
                    True,
                    corte_sim_b_s,
                )
                for esc in piloto.CASOS_ALEATORIOS
                for rng in flujos(piloto.SEMILLA, replicas_cierre)
            ),
        ]
        correr(tareas)

    corridas_anuales = {
        (alt_id, esc_id): lista[0]
        for (tag, *rest), lista in corridas.items()
        if tag == "anual"
        for alt_id, esc_id in (tuple(rest),)
    }

    # Reutilizamos las réplicas de 18.000 (ventana ciclo 1 [16, 160 h]) en barrido_cadencia para 1.0 y Alt A
    corridas_por_alt = {
        "alternativa_A": {
            "R0_nominal": corridas["alt_A", "R0_nominal"],
            "A996_base": corridas["alt_A", "A996_base"],
            "A980_ZF": corridas["alt_A", "A980_ZF"],
        },
        "alternativa_B": {
            "R0_nominal": corridas["alt_B", "R0_nominal"],
            "A996_base": corridas["alt_B", "A996_base"],
            "A980_ZF": corridas["alt_B", "A980_ZF"],
        },
    }
    for esc in piloto.CASOS_ALEATORIOS:
        corridas[esc["id"], 1.0] = corridas_por_alt["alternativa_B"][esc["id"]]
        corridas[esc["id"], margen_alt_a] = corridas_por_alt["alternativa_A"][esc["id"]]

    alt_a_res = _evaluar_alternativa_anual(
        "Alternativa_A_cadencia_cierre",
        CADENCIA_CIERRE_ALT_A,
        piloto.HORAS_ANUALES,
        takt_alt_a,
        perdidas_a,
        cupos,
        corridas_por_alt["alternativa_A"],
        calidad,
    )
    alt_b_res = _evaluar_alternativa_anual(
        "Alternativa_B_ampliacion_calendario",
        3600.0 / takt_alt_b,
        piloto.HORAS_ANUALES + HORAS_ADICIONALES_ALT_B,
        takt_alt_b,
        perdidas_b,
        cupos,
        corridas_por_alt["alternativa_B"],
        calidad,
    )
    resolucion_ventana = _resumir_resolucion_y_sesgo(
        corridas_por_alt,
        {"margen_cig_pz_h": abs(balance["por_familia"]["CIG"]["margen_entregables"]) / piloto.HORAS_ANUALES},
    )

    return {
        "configuracion": {
            "layout": "U-45-COM",
            "modelo_piloto": "integrado_39_2_6_enlaces_qtap_6_bast_lab_lote4",
            "dotacion": opciones["dotacion"],
            "takt_s": takt_nom,
            "cadencia_nominal_pz_h": 3600 / takt_nom,
            "horas_anuales": piloto.HORAS_ANUALES,
            "horas_civiles_anuales": HORAS_CIVILES_ANUALES,
            "buenas_objetivo_por_familia": BUENAS,
            "cupos_entradas_p_U": cupos,
            "cadencia_requerida_reserva_pz_h": requerida,
            "cadencia_cierre_alt_a_pz_h": CADENCIA_CIERRE_ALT_A,
            "horas_adicionales_alt_b": HORAS_ADICIONALES_ALT_B,
            "horas_exactas_alt_b": balance["por_familia"]["CIG"]["requerido"]["p_U"][
                "horas_necesarias_al_takt"
            ],
            "semilla": piloto.SEMILLA,
            "replicas": replicas,
            "replicas_cierre_largo": replicas_cierre,
            "entradas_barrido_9k": PIEZAS,
            "entradas_cierre_largo_18k": PIEZAS_CIERRE,
        },
        "balance_anual": balance,
        "comparativa_alternativas_balance_anual": {
            "criterio_entrega": (
                f"{BUENAS} buenas por familia con probabilidad mínima "
                f"{balance['probabilidad_exigida_por_familia']:.8f} "
                f"bajo p_U = {balance['rechazo_cota_superior_p_U']:.6f}"
            ),
            "alternativa_A_cadencia_cierre": alt_a_res,
            "alternativa_B_ampliacion_calendario": alt_b_res,
        },
        "resolucion_estadistica_y_sesgo_ventana": resolucion_ventana,
        "corte_anual_exacto": _resumir_corte_anual_exacto(
            corridas_anuales, cal_info, cupos, calidad
        ),
        "capacidad_estatica": (
            cap_est := capacidad_estatica(
                entradas,
                {
                    "A996_base": dimensionado["disponibilidad_tecnica_maquina_vdi3423"],
                    "A980_ZF": dimensionado["disponibilidad_tecnica_maquina_zf"],
                },
                dimensionado["fraccion_tiempo_manual_utilizable"],
            )
        ),
        "verificacion_cul02_fisico": _verificar_cul02_fisico(corridas_anuales, cap_est),
        "sensibilidades_riesgos_p2": _resumir_sensibilidades_p2(),
        "barrido_cadencia": {
            "R0_nominal": [
                {
                    "margen_cadencia": m,
                    "cadencia_pz_h": 3600 * m / takt_nom,
                    "familias": _resumir_nominal(corridas["R0_nominal", m][0]),
                    "colas_recurso_maximas": _colas_mayores(corridas["R0_nominal", m]),
                }
                for m in margenes_nominal
            ],
            **{
                escenario["id"]: [
                    {
                        "margen_cadencia": m,
                        "cadencia_pz_h": 3600 * m / takt_nom,
                        **_resumir_averias(corridas[escenario["id"], m]),
                    }
                    for m in margenes_averias
                ]
                for escenario in piloto.CASOS_ALEATORIOS
            },
        },
        "limites": [
            (
                f"La simulación de corte anual reproduce íntegros los cupos exactos (303.461/303.461/303.768) "
                f"con calendario de Tarancón 2025 ({cal_info['horas_pre_agosto']:.0f} h pre-agosto, "
                f"{cal_info['horas_cierre_agosto']:.0f} h cierre agosto y {cal_info['horas_post_agosto_alt_a']:.0f}/"
                f"{cal_info['horas_post_agosto_alt_b']:.1f} h post-agosto) y cargas finales parciales sin descartes."
            ),
            "La comparación A vs B comparte semillas comunes (CRN) en las 12 réplicas de ventana (18.000 entradas) y en el corte anual completo sin averías y con cobertura efectiva de mantenimiento.",
            "La capacidad estática es una cota por recurso sin colas, lotes, caminatas del personal ni acoplamiento; distingue f=0,85 (reserva de diseño) de f=1,0 (tiempos directos en el DES).",
            "Las sensibilidades sin frecuencia empírica de planta (riesgos 11 suministro, 12 retornos/cuarentena, 16 laboratorio y 17 muestras parciales) se mantienen separadas en sensibilidades_riesgos_p2.",
        ],
    }


def main():
    """Ejecuta el cierre, lo publica en SQLite y lo emite en la salida estándar."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--replicas", default=REPLICAS, type=int)
    p.add_argument("--replicas-cierre", default=REPLICAS_CIERRE, type=int)
    p.add_argument("--procesos", default=min(24, os.cpu_count() or 1), type=int)
    a = p.parse_args()
    if a.replicas < 2 or a.replicas_cierre < 2 or a.procesos < 1:
        p.error("se requieren al menos dos réplicas y un proceso")
    informe = calcular(
        replicas=a.replicas, replicas_cierre=a.replicas_cierre, procesos=a.procesos
    )
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
