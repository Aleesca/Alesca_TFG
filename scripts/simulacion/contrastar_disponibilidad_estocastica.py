"""Contraste Monte Carlo sobre reloj nominal (66,908 s/entrada) con LeyFallo operativa.

Sustituye la interpretación de 0,85 como disponibilidad de máquina por leyes
explícitas de avería en reloj operativo (busy-time, VDI 3423; Chwif et al., 2014)
y compara el parque de referencia (F_cap = 0,85, 124 puestos) frente al techo
estático al 99,6 % en equipos (111 puestos, manteniendo f = 0,85 en puestos
manuales). Publica métricas de flujo de planta (nivel de servicio, caudal,
estancia media y P95, WIP, cuello de botella) y KPI diagnósticos por estación
(disponibilidad técnica realizada VDI 3423 y eficiencia técnica ISO 22400-2).

Ejecutar con:
    bash scripts/uv.sh run --locked python scripts/simulacion/contrastar_disponibilidad_estocastica.py
"""

from __future__ import annotations

import argparse
import hashlib
import math
import statistics
import time
import tracemalloc
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import almacen_datos as datos
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import PIEZAS_POR_FAMILIA, SEMILLA, caso_referencia
from simulacion_estocastica.escenarios import (
    LIMITE_EVENTOS_DEFECTO,
    MAX_FALLOS_CAMPANA_LARGA,
    RELOJ_OPERATIVO,
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.motor import MotorEstocastico
from simulacion_estocastica.muestreo import flujos_rango
from simulacion_estocastica.resultados import estimar, fines_de
from simulacion_estocastica.ventanas import (
    BLOQUE_INTERVALOS,
    CICLO_PREPARACION,
    CORTE_CONTINUIDAD,
    PIEZAS_CAMPANA_LARGA,
    agregar_replicas_ventanas,
    cortes_campana,
    resumir_replica_ventanas,
)

ROOT = Path(__file__).resolve().parents[2]
DESTINO = "data/fabricacion/resultados/contraste-disponibilidad-estocastica.json"
DESTINO_LARGO = (
    "data/fabricacion/resultados/contraste-disponibilidad-estocastica-largo.json"
)
PILOTO_LARGO = 8
MAX_REPLICAS_AMPLIACION = 24

HORAS_ANUALES = 5640
ENTRADAS_ANUALES = 303461
CALIDAD_ETA = 1.0 - 164.0 / 17441.0
TAKT_NOMINAL_ENTRADAS_S = HORAS_ANUALES * 3600.0 / ENTRADAS_ANUALES
TAKT_NOMINAL_BUENAS_S = HORAS_ANUALES * 3600.0 / 300000.0

REPLICAS = 12
MANTENEDORES = 3
CV_PROCESO_BASE = 0.05

# 7 puestos manuales/recepción/control sin avería mecánica CNC (conservan f = 0,85).
RECURSOS_MANUALES = frozenset(
    {
        "recepcion",
        "banco_culata",
        "metrologia_culata",
        "banco_tapa",
        "control_tapa",
        "recepcion_ciguenal",
        "control_final_OP140",
    }
)

# Escenarios de disponibilidad técnica VDI 3423 (reloj operativo / busy-time).
ESCENARIOS_DISPONIBILIDAD = (
    {
        "id": "R0_nominal",
        "descripcion": "Referencia determinista sobre reloj nominal (66,908 s/entrada), sin averías ni dispersión.",
        "disponibilidad_objetivo": 1.0,
        "mttr_s": 0.0,
        "mttf_op_s": None,
        "cv_proceso": 0.0,
        "replicas": 1,
    },
    {
        "id": "A996_base",
        "descripcion": "Hipótesis base del alumno: A_T = 99,6 % (VDI 3423), MTTR = 30 min, MTTF_op = 124,5 h, CV ciclo = 0,05.",
        "disponibilidad_objetivo": 0.996,
        "mttr_s": 1800.0,
        "mttf_op_s": 1800.0 * 0.996 / 0.004,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A980_ZF",
        "descripcion": "Sensibilidad contractual ZF Friedrichshafen AG (2022) §1.5.3 / VDI 3423: A_T = 98,0 %, MTTR = 45 min, MTTF_op = 36,75 h, CV = 0,05.",
        "disponibilidad_objetivo": 0.980,
        "mttr_s": 2700.0,
        "mttf_op_s": 2700.0 * 0.980 / 0.020,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
    {
        "id": "A950_estres",
        "descripcion": "Sensibilidad de estrés de línea (referencia líneas automotrices Toyota/bloques): A_T = 95,0 %, MTTR = 60 min, MTTF_op = 19,0 h, CV = 0,05.",
        "disponibilidad_objetivo": 0.950,
        "mttr_s": 3600.0,
        "mttf_op_s": 3600.0 * 0.950 / 0.050,
        "cv_proceso": CV_PROCESO_BASE,
        "replicas": REPLICAS,
    },
)

FUENTES_SHA256 = (
    "scripts/simulacion/simulacion_determinista/simulacion_determinista.py",
    "scripts/simulacion/simulacion_estocastica/escenarios.py",
    "scripts/simulacion/simulacion_estocastica/muestreo.py",
    "scripts/simulacion/simulacion_estocastica/motor.py",
    "scripts/simulacion/simulacion_estocastica/experimentos.py",
    "scripts/simulacion/simulacion_estocastica/resultados.py",
    "scripts/simulacion/contrastar_disponibilidad_estocastica.py",
)
FUENTES_SHA256_LARGO = (
    *FUENTES_SHA256,
    "scripts/simulacion/simulacion_estocastica/ventanas.py",
)


def parque_estatico_maquinas(caso: dict, disponibilidad_maquina: float) -> dict[str, int]:
    """Calcula el techo estático de equipos para ``disponibilidad_maquina`` conservando f=0,85 en manuales."""
    if not 0 < disponibilidad_maquina <= 1.0:
        raise ValueError("disponibilidad_maquina fuera de (0, 1]")
    parque: dict[str, int] = {}
    takt = Decimal(str(TAKT_NOMINAL_ENTRADAS_S))
    disp = Decimal(str(disponibilidad_maquina))
    for recurso, unidades_base in caso["parque"].items():
        if recurso in RECURSOS_MANUALES:
            parque[recurso] = unidades_base
            continue
        carga = Decimal(str(caso["carga_modelo_s"][recurso]))
        parque[recurso] = int(
            (carga / (takt * disp)).to_integral_value(rounding=ROUND_CEILING)
        )
    return parque


def rutas_comerciales_dedicadas(caso: dict) -> dict[str, tuple]:
    """Construye las rutas comerciales con bahías dedicadas en CUL-01 y TAP-01 E1 (ATC)."""
    rutas = dict(caso["rutas"])
    cul_ruta = list(rutas["CUL"])
    cul_ruta[1] = replace(cul_ruta[1], recurso="CUL-01-BRUTO")
    cul_ruta[2] = replace(cul_ruta[2], recurso="CUL-01-A")
    cul_ruta[3] = replace(cul_ruta[3], recurso="CUL-01-CIERRES")
    rutas["CUL"] = tuple(cul_ruta)

    tapa = datos.load(ROOT / det.TAP)
    esc_e1 = next(
        item
        for item in tapa["comparativa_escenarios_TAP_01"]
        if item["escenario"] == 1
    )
    tap_ruta = list(rutas["TAP"])
    sub_tap01 = replace(tap_ruta[1].suboperaciones[0], proceso_s=esc_e1["ciclo_s"])
    tap_ruta[1] = replace(tap_ruta[1], suboperaciones=(sub_tap01,))
    rutas["TAP"] = tuple(tap_ruta)
    return rutas


def parques_comerciales_dedicados(caso: dict) -> dict[str, dict[str, int]]:
    """Define la matriz de parques dedicados: U-50 histórico, U-45-COM y sensibilidades."""
    base_comun = {
        k: v for k, v in caso["parque"].items() if k != "centro_culata"
    }
    base_comun["metrologia_culata"] = 12

    def _construir(**ajustes: int) -> dict[str, int]:
        parque = dict(base_comun)
        parque.update(ajustes)
        return parque

    u45_base = {
        "CUL-01-BRUTO": 8,
        "CUL-01-A": 19,
        "CUL-01-CIERRES": 18,
        "lavadora_culata": 4,
        "centro_tapa": 5,
        "torno_pistas_OP20": 1,
        "centro_taladrado_OP60_110": 3,
        "rectificadora_cbn_OP90": 4,
        "equilibradora_OP130": 2,
    }
    return {
        "U50_historico": _construir(
            **{
                "CUL-01-BRUTO": 9,
                "CUL-01-A": 21,
                "CUL-01-CIERRES": 20,
                "lavadora_culata": 5,
                "centro_tapa": 6,
                "torno_pistas_OP20": 2,
                "centro_taladrado_OP60_110": 4,
                "rectificadora_cbn_OP90": 4,
                "equilibradora_OP130": 2,
            }
        ),
        "U45_COM": _construir(**u45_base),
        "U45_COM_OP20_2": _construir(**{**u45_base, "torno_pistas_OP20": 2}),
        "U45_COM_TAP01_6": _construir(**{**u45_base, "centro_tapa": 6}),
        "U44_COM_CULA_18": _construir(**{**u45_base, "CUL-01-A": 18}),
        "U42_compacto": _construir(
            **{**u45_base, "CUL-01-BRUTO": 7, "CUL-01-A": 18, "CUL-01-CIERRES": 17}
        ),
    }


def _wip_max_buffer(intervalos: dict, familia: str, op_prev: str, op_next: str) -> int:
    """Calcula por barrido de eventos el pico exacto de piezas esperando entre dos operaciones."""
    eventos: list[tuple[float, int]] = []
    for (f_id, _idx), tramos in intervalos.items():
        if f_id != familia or not tramos:
            continue
        t_enter = None
        t_exit = None
        for op_id, inicio, fin, _unidad in tramos:
            if op_id == op_prev:
                t_enter = fin
            elif op_id == op_next:
                t_exit = inicio
                break
        if t_enter is not None and t_exit is not None and t_exit > t_enter:
            eventos.append((t_enter, 1))
            eventos.append((t_exit, -1))
    eventos.sort(key=lambda item: (item[0], item[1]))
    actual = 0
    maximo = 0
    for _t, delta in eventos:
        actual += delta
        maximo = max(maximo, actual)
    return maximo


def _percentil(valores: list[float], p: float) -> float:
    """Calcula un percentil lineal simple sobre una lista no vacía."""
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


def _politica_escenario(parque: dict[str, int], esc: dict) -> Politica:
    """Construye la política estocástica con LeyFallo operativa solo en máquinas."""
    if esc["mttf_op_s"] is None:
        return Politica(cv_proceso=esc["cv_proceso"], mantenedores=MANTENEDORES)
    ley = LeyFallo(
        media_ttf_s=esc["mttf_op_s"],
        media_reparacion_s=esc["mttr_s"],
        max_fallos_por_unidad=MAX_FALLOS_CAMPANA_LARGA,
        reloj=RELOJ_OPERATIVO,
    )
    leyes = {
        recurso: ley for recurso in parque if recurso not in RECURSOS_MANUALES
    }
    return Politica(
        cv_proceso=esc["cv_proceso"],
        mantenedores=MANTENEDORES,
        leyes_por_recurso=leyes,
    )


def _correr_replica_larga_disponibilidad(args: tuple) -> dict:
    """Ejecuta y resume en streaming una réplica de la campaña larga sin personal."""
    (
        rutas,
        parque,
        llegadas,
        politica,
        semilla,
        indice,
        cortes_s,
        piezas_por_familia,
        medir_memoria,
    ) = args
    rng_ciclos, rng_fallos, _rng_transporte = next(
        flujos_rango(semilla, indice, indice + 1)
    )
    if medir_memoria:
        tracemalloc.start()
    t0 = time.perf_counter()
    motor = MotorEstocastico(
        rutas,
        parque,
        None,
        politica,
        rng_ciclos=rng_ciclos,
        rng_fallos=rng_fallos,
        cortes_s=cortes_s,
        conservar_intervalos=False,
    )
    res = motor.correr(llegadas, limite_eventos=LIMITE_EVENTOS_DEFECTO)
    duracion_wall_s = time.perf_counter() - t0
    memoria_pico_mb = None
    if medir_memoria:
        _cur, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        memoria_pico_mb = peak / 1e6
    resumen = resumir_replica_ventanas(
        res,
        parque,
        intervalo_s=TAKT_NOMINAL_ENTRADAS_S,
        piezas_por_familia=piezas_por_familia,
        bloque=BLOQUE_INTERVALOS,
        corte_ciclo2=CICLO_PREPARACION,
        recursos_manuales=RECURSOS_MANUALES,
        calidad_eta=CALIDAD_ETA,
    )
    resumen["coste_computo"] = {
        "tiempo_wall_s": duracion_wall_s,
        "memoria_pico_mb": memoria_pico_mb,
    }
    return resumen


def _resumir_corrida(
    parque: dict[str, int],
    salidas: list,
    ref_makespan_s: float,
) -> dict:
    """Calcula métricas de flujo de planta y KPI diagnósticos VDI 3423 / ISO 22400-2."""
    makespans = [r.base.makespan_s for r in salidas]
    fallos_tot = [float(r.fallos) for r in salidas]
    rep_tot_h = [r.reparacion_s / 3600.0 for r in salidas]
    esp_mant_h = [r.espera_mantenimiento_s / 3600.0 for r in salidas]

    # Cumplimiento de ritmo: terminar las 540 entradas por familia con retraso <= 5 % del makespan nominal.
    umbral_plazo_s = ref_makespan_s * 1.05
    cumple_plazo = sum(1 for t in makespans if t <= umbral_plazo_s)

    por_familia = {}
    for fam in det.FAMILIAS:
        estancias_medias = []
        estancias_p95 = []
        wips = []
        caudales_pzh = []
        for r in salidas:
            # Estancia individual por pieza terminada desde los intervalos de operación.
            t_piezas = []
            for (f_id, idx), ops in r.base.intervalos.items():
                if f_id != fam or not ops:
                    continue
                llegada_s = idx * TAKT_NOMINAL_ENTRADAS_S
                fin_s = max(tramo[2] for tramo in ops)
                t_piezas.append(fin_s - llegada_s)
            estancias_medias.append(statistics.fmean(t_piezas))
            estancias_p95.append(_percentil(t_piezas, 0.95))
            wips.append(sum(t_piezas) / r.base.makespan_s)
            caudales_pzh.append(r.base.terminadas[fam] * 3600.0 / r.base.makespan_s)
        est_media = estimar(estancias_medias)
        semi_est = (
            0.0 if est_media.ic95_sup is None else est_media.ic95_sup - est_media.media
        )
        por_familia[fam] = {
            "estancia_media_s": round(est_media.media, 3),
            "estancia_ic95_semi_s": round(semi_est, 3),
            "estancia_p95_s": round(statistics.fmean(estancias_p95), 3),
            "wip_medio_piezas": round(statistics.fmean(wips), 3),
            "caudal_medio_pzh": round(statistics.fmean(caudales_pzh), 3),
        }

    # KPI diagnósticos por estación (ISO 22400-2 y VDI 3423 como salida del DES).
    estaciones = {}
    for recurso, uds in parque.items():
        util_reloj = []
        disp_tec_vdi = []
        ef_tec_iso = []
        oee_diag = []
        fallos_rec = []
        for r in salidas:
            apt = r.base.proceso_s[recurso]
            aust = r.base.preparacion_s[recurso]
            t_op = apt + aust
            t_rep = r.reparacion_por_recurso_s.get(recurso, 0.0)
            t_esp = r.espera_mantenimiento_por_recurso_s.get(recurso, 0.0)
            t_av = t_rep + t_esp
            denom_reloj = r.base.makespan_s * uds
            util_reloj.append(t_op / denom_reloj if denom_reloj > 0 else 0.0)
            disp_vdi = t_op / (t_op + t_av) if (t_op + t_av) > 0 else 1.0
            disp_tec_vdi.append(disp_vdi)
            ef_iso = apt / (apt + t_av) if (apt + t_av) > 0 else 1.0
            ef_tec_iso.append(ef_iso)
            oee_diag.append(disp_vdi * CALIDAD_ETA)
            fallos_rec.append(float(r.fallos_por_recurso.get(recurso, 0)))
        estaciones[recurso] = {
            "unidades": uds,
            "es_maquina": recurso not in RECURSOS_MANUALES,
            "utilizacion_reloj_media": round(statistics.fmean(util_reloj), 4),
            "disponibilidad_tecnica_vdi3423": round(statistics.fmean(disp_tec_vdi), 5),
            "eficiencia_tecnica_iso22400": round(statistics.fmean(ef_tec_iso), 5),
            "oee_diagnostico_estacion": round(statistics.fmean(oee_diag), 5),
            "fallos_medios": round(statistics.fmean(fallos_rec), 3),
        }

    cuello = max(
        estaciones.items(), key=lambda kv: kv[1]["utilizacion_reloj_media"]
    )
    est_ms = estimar(makespans)
    semi_ms = 0.0 if est_ms.ic95_sup is None else est_ms.ic95_sup - est_ms.media

    wips_cig1 = [
        _wip_max_buffer(r.base.intervalos, "CIG", "OP-10", "OP-20") for r in salidas
    ]
    wips_tap1 = [
        _wip_max_buffer(r.base.intervalos, "TAP", "TAP-02", "TAP-03") for r in salidas
    ]
    buffers_wip_max = {
        "WIP-CIG-1": {
            "media_max_piezas": round(statistics.fmean(wips_cig1), 2),
            "max_global_piezas": max(wips_cig1),
        },
        "WIP-TAP-1": {
            "media_max_piezas": round(statistics.fmean(wips_tap1), 2),
            "max_global_piezas": max(wips_tap1),
        },
    }

    return {
        "replicas": len(salidas),
        "makespan_medio_s": round(est_ms.media, 3),
        "makespan_ic95_semi_s": round(semi_ms, 3),
        "makespan_max_s": round(max(makespans), 3),
        "cumplimiento_plazo_5pct": f"{cumple_plazo}/{len(salidas)}",
        "tasa_cumplimiento_plazo_5pct": round(cumple_plazo / len(salidas), 4),
        "fallos_medios_planta": round(statistics.fmean(fallos_tot), 3),
        "reparacion_media_h": round(statistics.fmean(rep_tot_h), 4),
        "espera_mantenimiento_media_h": round(statistics.fmean(esp_mant_h), 4),
        "cuello_botella_reloj": {
            "recurso": cuello[0],
            "utilizacion_reloj_media": cuello[1]["utilizacion_reloj_media"],
        },
        "buffers_wip_max": buffers_wip_max,
        "por_familia": por_familia,
        "estaciones": estaciones,
    }


def _evaluar_matriz_parques(
    rutas: dict,
    parques: dict[str, dict[str, int]],
    llegadas: list,
    semilla: int,
) -> dict:
    """Evalúa todos los parques de una matriz bajo R0 y los escenarios VDI 3423."""
    salida = {}
    for nombre_parque, parque in parques.items():
        salidas_r0 = ejecutar(
            rutas,
            parque,
            llegadas,
            politica=_politica_escenario(parque, ESCENARIOS_DISPONIBILIDAD[0]),
            semilla=semilla,
            replicas=1,
            comprobar=True,
        )
        ref_makespan_s = salidas_r0[0].base.makespan_s
        esc_out = {
            "R0_nominal": _resumir_corrida(parque, salidas_r0, ref_makespan_s)
        }
        for esc in ESCENARIOS_DISPONIBILIDAD[1:]:
            salidas = ejecutar(
                rutas,
                parque,
                llegadas,
                politica=_politica_escenario(parque, esc),
                semilla=semilla,
                replicas=esc["replicas"],
                comprobar=False,
            )
            esc_out[esc["id"]] = _resumir_corrida(parque, salidas, ref_makespan_s)
        salida[nombre_parque] = {
            "total_puestos": sum(parque.values()),
            "parque": parque,
            "escenarios": esc_out,
        }
    return salida


def _deficit_maximo_fines(
    fines_nom: list[float], fines_fallo: list[float], inicio_s: float
) -> int:
    """Calcula el déficit máximo instantáneo de salidas desde ``inicio_s``."""
    instantes = {t for t in (*fines_nom, *fines_fallo) if t >= inicio_s}
    return max(
        (bisect_right(fines_nom, t) - bisect_right(fines_fallo, t) for t in instantes),
        default=0,
    )


def _ensayos_parada_puntual(
    caso: dict,
    rutas_com: dict,
    parques_com: dict[str, dict[str, int]],
    llegadas: list,
    semilla: int,
) -> dict:
    """Evalúa paradas explícitas en CUL-01-A (2.684,874 s) y OP-20 (30 y 45 min)."""
    inicio_s = 180.0 * TAKT_NOMINAL_ENTRADAS_S
    dur_cul_a = caso["carga_modelo_s"]["centro_culata"]

    # Referencias nominales por parque usado en los ensayos.
    refs = {}
    for nombre in ("U45_COM", "U44_COM_CULA_18", "U45_COM_OP20_2"):
        refs[nombre] = ejecutar(
            rutas_com,
            parques_com[nombre],
            llegadas,
            politica=Politica(mantenedores=MANTENEDORES),
            semilla=semilla,
            replicas=1,
            comprobar=True,
        )[0]

    cul_a = {}
    for nombre in ("U45_COM", "U44_COM_CULA_18"):
        res_f = ejecutar(
            rutas_com,
            parques_com[nombre],
            llegadas,
            politica=Politica(
                mantenedores=MANTENEDORES,
                fallos=(FalloExplicito("CUL-01-A", 0, inicio_s, dur_cul_a),),
            ),
            semilla=semilla,
            replicas=1,
            comprobar=True,
        )[0]
        ref_r = refs[nombre]
        delta_s = res_f.base.makespan_s - ref_r.base.makespan_s
        cul_a[nombre] = {
            "recurso": "CUL-01-A",
            "unidades": parques_com[nombre]["CUL-01-A"],
            "inicio_s": round(inicio_s, 3),
            "duracion_s": round(dur_cul_a, 3),
            "makespan_nominal_s": round(ref_r.base.makespan_s, 3),
            "makespan_parada_s": round(res_f.base.makespan_s, 3),
            "delta_makespan_s": round(delta_s, 3),
            "delta_makespan_pct": round(100.0 * delta_s / ref_r.base.makespan_s, 3),
            "deficit_maximo_cul_piezas": _deficit_maximo_fines(
                fines_de(ref_r.base.intervalos, "CUL"),
                fines_de(res_f.base.intervalos, "CUL"),
                inicio_s,
            ),
            "wip_max_previo_cul_a_piezas": _wip_max_buffer(
                res_f.base.intervalos,
                "CUL",
                "CUL-01.1",
                "CUL-01.2+CUL-01.3+CUL-01.4",
            ),
        }

    op20 = {}
    for nombre in ("U45_COM", "U45_COM_OP20_2"):
        for dur_min, dur_s in ((30, 1800.0), (45, 2700.0)):
            clave = f"{nombre}_parada_{dur_min}min"
            res_f = ejecutar(
                rutas_com,
                parques_com[nombre],
                llegadas,
                politica=Politica(
                    mantenedores=MANTENEDORES,
                    fallos=(FalloExplicito("torno_pistas_OP20", 0, inicio_s, dur_s),),
                ),
                semilla=semilla,
                replicas=1,
                comprobar=True,
            )[0]
            ref_r = refs[nombre]
            delta_s = res_f.base.makespan_s - ref_r.base.makespan_s
            wip_cig1 = _wip_max_buffer(
                res_f.base.intervalos, "CIG", "OP-10", "OP-20"
            )
            op20[clave] = {
                "parque": nombre,
                "tornos_op20": parques_com[nombre]["torno_pistas_OP20"],
                "inicio_s": round(inicio_s, 3),
                "duracion_s": dur_s,
                "makespan_nominal_s": round(ref_r.base.makespan_s, 3),
                "makespan_parada_s": round(res_f.base.makespan_s, 3),
                "delta_makespan_s": round(delta_s, 3),
                "delta_makespan_pct": round(100.0 * delta_s / ref_r.base.makespan_s, 3),
                "deficit_maximo_cig_piezas": _deficit_maximo_fines(
                    fines_de(ref_r.base.intervalos, "CIG"),
                    fines_de(res_f.base.intervalos, "CIG"),
                    inicio_s,
                ),
                "wip_cig_1_max_piezas": wip_cig1,
                "cabe_en_36": wip_cig1 <= 36,
                "cabe_en_48": wip_cig1 <= 48,
            }

    return {"cul_a": cul_a, "op20": op20}


def ejecutar_contraste(semilla: int = SEMILLA) -> dict:
    """Ejecuta la matriz comparativa parques × escenarios de disponibilidad."""
    caso = caso_referencia()
    rutas = caso["rutas"]
    llegadas = [
        det.Llegadas(familia, PIEZAS_POR_FAMILIA, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]

    parques = {
        "parque_base_F085": dict(caso["parque"]),
        "parque_estatico_996": parque_estatico_maquinas(caso, 0.996),
    }
    resultados_parques = _evaluar_matriz_parques(rutas, parques, llegadas, semilla)

    rutas_com = rutas_comerciales_dedicadas(caso)
    parques_com = parques_comerciales_dedicados(caso)
    resultados_comerciales = _evaluar_matriz_parques(
        rutas_com, parques_com, llegadas, semilla
    )
    ensayos_parada = _ensayos_parada_puntual(
        caso, rutas_com, parques_com, llegadas, semilla
    )

    diferencias_parque = {
        r: parques["parque_estatico_996"][r] - parques["parque_base_F085"][r]
        for r in parques["parque_base_F085"]
        if parques["parque_estatico_996"][r] != parques["parque_base_F085"][r]
    }

    return {
        "estado": "contraste_estocastico_disponibilidad_reloj_nominal",
        "criterio": (
            "Retirar 0,85 como disponibilidad de máquina, simular sobre reloj nominal de "
            "entradas (66,9081 s/entrada) con LeyFallo en reloj operativo (busy-time, "
            "VDI 3423) y validar la línea base comercial dedicada U-45-COM (116 puestos, "
            "con CUL-04 manual=12 y TAP-01 E1) frente a U-50 histórico y sensibilidades."
        ),
        "parametros_comunes": {
            "horas_anuales": HORAS_ANUALES,
            "demanda_buenas_por_familia": 300000,
            "entradas_anuales_por_familia": ENTRADAS_ANUALES,
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
            "takt_nominal_buenas_s": round(TAKT_NOMINAL_BUENAS_S, 6),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "piezas_por_familia_ventana": PIEZAS_POR_FAMILIA,
            "semilla": semilla,
            "replicas_estocasticas": REPLICAS,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "reloj_fallo": RELOJ_OPERATIVO,
            "politica_interrupcion": "preempt-resume",
            "recursos_manuales_sin_averia_cnc": sorted(RECURSOS_MANUALES),
        },
        "escenarios_definicion": list(ESCENARIOS_DISPONIBILIDAD),
        "diferencias_parque_estatico_996_vs_base": diferencias_parque,
        "resultados": resultados_parques,
        "resultados_comerciales_dedicados": resultados_comerciales,
        "ensayos_parada_puntual": ensayos_parada,
        "limites": [
            "Ventana de 540 entradas/familia con arranque en vacío y vaciado completo (misma ventana base de campana.py); compara comportamiento relativo de parques y escenarios, no sustituye una simulación anual de 5.640 h con turnos y manutención física.",
            "MTTR (30/45/60 min) y MTTF_op son parámetros de escenario coherentes con A_T = 99,6 % (hipótesis base), 98,0 % (ZF Friedrichshafen AG 2022 §1.5.3 / VDI 3423) y 95,0 % (estrés de línea), no mediciones de taller.",
            "El OEE diagnóstico por estación se calcula como salida (A_T_real × η) sin factor P adicional, porque ATC, indexado y reglajes ya constan en la carga estándar (ISO 22400-2:2014).",
        ],
        "huellas_sha256": {
            ruta: hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
            for ruta in FUENTES_SHA256
        },
    }


def _imprimir_matriz(titulo: str, resultados: dict) -> None:
    """Imprime un resumen tabular por parque y escenario."""
    print(f"\n=== {titulo} ===")
    for nombre_p, bloque in resultados.items():
        print(f"\n--- {nombre_p} ({bloque['total_puestos']} puestos) ---")
        for esc_id, m in bloque["escenarios"].items():
            cul = m["por_familia"]["CUL"]
            tap = m["por_familia"]["TAP"]
            cig = m["por_familia"]["CIG"]
            b = m["buffers_wip_max"]
            print(
                f"  {esc_id:12s} | ms={m['makespan_medio_s']:9.1f}s (max {m['makespan_max_s']:9.1f}s) "
                f"| <=5%: {m['cumplimiento_plazo_5pct']:5s} "
                f"| fallos={m['fallos_medios_planta']:5.1f} "
                f"| cuello={m['cuello_botella_reloj']['recurso']}({m['cuello_botella_reloj']['utilizacion_reloj_media']*100:.1f}%) "
                f"| WIPmax(CIG1/TAP1)={b['WIP-CIG-1']['max_global_piezas']}/{b['WIP-TAP-1']['max_global_piezas']} "
                f"| P95(CUL/TAP/CIG)={cul['estancia_p95_s']:.0f}/{tap['estancia_p95_s']:.0f}/{cig['estancia_p95_s']:.0f}s"
            )


def _ejecutar_lote_replicas_largo(
    rutas: dict,
    parque: dict[str, int],
    llegadas: list,
    politica: Politica,
    semilla: int,
    desde: int,
    hasta: int,
    cortes_s: list[float],
    piezas_por_familia: int,
    *,
    procesos: int,
    medir_memoria_en: int | None = None,
) -> list[dict]:
    """Ejecuta un rango de réplicas resumiendo cada una antes de pasar a la siguiente."""
    tareas = [
        (
            rutas,
            parque,
            llegadas,
            politica,
            semilla,
            idx,
            cortes_s,
            piezas_por_familia,
            medir_memoria_en == idx,
        )
        for idx in range(desde, hasta)
    ]
    if procesos > 1 and len(tareas) > 1:
        with ProcessPoolExecutor(max_workers=min(procesos, len(tareas))) as pool:
            return list(pool.map(_correr_replica_larga_disponibilidad, tareas))
    return [_correr_replica_larga_disponibilidad(t) for t in tareas]


def ejecutar_contraste_largo(
    semilla: int = SEMILLA,
    piezas_por_familia: int = PIEZAS_CAMPANA_LARGA,
    replicas: int = REPLICAS,
    *,
    procesos: int = 1,
) -> dict:
    """Ejecuta la campaña larga de 18.000 entradas/familia sobre U-45-COM (sin personal)."""
    caso = caso_referencia()
    rutas_com = rutas_comerciales_dedicadas(caso)
    u45 = parques_comerciales_dedicados(caso)["U45_COM"]
    llegadas = [
        det.Llegadas(familia, piezas_por_familia, TAKT_NOMINAL_ENTRADAS_S)
        for familia in det.FAMILIAS
    ]
    medio = (CICLO_PREPARACION + piezas_por_familia) // 2
    cortes_idx, cortes_s = cortes_campana(
        piezas_por_familia,
        TAKT_NOMINAL_ENTRADAS_S,
        bloque=BLOQUE_INTERVALOS,
        extra_cortes=(
            CORTE_CONTINUIDAD,
            CICLO_PREPARACION,
            medio,
            piezas_por_familia,
        ),
    )

    # Comprobación exacta de R0 frente al motor determinista con las mismas entradas.
    det_r0 = det.simular(rutas_com, u45, llegadas, comprobar=False)

    escenarios_out = {}
    for esc in ESCENARIOS_DISPONIBILIDAD:
        esc_id = esc["id"]
        pol = _politica_escenario(u45, esc)
        n_inicial = 1 if esc_id == "R0_nominal" else replicas
        t_esc0 = time.perf_counter()
        resumenes = _ejecutar_lote_replicas_largo(
            rutas_com,
            u45,
            llegadas,
            pol,
            semilla,
            0,
            n_inicial,
            cortes_s,
            piezas_por_familia,
            procesos=1 if esc_id == "R0_nominal" else procesos,
            medir_memoria_en=0 if esc_id in ("R0_nominal", "A950_estres") else None,
        )
        if any(r["telemetria"]["tope_fallos_alcanzado"] for r in resumenes):
            raise RuntimeError(
                f"Se alcanzó max_fallos_por_unidad={MAX_FALLOS_CAMPANA_LARGA} en {esc_id}"
            )
        if esc_id == "R0_nominal":
            r0_v = resumenes[0]["vaciado"]
            if not math.isclose(
                r0_v["duracion_total_campana_s"], det_r0.makespan_s, rel_tol=0.0, abs_tol=1e-6
            ):
                raise ValueError("R0_nominal largo no coincide con el motor determinista")
            if r0_v["terminadas_final"] != det_r0.terminadas:
                raise ValueError("R0_nominal largo difiere en terminadas del determinista")
            agg = agregar_replicas_ventanas(
                resumenes, piloto_n=PILOTO_LARGO, fraccion_precision=0.05
            )
            ampliacion = {
                "aplicada": False,
                "n_inicial": 1,
                "n_final": 1,
                "criterio": "Escenario determinista unico",
                "limite_ampliacion": 1,
            }
        else:
            agg = agregar_replicas_ventanas(
                resumenes, piloto_n=PILOTO_LARGO, fraccion_precision=0.05
            )
            deriva = agg["segundo_ciclo_9000_18000"]["diagnostico_estabilidad"][
                "deriva_detectada"
            ]
            if not deriva and not agg["precision"]["final"]["precision_5pct_alcanzada"]:
                resumenes.extend(
                    _ejecutar_lote_replicas_largo(
                        rutas_com,
                        u45,
                        llegadas,
                        pol,
                        semilla,
                        n_inicial,
                        MAX_REPLICAS_AMPLIACION,
                        cortes_s,
                        piezas_por_familia,
                        procesos=procesos,
                    )
                )
                if any(r["telemetria"]["tope_fallos_alcanzado"] for r in resumenes):
                    raise RuntimeError(
                        f"Se alcanzó max_fallos_por_unidad={MAX_FALLOS_CAMPANA_LARGA} en ampliación de {esc_id}"
                    )
                agg = agregar_replicas_ventanas(
                    resumenes, piloto_n=PILOTO_LARGO, fraccion_precision=0.05
                )
            ampliacion = {
                "aplicada": len(resumenes) > n_inicial,
                "n_inicial": n_inicial,
                "n_final": len(resumenes),
                "criterio": (
                    "Si la semiamplitud relativa IC95 del 5 % se supera en medias principales "
                    "sin deriva en el segundo ciclo, ampliar hasta 24 réplicas; con deriva, "
                    "mantener 12 réplicas como estrés de horizonte finito."
                ),
                "limite_ampliacion": MAX_REPLICAS_AMPLIACION,
            }

        tiempo_esc_s = time.perf_counter() - t_esc0
        picos_mb = [
            r["coste_computo"]["memoria_pico_mb"]
            for r in resumenes
            if r["coste_computo"]["memoria_pico_mb"] is not None
        ]
        wall_reps = [r["coste_computo"]["tiempo_wall_s"] for r in resumenes]
        agg["ampliacion_muestra"] = ampliacion
        agg["coste_computo"] = {
            "tiempo_total_escenario_s": round(tiempo_esc_s, 3),
            "tiempo_replica_media_s": round(statistics.fmean(wall_reps), 3),
            "memoria_pico_replica0_mb": (
                round(picos_mb[0], 2) if picos_mb else None
            ),
            "limite_eventos_por_replica": LIMITE_EVENTOS_DEFECTO,
            "eventos_procesados_max": agg["telemetria"]["eventos_procesados_max"],
            "eventos_procesados_media": round(
                agg["telemetria"]["eventos_procesados_media"], 1
            ),
        }
        escenarios_out[esc_id] = agg

    return {
        "estado": "contraste_estocastico_disponibilidad_campana_larga_18000",
        "alcance": (
            "Campaña Monte Carlo continua de 18.000 entradas por familia (54.000 totales, "
            "334,54 h de llegadas sobre reloj continuo de apertura) para U-45-COM (116 puestos "
            "base) sin contención de personal directo, con tres mantenedores y LeyFallo en "
            "reloj operativo (preempt-resume). Quedan fuera turnos/relevos, manutención física, "
            "simulación anual y montaje de motor."
        ),
        "parque_nombre": "U45_COM",
        "total_puestos": sum(u45.values()),
        "parque": u45,
        "parametros_comunes": {
            "piezas_por_familia": piezas_por_familia,
            "piezas_totales": piezas_por_familia * len(det.FAMILIAS),
            "takt_nominal_entradas_s": round(TAKT_NOMINAL_ENTRADAS_S, 6),
            "ventana_llegadas_h": round(
                piezas_por_familia * TAKT_NOMINAL_ENTRADAS_S / 3600.0, 4
            ),
            "jornadas_24h": round(
                piezas_por_familia * TAKT_NOMINAL_ENTRADAS_S / 86400.0, 4
            ),
            "bloque_intervalos": BLOQUE_INTERVALOS,
            "corte_llenado_continuidad": CORTE_CONTINUIDAD,
            "corte_inicio_ciclo2": CICLO_PREPARACION,
            "cortes_intervalos": cortes_idx,
            "semilla": semilla,
            "piloto_n": PILOTO_LARGO,
            "replicas_base": replicas,
            "mantenedores": MANTENEDORES,
            "cv_proceso_base": CV_PROCESO_BASE,
            "max_fallos_por_unidad": MAX_FALLOS_CAMPANA_LARGA,
            "reloj_fallo": RELOJ_OPERATIVO,
            "politica_interrupcion": "preempt-resume",
            "calidad_eta_diseno": round(CALIDAD_ETA, 6),
            "recursos_manuales_sin_averia_cnc": sorted(RECURSOS_MANUALES),
            "limite_eventos_por_replica": LIMITE_EVENTOS_DEFECTO,
        },
        "verificacion_r0_vs_determinista": {
            "makespan_r0_s": escenarios_out["R0_nominal"]["vaciado"][
                "duracion_total_campana_s"
            ]["media"],
            "makespan_det_s": det_r0.makespan_s,
            "diferencia_abs_s": abs(
                escenarios_out["R0_nominal"]["vaciado"]["duracion_total_campana_s"][
                    "media"
                ]
                - det_r0.makespan_s
            ),
            "terminadas_conciliadas": True,
        },
        "escenarios_definicion": list(ESCENARIOS_DISPONIBILIDAD),
        "escenarios": escenarios_out,
        "antecedente_campana_corta": DESTINO,
        "huellas_sha256": {
            ruta: hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
            for ruta in FUENTES_SHA256_LARGO
        },
    }


def main() -> None:
    """Ejecuta el contraste corto o largo de disponibilidad y lo guarda en SQLite."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--modo",
        choices=("corto", "largo"),
        default="corto",
        help="Campaña corta (540 entradas, por defecto) o campaña larga (18.000 entradas).",
    )
    parser.add_argument(
        "--procesos",
        type=int,
        default=1,
        help="Número de procesos paralelos para las réplicas del modo largo.",
    )
    args = parser.parse_args()
    if args.modo == "largo":
        resultado = ejecutar_contraste_largo(procesos=max(1, args.procesos))
        datos.save(
            ROOT / DESTINO_LARGO,
            resultado,
            ensure_ascii=False,
            indent=2,
            encoding="utf-8",
            suffix="\n",
        )
        print(f"Guardado en {DESTINO_LARGO}")
        for esc_id, bloque in resultado["escenarios"].items():
            c2 = bloque["segundo_ciclo_9000_18000"]
            vac = bloque["vaciado"]
            prec = bloque["precision"]["final"]
            cost = bloque["coste_computo"]
            print(
                f"  {esc_id:12s} | n={bloque['replicas']:2d} | vac_h={vac['tiempo_vaciado_s']['media']/3600:.2f} "
                f"| esp_mant_c2={c2['espera_mantenimiento_h']['media']:.2f}h "
                f"| est_CIG_c2={c2['por_familia']['CIG']['estancia_cohorte_media_s']['media']:.1f}s "
                f"| P95_CIG_c2={c2['por_familia']['CIG']['estancia_cohorte_p95_s']['media']:.1f}s "
                f"| {c2['diagnostico_estabilidad']['clasificacion_regimen']} "
                f"| prec={prec.get('semiamplitud_relativa_max')} "
                f"| ev_max={cost['eventos_procesados_max']:,}"
            )
        return

    resultado = ejecutar_contraste()
    datos.save(
        ROOT / DESTINO,
        resultado,
        ensure_ascii=False,
        indent=2,
        encoding="utf-8",
        suffix="\n",
    )
    print(f"Guardado en {DESTINO}")
    print(
        "Diferencias parque_estatico_996 vs parque_base_F085:",
        resultado["diferencias_parque_estatico_996_vs_base"],
    )
    _imprimir_matriz("Parques agregados (control)", resultado["resultados"])
    _imprimir_matriz(
        "Matriz comercial dedicada (VDI 3423)",
        resultado["resultados_comerciales_dedicados"],
    )
    print("\n=== Ensayos de parada puntual ===")
    for clave, v in resultado["ensayos_parada_puntual"]["cul_a"].items():
        print(
            f"  CUL-01-A {clave:16s} | uds={v['unidades']} | delta={v['delta_makespan_s']:+.1f}s ({v['delta_makespan_pct']:+.2f}%) "
            f"| deficit_max={v['deficit_maximo_cul_piezas']} pz | wip_prev={v['wip_max_previo_cul_a_piezas']} pz"
        )
    for clave, v in resultado["ensayos_parada_puntual"]["op20"].items():
        print(
            f"  OP-20    {clave:26s} | tornos={v['tornos_op20']} | delta={v['delta_makespan_s']:+.1f}s ({v['delta_makespan_pct']:+.2f}%) "
            f"| deficit_max={v['deficit_maximo_cig_piezas']} pz | WIP-CIG-1={v['wip_cig_1_max_piezas']} pz (<=36:{v['cabe_en_36']}, <=48:{v['cabe_en_48']})"
        )


if __name__ == "__main__":
    main()
