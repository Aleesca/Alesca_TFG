"""Distribución en planta elegida, según el encaje comercial guardado."""

import almacen_datos as datos

ENCAJE_COMERCIAL = "data/distribucion-planta/resultados/encaje-comercial.json"


def identificador():
    """Nombre de la distribución elegida entre las del encaje comercial."""
    return datos.load(datos.ROOT / ENCAJE_COMERCIAL, pointer="/configuracion_elegida")


def cargar(encaje=None):
    """Plano, cruces y comprobaciones de la distribución elegida."""
    encaje = encaje or datos.load(datos.ROOT / ENCAJE_COMERCIAL)
    return encaje["layouts"][encaje["configuracion_elegida"]]
