"""Agregados entre réplicas y lectura de la recuperación.

La desviación y el intervalo describen las réplicas del escenario. No son una
calibración de la planta. El intervalo usa la t de Student bilateral al 95 %
con tres decimales de tabla hasta 30 grados de libertad, y 1,96 a partir de ahí.
"""

from __future__ import annotations

import math
import statistics
from collections import Counter
from dataclasses import dataclass

# gl 1..30. Fuente de redondeo: tabla habitual a tres decimales.
_T95 = (
    0.0,
    12.706,
    4.303,
    3.182,
    2.776,
    2.571,
    2.447,
    2.365,
    2.306,
    2.262,
    2.228,
    2.201,
    2.179,
    2.160,
    2.145,
    2.131,
    2.120,
    2.110,
    2.101,
    2.093,
    2.086,
    2.080,
    2.074,
    2.069,
    2.064,
    2.060,
    2.056,
    2.052,
    2.048,
    2.045,
    2.042,
)


@dataclass(frozen=True)
class Estimacion:
    """Agrupa media, tamaño, desviación muestral e intervalo de confianza."""

    media: float
    n: int
    desviacion: float
    ic95_inf: float | None
    ic95_sup: float | None


def critico_ic95(n: int) -> float:
    """Valor crítico bilateral al 95 % para ``n`` réplicas."""
    if n < 2:
        raise ValueError("critico")
    grados = n - 1
    if grados < len(_T95):
        return _T95[grados]
    return 1.96


def estimar(valores: list[float]) -> Estimacion:
    """Calcula la media y el intervalo t al 95 % para las réplicas disponibles."""
    if not valores:
        raise ValueError("sin replicas")
    n = len(valores)
    media = statistics.fmean(valores)
    if n == 1:
        return Estimacion(media, n, 0.0, None, None)
    desviacion = statistics.stdev(valores)
    mitad = critico_ic95(n) * desviacion / math.sqrt(n)
    return Estimacion(media, n, desviacion, media - mitad, media + mitad)


def fines_de(intervalos, familia: str) -> list[float]:
    """Ordena los finales de la última operación de las piezas de una familia."""
    fines = [
        tramos[-1][2]
        for (clave, _identificador), tramos in intervalos.items()
        if clave == familia and tramos
    ]
    fines.sort()
    return fines


def _deficits(fines_referencia, fines_fallo):
    """Acumula el saldo tras todas las salidas simultáneas, incluidos los empates."""
    cambios = Counter(fines_referencia)
    cambios.subtract(fines_fallo)
    saldo = 0
    for instante in sorted(cambios):
        saldo += cambios[instante]
        yield instante, saldo


def deficit_maximo(fines_referencia, fines_fallo, inicio_s, fin_s=math.inf) -> int:
    """Máximo saldo observado en instantes de salida dentro de [inicio_s, fin_s)."""
    return max(
        (saldo for t, saldo in _deficits(fines_referencia, fines_fallo) if inicio_s <= t < fin_s),
        default=0,
    )
