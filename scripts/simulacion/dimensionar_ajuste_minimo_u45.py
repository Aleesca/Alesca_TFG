"""Ajuste mínimo de capacidad de U-45-COM: corte anual DES y palancas separadas.

Sin argumentos rehace el análisis sobre las trayectorias anuales guardadas y simula
solo las que falten (unos 25 minutos por trayectoria, hasta cuatro en paralelo).

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/dimensionar_ajuste_minimo_u45.py
"""

from __future__ import annotations

import argparse
import bisect
import math
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace

import almacen_datos as datos
import cerrar_capacidad_u45 as cierre
import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import MAX_FALLOS_POR_UNIDAD, Politica
from simulacion_estocastica.muestreo import flujos

DESTINO = "data/fabricacion/resultados/ajuste-minimo-u45.json"
PROCESOS_MAX = 4

# Reparto del 5 %: el 2,5 % de estimar p_U no cambia; el otro 2,5 % se divide
# entre rechazo (tres familias) y plazo (conjunto).
ALPHA_RECHAZO_FAMILIA = 0.005
ALPHA_PLAZO = 0.010
# Retraso de flujo que solo supera esa fracción de las piezas, por familia.
CUANTIL_PLAZO = 1 - ALPHA_PLAZO / len(det.FAMILIAS)

# A y B son las alternativas del cierre. C adelanta el último lote subiendo la
# cadencia de admisión sin añadir horas ni equipos.
CADENCIAS = {"A": cierre.CADENCIA_CIERRE_ALT_A, "B": None, "C": 54.0}
HORAS_ALTERNATIVA = {
    "A": float(piloto.HORAS_ANUALES),
    "B": piloto.HORAS_ANUALES + cierre.HORAS_ADICIONALES_ALT_B,
    "C": float(piloto.HORAS_ANUALES),
}
HORAS_DIA = 24.0
HORAS_TURNO = 8.0
# 5.664 h es el día 236 del calendario de Tarancón, retirado como ajuste de empresa.
HORAS_DIA_236 = piloto.HORAS_ANUALES + HORAS_DIA

# Orden de lanzamiento: primero el mantenimiento actual y el reforzado.
MANTENIMIENTOS = ("A980_cov3", "A980_cov5", "A980_ZF", "A996_base")
ESPECIFICACIONES = tuple(
    (alt, mant) for mant in MANTENIMIENTOS for alt in ("B", "C", "A")
) + (("A", "R0"), ("B", "R0"))

# Mantenimiento actual (tres técnicos) y reforzado (+2 por turno).
MANTENIMIENTO_ACTUAL, MANTENIMIENTO_REFORZADO = "A980_cov3", "A980_cov5"

HORAS_REJILLA = tuple(
    sorted({*(5620.0 + i for i in range(81)), 5640.0, 5650.6, 5664.0, 5688.0})
)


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
        f: cupo_minimo(f, calidad["alpha_produccion_por_familia"], p_u)
        for f in det.FAMILIAS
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
        "probabilidad_conjunta_minima": 1 - total,
    }


def horas_de_presencia(t_s, pausa_s, vaciado_agosto_h):
    """Horas de planta atendida: el vaciado de agosto cuenta; el cierre, no."""
    inicio, fin = pausa_s
    vaciado_s = vaciado_agosto_h * 3600.0
    if t_s < fin:
        return min(t_s, inicio + vaciado_s) / 3600.0
    return (t_s - (fin - inicio) + vaciado_s) / 3600.0


def resumir_familia(liberaciones_s, takt, pausa_s, vaciado_agosto_h, cupo):
    """Condensa una familia: entradas, liberaciones por hora y retraso de flujo."""
    inicio, fin = pausa_s
    entradas = [
        horas_de_presencia(
            k * takt + (fin - inicio if k * takt >= inicio else 0.0),
            pausa_s,
            vaciado_agosto_h,
        )
        for k in range(len(liberaciones_s))
    ]
    salidas = [horas_de_presencia(t, pausa_s, vaciado_agosto_h) for t in liberaciones_s]
    retrasos = sorted(s - e for s, e in zip(salidas, entradas, strict=True))
    n = len(retrasos)
    return {
        "entradas_admitidas": n,
        "h_ultima_entrada": entradas[cupo - 1],
        "h_liberacion_cupo": salidas[cupo - 1],
        "entradas_hasta_h": [bisect.bisect_right(entradas, h) for h in HORAS_REJILLA],
        "liberadas_hasta_h": [bisect.bisect_right(salidas, h) for h in HORAS_REJILLA],
        "retraso_flujo_h": {
            "p50": retrasos[n // 2],
            "p99": retrasos[int(0.99 * (n - 1))],
            "plazo": retrasos[math.ceil(CUANTIL_PLAZO * n) - 1],
            "max": retrasos[-1],
        },
    }


def _disponibilidad_anual(rutas, cupos, maquinas, mantenimiento):
    """Trabajo nominal de las máquinas frente a él más reparación y espera."""
    trabajo = 0.0
    for f, ruta in rutas.items():
        for recurso, carga in det._cargas_modelo({f: ruta}).items():
            if recurso in maquinas:
                trabajo += carga * cupos[f] / 3600.0
    parada = math.fsum(mantenimiento["reparacion_por_recurso_h"].values())
    parada += math.fsum(mantenimiento["espera_mant_por_recurso_h"].values())
    return 100.0 * trabajo / (trabajo + parada)


def simular_anual(especificacion):
    """Simula el año completo de una alternativa con los cupos del criterio."""
    alternativa, mantenimiento = especificacion
    rutas, parque, takt_nominal, opciones = piloto._entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        permitir_ultima_carga_parcial=True,
    )
    cadencia = CADENCIAS[alternativa]
    takt = takt_nominal if cadencia is None else 3600.0 / cadencia
    politica, rng = Politica(), None
    if mantenimiento != "R0":
        caso = piloto.CASOS_ALEATORIOS[0 if mantenimiento == "A996_base" else 1]
        politica = piloto._politica_u45_disponibilidad(parque, caso)
        politica = replace(
            politica,
            leyes_por_recurso={
                r: replace(ley, max_fallos_por_unidad=MAX_FALLOS_POR_UNIDAD)
                for r, ley in politica.leyes_por_recurso.items()
            },
        )
        rng = next(flujos(piloto.SEMILLA, 1))
    coberturas = cierre._coberturas_mantenimiento()
    cobertura = {
        "A980_cov3": coberturas["cov3_prev_interno"],
        "A980_cov5": coberturas["cov5_prev_fuera_turno"],
    }.get(mantenimiento)
    if cobertura is not None:
        opciones = {**opciones, "cobertura_mantenimiento": cobertura}

    cupos = criterio_riesgo()["cupos_liberadas"]
    pausa_s = cierre._calendario_anual_u45()["pausa_calendario_s"]
    resultado, fines, _ = piloto._correr(
        (rutas, parque, takt, opciones),
        cupos,
        politica,
        rng,
        pausa_calendario=pausa_s,
    )
    agosto = resultado["transicion_agosto"]["duracion_vaciado_agosto_h"]
    if agosto is None:
        raise RuntimeError("La línea no vació antes de terminar el cierre de agosto")
    return {
        "alternativa": alternativa,
        "mantenimiento": mantenimiento,
        "takt_s": takt,
        "cadencia_pz_h": 3600.0 / takt,
        "vaciado_agosto_h": agosto,
        "disponibilidad_efectiva_pct": (
            None
            if mantenimiento == "R0"
            else _disponibilidad_anual(
                rutas,
                cupos,
                politica.leyes_por_recurso,
                resultado["mantenimiento_detalle"],
            )
        ),
        "fallos": resultado["fallos_antes_corte"],
        "espera_mantenimiento_h": resultado["espera_mantenimiento_total_h"],
        "wip_maximo": resultado["picos"]["wip_familia_piezas"],
        "familias": {
            f: resumir_familia(fines[f], takt, pausa_s, agosto, cupos[f])
            for f in det.FAMILIAS
        },
    }


def _en_hora(fila, horas, clave):
    """Valor de una serie de la rejilla en una hora concreta."""
    return fila[clave][HORAS_REJILLA.index(horas)]


def evaluar(trayectoria, horas, criterio):
    """Entregas en plazo, existencias y riesgo de una trayectoria a ``horas``."""
    p_u = criterio["p_U"]
    familias = {}
    for f, fila in trayectoria["familias"].items():
        cupo = criterio["cupos_liberadas"][f]
        entradas = _en_hora(fila, horas, "entradas_hasta_h")
        liberadas = _en_hora(fila, horas, "liberadas_hasta_h")
        muestras = piloto.muestras_destructivas(f, liberadas)
        familias[f] = {
            "existencias_iniciales": 0,
            "entradas": entradas,
            "liberadas_en_plazo": liberadas,
            "en_curso_al_corte": entradas - liberadas,
            "preformas_sin_admitir": fila["entradas_admitidas"] - entradas,
            "muestras_destructivas": muestras,
            "conformes_esperadas": math.floor(
                liberadas * (1 - rechazo.calcular()["rechazo_estimado"])
            )
            - muestras,
            "deficit_liberadas": max(0, cupo - liberadas),
            "riesgo_rechazo": probabilidad_insuficiente(f, liberadas, p_u),
            "margen_plazo_h": horas - fila["h_liberacion_cupo"],
        }
    completa = all(x["deficit_liberadas"] == 0 for x in familias.values())
    # Horas que sobran si el retraso tras la última entrada es el del cuantil.
    holgura = {
        clave: min(
            horas - x["h_ultima_entrada"] - x["retraso_flujo_h"][clave]
            for x in trayectoria["familias"].values()
        )
        for clave in ("plazo", "max")
    }
    rechazo_total = math.fsum(x["riesgo_rechazo"] for x in familias.values())
    return {
        "horas": horas,
        "cupo_completo": completa,
        "holgura_sobre_retraso_plazo_h": holgura["plazo"],
        "holgura_sobre_retraso_maximo_h": holgura["max"],
        "probabilidad_conjunta_condicionada_a_terminar": max(
            0.0, 1 - criterio["alpha_estimacion_p_U"] - rechazo_total
        ),
        "probabilidad_conjunta_minima": (
            criterio["probabilidad_conjunta_minima"]
            if completa and holgura["plazo"] >= 0
            else None
        ),
        "por_familia": familias,
    }


def horas_necesarias(trayectoria):
    """Primera hora de presencia en que las tres familias han liberado su cupo."""
    return max(f["h_liberacion_cupo"] for f in trayectoria["familias"].values())


def horas_con_reserva(trayectoria):
    """Horas que además cubren el retraso del cuantil tras la última entrada."""
    return max(
        horas_necesarias(trayectoria),
        *(
            f["h_ultima_entrada"] + f["retraso_flujo_h"]["plazo"]
            for f in trayectoria["familias"].values()
        ),
    )


def palancas(trayectoria, criterio):
    """Separa el adelanto del último lote, las horas y lo que quedaría pendiente."""
    horas = HORAS_ALTERNATIVA[trayectoria["alternativa"]]
    base = evaluar(trayectoria, horas, criterio)
    cupos = criterio["cupos_liberadas"]
    vaciado = {
        f: {
            # Con existencias finales iguales a las iniciales cuentan las entradas.
            "resuelve_en_curso_pz": min(x["deficit_liberadas"], x["en_curso_al_corte"]),
            "deficit_residual_pz": max(0, cupos[f] - x["entradas"]),
            "existencias_a_reponer_pz": x["en_curso_al_corte"],
        }
        for f, x in base["por_familia"].items()
    }
    reserva = horas_con_reserva(trayectoria)
    adicionales = max(0.0, reserva - piloto.HORAS_ANUALES)
    return {
        "alternativa": trayectoria["alternativa"],
        "mantenimiento": trayectoria["mantenimiento"],
        "sin_palanca": base,
        "palanca_1_vaciado_ciclico": vaciado,
        "palanca_2_horas": {
            "horas_hasta_liberar_cupo": horas_necesarias(trayectoria),
            "horas_con_reserva_de_plazo": reserva,
            "horas_adicionales_sobre_5640": adicionales,
            "turnos_adicionales": math.ceil(adicionales / HORAS_TURNO),
        },
    }


def seleccionar(trayectorias, criterio):
    """Evalúa todas las combinaciones, ordenadas de menor a mayor cambio.

    Primero sin técnicos adicionales, después con menos horas y por último con
    menor cadencia; la primera que cumple es la mínima.
    """
    combinaciones = sorted(
        (
            (mantenimiento, horas, alternativa)
            for alternativa in CADENCIAS
            for horas in {HORAS_ALTERNATIVA[alternativa], HORAS_DIA_236}
            for mantenimiento in (MANTENIMIENTO_ACTUAL, MANTENIMIENTO_REFORZADO)
        ),
        key=lambda c: (
            c[0] == MANTENIMIENTO_REFORZADO,
            c[1],
            trayectorias[f"{c[2]}_{c[0]}"]["cadencia_pz_h"],
        ),
    )
    filas = []
    for mantenimiento, horas, alternativa in combinaciones:
        t = trayectorias[f"{alternativa}_{mantenimiento}"]
        e = evaluar(t, horas, criterio)
        filas.append(
            {
                "alternativa": alternativa,
                "cadencia_pz_h": t["cadencia_pz_h"],
                "horas": horas,
                "mantenimiento": mantenimiento,
                "deficit_liberadas": {
                    f: x["deficit_liberadas"] for f, x in e["por_familia"].items()
                },
                "holgura_sobre_retraso_plazo_h": e["holgura_sobre_retraso_plazo_h"],
                "holgura_sobre_retraso_maximo_h": e["holgura_sobre_retraso_maximo_h"],
                "probabilidad_conjunta_minima": e["probabilidad_conjunta_minima"],
                "cumple": e["probabilidad_conjunta_minima"] is not None,
            }
        )
    minima = next((f for f in filas if f["cumple"]), None)
    conservadora = minima and next(
        (
            f
            for f in filas
            if f["cumple"]
            and f["mantenimiento"] == MANTENIMIENTO_REFORZADO
            and (f["alternativa"], f["horas"])
            == (minima["alternativa"], minima["horas"])
        ),
        None,
    )
    return {"candidatas": filas, "minima": minima, "conservadora": conservadora}


def analizar(trayectorias):
    """Construye el resultado completo a partir de las trayectorias anuales."""
    criterio = criterio_riesgo()
    completas = all(f"{a}_{m}" in trayectorias for a, m in ESPECIFICACIONES)
    salida = {
        "criterio_riesgo": criterio,
        "horas_rejilla": list(HORAS_REJILLA),
        "des_anual": trayectorias,
    }
    if completas:
        salida["palancas"] = {
            f"{a}_{m}": palancas(trayectorias[f"{a}_{m}"], criterio)
            for a, m in ESPECIFICACIONES
        }
        salida["seleccion"] = seleccionar(trayectorias, criterio)
        salida["limites"] = [
            (
                "Una trayectoria anual por caso, con semilla común: el riesgo de "
                "plazo del 1 % es un presupuesto contrastado con el cuantil del "
                "retraso de flujo del año, no una probabilidad entre réplicas."
            ),
            (
                "Arranque en vacío el primer día. La palanca de vaciado cíclico "
                "exige existencias iniciales iguales a las finales y su reposición."
            ),
            "El vaciado previo a agosto se cuenta como hora de presencia.",
            (
                "El mantenimiento actual se simula con reparto mecánico/eléctrico "
                "70/30; el extremo 100/0 de la cobertura de turno queda sin simular."
            ),
            (
                "Las frecuencias de fallo y reparación son hipótesis del piloto; "
                "retornos, laboratorio y suministro quedan como sensibilidades."
            ),
        ]
    return salida


def main():
    """Simula las trayectorias que falten, analiza y publica en SQLite."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--procesos", default=PROCESOS_MAX, type=int)
    p.add_argument("--rehacer-des", action="store_true")
    a = p.parse_args()
    if not 1 <= a.procesos <= PROCESOS_MAX:
        p.error(f"--procesos admite de 1 a {PROCESOS_MAX}")

    trayectorias = {}
    if not a.rehacer_des and datos.exists(DESTINO):
        trayectorias = datos.load(DESTINO, pointer="/des_anual")
    pendientes = [e for e in ESPECIFICACIONES if f"{e[0]}_{e[1]}" not in trayectorias]
    if pendientes:
        with ProcessPoolExecutor(max_workers=a.procesos) as ejecutor:
            tareas = {ejecutor.submit(simular_anual, e): e for e in pendientes}
            for tarea in as_completed(tareas):
                clave = "_".join(tareas[tarea])
                trayectorias[clave] = tarea.result()
                datos.save(DESTINO, analizar(trayectorias), ensure_ascii=False)
                print(
                    f"{clave}: {horas_necesarias(trayectorias[clave]):.2f} h",
                    flush=True,
                )
    informe = analizar(trayectorias)
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(informe.get("seleccion"))


if __name__ == "__main__":
    main()
