"""AHP jerarquico de criterios con juicios explicitos y control de consistencia."""

import math

import numpy as np

RI = {1: 0.0, 2: 0.0, 3: 0.52, 5: 1.11}


def resolver_matriz(nombres, juicios):
    """Completa reciprocidad, calcula Perron y rechaza juicios incompletos."""
    n = len(nombres)
    if n not in RI or len(set(nombres)) != n:
        raise ValueError("Orden no admitido o elementos duplicados")
    index = {name: i for i, name in enumerate(nombres)}
    matriz = np.eye(n)
    vistos = set()
    escala = [*range(1, 10), *(1 / i for i in range(2, 10))]
    for juicio in juicios:
        a, b = juicio["izquierda"], juicio["derecha"]
        v = juicio["valor"]
        if a not in index or b not in index or a == b:
            raise ValueError("Par ajeno o diagonal")
        par = frozenset((a, b))
        if par in vistos:
            raise ValueError("Par duplicado")
        if (
            isinstance(v, bool)
            or not isinstance(v, (int, float))
            or not any(math.isclose(v, x, abs_tol=1e-12) for x in escala)
            or not juicio.get("justificacion")
        ):
            raise ValueError("Juicio fuera de escala o sin justificacion")
        vistos.add(par)
        matriz[index[a], index[b]] = v
        matriz[index[b], index[a]] = 1 / v
    if len(vistos) != n * (n - 1) // 2:
        raise ValueError("Faltan comparaciones por pares")
    valores, vectores = np.linalg.eig(matriz)
    principal = int(np.argmax(valores.real))
    autovalor = float(valores[principal].real)
    vector = np.abs(vectores[:, principal].real)
    pesos = vector / vector.sum()
    ci = max(0.0, (autovalor - n) / (n - 1)) if n > 1 else 0.0
    cr = ci / RI[n] if RI[n] else 0.0
    if cr > 0.10:
        raise ValueError(f"Matriz inconsistente: CR={cr:.4f} > 0.10")
    return {
        "elementos": nombres,
        "matriz": matriz.tolist(),
        "prioridades": dict(zip(nombres, pesos.tolist(), strict=True)),
        "lambda_max": autovalor,
        "CI": ci,
        "RI": RI[n],
        "CR": cr,
    }


def ponderar(config):
    """Multiplica prioridades de grupo y locales sin usar las notas de parcelas."""
    grupos = config["grupos"]
    if len(grupos) != 3 or any(len(g["criterios"]) != 5 for g in grupos):
        raise ValueError("Se requieren tres grupos de cinco criterios")
    ids = [g["id"] for g in grupos]
    superior = resolver_matriz(ids, config["juicios_grupos"])
    locales, pesos = {}, {}
    for grupo in grupos:
        local = resolver_matriz(grupo["criterios"], grupo["juicios"])
        locales[grupo["id"]] = local
        for nombre, prioridad in local["prioridades"].items():
            if nombre in pesos:
                raise ValueError("Criterio repetido entre grupos")
            pesos[nombre] = prioridad * superior["prioridades"][grupo["id"]]
    if len(pesos) != 15:
        raise ValueError("Se requieren los quince criterios")
    return {
        "metodo": "AHP_por_pares_de_criterios_y_medicion_absoluta_de_alternativas",
        "estado_juicios": config["estado"],
        "matriz_grupos": superior,
        "matrices_locales": locales,
        "pesos": pesos,
        "limite": "El estado de aceptacion procede de la entrada; CR mide coherencia, no ratifica preferencias ni valida la evidencia territorial.",
    }
