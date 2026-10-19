"""Evaluate fixed-layout site alternatives with hierarchical AHP.

Read a workbook of criteria, judgments, admission, and costs, then write
weights, scores, and sensitivity for that comparison. The consistency
ceiling in this code is 0.10 and the random-index series is the table
stored in this module. Missing evidence blocks a selection. The command
does not fill gaps or treat a sufficient area as a geometric fit.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import subprocess
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
from openpyxl import load_workbook

# Saaty (2008), EJPAM 1(1), tabla 5, p. 129. No mezclar series RI.
RI = [0, 0, 0, 0.52, 0.89, 1.11, 1.25, 1.35, 1.40, 1.45, 1.49,
      1.52, 1.54, 1.56, 1.58, 1.59]
RI_SOURCE = "https://www.ejpam.com/index.php/ejpam/article/viewFile/6/18#page=8"
TIE_TOLERANCE = 1e-8  # Precisión numérica, en puntos de la escala 0–100.
ADMISSION_IDS = [f"A-{i:02}" for i in range(1, 8)]
COST_ITEMS = ["suelo", "obras", "acometidas", "fiscalidad_inicial", "logistica",
              "energia", "agua", "residuos", "personal", "fiscalidad_anual",
              "mantenimiento", "otros"]
REGIONS = {"Castilla y León", "Aragón", "Galicia"}


def number(value):
    """Coerce a finite int or float to float.

    Accept only magnitudes that can be used as real numbers in a score or a
    check. Booleans are rejected because they are integers in Python. NaN and
    infinities are rejected instead of being carried into a later result.

    Args:
        value: Candidate magnitude. The signature does not annotate a type.

    Returns:
        The same magnitude as a float.

    Raises:
        TypeError: value is a bool or is not an int or float.
        ValueError: value is NaN or infinite.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"Se esperaba un número, recibido {value!r}")
    if not math.isfinite(value):
        raise ValueError("No se admiten valores infinitos ni NaN")
    return float(value)


def index_unique(rows, keys):
    """Index rows by one composite key and reject duplicates.

    Build the key from the named fields in order. None and an empty string
    count as incomplete and do not collapse into one blank key. A repeated
    key is rejected rather than overwritten. The row objects are not copied.

    Args:
        rows: Sequence of mappings to index.
        keys: Field names that form the key, in order.

    Returns:
        Mapping from each key tuple to its row.

    Raises:
        ValueError: A key field is missing or blank, or two rows share a key.
    """
    result = {}
    for row in rows:
        key = tuple(row.get(k) for k in keys)
        if any(v in (None, "") for v in key):
            raise ValueError(f"Identificador incompleto en {keys}: {key}")
        if key in result:
            raise ValueError(f"Registro duplicado: {key}")
        result[key] = row
    return result


def ahp(matrix):
    """Return the Perron vector and consistency ratio of a reciprocal matrix.

    Normalize the principal eigenvector of a complete positive reciprocal
    matrix and compare its consistency index with the documented Saaty RI
    series. Reject matrices that are empty, not square, not positive, not
    reciprocal, or outside the orders covered by that series.

    Args:
        matrix: Square sequence of positive finite pairwise judgments. The
            diagonal is 1 and each entry times its transpose is 1.

    Returns:
        Mapping with normalized weights, lambda_max, CI, RI, CR, and the
        matrix that was evaluated.

    Raises:
        ValueError: The matrix fails the shape, sign, reciprocity, diagonal,
            or documented-order conditions, or the principal vector is not
            positive.
    """
    a = np.asarray(matrix, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1] or not len(a):
        raise ValueError("La matriz debe ser cuadrada y no vacía")
    n = len(a)
    if n >= len(RI):
        raise ValueError("La serie RI documentada no cubre este orden")
    if not np.all(np.isfinite(a)) or np.any(a <= 0):
        raise ValueError("La matriz debe contener valores positivos finitos")
    if not np.allclose(a * a.T, 1, atol=1e-10, rtol=1e-10):
        raise ValueError("La matriz no es recíproca")
    if not np.allclose(np.diag(a), 1, atol=1e-10, rtol=0):
        raise ValueError("La diagonal debe valer 1")
    values, vectors = np.linalg.eig(a)
    principal = int(np.argmax(values.real))
    eigenvalue = float(values[principal].real)
    weights = vectors[:, principal].real
    if weights.sum() < 0:
        weights = -weights
    if np.any(weights <= 0):
        raise ValueError("No se obtuvo un autovector principal positivo")
    weights /= weights.sum()
    ci = max(0.0, (eigenvalue - n) / (n - 1)) if n > 1 else 0.0
    cr = ci / RI[n] if n > 2 else 0.0
    return {"pesos": weights.tolist(), "lambda_max": eigenvalue,
            "CI": ci, "RI": RI[n], "CR": cr, "matriz": a.tolist()}


def pairwise(ids, rows):
    """Build a pairwise matrix for one level of the hierarchy.

    Every unordered pair of ids needs one row with a whole-number intensity
    from 1 to 9, a direction, and a justification. The favored id receives
    the intensity and the other receives its reciprocal. Equal importance is
    accepted only at intensity 1. A missing intensity or justification
    returns a pending result and does not guess a value. Duplicate and
    out-of-hierarchy pairs are rejected.

    Args:
        ids: Ordered identifiers of the rows and columns.
        rows: Comparison records with a, b, intensidad, preferido, and
            justificacion.

    Returns:
        A pending mapping naming the missing pairs, or a calculated mapping
        with the ids and the result of ahp.

    Raises:
        ValueError: A pair lies outside ids, is repeated, or has an intensity
            or direction this function rejects, or ahp rejects the completed
            matrix.
    """
    matrix = np.ones((len(ids), len(ids)))
    pairs = {}
    for row in rows:
        a, b = row.get("a"), row.get("b")
        if a not in ids or b not in ids or a == b:
            raise ValueError(f"Comparación ajena a la jerarquía: {a}, {b}")
        pair = frozenset((a, b))
        if pair in pairs:
            raise ValueError(f"Comparación duplicada: {a}, {b}")
        pairs[pair] = row
    missing = []
    for a, b in itertools.combinations(ids, 2):
        row = pairs.get(frozenset((a, b)))
        if not row or row.get("intensidad") in (None, ""):
            missing.append(f"{a}/{b}")
            continue
        intensity = number(row["intensidad"])
        if intensity not in range(1, 10):
            raise ValueError("La intensidad debe ser un entero entre 1 y 9")
        direction = row.get("preferido")
        if direction not in (row["a"], row["b"], "igual"):
            raise ValueError(f"Dirección de preferencia inválida: {direction}")
        if direction == "igual" and intensity != 1:
            raise ValueError("Igual importancia requiere intensidad 1")
        if not row.get("justificacion"):
            missing.append(f"justificación de {a}/{b}")
            continue
        value = intensity if direction == a else 1 / intensity
        i, j = ids.index(a), ids.index(b)
        matrix[i, j], matrix[j, i] = value, 1 / value
    if missing:
        return {"estado": "pendiente", "faltan": missing}
    return {"estado": "calculado", "ids": ids, **ahp(matrix)}


def score(value, anchors, kind, direction):
    """Map one observation onto the 0-100 scale of its anchors.

    None and an empty string stay unscored. A qualitative value must name an
    anchor; an unknown level is rejected and is not stored as the worst
    score. Any other kind is interpolated as numeric. Numeric anchors are
    sorted by the measured value, and a value outside that span takes the
    score of the nearest end rather than extrapolating. Anchor scores must
    stay inside 0-100 and must not fall when the favorable direction is max,
    or rise when it is min.

    Args:
        value: Observed level or magnitude. None and an empty string are
            unscored.
        anchors: Scale rows with valor and puntuacion.
        kind: cualitativo, or any other text treated as numeric.
        direction: min or max. Required for a numeric scale.

    Returns:
        The score as a float, or None when value is missing.

    Raises:
        ValueError: The qualitative level is unknown, a score lies outside
            0-100, the numeric anchors have fewer than two distinct values,
            the direction is not min or max, or the anchors contradict it.
        TypeError: A numeric anchor or value is not an int or float.
    """
    if value is None or value == "":
        return None
    if kind == "cualitativo":
        mapping = index_unique(anchors, ["valor"])
        row = mapping.get((value,))
        if not row:
            raise ValueError(f"Nivel cualitativo sin escala: {value}")
        result = number(row["puntuacion"])
        if not 0 <= result <= 100:
            raise ValueError("Puntuación fuera de 0–100")
        return result
    points = sorted((number(r["valor"]), number(r["puntuacion"])) for r in anchors)
    if len(points) < 2 or len({x for x, _ in points}) != len(points):
        raise ValueError("La escala requiere al menos dos anclas diferentes")
    if any(not 0 <= y <= 100 for _, y in points):
        raise ValueError("Puntuación fuera de 0–100")
    differences = np.diff([y for _, y in points])
    if direction not in ("min", "max"):
        raise ValueError("Sentido favorable inválido")
    if (direction == "max" and np.any(differences < 0)) or (
        direction == "min" and np.any(differences > 0)
    ):
        raise ValueError("Las anclas contradicen el sentido favorable")
    return float(np.interp(number(value), [x for x, _ in points], [y for _, y in points]))


def perturb(weights, family, change):
    """Rescale family weights after a relative change to one family.

    The chosen weight becomes its old value times one plus the change. That
    new weight must lie strictly between 0 and 1, and the old weight must be
    below 1. Every other weight is multiplied by (1 - new) / (1 - old). The
    input mapping is not modified. The function does not check that the
    weights already sum to 1; the rescaling preserves that sum only when
    they do.

    Args:
        weights: Mapping from family name to weight.
        family: Key of the family that changes.
        change: Relative change. A value of 0.1 asks for a ten percent
            increase of that family's current weight.

    Returns:
        New mapping with the same keys and the rescaled weights.

    Raises:
        ValueError: The new weight is not strictly inside (0, 1), or the old
            weight is 1 or greater.
        KeyError: family is not a key of weights.
    """
    old = weights[family]
    new = old * (1 + change)
    if not 0 < new < 1 or old >= 1:
        raise ValueError("Perturbación fuera del intervalo de pesos")
    return {k: new if k == family else v * (1 - new) / (1 - old)
            for k, v in weights.items()}


def backed(row):
    """Report whether a row names an accepted provenance.

    A usable row has a source, a consultation, and a condition of observado,
    supuesto, or artificial. Any other condition, or a missing field, makes
    the row unusable. The check does not decide whether the cited source
    exists.

    Args:
        row: Evidence mapping, or a false value.

    Returns:
        True when fuente, consulta, and an accepted condicion are present.
    """
    return bool(row and row.get("fuente") and row.get("consulta")
                and row.get("condicion") in ("observado", "supuesto", "artificial"))


def physical_spaces(rows, revised=False):
    """Index physical spaces so each identifier counts once.

    A historical row may carry id when espacio_id is absent. Two modalities
    of the same identifier remain one coverage unit: the result keeps a
    single row per identifier, the last one whose shared metadata agrees.
    With revised data, region, asset type, and modality must belong to the
    lists fixed in this module, and one physical reference cannot appear
    under two identifiers. Without that flag those checks are skipped.

    Args:
        rows: Sequence of alternative or space mappings.
        revised: Whether the format-2 metadata rules apply. Defaults to False
            when the caller omits it.

    Returns:
        Mapping from space identifier to the retained row.

    Raises:
        ValueError: A revised row lacks metadata, uses a region, asset type,
            or modality outside the fixed lists, repeats a modality, disagrees
            on shared metadata, or reuses a physical reference.
        KeyError: A row has neither espacio_id nor id.
    """
    spaces, variants = {}, set()
    for row in rows:
        if revised and any(not row.get(k) for k in
                           ("espacio_id", "tipo_activo", "modalidad", "referencia_fisica")):
            raise ValueError("Espacio físico con metadatos incompletos")
        sid = row.get("espacio_id") or row["id"]
        if revised and (row["region"] not in REGIONS or
                        row["tipo_activo"] not in ("nave", "parcela") or
                        row["modalidad"] not in ("compra", "alquiler")):
            raise ValueError("Región, tipo de activo o modalidad inválidos")
        variant = (sid, row.get("modalidad"))
        if variant in variants:
            raise ValueError(f"Modalidad duplicada del espacio físico: {variant}")
        variants.add(variant)
        if sid in spaces and any(row.get(k) != spaces[sid].get(k)
                                 for k in ("region", "tipo_activo", "referencia_fisica")):
            raise ValueError(f"Metadatos incompatibles del mismo espacio: {sid}")
        if revised and any(row["referencia_fisica"] == other["referencia_fisica"]
                           and sid != other_id for other_id, other in spaces.items()):
            raise ValueError("Referencia física duplicada con identificadores distintos")
        spaces[sid] = row
    return spaces


def annual_flows(scenario):
    """Derive annual component counts from an equivalent engine volume.

    The scenario must name motores_equivalentes_anuales and a positive whole
    number of engines. Cylinder heads and crankshafts each copy that count.
    Hours stay unknown. This function does not read a calendar and does not
    infer whether the plant can run those pieces.

    Args:
        scenario: Mapping with unidad_volumen and motores_anuales.

    Returns:
        Mapping of annual head and crankshaft counts, the piece unit, and
        horas_anuales set to None.

    Raises:
        ValueError: The volume unit differs, or the volume is not a positive
            whole number.
        TypeError: The volume is not an int or float.
    """
    if scenario.get("unidad_volumen") != "motores_equivalentes_anuales":
        raise ValueError("Unidad del volumen incompatible")
    volume = number(scenario["motores_anuales"])
    if volume <= 0 or volume != int(volume):
        raise ValueError("El volumen anual debe ser un entero positivo")
    return {"culatas_anuales": int(volume), "ciguenales_anuales": int(volume),
            "unidad": "piezas_anuales", "horas_anuales": None}


def range_check(need, capacity):
    """Compare a numeric capacity with the closed bounds of a need.

    An unbacked need or capacity is inconclusive and its numbers are not
    read. Backed records must share a unit. A missing bound or value stays
    inconclusive. A capacity below the lower bound fails, and a capacity
    at or above the upper bound passes. Any other value, including the
    lower bound when it is below the upper bound, stays inconclusive.
    Geometry, staffing, and the meaning of the unit are outside this
    comparison.

    Args:
        need: Mapping with minimo, maximo, unidad, and provenance fields.
        capacity: Mapping with valor, unidad, and provenance fields.

    Returns:
        One of cumple, incumple, or inconcluso.

    Raises:
        ValueError: The units differ, a present bound or value is not finite,
            the lower bound is negative, the upper bound is below the lower
            bound, or the capacity is negative.
        TypeError: A present bound or value is not an int or float.
    """
    if not backed(need) or not backed(capacity):
        return "inconcluso"
    if need.get("unidad") != capacity.get("unidad"):
        raise ValueError("Unidad incompatible entre necesidad y capacidad")
    low, high, value = (need.get("minimo"), need.get("maximo"), capacity.get("valor"))
    if any(v in (None, "") for v in (low, high, value)):
        return "inconcluso"
    low, high, value = number(low), number(high), number(value)
    if low < 0 or high < low or value < 0:
        raise ValueError("Rango o capacidad inválidos")
    return "incumple" if value < low else "cumple" if value >= high else "inconcluso"


def evaluate(model):
    """Score the alternatives and record what blocks a selection.

    The mapping supplies parameters, parks, criteria, scenarios, judgments,
    scales, data, admission, and costs. Format 2 also reads needs and
    capacities and counts physical spaces rather than modalities. Pairwise
    weights use the Saaty series stored in this module, and CR_max must be
    0.10. A variant is selected only when the judgments are complete and
    consistent, admission passes, every score exists, and the review and
    coverage gates in this function are clear. Missing evidence stays
    inconclusive and blocks the selection. Artificial data never becomes a
    territorial choice. An area that passes its numeric range does not prove
    geometric fit. Scoring a cost criterion uses millions over the stated
    horizon and requires 2026 constant euros.

    Args:
        model: Mapping of the input tables named above.

    Returns:
        Mapping with the random-index series, the pairwise matrices, the BASE
        variant when that scenario exists, and the sensitivity variants. A
        blocked variant has seleccion set to None.

    Raises:
        ValueError: A parameter, identifier, judgment, scale, unit, cost,
            admission state, or coverage input fails a check in this function.
        KeyError: A required table or field is absent.
        TypeError: A magnitude that must be numeric has another type.
    """
    params = model["parametros"]
    if number(params["CR_max"]) != 0.10:
        raise ValueError("El plan autorizado fija CR máximo en 0,10")
    alternatives = index_unique(model["parques"], ["id"])
    revised = params.get("formato", 1) == 2
    spaces = physical_spaces(alternatives.values(), revised)
    criteria = index_unique(model["criterios"], ["id"])
    scenarios = index_unique(model["escenarios"], ["id"])
    data = index_unique(model["datos"], ["escenario", "alternativa", "indicador"])
    admission = index_unique(model["admisibilidad"], ["escenario", "alternativa", "requisito"])
    costs = index_unique(model["costes"], ["escenario", "alternativa", "concepto"])
    needs = index_unique(model.get("necesidades", []), ["escenario", "magnitud"])
    capacities = index_unique(model.get("capacidades", []), ["escenario", "alternativa", "magnitud"])
    if revised:
        for scenario in scenarios.values():
            annual_flows(scenario)
        for row in needs.values():
            if (row["escenario"],) not in scenarios or row.get("requisito") not in ADMISSION_IDS:
                raise ValueError("Necesidad con escenario o requisito desconocidos")
        for row in capacities.values():
            if (row["escenario"],) not in scenarios or (row["alternativa"],) not in alternatives:
                raise ValueError("Capacidad con escenario o alternativa desconocidos")
            if (row["escenario"], row["magnitud"]) not in needs:
                raise ValueError("Capacidad sin necesidad correspondiente")
    if params.get("tipo_datos") not in ("observado", "artificial"):
        raise ValueError("Indicar datos observados o comprobación artificial")
    if params["tipo_datos"] == "observado" and any(
        r.get("condicion") == "artificial" for r in model["datos"] + model["costes"] + model["admisibilidad"]
        + list(needs.values()) + list(capacities.values())
    ):
        raise ValueError("Los datos artificiales no se mezclan con evidencia territorial")
    if any(r["tipo"] not in ("numerico", "cualitativo", "coste") for r in criteria.values()):
        raise ValueError("Tipo de indicador desconocido")
    if any((r["indicador"],) not in criteria for r in model["escalas"]):
        raise ValueError("Escala de indicador ajeno a la matriz")
    if any(r["concepto"] not in COST_ITEMS + ["ayudas"] for r in model["costes"]):
        raise ValueError("Concepto económico desconocido: revisar el desglose")
    families = list(dict.fromkeys(r["familia"] for r in criteria.values()))
    if not criteria or not alternatives or not scenarios:
        raise ValueError("Faltan criterios, alternativas o escenarios")
    for row in model["datos"] + model["admisibilidad"] + model["costes"]:
        if (row["alternativa"],) not in alternatives or (row["escenario"],) not in scenarios:
            raise ValueError("Dato con alternativa o escenario desconocidos")
    if any((r["indicador"],) not in criteria for r in model["datos"]):
        raise ValueError("Dato de indicador ajeno a la matriz")
    if any(r["requisito"] not in ADMISSION_IDS for r in model["admisibilidad"]):
        raise ValueError("Requisito de admisibilidad desconocido")
    groups = {"OBJ": families}
    groups.update({f: [r["id"] for r in criteria.values() if r["familia"] == f]
                   for f in families})
    if any(r["grupo"] not in groups for r in model["juicios"]):
        raise ValueError("Grupo pareado ajeno a la jerarquía")
    direct = model.get("ponderacion_directa")
    if direct is not None:
        if any(r.get("intensidad") not in (None, "") for r in model["juicios"]):
            raise ValueError("No mezclar ponderación directa y juicios pareados")
        supplied = direct["pesos_indicadores"]
        if set(supplied) != {r["id"] for r in criteria.values()} or not direct.get("fuente"):
            raise ValueError("Pesos directos: faltan indicadores o fuente")
        global_weights = {cid: number(value) for cid, value in supplied.items()}
        if any(v <= 0 for v in global_weights.values()) or not math.isclose(
                sum(global_weights.values()), 1, abs_tol=1e-10, rel_tol=0):
            raise ValueError("Los pesos directos deben ser positivos y sumar uno")
        family_weights = {f: sum(global_weights[cid] for cid in groups[f]) for f in families}
        local_weights = {cid: global_weights[cid] / family_weights[r["familia"]]
                         for (cid,), r in criteria.items()}
        matrices = {}
        complete = True
        consistent = None  # CR no procede sin comparaciones pareadas.
    else:
        matrices = {g: pairwise(ids, [r for r in model["juicios"] if r["grupo"] == g])
                    for g, ids in groups.items()}
        complete = all(m["estado"] == "calculado" for m in matrices.values())
        consistent = complete and all(m["CR"] <= 0.1 for m in matrices.values())
        family_weights = dict(zip(families, matrices["OBJ"].get("pesos", []), strict=False))
        local_weights = {}
        if complete:
            for f in families:
                local_weights.update(zip(groups[f], matrices[f]["pesos"], strict=True))
    anchors = {cid: [r for r in model["escalas"] if r["indicador"] == cid]
               for cid, in criteria}
    # Validar toda escala antes de puntuar, incluso con datos todavía vacíos.
    for cid, in criteria:
        rows = anchors[cid]
        if not rows:
            raise ValueError(f"Indicador sin escala: {cid}")
        for row in rows:
            score(row["valor"], rows, criteria[cid,]["tipo"], criteria[cid,]["sentido"])

    def run(scenario, horizon, weights, label):
        results = []
        for aid, in alternatives:
            states, issues = [], []
            for rid in ADMISSION_IDS:
                row = admission.get((scenario, aid, rid))
                state = row.get("estado") if row else "inconcluso"
                if state not in ("cumple", "incumple", "inconcluso"):
                    raise ValueError(f"Estado de admisibilidad inválido: {state}")
                if state != "inconcluso" and not backed(row):
                    state = "inconcluso"
                if revised:
                    required = [n for n in needs.values()
                                if n["escenario"] == scenario and n["requisito"] == rid]
                    checks = [range_check(n, capacities.get((scenario, aid, n["magnitud"])))
                              for n in required]
                    if "incumple" in checks:
                        state = "incumple"
                    elif state != "incumple" and ("inconcluso" in checks or
                            (rid in ("A-02", "A-03", "A-04", "A-05", "A-06") and not checks)):
                        state = "inconcluso"
                    # El área suficiente no demuestra por sí sola encaje geométrico.
                    if rid == "A-02" and state == "cumple" and not (
                            row.get("encaje_geometrico") == "comprobado" and row.get("fuente_geometria")):
                        state = "inconcluso"
                states.append(state)
                if state == "inconcluso":
                    issues.append(f"{rid}: evidencia pendiente")
            admissible = ("incumple" if "incumple" in states else
                          "inconcluso" if "inconcluso" in states else "cumple")
            scores, raw = {}, {}
            for cid, criterion in ((r["id"], r) for r in criteria.values()):
                if criterion["tipo"] == "coste":
                    values = []
                    for item in COST_ITEMS:
                        row = costs.get((scenario, aid, item))
                        if (not backed(row) or row.get("inicial") in (None, "")
                                or row.get("anual") in (None, "")):
                            values = None
                            break
                        initial, annual = number(row["inicial"]), number(row["anual"])
                        if initial < 0 or annual < 0:
                            raise ValueError("Coste negativo; registrar ayudas por separado")
                        values.append(initial + annual * horizon)
                    value = sum(values) / 1e6 if values is not None else None
                    aid_row = costs.get((scenario, aid, "ayudas"))
                    if value is not None and aid_row:
                        if scenario == "BASE" and aid_row.get("concedida") != "si":
                            issues.append("Ayuda no concedida excluida del caso base")
                        elif not backed(aid_row) or aid_row.get("inicial") in (None, "") or aid_row.get("anual") in (None, ""):
                            value = None
                        else:
                            if number(aid_row["inicial"]) < 0 or number(aid_row["anual"]) < 0:
                                raise ValueError("El importe de ayuda debe ser no negativo")
                            value -= (number(aid_row["inicial"]) + number(aid_row["anual"]) * horizon) / 1e6
                    # El libro exige importes convertidos, no precios históricos sin deflactor.
                    if params.get("unidad_economica") != "EUR_2026_constantes":
                        raise ValueError("La base monetaria debe ser euros constantes de 2026")
                else:
                    row = data.get((scenario, aid, cid))
                    value = row.get("valor") if backed(row) else None
                    if value is not None and row.get("unidad") != criterion["unidad"]:
                        raise ValueError(f"Unidad incompatible en {aid}/{cid}")
                raw[cid] = value
                scores[cid] = score(value, anchors[cid], criterion["tipo"], criterion["sentido"])
                if scores[cid] is None:
                    issues.append(f"{cid}: dato o procedencia pendiente")
            total, contributions = None, {}
            if complete and admissible == "cumple" and all(v is not None for v in scores.values()):
                contributions = {cid: weights[criteria[cid,]["familia"]] * local_weights[cid] * v
                                 for cid, v in scores.items()}
                total = sum(contributions.values())
            results.append({"alternativa": aid, "admisibilidad": admissible,
                            "valores": raw, "puntuaciones": scores,
                            "contribuciones": contributions, "total": total,
                            "incidencias": issues})
            if revised:
                results[-1].update(espacio_id=alternatives[aid,]["espacio_id"],
                                   modalidad=alternatives[aid,]["modalidad"])
        ranked = sorted((r for r in results if r["total"] is not None), key=lambda r: -r["total"])
        for r in ranked:
            r["posicion"] = 1 + sum(x["total"] > r["total"] + TIE_TOLERANCE for x in ranked)
        ties = [r["alternativa"] for r in ranked if r["posicion"] == 1]
        blockers = []
        if not complete:
            blockers.append("Juicios pareados incompletos")
        elif direct is None and not consistent:
            blockers.append("CR superior a 0,10: revisar juicios")
        if params.get("revision_entradas") != "revisadas":
            blockers.append("Criterios, escenarios y escalas pendientes de revisión")
        if params.get("cobertura_territorial") != "justificada":
            blockers.append("Cobertura de alternativas comparables sin acreditar")
        if len(spaces) < 4 or len({r["region"] for r in spaces.values()}) < 2:
            blockers.append("No se alcanza el mínimo territorial de cuatro parques en dos regiones"
                            if not revised else "No se alcanza el mínimo de cuatro espacios físicos en dos regiones")
        if revised:
            counts = {region: sum(r["region"] == region for r in spaces.values()) for region in REGIONS}
            if (len(spaces) < 6 or any(n < 2 for n in counts.values())) and not params.get("justificacion_cobertura"):
                blockers.append("Mínimo excepcional sin justificación de búsqueda y reemplazos")
        if not ranked:
            blockers.append("No hay alternativa admisible con indicadores completos")
        if any(r["admisibilidad"] == "inconcluso" or (
            r["admisibilidad"] == "cumple" and r["total"] is None
        ) for r in results):
            blockers.append("Alternativas con datos críticos inconclusos: no se puede cerrar comparación")
        if params.get("tipo_datos") != "observado":
            blockers.append("Comprobación artificial: sin selección territorial")
        return {"variante": label, "escenario": scenario, "horizonte": horizon,
                "pesos_familias": weights, "resultados": results,
                "cabeza_clasificacion": ties, "seleccion": ties if not blockers else None,
                "impedimentos": blockers}

    base = run("BASE", 10, family_weights, "BASE") if ("BASE",) in scenarios else None
    sensitivity = []
    for sid, in scenarios:
        for horizon in (5, 10, 15):
            variant = run(sid, horizon, family_weights, f"{sid}_{horizon}a")
            sensitivity.append(variant)
    if complete and len(families) > 1:
        for family, change in itertools.product(families, (-0.2, -0.1, 0.1, 0.2)):
            sensitivity.append(run("BASE", 10, perturb(family_weights, family, change),
                                   f"{family}_{change:+.0%}"))
    for variant in sensitivity:
        if not base or base["seleccion"] is None or variant["seleccion"] is None:
            variant["estabilidad"] = "inconclusa"
        elif len(variant["seleccion"]) > 1:
            variant["estabilidad"] = "empate"
        else:
            before = sorted((r["alternativa"], r.get("posicion")) for r in base["resultados"])
            after = sorted((r["alternativa"], r.get("posicion")) for r in variant["resultados"])
            variant["estabilidad"] = "se mantiene" if before == after else "cambia"
    output = {"serie_RI": {"valores_por_orden": RI[1:], "fuente": RI_SOURCE},
            "tolerancia_empate": TIE_TOLERANCE, "matrices": matrices,
            "consistencia_aceptable": consistent, "base": base,
            "sensibilidad": sensitivity}
    if revised:
        output["espacios_fisicos"] = len(spaces)
        output["flujos"] = {sid: annual_flows(row) for (sid,), row in scenarios.items()}
    if direct is not None:
        output["metodo_ponderacion"] = "directa"
        output["pesos_locales"] = local_weights
        output["ponderacion_directa"] = direct
    return output


def read_book(path):
    """Load the site workbook into the mapping evaluate expects.

    Read the cells stored in the file. A text formula is rejected so an
    uncalculated sheet cannot pass as data. Parametros becomes a key-to-value
    mapping; every other recognized sheet stays a list of row mappings.
    Hechos, Necesidades, and Capacidades are included only when those sheets
    exist. The workbook is closed before the mapping is returned. This
    function does not recalculate formulas. A file that openpyxl cannot open
    raises that library's exception.

    Args:
        path: Filesystem path of an xlsx workbook.

    Returns:
        Mapping from table name to rows, or to the parameter mapping for
        Parametros.

    Raises:
        ValueError: A required sheet is missing, a header is empty or
            duplicated, a cell still holds a formula, or a parameter key is
            incomplete or duplicated.
        KeyError: A parameter row lacks clave or valor.
    """
    workbook = load_workbook(path, read_only=True, data_only=False)
    model = {}
    sheets = {"Parametros": "parametros", "Criterios": "criterios", "Escalas": "escalas",
              "Parques": "parques", "Escenarios": "escenarios", "Datos": "datos",
              "Admisibilidad": "admisibilidad", "Costes": "costes", "Juicios": "juicios"}
    if "Hechos" in workbook.sheetnames:
        sheets["Hechos"] = "hechos"
    for sheet, key in (("Necesidades", "necesidades"), ("Capacidades", "capacidades")):
        if sheet in workbook.sheetnames:
            sheets[sheet] = key
    try:
        for sheet, key in sheets.items():
            if sheet not in workbook.sheetnames:
                raise ValueError(f"Falta la hoja {sheet}")
            iterator = workbook[sheet].iter_rows(values_only=True)
            header = next(iterator)
            if not header or len(header) != len(set(header)) or any(h is None for h in header):
                raise ValueError(f"Cabecera vacía/duplicada en {sheet}")
            rows = []
            for values in iterator:
                if not any(v is not None for v in values):
                    continue
                if any(isinstance(v, str) and v.startswith("=") for v in values):
                    raise ValueError(f"La hoja {sheet} requiere valores, no fórmulas sin recalcular")
                rows.append(dict(zip(header, values, strict=True)))
            if key == "parametros":
                index_unique(rows, ["clave"])
                model[key] = {r["clave"]: r["valor"] for r in rows}
            else:
                model[key] = rows
    finally:
        workbook.close()
    return model


def json_default(value):
    """Serialize a date or datetime for json.dumps.

    Args:
        value: Object that json.dumps could not encode by itself.

    Returns:
        ISO 8601 text for a date or a datetime.

    Raises:
        TypeError: value has any other type. The message is the type name.
    """
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def digest(path):
    """Hash a file with SHA-256.

    Read the stored bytes. Newlines and character encoding are not
    normalized, and the contents are not interpreted.

    Args:
        path: Path of an existing file.

    Returns:
        Lowercase hexadecimal SHA-256 digest.

    Raises:
        OSError: The path cannot be read.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    """Write one evaluation directory from a workbook path.

    The command takes a workbook path and a required --salida directory that
    must not already exist. It writes resultados.json, entradas.json,
    sensibilidad.csv, and resultados.csv, then prints the BASE selection and
    its blockers. Git revision and status are recorded when those commands
    return. The input is recorded relative to the repository, or by filename
    for an external workbook, with its SHA-256 in both cases. Personal
    directory names are not published. The help text is this module's docstring.

    Raises:
        SystemExit: The command line omits a required argument.
        FileExistsError: The output directory already exists.
        FileNotFoundError: The git executable cannot be started.
        ValueError: The workbook or the evaluation rejects the input.
        OSError: The workbook or the output directory cannot be read or
            created.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--pesos-directos", type=Path)
    args = parser.parse_args()
    model = read_book(args.entrada)
    if args.pesos_directos:
        model["ponderacion_directa"] = json.loads(args.pesos_directos.read_text(encoding="utf-8"))
    result = evaluate(model)
    repo = Path(__file__).resolve().parents[1]
    entrada = args.entrada.resolve()
    try:
        entrada_publicada = entrada.relative_to(repo).as_posix()
    except ValueError:
        entrada_publicada = entrada.name
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=False)
    status = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True, check=False)
    result["trazabilidad"] = {"fecha_UTC": datetime.now(UTC).isoformat(),
        "entrada": entrada_publicada, "sha256_entrada": digest(args.entrada),
        "sha256_codigo": digest(Path(__file__)), "git_revision": git.stdout.strip(),
        "arbol_con_cambios": bool(status.stdout.strip()), "sha256_uv_lock": digest(repo / "uv.lock")}
    args.salida.mkdir(parents=True, exist_ok=False)
    for name, obj in (("resultados.json", result), ("entradas.json", model)):
        (args.salida / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2,
                                                 default=json_default, allow_nan=False) + "\n", encoding="utf-8")
    with (args.salida / "sensibilidad.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["variante", "escenario", "horizonte", "estabilidad", "seleccion", "impedimentos"])
        for r in result["sensibilidad"]:
            writer.writerow([r["variante"], r["escenario"], r["horizonte"], r["estabilidad"],
                             ";".join(r["seleccion"] or []), "; ".join(r["impedimentos"])])
    with (args.salida / "resultados.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["alternativa", "admisibilidad", "puntuacion", "posicion", "incidencias"])
        for r in result["base"]["resultados"] if result["base"] else []:
            writer.writerow([r["alternativa"], r["admisibilidad"], r["total"], r.get("posicion"),
                             "; ".join(r["incidencias"])])
    print("Selección:", result["base"]["seleccion"] if result["base"] else "sin escenario BASE")
    if result["base"]:
        print("\n".join(result["base"]["impedimentos"]))


if __name__ == "__main__":
    main()
