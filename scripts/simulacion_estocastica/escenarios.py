"""Escenarios de la simulación estocástica.

Los tiempos publicados de ruta siguen siendo los nominales del modelo
determinista. Cualquier dispersión, fallo, buffer o transporte que se añada
aquí es una hipótesis de sensibilidad: no calibra la planta ni vuelve a
aplicar la disponibilidad ya usada al dimensionar el parque.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Topes del paquete. El contraste de 9.000 piezas por familia sigue en el
# motor determinista; esta capa no lo relanza.
MAX_REPLICAS = 128
MAX_PIEZAS = 2_000
MAX_HORIZONTE_S = 400 * 24 * 3600
MAX_EVENTOS = 2_000_000
MAX_CV = 2.0
MAX_FALLOS_POR_UNIDAD = 100
MAX_MANTENEDORES = 32
MAX_MEDIOS = 32

# Coeficientes de variación de ciclo propuestos solo como sensibilidad.
# No son desviaciones medidas de culata, tapa o cigüeñal.
HIPOTESIS_CV_CICLO_BAJA = 0.10
HIPOTESIS_CV_CICLO_ALTA = 0.30


@dataclass(frozen=True, eq=False)
class FalloExplicito:
    """Ventana de fallo decidida por el escenario, no extraída al azar.

    ``inicio_s`` es tiempo de reloj. ``reparacion_s`` empieza cuando hay un
    mantenedor libre; la espera anterior se cuenta aparte.
    """

    recurso: str
    unidad: int
    inicio_s: float
    reparacion_s: float


@dataclass(frozen=True, eq=False)
class LeyFallo:
    """Hipótesis de fallo sobre el reloj, no sobre horas de máquina.

    El tiempo hasta el fallo y la reparación se extraen de una exponencial
    con esa media. El reloj sigue corriendo con la máquina parada o libre,
    así que la media no es un MTBF de tiempo operativo.
    """

    media_ttf_s: float
    media_reparacion_s: float
    max_fallos_por_unidad: int = 20


@dataclass(frozen=True, eq=False)
class Politica:
    """Parámetros estocásticos. El valor 0 deja el tramo determinista."""

    cv_proceso: float = 0.0
    cv_preparacion: float = 0.0
    transporte_s: float = 0.0
    medios: int | None = None
    mantenedores: int = 1
    fallos: tuple[FalloExplicito, ...] = ()
    ley: LeyFallo | None = None


def _finito_no_negativo(valor: float, nombre: str) -> None:
    """Exige un número finito y no negativo y rechaza booleanos."""
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise TypeError(nombre)
    if not math.isfinite(valor) or valor < 0:
        raise ValueError(nombre)


def validar_politica(politica: Politica) -> None:
    """Comprueba los límites de variabilidad, transporte y averías del escenario."""
    _finito_no_negativo(politica.cv_proceso, "cv de proceso")
    _finito_no_negativo(politica.cv_preparacion, "cv de preparacion")
    _finito_no_negativo(politica.transporte_s, "transporte")
    if politica.cv_proceso > MAX_CV or politica.cv_preparacion > MAX_CV:
        raise ValueError("cv fuera de la sensibilidad admitida")
    if politica.transporte_s > MAX_HORIZONTE_S:
        raise ValueError("transporte fuera de horizonte")
    if politica.medios is not None and not 1 <= politica.medios <= MAX_MEDIOS:
        raise ValueError("medios de transporte")
    if not 1 <= politica.mantenedores <= MAX_MANTENEDORES:
        raise ValueError("mantenedores")
    if politica.ley is not None and politica.fallos:
        raise ValueError("la ley de fallo y los fallos explicitos no se mezclan")
    for fallo in politica.fallos:
        _finito_no_negativo(fallo.inicio_s, "inicio de fallo")
        if not fallo.reparacion_s > 0 or fallo.reparacion_s > MAX_HORIZONTE_S:
            raise ValueError("reparacion")
        if fallo.unidad < 0:
            raise ValueError("unidad")
    if politica.ley is not None:
        if not politica.ley.media_ttf_s > 0 or not politica.ley.media_reparacion_s > 0:
            raise ValueError("media de fallo")
        if not 1 <= politica.ley.max_fallos_por_unidad <= MAX_FALLOS_POR_UNIDAD:
            raise ValueError("tope de fallos")


def validate_run_limits(
    *,
    replicas: int,
    piezas: int,
    horizonte_s: float | None,
    limite_eventos: int,
) -> None:
    """Comprueba los topes de réplicas, piezas, horizonte y eventos."""
    if not 1 <= replicas <= MAX_REPLICAS:
        raise ValueError("replicas")
    if not 1 <= piezas <= MAX_PIEZAS:
        raise ValueError("piezas")
    if horizonte_s is not None and (
        not horizonte_s > 0 or horizonte_s > MAX_HORIZONTE_S
    ):
        raise ValueError("horizonte")
    if not 1 <= limite_eventos <= MAX_EVENTOS:
        raise ValueError("eventos")
