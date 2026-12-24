"""Construcción abreviada de casos pequeños para las pruebas del motor."""

from simulador import motor

TURNO_S = 8 * 3600.0
SOLAPE_RELEVO_S = 10 * 60.0


def paso(nombre, proceso_s, piezas=1, preparacion_s=0, lote=1):
    """Paso de una sola suboperación en el recurso del mismo nombre."""
    sub = motor.Suboperacion(nombre, proceso_s, preparacion_s, lote, nombre)
    return motor.Paso(nombre, piezas, (sub,))


def fases_manuales(rutas):
    """Reserva a una persona durante todo el ciclo de cada suboperación."""
    return {
        sub.id: (motor.FaseAtencion(sub.proceso_s, True, "ciclo completo"),)
        for ruta in rutas.values()
        for p in ruta
        for sub in p.suboperaciones
    }


def simular_turnos(rutas, parque, llegadas, **opciones):
    """Corrida con calendario, una persona por recurso y sin transporte por defecto."""
    base = {
        "turno_s": TURNO_S,
        "solape_relevo_s": SOLAPE_RELEVO_S,
        "fases": fases_manuales(rutas),
        "cadenas": {},
        "comprobar": True,
    }
    if "dotacion" not in opciones:
        base["dotacion"] = dict.fromkeys(parque, 1)
    return motor.simular(rutas, parque, llegadas, **(base | opciones))


def fines(resultado, familia="CUL"):
    """Instante de salida de cada pieza."""
    return [fin for _, _, fin in resultado.salidas_piezas[familia]]


def colas_en(resultado, instante):
    """Colas de la instantánea tomada en ``instante``."""
    (corte,) = [c for c in resultado.instantaneas_cortes if c.instante_s == instante]
    return corte.colas
