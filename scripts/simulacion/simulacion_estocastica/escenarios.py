"""Escenarios de la simulación estocástica.

Los tiempos publicados de ruta siguen siendo los nominales del modelo
determinista. Cualquier dispersión, fallo, buffer o transporte que se añada
aquí es una hipótesis de sensibilidad: no calibra la planta ni vuelve a
aplicar la disponibilidad ya usada al dimensionar el parque.
"""

MAX_REPLICAS = 128
# Por réplica. Las campañas largas con fases de personal superan el límite por defecto del motor.
MAX_EVENTOS = 5_000_000
MAX_FALLOS_CAMPANA_LARGA = 100
