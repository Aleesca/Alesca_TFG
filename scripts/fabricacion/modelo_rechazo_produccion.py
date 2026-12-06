"""Extrapolación binomial del recuento Toyota; sin dependencias estadísticas."""

import math


def binomial_cdf(k, n, p):
    """P(X <= k), sumando hacia abajo desde k; uso con colas moderadas."""
    if k < 0:
        return 0.0
    if k >= n or p == 0:
        return 1.0
    if p == 1:
        return 0.0
    if k >= n * p:
        j = k + 1
        term = math.exp(
            math.lgamma(n + 1)
            - math.lgamma(j + 1)
            - math.lgamma(n - j + 1)
            + j * math.log(p)
            + (n - j) * math.log1p(-p)
        )
        tail = term
        while j < n and term > 1e-18:
            term *= (n - j) / (j + 1) * p / (1 - p)
            tail += term
            j += 1
        return max(0.0, 1 - tail)
    term = math.exp(
        math.lgamma(n + 1)
        - math.lgamma(k + 1)
        - math.lgamma(n - k + 1)
        + k * math.log(p)
        + (n - k) * math.log1p(-p)
    )
    total = term
    for j in range(k, 0, -1):
        term *= j / (n - j + 1) * (1 - p) / p
        total += term
    return min(1.0, total)


def limite_superior(rechazos, muestra, alpha):
    """Límite unilateral exacto por inversión de la binomial (Clopper–Pearson)."""
    low, high = rechazos / muestra, 1.0
    for _ in range(70):
        mid = (low + high) / 2
        if binomial_cdf(rechazos, muestra, mid) > alpha:
            low = mid
        else:
            high = mid
    return high


def calcular(rechazos=164, muestra=17441, buenas=300000, familias=3):
    """Dimensiona las entradas mínimas según el riesgo binomial repartido por familia."""
    # Riesgo total 5%: 2.5% para estimar p y 2.5% conjunto de producción.
    alpha_estimacion = 0.025
    alpha_produccion = 0.025 / familias
    p = rechazos / muestra
    upper = limite_superior(rechazos, muestra, alpha_estimacion)
    low, high = buenas, math.ceil(buenas / (1 - upper)) + 10000
    while binomial_cdf(high - buenas, high, upper) < 1 - alpha_produccion:
        high *= 2
    while low < high:
        mid = (low + high) // 2
        if binomial_cdf(mid - buenas, mid, upper) >= 1 - alpha_produccion:
            high = mid
        else:
            low = mid + 1
    esperadas = math.ceil(buenas * muestra / (muestra - rechazos))
    return {
        "muestra": muestra,
        "rechazos": rechazos,
        "rechazo_estimado": p,
        "calidad_estimada": 1 - p,
        "rechazo_limite_superior": upper,
        "alpha_estimacion": alpha_estimacion,
        "alpha_produccion_por_familia": alpha_produccion,
        "riesgo_conjunto_acotado": 0.05,
        "familias": familias,
        "buenas_por_familia": buenas,
        "entradas_esperadas_por_familia": esperadas,
        "entradas_planificadas_por_familia": low,
        "reserva_sobre_esperadas_por_familia": low - esperadas,
        "entradas_planificadas_totales": familias * low,
        "metodo": "Binomial iid; límite exacto unilateral de rechazo97.5%; dimensionado binomial por familia con riesgo0.025/3. Unión de riesgos<=0.05 bajo el modelo.",
        "limite": "Supone tasa común estable, piezas independientes y recuento de defectos equivalente a rechazo final sin reparación. No acredita transferencia Toyota-TFG ni cubre variación sistemática entre familias, lotes o herramientas.",
        "fuente_metodo": "https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm",
    }


if __name__ == "__main__":
    print(calcular())
