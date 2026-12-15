"""Contraste de horizonte de U-45-COM: ventanas de dos semanas frente al año completo.

Simula la misma configuración (54,0 piezas/h y cobertura de mantenimiento actual)
con réplicas independientes de dos semanas a tres turnos y del año completo, y
compara las métricas de régimen que ambas miden. El año añade los transitorios
de calendario (vaciado de agosto y cierre), que se informan aparte.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/contrastar_horizonte_u45.py
"""

from __future__ import annotations

import argparse
import math
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import almacen_datos as datos
import cerrar_capacidad_u45 as cierre
import dimensionar_ajuste_minimo_u45 as ajuste
import piloto_integrado_u45 as piloto
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import MAX_FALLOS_POR_UNIDAD
from simulacion_estocastica.muestreo import flujos_rango
from simulacion_estocastica.resultados import critico_ic95, estimar

DESTINO = "data/fabricacion/resultados/contraste-horizonte-u45.json"
CADENCIA_PZ_H = 54.0
DOS_SEMANAS_H = 14 * 24
CALENTAMIENTO_H = 16
REPLICAS_ANUALES = 3
REPLICAS_DOS_SEMANAS = 10
# Flujos disjuntos: el año usa los primeros y las dos semanas los siguientes.
TRAYECTORIAS = tuple(("anual", i) for i in range(REPLICAS_ANUALES)) + tuple(
    ("dos_semanas", REPLICAS_ANUALES + i) for i in range(REPLICAS_DOS_SEMANAS)
)
METRICAS = (
    "caudal_pz_h",
    "wip_medio_pz",
    "retraso_p50_h",
    "retraso_p99_h",
    "fallos_100h",
    "espera_mantenimiento_100h",
)


def simular(trayectoria):
    """Simula una réplica del horizonte indicado y devuelve sus métricas de régimen."""
    horizonte, replica = trayectoria
    rutas, parque, _, opciones = piloto._entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        permitir_ultima_carga_parcial=True,
    )
    takt = 3600.0 / CADENCIA_PZ_H
    politica = piloto._politica_u45_disponibilidad(parque, piloto.CASOS_ALEATORIOS[1])
    politica = replace(
        politica,
        leyes_por_recurso={
            r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
            for r, ley in politica.leyes_por_recurso.items()
        },
    )
    cobertura = {
        **cierre._coberturas_mantenimiento()["cov3_prev_interno"],
        "semilla_mant": piloto.SEMILLA + 91 + replica,
    }
    if horizonte == "anual":
        piezas = ajuste.criterio_riesgo()["cupos_liberadas"]
        pausa = cierre._calendario_anual_u45()["pausa_calendario_s"]
    else:
        piezas = round(DOS_SEMANAS_H * CADENCIA_PZ_H)
        pausa = None
    resultado, fines, _ = piloto._correr(
        (rutas, parque, takt, {**opciones, "cobertura_mantenimiento": cobertura}),
        piezas,
        politica,
        next(flujos_rango(piloto.SEMILLA, replica, replica + 1)),
        pausa_calendario=pausa,
    )
    fin_h = resultado["horas_llegadas"]
    if pausa is None:
        tramos = [(CALENTAMIENTO_H, fin_h)]
    else:
        cierre_h, reapertura_h = (t / 3600.0 for t in pausa)
        tramos = [(CALENTAMIENTO_H, cierre_h), (reapertura_h + CALENTAMIENTO_H, fin_h)]
    return {
        "horizonte": horizonte,
        "replica": replica,
        "regimen": metricas_regimen(resultado["cortes"], fines, takt, pausa, tramos),
        "vaciado_agosto_h": (resultado["transicion_agosto"] or {}).get(
            "duracion_vaciado_agosto_h"
        ),
        "vaciado_final_h": resultado["horas_hasta_ultima_salida"] - fin_h,
    }


def metricas_regimen(cortes, fines, takt, pausa, tramos):
    """Caudal, WIP, retraso de flujo y averías en los tramos de régimen."""
    turnos = {round(c["hora"]): c for c in cortes if (c["hora"] / 8).is_integer()}
    a_tramos = []
    for a, b in tramos:
        ini = turnos[min(h for h in turnos if h >= a)]
        fin = turnos[max(h for h in turnos if h <= b)]
        a_tramos.append((ini, fin))
    medidas = [fin["hora"] - ini["hora"] for ini, fin in a_tramos]

    def delta(clave, familia=None):
        valor = 0.0
        for ini, fin in a_tramos:
            valor += fin[clave][familia] - ini[clave][familia] if familia else fin[clave] - ini[clave]
        return valor

    wip = [
        sum(c["wip"].values())
        for c in turnos.values()
        if any(a <= c["hora"] <= b for a, b in tramos)
    ]
    retrasos = []
    for f in det.FAMILIAS:
        for k, salida in enumerate(fines[f]):
            entrada = k * takt
            if pausa is not None and entrada >= pausa[0]:
                entrada += pausa[1] - pausa[0]
            if any(a <= entrada / 3600.0 <= b for a, b in tramos):
                retrasos.append((salida - entrada) / 3600.0)
    retrasos.sort()
    medido = sum(medidas)
    return {
        "horas_regimen": medido,
        "caudal_pz_h": sum(delta("salidas", f) for f in det.FAMILIAS) / medido,
        "wip_medio_pz": math.fsum(wip) / len(wip),
        "retraso_p50_h": retrasos[len(retrasos) // 2],
        "retraso_p99_h": retrasos[int(0.99 * (len(retrasos) - 1))],
        "fallos_100h": 100.0 * delta("fallos") / medido,
        "espera_mantenimiento_100h": 100.0 * delta("espera_mantenimiento_s") / 3600.0 / medido,
    }


def comparar(trayectorias):
    """Media e IC 95 % por horizonte y diferencia con IC conservador de Welch."""
    salida = {}
    for m in METRICAS:
        grupos = {
            h: [t["regimen"][m] for t in trayectorias if t["horizonte"] == h]
            for h in ("dos_semanas", "anual")
        }
        est = {h: estimar(v) for h, v in grupos.items()}
        dif = est["anual"].media - est["dos_semanas"].media
        error = math.sqrt(
            sum(e.desviacion**2 / e.n for e in est.values())
        )
        mitad = critico_ic95(min(e.n for e in est.values())) * error
        salida[m] = {
            **{
                h: {"media": e.media, "ic95": [e.ic95_inf, e.ic95_sup], "replicas": grupos[h]}
                for h, e in est.items()
            },
            "diferencia_anual_menos_dos_semanas": dif,
            "diferencia_relativa_pct": 100.0 * dif / est["dos_semanas"].media,
            "ic95_diferencia": [dif - mitad, dif + mitad],
            "significativa": not dif - mitad <= 0.0 <= dif + mitad,
        }
    return salida


def main():
    """Simula las réplicas, compara los horizontes y publica en SQLite."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--procesos", default=8, type=int)
    a = p.parse_args()
    with ProcessPoolExecutor(max_workers=a.procesos) as ejecutor:
        trayectorias = list(ejecutor.map(simular, TRAYECTORIAS))
    informe = {
        "configuracion": {
            "cadencia_pz_h": CADENCIA_PZ_H,
            "mantenimiento": "cov3_prev_interno",
            "dos_semanas_h": DOS_SEMANAS_H,
            "calentamiento_h": CALENTAMIENTO_H,
            "flujos": "réplicas independientes de piloto.SEMILLA; el año usa los primeros",
        },
        "comparacion": comparar(trayectorias),
        "transitorios_anuales": [
            {k: t[k] for k in ("replica", "vaciado_agosto_h", "vaciado_final_h")}
            for t in trayectorias
            if t["horizonte"] == "anual"
        ],
        "trayectorias": trayectorias,
    }
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    for m, fila in informe["comparacion"].items():
        print(
            f"{m}: 2 sem {fila['dos_semanas']['media']:.3f} | año {fila['anual']['media']:.3f}"
            f" | dif {fila['diferencia_relativa_pct']:+.2f} %"
            f" | {'significativa' if fila['significativa'] else 'no significativa'}"
        )


if __name__ == "__main__":
    main()
