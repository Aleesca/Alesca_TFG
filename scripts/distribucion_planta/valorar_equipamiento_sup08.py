"""Valora el equipamiento que la plantilla ampliada añade a la dotación existente de SUP-08."""

import math

import contrastar_presencia as presencia

TARIFAS = {
    "taquillas": 165,
    "duchas": 192.50,
    "inodoros": 438.42,
    "urinarios": 266.66,
    "lavabos": 155.86,
}



def calcular(tarifas=TARIFAS, casos=None):
    """Costes directos por unidad, sin obra general ni amortización."""
    if set(tarifas) != set(TARIFAS) or any(
        not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0
        for v in tarifas.values()
    ):
        raise ValueError("Se requiere una tarifa finita no negativa por cada elemento")
    casos = presencia.calcular()["casos"] if casos is None else casos
    resultado = {}
    for nombre, caso in casos[str(presencia.MANDOS_POR_TURNO)]["alternativas"].items():
        dotacion = caso["dotacion_taller"]
        requerida, existente = dotacion["requerida"], dotacion["existente"]
        cantidades = {"taquillas": max(0, -caso["taquillas"]["margen"])}
        cantidades.update(
            {
                elemento: max(
                    0, requerida[f"{elemento}_total"] - existente[f"{elemento}_total"]
                )
                for elemento in TARIFAS
                if elemento != "taquillas"
            }
        )
        costes = {k: round(cantidades[k] * tarifas[k], 2) for k in TARIFAS}
        resultado[nombre] = {
            "unidades_adicionales": cantidades,
            "costes_eur": costes,
            "total_eur": round(sum(costes.values()), 2),
        }
    return resultado
