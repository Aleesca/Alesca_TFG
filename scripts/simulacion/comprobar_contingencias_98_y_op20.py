"""Comprobación reproducible de las contingencias al 98 % (punto 9) y doble avería OP-20 (punto 10).

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/comprobar_contingencias_98_y_op20.py

Guarda los resultados en ``data/fabricacion/resultados/contingencias-98-y-op20.json`` sin
sobrescribir las campañas largas (``averias-por-tipo.json``, ``respuesta-averias.json``).
"""

from __future__ import annotations

import hashlib
import json
import math
import multiprocessing
from concurrent.futures import ProcessPoolExecutor

import almacen_datos as datos
import dimensionar_ajuste_minimo as ajuste
import ensayar_averias_por_tipo as tipo
import ensayar_fiabilidad_plazo_cobertura_continua as fiab
import ensayar_prueba_conjunta as conjunta
import ensayar_recorridos_y_preventivo as ensayo_anual
import planificar_respuesta_averias as resp
from contrastar_disponibilidad_estocastica import escenario_disponibilidad

DESTINO = "data/fabricacion/resultados/contingencias-98-y-op20.json"
SEMILLAS_PEORES_98 = (20263052, 20263014, 20263042, 20263022)
CAMBIO_PARALELO_INICIO_H = 4.0
PERDIDA_OP20_PARALELO_H = 8.0
CAMBIO_OP100_H = float(resp.CAMBIO_OP100_H)


def _huella_cuadrante() -> str:
    h = hashlib.sha256()
    for ruta in (
        "data/fabricacion/resultados/cuadrante-anual.json",
        "data/fabricacion/resultados/ensayo-ausencias.json",
        "data/fabricacion/resultados/personal-ciguenal.json",
    ):
        h.update(datos.read_bytes(ruta))
    return h.hexdigest()[:16]


def _casos_punto_10() -> list[dict]:
    # Casos distintos (sin duplicar paradas idénticas cuando el corte de admisión trunca antes de 24 h):
    # - mitad: 24 h y 48 h completos de OP-100 torneando pistas;
    # - preagosto_24h_antes y cierre_24h_antes: 16 h efectivas de OP-100 en pistas hasta el corte horario;
    # - preagosto_cierre y cierre (a 8 h del corte): OP-20 pierde 8 h hasta el corte horario.
    escenarios = (
        ("mitad", 24, ensayo_anual.INSTANTES_H["mitad"], None),
        ("mitad", 48, ensayo_anual.INSTANTES_H["mitad"], None),
        ("preagosto_24h_antes", 24, resp.FIN_ADMISION_AGOSTO_H - 24.0, resp.FIN_ADMISION_AGOSTO_H),
        (
            "cierre_24h_antes",
            24,
            ensayo_anual.FIN_LLEGADAS_MIN_H - 24.0,
            ensayo_anual.FIN_LLEGADAS_MIN_H,
        ),
        (
            "preagosto_cierre",
            24,
            resp.FIN_ADMISION_AGOSTO_H - PERDIDA_OP20_PARALELO_H,
            resp.FIN_ADMISION_AGOSTO_H,
        ),
    )
    lista = []
    for nombre, vuelta_h, t0, corte_h in escenarios:
        d_pistas = (
            min(float(vuelta_h), max(0.0, corte_h - (t0 + PERDIDA_OP20_PARALELO_H)))
            if corte_h is not None
            else float(vuelta_h)
        )
        dur_op100 = CAMBIO_OP100_H + d_pistas + CAMBIO_OP100_H
        paradas = [
            [ensayo_anual.OP20, 0, t0, PERDIDA_OP20_PARALELO_H],
            [resp.OP100, 1, t0 + CAMBIO_PARALELO_INICIO_H, dur_op100],
        ]
        for semilla in ensayo_anual.SEMILLAS:
            lista.append(
                {
                    "ensayo": "doble_averia_paralela_4h",
                    "clave": f"paralela4h_{vuelta_h}h_{nombre}_s{semilla}",
                    "semilla": semilla,
                    "instante": nombre,
                    "vuelta_torno_h": vuelta_h,
                    "horas_op100_en_pistas": d_pistas,
                    "vuelta_anticipada_fin_admision": True,
                    "paradas_h": paradas,
                }
            )
    # Contraste sin devolución anticipada en preagosto_24h_antes (OP-100 retenida 48 h completas).
    t0 = resp.FIN_ADMISION_AGOSTO_H - 24.0
    paradas_sin = [
        [ensayo_anual.OP20, 0, t0, PERDIDA_OP20_PARALELO_H],
        [resp.OP100, 1, t0 + CAMBIO_PARALELO_INICIO_H, CAMBIO_OP100_H + 48.0 + CAMBIO_OP100_H],
    ]
    for semilla in ensayo_anual.SEMILLAS:
        lista.append(
            {
                "ensayo": "doble_averia_sin_vuelta_anticipada",
                "clave": f"sin_vuelta_anticipada_48h_preagosto_24h_antes_s{semilla}",
                "semilla": semilla,
                "instante": "preagosto_24h_antes",
                "vuelta_torno_h": 48,
                "horas_op100_en_pistas": 48.0,
                "vuelta_anticipada_fin_admision": False,
                "paradas_h": paradas_sin,
            }
        )
    return lista


def _simular_punto_9_semillas(semillas: tuple[int, ...]) -> dict:
    esc = escenario_disponibilidad("A980_medidas")
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    ctx = multiprocessing.get_context("spawn")
    afinidad = (
        (nucleos, ctx.Array("b", [1] * len(nucleos)), ctx.Lock()) if nucleos else (None, None, None)
    )
    tareas = [
        {
            "bloque": "E",
            "clave": f"A980_medidas_preventivo_{fiab.REPARTO_BASE}_s{s}",
            "reparto": fiab.REPARTO_BASE,
            "semilla": s,
            "escenario": esc["id"],
            "con_flota_por_tipo": True,
            "medir_trimestres": True,
        }
        for s in semillas
    ]
    with ProcessPoolExecutor(
        max_workers=len(nucleos) or ajuste.PROCESOS_MAX,
        mp_context=ctx,
        initializer=fiab._init_worker,
        initargs=(*afinidad, "cov4_vent"),
    ) as pool:
        resultados = list(pool.map(fiab._simular_tarea_worker, tareas))
    casos = {}
    for s, res in zip(semillas, resultados, strict=True):
        fila = res["fila"]
        margen = fila["margen_h"]
        casos[f"s{s}"] = {
            "semilla": s,
            "margen_h": round(margen, 3) if margen is not None else None,
            "vaciado_agosto_h": round(fila["vaciado_agosto_h"], 3)
            if fila.get("vaciado_agosto_h") is not None
            else None,
            "cumple_plazo": bool(fila["cumple"]),
            "conserva_reserva_semanal": bool(
                fila["cumple"] and margen is not None and margen >= conjunta.COTA_SEMANAL_H
            ),
        }
    return casos


def _simular_punto_10(casos_lista: list[dict]) -> dict:
    nucleos = fiab._orden_nucleos_preferidos(ajuste.PROCESOS_MAX)
    ctx = multiprocessing.get_context("spawn")
    afinidad = (
        (nucleos, ctx.Array("b", [1] * len(nucleos)), ctx.Lock()) if nucleos else (None, None, None)
    )
    with ProcessPoolExecutor(
        max_workers=len(nucleos) or ajuste.PROCESOS_MAX,
        mp_context=ctx,
        initializer=fiab._init_worker,
        initargs=(*afinidad, fiab.MANTENIMIENTO),
    ) as pool:
        filas = list(pool.map(resp.simular_doble, casos_lista))
    salida = {}
    for caso, fila in zip(casos_lista, filas, strict=True):
        margen = fila["margen_h"]
        salida[caso["clave"]] = {
            "semilla": caso["semilla"],
            "instante": caso["instante"],
            "vuelta_torno_h": caso["vuelta_torno_h"],
            "vuelta_anticipada_fin_admision": caso["vuelta_anticipada_fin_admision"],
            "paradas_h": caso["paradas_h"],
            "margen_h": round(margen, 3) if margen is not None else None,
            "vaciado_agosto_h": round(fila["vaciado_agosto_h"], 3)
            if fila.get("vaciado_agosto_h") is not None
            else None,
            "cumple_plazo": bool(fila["cumple"]),
            "conserva_reserva_semanal": bool(
                fila["cumple"] and margen is not None and margen >= conjunta.COTA_SEMANAL_H
            ),
        }
    return salida


def main() -> None:
    # Balance estático sobre el registro almacenado de 59 años (A980_medidas_preventivo).
    prev = datos.load(tipo.DESTINO, pointer="/escenarios/A980_medidas_preventivo")
    margenes_59 = {
        k: v["margen_h"] for k, v in prev["casos"].items() if v.get("margen_h") is not None
    }
    peor_clave = min(margenes_59, key=margenes_59.get)
    peor_margen = margenes_59[peor_clave]
    deficit_semanal = max(0.0, conjunta.COTA_SEMANAL_H - peor_margen)
    turnos_estaticos = math.ceil(deficit_semanal / 8.0)

    print(
        "Simulando punto 9 (4 peores semillas A980_medidas_preventivo con cuadrante 20 semillas)...",
        flush=True,
    )
    p9_casos = _simular_punto_9_semillas(SEMILLAS_PEORES_98)
    print(
        "Simulando punto 10 (doble avería OP-20 con preparación paralela a 4 h y retorno fin admisión)...",
        flush=True,
    )
    p10_casos = _simular_punto_10(_casos_punto_10())

    con_vuelta = [v for v in p10_casos.values() if v["vuelta_anticipada_fin_admision"]]
    sin_vuelta = [v for v in p10_casos.values() if not v["vuelta_anticipada_fin_admision"]]

    documento = {
        "huella_cuadrante_20_semillas": _huella_cuadrante(),
        "cota_reserva_semanal_h": conjunta.COTA_SEMANAL_H,
        "punto_9_disponibilidad_98": {
            "balance_estatico_registro_59_anos": {
                "fuente": "data/fabricacion/resultados/averias-por-tipo.json#/escenarios/A980_medidas_preventivo",
                "anos_incumplen_plazo": sum(m < 0.0 for m in margenes_59.values()),
                "anos_incumplen_reserva_semanal": sum(
                    m < conjunta.COTA_SEMANAL_H for m in margenes_59.values()
                ),
                "peor_semilla": peor_clave,
                "peor_margen_h": round(peor_margen, 3),
                "deficit_frente_reserva_semanal_h": round(deficit_semanal, 3),
                "turnos_sabado_8h_estatico_estimado": turnos_estaticos,
                "nota": "Estimación por balance estático (8 h netas/turno); no simula el calendario de sábados ni sustituye a relanzar los 59 años.",
            },
            "verificacion_peores_4_semillas_cuadrante_revisado": {
                "casos": p9_casos,
                "todas_cumplen_plazo": all(v["cumple_plazo"] for v in p9_casos.values()),
                "todas_conservan_reserva_semanal": all(
                    v["conserva_reserva_semanal"] for v in p9_casos.values()
                ),
                "margen_min_h": min(
                    v["margen_h"] for v in p9_casos.values() if v["margen_h"] is not None
                ),
            },
        },
        "punto_10_doble_averia_op20": {
            "politica": {
                "inicio_preparacion_op100_h": CAMBIO_PARALELO_INICIO_H,
                "perdida_op20_h": PERDIDA_OP20_PARALELO_H,
                "cambio_op100_h": CAMBIO_OP100_H,
                "regla_retorno_fin_admision": "Modelada por horario fijo de corte de admisión (FIN_ADMISION_AGOSTO_H / FIN_LLEGADAS_MIN_H), no por vaciado dinámico de WIP; criterio operativo preventivo para no retener OP-100 en pistas sin entradas.",
            },
            "casos": p10_casos,
            "resumen_con_vuelta_anticipada": {
                "casos_totales": len(con_vuelta),
                "todos_cumplen_plazo": all(v["cumple_plazo"] for v in con_vuelta),
                "todos_conservan_reserva_semanal": all(
                    v["conserva_reserva_semanal"] for v in con_vuelta
                ),
                "margen_min_h": min(v["margen_h"] for v in con_vuelta if v["margen_h"] is not None),
            },
            "contraste_sin_vuelta_anticipada_preagosto_24h": {
                "casos_totales": len(sin_vuelta),
                "todos_conservan_reserva_semanal": all(
                    v["conserva_reserva_semanal"] for v in sin_vuelta
                ),
                "margen_min_h": min(v["margen_h"] for v in sin_vuelta if v["margen_h"] is not None),
            },
        },
        "limite": "Comprobación dirigida sobre las semillas críticas con el cuadrante de 20 semillas; no reemplaza las campañas largas de 59 años ni la matriz completa de respuesta-averias.json, cuyo relanzado queda pendiente de aprobación explícita.",
    }
    datos.save(DESTINO, documento, ensure_ascii=False, indent=2)
    print(
        json.dumps(
            {
                "destino": DESTINO,
                "p9": documento["punto_9_disponibilidad_98"][
                    "verificacion_peores_4_semillas_cuadrante_revisado"
                ],
                "p10_con_vuelta": documento["punto_10_doble_averia_op20"][
                    "resumen_con_vuelta_anticipada"
                ],
                "p10_sin_vuelta": documento["punto_10_doble_averia_op20"][
                    "contraste_sin_vuelta_anticipada_preagosto_24h"
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
