"""Valora incrementos físicos de P07 sobre la dotación existente de SUP-08."""

import math

import contrastar_presencia_p07 as presencia

TARIFAS = {
    "taquillas": 165,
    "duchas": 192.50,
    "inodoros": 438.42,
    "urinarios": 266.66,
    "lavabos": 155.86,
}

ELEMENTOS = ("taquillas", "duchas", "inodoros", "urinarios", "lavabos")


def calcular(tarifas=TARIFAS, casos=None):
    """Costes directos por unidad, sin obra general ni amortización."""
    if set(tarifas) != set(ELEMENTOS) or any(
        not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0
        for v in tarifas.values()
    ):
        raise ValueError("Se requiere una tarifa finita no negativa por cada elemento")
    casos = presencia.calcular()["casos"] if casos is None else casos
    resultado = {}
    for nombre, caso in casos["10"]["alternativas"].items():
        dotacion = caso["dotacion_taller"]
        requerida, existente = dotacion["requerida"], dotacion["existente"]
        cantidades = {"taquillas": max(0, -caso["taquillas"]["margen"])}
        cantidades.update(
            {
                elemento: max(
                    0, requerida[f"{elemento}_total"] - existente[f"{elemento}_total"]
                )
                for elemento in ELEMENTOS[1:]
            }
        )
        costes = {k: round(cantidades[k] * tarifas[k], 2) for k in ELEMENTOS}
        resultado[nombre] = {
            "unidades_adicionales": cantidades,
            "costes_eur": costes,
            "total_eur": round(sum(costes.values()), 2),
        }
    return resultado
