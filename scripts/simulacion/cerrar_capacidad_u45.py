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

import almacen_datos as datos
import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
from contrastar_disponibilidad_estocastica import RECURSOS_MANUALES
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica
from simulacion_estocastica.muestreo import flujos

DESTINO = "data/fabricacion/resultados/cierre-capacidad-u45.json"
BUENAS = rechazo.calcular()["buenas_por_familia"]
PIEZAS = 9000
PIEZAS_REINICIO = 1800
REPLICAS = 12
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
        for escenario, disponibilidad in disponibilidades.items():
            if tipo == "puesto":
                factor = (
                    fraccion_manual if nombre in RECURSOS_MANUALES else disponibilidad
                )
            elif tipo == "personal":
                factor = 1 - piloto.PAUSA_S / piloto.TURNO_S
            else:
                factor = 1.0
            capacidad[escenario] = unidades * 3600 * factor / total
        restricciones.append(
            {
                "tipo": tipo,
                "nombre": nombre,
                "unidades": unidades,
                "carga_s_por_entrada": dict(por_familia),
                "capacidad_pz_h": capacidad,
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


def _correr_caso(argumentos):
    """Ejecuta una trayectoria y devuelve solo lo que usa el cierre."""
    clave, politica, entradas, piezas, rng, con_estabilidad = argumentos
    resultado, _, _ = piloto._correr(entradas, piezas, politica, rng)
    salida = {
        "arranque_y_vaciado": resultado["arranque_y_vaciado"],
        "picos": resultado["picos"],
    }
    if con_estabilidad:
        salida["estabilidad"] = piloto._tramos(resultado)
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


def calcular(*, replicas=REPLICAS, procesos=1):
    """Reúne el balance anual, las cotas estáticas y el barrido de cadencia."""
    entradas = piloto._entradas(lavado_dedicado=True)
    rutas, parque, takt, opciones = entradas
    dimensionado = datos.load(det.RECUENTO)

    def a_cadencia(margen):
        return rutas, parque, takt / margen, opciones

    with ProcessPoolExecutor(max_workers=procesos) as executor:
        corridas = defaultdict(list)

        def correr(tareas):
            for clave, corrida in executor.map(_correr_caso, tareas):
                corridas[clave].append(corrida)

        correr(
            [
                (("reinicio", 1.0), Politica(), entradas, PIEZAS_REINICIO, None, False),
                (("R0_nominal", 1.0), Politica(), entradas, PIEZAS, None, True),
            ]
        )
        perdidas = piloto._perdida_transicion(
            corridas["R0_nominal", 1.0][0], corridas["reinicio", 1.0][0], takt
        )
        balance = balance_anual(perdidas, takt)
        # La familia más exigente fija la cadencia común que cubre la reserva.
        requerida = max(
            familia["requerido"]["p_U"]["cadencia_necesaria_pz_h"]
            for familia in balance["por_familia"].values()
        )
        margen_requerido = requerida * takt / 3600
        margenes_nominal = sorted({*MARGENES_NOMINAL, margen_requerido})
        margenes_averias = sorted({*MARGENES_AVERIAS, margen_requerido})
        correr(
            [
                *(
                    (("R0_nominal", m), Politica(), a_cadencia(m), PIEZAS, None, True)
                    for m in margenes_nominal
                    if m != 1.0
                ),
                *(
                    (
                        (escenario["id"], m),
                        piloto._politica_u45_disponibilidad(parque, escenario),
                        a_cadencia(m),
                        PIEZAS,
                        rng,
                        True,
                    )
                    for escenario in piloto.CASOS_ALEATORIOS
                    for m in margenes_averias
                    for rng in flujos(piloto.SEMILLA, replicas)
                ),
            ]
        )

    return {
        "configuracion": {
            "layout": "U-45-COM",
            "dotacion": opciones["dotacion"],
            "takt_s": takt,
            "cadencia_nominal_pz_h": 3600 / takt,
            "horas_anuales": piloto.HORAS_ANUALES,
            "buenas_objetivo_por_familia": BUENAS,
            "cadencia_requerida_reserva_pz_h": requerida,
            "semilla": piloto.SEMILLA,
            "replicas": replicas,
            "entradas_por_familia_y_trayectoria": PIEZAS,
        },
        "balance_anual": balance,
        "capacidad_estatica": capacidad_estatica(
            entradas,
            {
                "A996_base": dimensionado["disponibilidad_tecnica_maquina_vdi3423"],
                "A980_ZF": dimensionado["disponibilidad_tecnica_maquina_zf"],
            },
            dimensionado["fraccion_tiempo_manual_utilizable"],
        ),
        "barrido_cadencia": {
            "R0_nominal": [
                {
                    "margen_cadencia": m,
                    "cadencia_pz_h": 3600 * m / takt,
                    "familias": _resumir_nominal(corridas["R0_nominal", m][0]),
                    "colas_recurso_maximas": _colas_mayores(corridas["R0_nominal", m]),
                }
                for m in margenes_nominal
            ],
            **{
                escenario["id"]: [
                    {
                        "margen_cadencia": m,
                        "cadencia_pz_h": 3600 * m / takt,
                        **_resumir_averias(corridas[escenario["id"], m]),
                    }
                    for m in margenes_averias
                ]
                for escenario in piloto.CASOS_ALEATORIOS
            },
        },
        "limites": [
            (
                f"Cada trayectoria cubre {PIEZAS:,} entradas por familia "
                f"(unas {round(PIEZAS * takt / 3600)} h al takt); "
                f"no simula las {piloto.HORAS_ANUALES:,} h."
            ).replace(",", "."),
            "La pérdida de transición procede del único cierre de agosto y del nominal; otras paradas de planta no se modelan.",
            "La capacidad estática es una cota por recurso sin colas, lotes, caminatas del personal ni acoplamiento entre recursos.",
            "Sin datos empíricos de planta o proveedor; preventivo fuera del piloto; sin conflictos dinámicos de tráfico, no conformidades ni retornos de calidad.",
        ],
    }


def main():
    """Ejecuta el cierre, lo publica en SQLite y lo emite en la salida estándar."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--replicas", default=REPLICAS, type=int)
    p.add_argument("--procesos", default=min(16, os.cpu_count() or 1), type=int)
    a = p.parse_args()
    if a.replicas < 2 or a.procesos < 1:
        p.error("se requieren al menos dos réplicas y un proceso")
    informe = calcular(replicas=a.replicas, procesos=a.procesos)
    datos.save(DESTINO, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
