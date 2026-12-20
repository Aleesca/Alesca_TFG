"""Cierre de capacidad de U-45-COM: balance anual y capacidad estática del parque.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/cerrar_capacidad_u45.py
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date

import almacen_datos as datos
import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
from contrastar_disponibilidad_estocastica import RECURSOS_MANUALES
from programacion_turnos_u45 import construir_calendario_anual_2025
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica

DESTINO = "data/fabricacion/resultados/cierre-capacidad-u45.json"
BUENAS = rechazo.calcular()["buenas_por_familia"]
PIEZAS = 9000
PIEZAS_REINICIO = 1800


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
    manuales la fracción utilizable. Con cobertura continua el personal no
    descuenta pausa.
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
                    fase.duracion_s for fase in opciones["fases"][sub.id] if fase.manual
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
                    tramo.recogida_s + tramo.ida_s + tramo.deposito_s + tramo.retorno_s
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
                factor_sin_res = 1.0 if nombre in RECURSOS_MANUALES else disponibilidad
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


def _arranque_y_vaciado(argumentos):
    """Transición de una trayectoria nominal: arranque, vaciado y salidas."""
    entradas, piezas = argumentos
    resultado, _, _ = piloto._correr(entradas, piezas, Politica(), None)
    return {"arranque_y_vaciado": resultado["arranque_y_vaciado"]}


def _calendario_anual_u45():
    """Construye los hitos reales del calendario Tarancón 2025 (pre/agosto/post)."""
    cal = construir_calendario_anual_2025()
    dias = [date.fromisoformat(iso) for iso in cal["fechas_abiertas"]]
    pre_agosto = sum(1 for d in dias if d < date(2025, 8, 1))
    post_agosto = sum(1 for d in dias if d >= date(2025, 8, 22))
    dias_agosto = (date(2025, 8, 22) - date(2025, 8, 1)).days
    if pre_agosto + post_agosto != len(dias):
        raise ValueError(
            "El calendario contiene días productivos dentro del cierre de agosto"
        )
    h_pre = float(pre_agosto * 24)
    h_agosto = float(dias_agosto * 24)
    h_post = float(post_agosto * 24)
    return {
        "dias_productivos_anuales": len(dias),
        "dias_pre_agosto": pre_agosto,
        "dias_cierre_agosto": dias_agosto,
        "dias_post_agosto": post_agosto,
        "horas_pre_agosto": h_pre,
        "horas_cierre_agosto": h_agosto,
        "horas_post_agosto": h_post,
        "corte_civil_h": h_pre + h_agosto + h_post,
        "pausa_calendario_s": (h_pre * 3600.0, (h_pre + h_agosto) * 3600.0),
    }


def _coberturas_mantenimiento():
    """Cobertura de turno actual y horas de preventivo, desde cobertura-turno-u45."""
    mant = datos.load(piloto.COBERTURA_TURNO, pointer="/mantenimiento")
    prev_lv_h = float(mant["plan_preventivo_estimado"]["horas_lv_anuales"])
    espec = {"mec": 1, "elec": 1, "poli": 1}
    return {
        "prev_lv_h": prev_lv_h,
        "cov3_prev_interno": {
            "especialidades": espec,
            "reparto_mec": 0.70,
            "preventivo_lv_h": prev_lv_h,
            "bloques_turno": 4,
        },
    }


def calcular():
    """Balance anual con la pérdida de transición nominal y cota estática del parque."""
    entradas = piloto._entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        permitir_ultima_carga_parcial=True,
    )
    _, _, takt, opciones = entradas
    dimensionado = datos.load(det.RECUENTO)
    with ProcessPoolExecutor(max_workers=2) as executor:
        nominal, reinicio = executor.map(
            _arranque_y_vaciado, ((entradas, PIEZAS), (entradas, PIEZAS_REINICIO))
        )
    balance = balance_anual(piloto._perdida_transicion(nominal, reinicio, takt), takt)
    estatica = capacidad_estatica(
        entradas,
        {
            "A996_base": dimensionado["disponibilidad_tecnica_maquina_vdi3423"],
            "A980_ZF": dimensionado["disponibilidad_tecnica_maquina_zf"],
        },
        dimensionado["fraccion_tiempo_manual_utilizable"],
    )
    return {
        "configuracion": {
            "layout": "U-45-COM",
            "modelo_piloto": "integrado_39_2_6_enlaces_qtap_6_bast_lab_lote4",
            "dotacion": opciones["dotacion"],
            "takt_s": takt,
            "cadencia_nominal_pz_h": 3600 / takt,
            "horas_anuales": piloto.HORAS_ANUALES,
            "buenas_objetivo_por_familia": BUENAS,
            "cupos_entradas_p_U": {
                f: balance["por_familia"][f]["requerido"]["p_U"]["entradas"]
                for f in det.FAMILIAS
            },
            "cadencia_requerida_reserva_pz_h": max(
                familia["requerido"]["p_U"]["cadencia_necesaria_pz_h"]
                for familia in balance["por_familia"].values()
            ),
        },
        "balance_anual": balance,
        "capacidad_estatica": estatica,
        "limites": [
            "La capacidad estática es una cota por recurso sin colas, lotes, caminatas del personal ni acoplamiento; distingue f=0,85 (reserva de diseño) de f=1,0 (tiempos directos en el DES).",
        ],
    }


def main(destino=None):
    """Ejecuta el balance en cobertura continua; exige un destino distinto del registro histórico."""
    if destino is None or destino == DESTINO:
        raise ValueError(
            f"{DESTINO} es un registro histórico de ocho oleadas y no admite sobrescritura con cobertura continua"
        )
    informe = calcular()
    datos.save(destino, informe, ensure_ascii=False, indent=2)
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", required=True, help="clave SQLite distinta del registro histórico")
    main(parser.parse_args().destino)
