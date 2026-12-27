"""Contrasta el plazo anual con cobertura continua y las semillas de referencia.

Doce años de la planta elegida: tres semillas y dos repartos de averías, con y sin bajas.

Ejecutar con:
    .\\scripts\\uv.ps1 run --locked python scripts/simulacion/validar_plazo_cobertura_continua.py
"""

import argparse
import math

import almacen_datos as datos
import paralelo
import reparto as diseno
import validar_plazo_reparto as plazo

DESTINO = "data/fabricacion/resultados/plazo-cobertura-continua.json"


def reserva_culata(casos):
    """Protege 24 h de admisión con la cola máxima y las otras corrientes completas."""
    corrientes = datos.load(
        "data/fabricacion/resultados/validacion-tapa.json",
        pointer="/entrada_y_vacios_con_rechazo_hipotetico/escenarios/hipotesis_adoptada/corrientes",
    )
    otros = sum(c["bastidores"] for c in corrientes if c["id"] != "preformas_culata")
    disponibles = min(c["max_otros_bastidores"] for c in casos.values()) - otros
    proteccion = math.ceil(24 * diseno.CADENCIA / plazo.espacio()["piezas_por_bastidor"])
    return {
        "otras_corrientes_bastidores": otros,
        "proteccion_24h_bastidores": proteccion,
        "ciclo_max_bastidores": disponibles - proteccion,
    }


def calcular(nivel0=False):
    casos = dict(paralelo.mapear(plazo.simular, plazo.tareas(nivel0)))
    return {
        "cadencia_pz_h": diseno.CADENCIA,
        "dotacion": diseno.DOTACION,
        "escenario_bajas": plazo.ESCENARIO,
        "alm_ent": plazo.espacio(),
        "reserva_culata": reserva_culata(casos),
        "casos": casos,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nivel0", action="store_true", help="dos casos cortos, sin guardar")
    nivel0 = parser.parse_args().nivel0
    resultado = calcular(nivel0)
    if not nivel0:
        datos.save(DESTINO, resultado, ensure_ascii=False, indent=2)
