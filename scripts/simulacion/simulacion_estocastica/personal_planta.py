"""Reserva de personal por ciclo completo y personas necesarias para cubrirla."""

from __future__ import annotations

from simulador.motor import FaseAtencion


def fases_reserva(rutas):
    """H-RES-01: presencia reservada durante todo proceso, incluido automático.

    No estima trabajo humano activo ni habilita compartir familias/puestos.
    Cada preparación también retiene una persona por su duración completa.
    """
    return {
        sub.id: (
            FaseAtencion(sub.proceso_s, True, "H-RES-01: cobertura de ciclo completo"),
        )
        for ruta in rutas.values()
        for paso in ruta
        for sub in paso.suboperaciones
    }


def pico_reserva(traza, recursos):
    """Mínimo exacto de personas para reproducir intervalos fijos sin demora."""
    eventos = {r: [] for r in recursos}
    for fila in traza:
        if fila["fin_s"] > fila["inicio_s"]:
            eventos[fila["recurso"]].extend(
                ((fila["inicio_s"], 1), (fila["fin_s"], -1))
            )
    picos = {}
    for r, lista in eventos.items():
        actual = pico = 0
        for _instante, cambio in sorted(lista):
            actual += cambio
            pico = max(pico, actual)
        picos[r] = pico
    return picos
