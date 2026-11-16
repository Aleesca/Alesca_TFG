"""Minimal reusable CP-SAT wrapper for a bounded simple assignment problem.

The module validates explicit domain-neutral inputs and delegates solving to
OR-Tools CP-SAT without reading repository data, plant records, or operational
scenarios. Solver statuses are mapped explicitly so feasible non-optimal,
infeasible, invalid-model, and unknown outcomes remain distinguishable.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

from ortools.sat.python import cp_model

MAX_ELEMENTOS = 1000
MAX_RECURSOS = 1000
MAX_CAPACIDAD = 10**9
MAX_COSTE_ABS = 10**12
MAX_TRABAJADORES = 64

ESTADOS_SOLVER: dict[Any, tuple[str, bool, bool]] = {
    cp_model.OPTIMAL: ("OPTIMAL", True, True),
    cp_model.FEASIBLE: ("FEASIBLE", True, False),
    cp_model.INFEASIBLE: ("INFEASIBLE", False, False),
    cp_model.MODEL_INVALID: ("MODEL_INVALID", False, False),
    cp_model.UNKNOWN: ("UNKNOWN", False, False),
}


def _validar_id(valor: Any, etiqueta: str) -> str:
    """Validate a non-empty identifier without leading or trailing spaces."""
    if not isinstance(valor, str):
        raise TypeError(f"{etiqueta} debe ser str: {valor!r}")
    if not valor.strip() or valor != valor.strip():
        raise ValueError(
            f"{etiqueta} debe ser una cadena no vacía sin espacios extremos: {valor!r}"
        )
    return valor


def _validar_entero(
    valor: Any, etiqueta: str, *, minimo: int | None = None, maximo: int | None = None
) -> int:
    """Validate a bounded Python int while rejecting booleans."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(f"{etiqueta} debe ser un entero exacto: {valor!r}")
    if minimo is not None and valor < minimo:
        raise ValueError(f"{etiqueta} debe ser >= {minimo}: {valor}")
    if maximo is not None and valor > maximo:
        raise ValueError(f"{etiqueta} debe ser <= {maximo}: {valor}")
    return valor


def clasificar_estado(codigo_estado: Any) -> dict[str, Any]:
    """Classify a CP-SAT solver status code into explicit state flags.

    Args:
        codigo_estado: Status value returned by ``CpSolver.solve``.

    Returns:
        Dictionary containing ``estado``, ``es_factible``, and ``es_optimo``.

    Raises:
        ValueError: If ``codigo_estado`` is a boolean or is not a recognized
            ``cp_model`` solver status.
    """
    if isinstance(codigo_estado, bool) or codigo_estado not in ESTADOS_SOLVER:
        raise ValueError(f"Estado de solver no reconocido: {codigo_estado!r}")
    nombre, es_factible, es_optimo = ESTADOS_SOLVER[codigo_estado]
    return {
        "estado": nombre,
        "es_factible": es_factible,
        "es_optimo": es_optimo,
    }


def validar_problema_asignacion(
    elementos: Sequence[str],
    recursos: Mapping[str, int],
    opciones: Sequence[Mapping[str, Any]],
    *,
    tiempo_limite_s: float | None = None,
    num_trabajadores: int = 1,
) -> tuple[list[str], dict[str, int], list[dict[str, Any]], float | None, int]:
    """Validate and normalize explicit inputs for bounded simple assignment.

    Each element must receive exactly one compatible resource, each resource
    respects its integer capacity, and every allowed pair supplies an exact
    integer cost. No missing inputs or defaults are inferred.

    Args:
        elementos: Non-empty sequence of unique item identifiers.
        recursos: Non-empty mapping from resource identifier to integer capacity.
        opciones: Non-empty sequence of mappings with ``elemento``, ``recurso``,
            and ``coste``.
        tiempo_limite_s: Optional finite positive solver time limit in seconds.
        num_trabajadores: Positive integer worker count for CP-SAT.

    Returns:
        Tuple with normalized ``(elementos, recursos, opciones, tiempo_limite_s,
        num_trabajadores)``.

    Raises:
        TypeError: If any input has an invalid container or scalar type.
        ValueError: If any input violates uniqueness, completeness, or bound
            constraints.
    """
    if isinstance(elementos, (str, bytes, bytearray)) or not isinstance(
        elementos, Sequence
    ):
        raise TypeError("elementos debe ser una secuencia de identificadores")
    if not elementos or len(elementos) > MAX_ELEMENTOS:
        raise ValueError(f"elementos debe tener entre 1 y {MAX_ELEMENTOS} entradas")
    elementos_norm = [_validar_id(e, "elemento") for e in elementos]
    if len(set(elementos_norm)) != len(elementos_norm):
        raise ValueError("elementos contiene identificadores duplicados")
    conjunto_elementos = set(elementos_norm)

    if not isinstance(recursos, Mapping):
        raise TypeError("recursos debe ser un diccionario")
    if not recursos or len(recursos) > MAX_RECURSOS:
        raise ValueError(f"recursos debe tener entre 1 y {MAX_RECURSOS} entradas")
    recursos_norm: dict[str, int] = {}
    for recurso, capacidad in recursos.items():
        recurso_id = _validar_id(recurso, "recurso")
        recursos_norm[recurso_id] = _validar_entero(
            capacidad, f"capacidad[{recurso_id}]", minimo=0, maximo=MAX_CAPACIDAD
        )

    if isinstance(opciones, (str, bytes, bytearray)) or not isinstance(
        opciones, Sequence
    ):
        raise TypeError("opciones debe ser una secuencia de asignaciones permitidas")
    if not opciones:
        raise ValueError("opciones no puede estar vacío")

    claves_esperadas = {"elemento", "recurso", "coste"}
    pares_vistos: set[tuple[str, str]] = set()
    elementos_cubiertos: set[str] = set()
    opciones_norm: list[dict[str, Any]] = []

    for indice, opcion in enumerate(opciones):
        if not isinstance(opcion, Mapping):
            raise TypeError(f"opciones[{indice}] debe ser un diccionario")
        if set(opcion.keys()) != claves_esperadas:
            raise ValueError(
                f"opciones[{indice}] debe contener exactamente las claves "
                "{'elemento', 'recurso', 'coste'}"
            )
        elemento = _validar_id(opcion["elemento"], f"opciones[{indice}].elemento")
        recurso = _validar_id(opcion["recurso"], f"opciones[{indice}].recurso")
        if elemento not in conjunto_elementos:
            raise ValueError(
                f"opciones[{indice}] referencia elemento ajeno: {elemento}"
            )
        if recurso not in recursos_norm:
            raise ValueError(f"opciones[{indice}] referencia recurso ajeno: {recurso}")
        par = (elemento, recurso)
        if par in pares_vistos:
            raise ValueError(f"Par duplicado en opciones: {par}")
        coste = _validar_entero(
            opcion["coste"],
            f"opciones[{indice}].coste",
            minimo=-MAX_COSTE_ABS,
            maximo=MAX_COSTE_ABS,
        )
        pares_vistos.add(par)
        elementos_cubiertos.add(elemento)
        opciones_norm.append({"elemento": elemento, "recurso": recurso, "coste": coste})

    faltantes = sorted(conjunto_elementos - elementos_cubiertos)
    if faltantes:
        raise ValueError(f"Faltan opciones compatibles para elementos: {faltantes}")

    tiempo_norm: float | None = None
    if tiempo_limite_s is not None:
        if isinstance(tiempo_limite_s, bool) or not isinstance(
            tiempo_limite_s, (int, float)
        ):
            raise TypeError(
                f"tiempo_limite_s debe ser un número finito > 0: {tiempo_limite_s!r}"
            )
        if not math.isfinite(tiempo_limite_s) or tiempo_limite_s <= 0:
            raise ValueError(
                f"tiempo_limite_s debe ser un número finito > 0: {tiempo_limite_s!r}"
            )
        tiempo_norm = float(tiempo_limite_s)

    trabajadores_norm = _validar_entero(
        num_trabajadores, "num_trabajadores", minimo=1, maximo=MAX_TRABAJADORES
    )

    return elementos_norm, recursos_norm, opciones_norm, tiempo_norm, trabajadores_norm


def resolver_asignacion(
    elementos: Sequence[str],
    recursos: Mapping[str, int],
    opciones: Sequence[Mapping[str, Any]],
    *,
    tiempo_limite_s: float | None = None,
    num_trabajadores: int = 1,
) -> dict[str, Any]:
    """Solve a bounded simple assignment problem with OR-Tools CP-SAT.

    Assign each item in ``elementos`` to exactly one compatible resource in
    ``recursos`` while respecting resource capacities and minimizing total
    integer cost. When the solver does not reach a feasible solution,
    ``asignaciones``, ``coste_total``, and ``mejor_cota`` stay ``None``.

    Args:
        elementos: Unique item identifiers to assign.
        recursos: Mapping from resource identifier to non-negative capacity.
        opciones: Compatible ``(elemento, recurso, coste)`` records.
        tiempo_limite_s: Optional finite positive solver time limit in seconds.
        num_trabajadores: Worker count passed to ``CpSolver.parameters``.

    Returns:
        Dictionary with explicit solver state flags, counts, and (when feasible)
        selected assignments, exact integer total cost, and best objective bound.
    """
    elementos_norm, recursos_norm, opciones_norm, tiempo_norm, trabajadores_norm = (
        validar_problema_asignacion(
            elementos,
            recursos,
            opciones,
            tiempo_limite_s=tiempo_limite_s,
            num_trabajadores=num_trabajadores,
        )
    )

    modelo = cp_model.CpModel()
    variables: dict[tuple[str, str], cp_model.IntVar] = {}
    costes: dict[tuple[str, str], int] = {}
    por_elemento: dict[str, list[cp_model.IntVar]] = {e: [] for e in elementos_norm}
    por_recurso: dict[str, list[cp_model.IntVar]] = {r: [] for r in recursos_norm}
    terminos_objetivo = []

    for opcion in opciones_norm:
        elemento = opcion["elemento"]
        recurso = opcion["recurso"]
        coste = opcion["coste"]
        var = modelo.new_bool_var(f"x[{elemento},{recurso}]")
        par = (elemento, recurso)
        variables[par] = var
        costes[par] = coste
        por_elemento[elemento].append(var)
        por_recurso[recurso].append(var)
        terminos_objetivo.append(coste * var)

    for vars_elemento in por_elemento.values():
        modelo.add_exactly_one(vars_elemento)

    for recurso, capacidad in recursos_norm.items():
        if por_recurso[recurso]:
            modelo.add(sum(por_recurso[recurso]) <= capacidad)

    modelo.minimize(sum(terminos_objetivo))

    solver = cp_model.CpSolver()
    solver.parameters.num_workers = trabajadores_norm
    if tiempo_norm is not None:
        solver.parameters.max_time_in_seconds = tiempo_norm

    codigo_estado = solver.solve(modelo)
    estado = clasificar_estado(codigo_estado)

    asignaciones: dict[str, str] | None = None
    coste_total: int | None = None
    mejor_cota: float | None = None

    if estado["es_factible"]:
        asignaciones = {}
        coste_calculado = 0
        for (elemento, recurso), var in variables.items():
            if solver.boolean_value(var):
                asignaciones[elemento] = recurso
                coste_calculado += costes[(elemento, recurso)]
        coste_total = coste_calculado
        mejor_cota = float(solver.best_objective_bound)

    return {
        **estado,
        "asignaciones": asignaciones,
        "coste_total": coste_total,
        "mejor_cota": mejor_cota,
        "numero_elementos": len(elementos_norm),
        "numero_recursos": len(recursos_norm),
        "numero_opciones": len(opciones_norm),
    }
