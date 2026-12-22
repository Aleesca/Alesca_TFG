"""Coste de las paradas de fin de semana y festivos en U-45 (antelación de OP-70 y límite).

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/evaluar_parada_semanal_u45.py
"""

from __future__ import annotations

import json
import math
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from itertools import pairwise

import almacen_datos as datos
import ensayar_capacidad_reparto_u45 as ensayo
import piloto_integrado_u45 as piloto
import programacion_turnos_u45 as prog
import reparto_u45 as diseno
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import FalloExplicito, Politica

DESTINO = "data/fabricacion/resultados/parada-semanal-u45.json"
FIABILIDAD = "data/fabricacion/resultados/fiabilidad-plazo-cobertura-continua-u45.json"
MARGEN = "/bloque_a_nominal_59/margen_critico_h"
SEMILLA = 20263041
INDUCCION, REVENIDO = "celda_induccion_OP70", "horno_revenido_OP80"
PASO_OP80 = 5  # índice de OP-80 en la ruta CIG
# Contraste DES: dos paradas separadas una semana productiva de cinco días.
DES_INICIOS_H = (24, 24 + 5 * 24)
DES_COLA_H = 24


def paradas(fechas_abiertas, cierre_verano):
    """Huecos entre días productivos consecutivos (22 h a 22 h), sin el de agosto."""
    inicio, fin = map(date.fromisoformat, cierre_verano)
    dias = [date.fromisoformat(f) for f in fechas_abiertas]
    horas = []
    for a, b in pairwise(dias):
        cerrados = (b - a).days - 1
        if cerrados and not (a < fin and b > inicio):
            horas.append(24 * cerrados)
    return dict(sorted(Counter(horas).items()))


def espera_horno(ciclo_s, hornos, entre_cestas_s):
    """Peor espera de la cesta parcial: llega justo tras la última completa, en régimen nominal."""
    return max(0.0, ciclo_s - (hornos - 1) * entre_cestas_s)


def revenido(entradas, disponibilidad):
    """Antelación con la que para OP-70 y recuperación de las piezas que deja sin templar."""
    rutas, parque, _, opciones = entradas
    takt = 3600 / diseno.CADENCIA
    paso = rutas["CIG"][PASO_OP80]
    (sub,) = paso.suboperaciones
    carga = opciones["fases"][sub.id][0].duracion_s
    traslado = sum(
        t.recogida_s + t.ida_s + t.deposito_s for t in opciones["cadenas"]["CIG", PASO_OP80]
    )
    hornos = parque[REVENIDO]
    entre_cestas = paso.piezas_ciclo * takt
    nodos = {
        n
        for (f, p), cadena in opciones["cadenas"].items()
        if f == "CIG" and p < PASO_OP80 - 1
        for t in cadena
        for n in (t.origen, t.destino)
    } | {t.origen for t in opciones["cadenas"]["CIG", PASO_OP80 - 1]}
    # Piezas/h de cada estación del cigüeñal, con preparación prorrateada.
    segundos = Counter()
    for otro in rutas["CIG"]:
        segundos[otro.recurso] += sum(
            s.proceso_s / otro.piezas_ciclo + s.preparacion_s / s.lote_preparacion
            for s in otro.suboperaciones
        )
    capacidad = {r: parque[r] * 3600 / t * disponibilidad for r, t in segundos.items()}
    cuello = min(capacidad, key=capacidad.get)
    variantes = {}
    for clave, horno_s in (
        ("b1_descargada_antes_de_cerrar", sub.proceso_s),
        ("b2_cargada_antes_de_cerrar", carga),
    ):
        espera = espera_horno(sub.proceso_s, hornos, entre_cestas)
        # La preparación es una cota: coincide un cambio de lote.
        antelacion = traslado + espera + sub.preparacion_s + horno_s
        con_un_horno_menos = (
            antelacion - espera + espera_horno(sub.proceso_s, hornos - 1, entre_cestas)
        )
        atraso = antelacion / takt
        variantes[clave] = {
            "antelacion_min": antelacion / 60,
            "antelacion_con_un_horno_parado_min": con_un_horno_menos / 60,
            "piezas_sin_templar": math.ceil(atraso),
            "recuperacion_h": atraso / (capacidad[cuello] - diseno.CADENCIA),
        }
    return {
        "plazas_declaradas_antes_de_OP70_pz": {
            n: opciones["plazas"][n] for n in sorted(nodos) if n in opciones["plazas"]
        },
        "cuello_recuperacion_cig": cuello,
        "variantes": variantes,
    }


def perdidas(rutas, limite_min, antelacion_op70_min):
    """Cota de un ciclo por máquina, limitada por la estación de ciclo más largo."""
    familias = {}
    for familia, ruta in rutas.items():
        estacion = max(
            (s for p in ruta if p.recurso != REVENIDO for s in p.suboperaciones),
            key=lambda s: s.proceso_s,
        )
        cota = estacion.proceso_s / 60
        # En cigüeñal se suma la parada anticipada de OP-70 con sus plazas previas llenas.
        op70 = antelacion_op70_min if familia == "CIG" else 0.0
        familias[familia] = {
            "estacion_ciclo_mayor": estacion.id,
            "perdida_fin_de_turno_min": cota,
            # Minutos con la línea abierta sin producir que aún admite el margen.
            "precalentamiento_admisible_min": limite_min - cota - op70,
        }
    return familias


def _trayectoria(tarea):
    """Trayectoria determinista con las dos unidades de OP-70 paradas ``antelacion_s`` cada vez."""
    antelacion_s, piezas = tarea
    entradas = list(ensayo.configurar_entradas(diseno.DOTACION, diseno.ZONA_POR_RECURSO, semilla=SEMILLA))
    entradas[2] = 3600 / diseno.CADENCIA
    entradas[3]["cobertura_mantenimiento"] = None
    fallos = tuple(
        FalloExplicito(INDUCCION, unidad, h * 3600 - antelacion_s, antelacion_s)
        for h in DES_INICIOS_H
        for unidad in range(entradas[1][INDUCCION])
        if antelacion_s
    )
    _, fines, _ = piloto._correr(
        tuple(entradas),
        piezas,
        Politica(mantenedores=entradas[1][INDUCCION], fallos=fallos),
    )
    return fines["CIG"]


def contraste_des(antelacion_s):
    """Horas que tarda en recuperarse cada una de dos paradas seguidas de OP-70."""
    # La liberación por lotes y el reorden de colas oscilan por debajo de un lote.
    umbral = piloto.LOTE_LIBERACION["CIG"] * (3600 / diseno.CADENCIA)
    piezas = round((DES_INICIOS_H[-1] + DES_COLA_H) * diseno.CADENCIA)
    with ProcessPoolExecutor(max_workers=2) as ex:
        nominal, ensayado = ex.map(_trayectoria, [(a, piezas) for a in (0.0, antelacion_s)])
    desde = [h * 3600 - antelacion_s for h in DES_INICIOS_H]
    paradas_des = []
    for hora, inicio, fin in zip(DES_INICIOS_H, desde, [*desde[1:], math.inf], strict=True):
        tardias = [b for a, b in zip(nominal, ensayado, strict=True) if inicio <= b < fin and b - a > umbral]
        paradas_des.append(
            {
                "parada_en_h": hora,
                "recuperado_tras_reanudar_h": max(0.0, max(tardias) / 3600 - hora) if tardias else 0.0,
            }
        )
    return {
        "metodo": "DES determinista, sin averías ni preventivo; fallo explícito simultáneo en las dos unidades",
        "piezas_por_familia": piezas,
        "umbral_retraso_recuperado_min": umbral / 60,
        "paradas": paradas_des,
    }


def calcular():
    entradas = ensayo.configurar_entradas(
        diseno.DOTACION, diseno.ZONA_POR_RECURSO, semilla=SEMILLA
    )
    calendario = prog.construir_calendario_anual_2025()
    por_tipo = paradas(
        calendario["fechas_abiertas"],
        datos.load(prog.CALENDARIO_2025)["cierres"]["BASE"],
    )
    numero = sum(por_tipo.values())
    margen_h = datos.load(FIABILIDAD, pointer=MARGEN)
    limite_min = margen_h * 60 / numero
    disponibilidad = piloto.CASOS_ALEATORIOS[1]["disponibilidad_objetivo"]
    op70 = revenido(entradas, disponibilidad)
    adoptada_min = op70["variantes"]["b2_cargada_antes_de_cerrar"]["antelacion_min"]
    return {
        "cadencia_pz_h": diseno.CADENCIA,
        "disponibilidad": disponibilidad,
        "paradas": {
            "numero_sin_agosto": numero,
            "por_horas_cerradas": por_tipo,
            "margen_critico_h": margen_h,
            "limite_por_parada_min": limite_min,
        },
        "revenido": op70,
        "familias": perdidas({f: entradas[0][f] for f in det.FAMILIAS}, limite_min, adoptada_min),
        "des": contraste_des(adoptada_min * 60),
    }


def main():
    datos.save(DESTINO, calcular(), ensure_ascii=False, indent=2)
    print(json.dumps(datos.load(DESTINO), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
