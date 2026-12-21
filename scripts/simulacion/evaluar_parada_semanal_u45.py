"""Coste de las paradas de fin de semana y festivos en U-45 (antelación de OP-70 y límite).

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/evaluar_parada_semanal_u45.py
    (añadir --sin-des para omitir el contraste dinámico, que tarda unos minutos)
"""

from __future__ import annotations

import argparse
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


def capacidades(rutas, parque, disponibilidad):
    """Piezas/h de cada estación de una familia, con preparación prorrateada."""
    resultado = {}
    for familia, ruta in rutas.items():
        segundos = Counter()
        for paso in ruta:
            segundos[paso.recurso] += sum(
                s.proceso_s / paso.piezas_ciclo + s.preparacion_s / s.lote_preparacion
                for s in paso.suboperaciones
            )
        resultado[familia] = {
            r: parque[r] * 3600 / t * disponibilidad for r, t in segundos.items()
        }
    return resultado


def recuperacion_h(piezas, capacidad_pz_h, cadencia):
    return piezas / (capacidad_pz_h - cadencia)


def revenido(entradas, capacidad):
    rutas, parque, _, opciones = entradas
    takt = 3600 / diseno.CADENCIA
    paso = rutas["CIG"][PASO_OP80]
    (sub,) = paso.suboperaciones
    carga, _, descarga = (f.duracion_s for f in opciones["fases"][sub.id])
    traslado = sum(
        t.recogida_s + t.ida_s + t.deposito_s for t in opciones["cadenas"]["CIG", PASO_OP80]
    )
    hornos = parque[REVENIDO]
    entre_cestas = paso.piezas_ciclo * takt
    preparacion = sub.preparacion_s  # cota: coincide un cambio de lote
    nodos = {
        n
        for (f, p), cadena in opciones["cadenas"].items()
        if f == "CIG" and p < PASO_OP80 - 1
        for t in cadena
        for n in (t.origen, t.destino)
    } | {t.origen for t in opciones["cadenas"]["CIG", PASO_OP80 - 1]}
    huecos = {n: opciones["plazas"][n] for n in sorted(nodos) if n in opciones["plazas"]}
    cadena_abajo = [s.recurso for s in rutas["CIG"][PASO_OP80 - 1 :]]
    cuello = min(capacidad["CIG"], key=capacidad["CIG"].get)
    cuello_abajo = min(cadena_abajo, key=capacidad["CIG"].get)
    variantes = {}
    for clave, horno_s in (
        ("b1_descargada_antes_de_cerrar", sub.proceso_s),
        ("b2_cargada_antes_de_cerrar", carga),
    ):
        espera = espera_horno(sub.proceso_s, hornos, entre_cestas)
        antelacion = traslado + espera + preparacion + horno_s
        con_un_horno_menos = (
            antelacion - espera + espera_horno(sub.proceso_s, hornos - 1, entre_cestas)
        )
        atraso = antelacion / takt
        variantes[clave] = {
            "antelacion_min": antelacion / 60,
            "antelacion_con_un_horno_parado_min": con_un_horno_menos / 60,
            "piezas_sin_templar": math.ceil(atraso),
            "recuperacion_h": {
                e: recuperacion_h(atraso, capacidad["CIG"][e], diseno.CADENCIA)
                for e in (INDUCCION, REVENIDO, cuello)
            },
            "exceso_sobre_plazas_declaradas_pz": max(
                0, math.ceil(atraso) - sum(huecos.values())
            ),
            "perdida_admision_min": {
                "con_sitio_aguas_arriba": 0.0,
                "solo_plazas_declaradas_vacias": max(
                    0, atraso - sum(huecos.values())
                )
                * takt
                / 60,
                "plazas_llenas": antelacion / 60,
            },
        }
    wip_2b = opciones["plazas"]["WIP-CIG-2B"]
    return {
        "traslado_OP70_a_horno_s": traslado,
        "carga_s": carga,
        "descarga_s": descarga,
        "ciclo_horno_s": sub.proceso_s,
        "preparacion_lote_s": preparacion,
        "piezas_por_cesta": paso.piezas_ciclo,
        "hornos": hornos,
        "entre_cestas_nominal_s": entre_cestas,
        "plazas_declaradas_antes_de_OP70_pz": huecos,
        "plazas_OP70_entrada_en_modelo": opciones["plazas"].get("OP-70:entrada"),
        "WIP-CIG-2B_pz": wip_2b,
        "WIP-CIG-2B_lleno_cubre_h": wip_2b / diseno.CADENCIA,
        "cuello_recuperacion_cig": cuello,
        "cuello_desde_OP70": cuello_abajo,
        "variantes": variantes,
    }


def perdidas(rutas, margen_h, numero, op70):
    """Cota de un ciclo por máquina, limitada por la estación de ciclo más largo."""
    limite = margen_h * 60 / numero
    familias = {}
    for familia, ruta in rutas.items():
        ciclos = {
            s.id: (s.proceso_s / 60, s.preparacion_s / 60)
            for p in ruta
            if p.recurso != REVENIDO
            for s in p.suboperaciones
        }
        estacion = max(ciclos, key=lambda k: ciclos[k][0])
        cota = ciclos[estacion][0]
        peores_op70 = {"sin_OP70": None}
        if familia == "CIG":
            peores_op70 = {
                k: v["perdida_admision_min"]["plazas_llenas"]
                for k, v in op70["variantes"].items()
            }
        familias[familia] = {
            "estacion_ciclo_mayor": estacion,
            "perdida_fin_de_turno_min": {
                "cota": cota,
                "media": cota / 2,
                "cota_con_preparacion_extrema": max(c + p for c, p in ciclos.values()),
            },
            # D: minutos con la línea abierta sin producir que aún admite el margen.
            "precalentamiento_admisible_min": {
                nombre: {
                    "ciclo_medio": limite - cota / 2,
                    "ciclo_cota": limite - cota,
                    **(
                        {}
                        if peor is None
                        else {"ciclo_cota_y_OP70_con_plazas_llenas": limite - cota - peor}
                    ),
                }
                for nombre, peor in peores_op70.items()
            },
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
    resumen, fines, _ = piloto._correr(
        tuple(entradas),
        piezas,
        Politica(mantenedores=entradas[1][INDUCCION], fallos=fallos),
    )
    return fines["CIG"], resumen["picos"]["cola_recurso_piezas"].get(INDUCCION, 0)


def contraste_des(variantes):
    takt = 3600 / diseno.CADENCIA
    # La liberación por lotes y el reorden de colas oscilan por debajo de un lote.
    umbral = piloto.LOTE_LIBERACION["CIG"] * takt
    fin_h = DES_INICIOS_H[-1] + DES_COLA_H
    piezas = round(fin_h * diseno.CADENCIA)
    tiempos = {k: v["antelacion_min"] * 60 for k, v in variantes.items()}
    with ProcessPoolExecutor(max_workers=3) as ex:
        (nominal, pico_nominal), *ensayos = ex.map(
            _trayectoria, [(a, piezas) for a in (0.0, *tiempos.values())]
        )
    casos = {}
    for (clave, antelacion), (fines, pico) in zip(tiempos.items(), ensayos, strict=True):
        retrasos = [b - a for a, b in zip(nominal, fines, strict=True)]
        ventanas = []
        for i, hora in enumerate(DES_INICIOS_H):
            desde = hora * 3600 - antelacion
            siguientes = DES_INICIOS_H[i + 1 :]
            hasta = siguientes[0] * 3600 - antelacion if siguientes else math.inf
            tramo = [(t, r) for t, r in zip(fines, retrasos, strict=True) if desde <= t < hasta]
            tardias = [t for t, r in tramo if r > umbral]
            ventanas.append(
                {
                    "parada_en_h": hora,
                    "retraso_max_liberacion_min": max(r for _, r in tramo) / 60,
                    "recuperado_tras_reanudar_h": (
                        max(0.0, max(tardias) / 3600 - hora) if tardias else 0.0
                    ),
                }
            )
        casos[clave] = {"paradas": ventanas, "pico_cola_OP70_pz": pico}
    return {
        "metodo": "DES determinista, sin averías ni preventivo; fallo explícito simultáneo en las dos unidades",
        "piezas_por_familia": piezas,
        "umbral_retraso_recuperado_min": umbral / 60,
        "pico_cola_OP70_nominal_pz": pico_nominal,
        "casos": casos,
    }


def calcular(*, con_des=True):
    entradas = ensayo.configurar_entradas(
        diseno.DOTACION, diseno.ZONA_POR_RECURSO, semilla=SEMILLA
    )
    rutas, parque = entradas[0], entradas[1]
    calendario = prog.construir_calendario_anual_2025()
    por_tipo = paradas(
        calendario["fechas_abiertas"],
        datos.load(prog.CALENDARIO_2025)["cierres"]["BASE"],
    )
    numero = sum(por_tipo.values())
    margen_h = datos.load(FIABILIDAD, pointer=MARGEN)
    disponibilidad = piloto.CASOS_ALEATORIOS[1]["disponibilidad_objetivo"]
    capacidad = capacidades(rutas, parque, disponibilidad)
    op70 = revenido(entradas, capacidad)
    resultado = {
        "cadencia_pz_h": diseno.CADENCIA,
        "disponibilidad": disponibilidad,
        "paradas": {
            "numero_sin_agosto": numero,
            "por_horas_cerradas": por_tipo,
            "margen_critico_h": margen_h,
            "limite_por_parada_min": margen_h * 60 / numero,
        },
        "capacidad_pz_h": capacidad,
        "revenido": op70,
        "familias": perdidas({f: rutas[f] for f in det.FAMILIAS}, margen_h, numero, op70),
    }
    if con_des:
        resultado["des"] = contraste_des(op70["variantes"])
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sin-des", action="store_true")
    a = p.parse_args()
    resultado = calcular(con_des=not a.sin_des)
    if a.sin_des:
        print(json.dumps(resultado, ensure_ascii=False, indent=1))
    else:
        datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
        print(json.dumps(datos.load(DESTINO), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
