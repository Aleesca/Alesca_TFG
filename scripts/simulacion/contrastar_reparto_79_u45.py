"""Contraste exploratorio de traslados unitarios del reparto U-45."""

from __future__ import annotations

import argparse
from itertools import permutations

import almacen_datos as datos
import ensayar_capacidad_reparto_u45 as ensayo
import reparto_u45 as diseno

GRUPOS = ("CUL", "TAP", *diseno.GRUPOS_CIG)
PIEZAS = 36_000
DESTINO = "data/fabricacion/resultados/reparto-79-u45.json"


def enumerar():
    """Un puesto entre dos grupos de producción, sin tocar recepción ni lavado."""
    casos = {"referencia": dict(diseno.DOTACION)}
    for origen, destino in permutations(GRUPOS, 2):
        reparto = dict(diseno.DOTACION)
        reparto[origen] -= 1
        reparto[destino] += 1
        casos[f"{origen}->{destino}"] = reparto
    return casos


def ordenar(resultados):
    """Ordena por el mínimo observado y compara cada caso con la referencia."""

    def minimo(caso):
        return min(
            (datos_familia["caudal_pz_h"], familia, replica["semilla"])
            for replica in caso["replicas"]
            for familia, datos_familia in replica["por_familia"].items()
        )

    base = minimo(resultados["referencia"])[0]
    filas = []
    for nombre, caso in resultados.items():
        caudal, familia, semilla = minimo(caso)
        filas.append(
            {
                "caso": nombre,
                "peor_caudal_pz_h": caudal,
                "familia_limitante": familia,
                "semilla_limitante": semilla,
                "sostiene_admision": caso["sostiene_admision"],
                "alcanza_reserva": caso["alcanza_reserva"],
                "diferencia_peor_caudal_vs_referencia_pz_h": caudal - base,
                "replicas": caso["replicas"],
            }
        )
    return sorted(filas, key=lambda fila: (-fila["peor_caudal_pz_h"], fila["caso"]))


def informe(resultados):
    base = resultados["referencia"]
    return {
        "dotacion_referencia": base["dotacion_efectiva_motor"],
        "cadencia_evaluacion_pz_h": base["cadencia_evaluacion_pz_h"],
        "cadencia_entrada_saturada_pz_h": base["cadencia_entrada_saturada_pz_h"],
        "piezas_por_familia": base["piezas_por_familia"],
        "ventana_evaluacion_h": base["ventana_evaluacion_h"],
        "reserva_comparacion": base["reserva_comparacion"],
        "resultados_ordenados": ordenar(resultados),
    }


def ejecutar(procesos=12):
    resultados = ensayo.correr_casos(
        enumerar(),
        PIEZAS,
        ensayo.SEMILLAS,
        cadencia_evaluacion=diseno.CADENCIA,
        zonas=diseno.ZONA_POR_RECURSO,
        relevo_lavado=diseno.RELEVO_LAVADO,
        procesos=procesos,
    )
    return informe(resultados)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--procesos", type=int, default=12)
    args = parser.parse_args()
    datos.save(DESTINO, ejecutar(args.procesos), ensure_ascii=False, indent=2)
