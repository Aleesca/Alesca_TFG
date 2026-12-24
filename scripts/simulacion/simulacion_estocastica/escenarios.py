"""Escenarios de la simulación estocástica.

Los tiempos publicados de ruta siguen siendo los nominales del modelo
determinista. Cualquier dispersión, fallo, buffer o transporte que se añada
aquí es una hipótesis de sensibilidad: no calibra la planta ni vuelve a
aplicar la disponibilidad ya usada al dimensionar el parque.
"""

from __future__ import annotations

from simulador.motor import MAX_HORIZONTE_S

# Topes del paquete. Admite hasta 54.000 piezas por réplica (18.000 entradas
# por familia en la campaña larga). Las corridas sin personal de 18.000 entradas
# procesan como máximo ~458.772 eventos (bajo el límite por defecto de 2.000.000),
# mientras que activar fases de atención de personal en 18.000 entradas alcanza
# ~2.249.250 eventos en R0 (dedicado_86), por lo que MAX_EVENTOS se amplía a
# 5.000.000 manteniendo 2.000.000 como límite por defecto salvo solicitud explícita.
MAX_REPLICAS = 128
MAX_PIEZAS = 54_000
MAX_EVENTOS = 5_000_000
MAX_FALLOS_CAMPANA_LARGA = 100

# Coeficientes de variación de ciclo propuestos solo como sensibilidad.
# No son desviaciones medidas de culata, tapa o cigüeñal.
HIPOTESIS_CV_CICLO_BAJA = 0.10
HIPOTESIS_CV_CICLO_ALTA = 0.30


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
