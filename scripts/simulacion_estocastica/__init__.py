"""Simulación estocástica de eventos discretos, junto al motor determinista."""

from .experimentos import contraste_sintetico, ejecutar, rutas_publicadas
from .resultados import estimar, proporcion, recuperacion

__all__ = [
    "contraste_sintetico",
    "ejecutar",
    "estimar",
    "proporcion",
    "recuperacion",
    "rutas_publicadas",
]
