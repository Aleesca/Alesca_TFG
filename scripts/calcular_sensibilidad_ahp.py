"""Sensibilidad de quince pesos y logística bajo el alcance declarado."""

import hashlib
import math
from copy import deepcopy
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]
BALANCE = "data/emplazamiento/resultados/balance-criterios.json"
SALIDA = "data/emplazamiento/resultados/sensibilidad-ahp.json"
SALIDA_DIRECTA = "data/emplazamiento/resultados/sensibilidad-ponderada.json"
MATRIX = "data/emplazamiento/comparacion-criterios.json"
ACADEMIC_MODE = "seleccion_academica_con_condiciones"
STRICT_MODE = "admisibilidad_previa_estricta"
CAMBIOS = (-0.2, -0.1, 0.1, 0.2)


def perturbar(pesos, criterio, cambio):
    """Modifica un peso y reescala los restantes conservando suma unitaria."""
    anterior = pesos[criterio]
    nuevo = anterior * (1 + cambio)
    if not 0 < nuevo < 1 or anterior >= 1:
        raise ValueError("Perturbación fuera del intervalo de pesos")
    factor = (1 - nuevo) / (1 - anterior)
    return {k: nuevo if k == criterio else v * factor for k, v in pesos.items()}


def cotas(pesos, notas):
    """Suma extremos con pesos comunes, sin usar puntos medios."""
    return tuple(sum(pesos[k] * notas[k][i] for k in pesos) for i in (0, 1))


def cargar_balance(balance):
    """Comprueba identidades, aptitud, pesos y reproducción del balance."""
    mode = balance.get("modo", STRICT_MODE)
    if mode not in {STRICT_MODE, ACADEMIC_MODE}:
        raise ValueError("Modo de comparación desconocido")
    filas = balance["parcelas"]
    if not filas:
        return {}, {}
    if len({f["espacio_id"] for f in filas}) != len(filas):
        raise ValueError("Candidatura duplicada")
    pesos = {d["criterio"]: d["peso"] for d in filas[0]["detalle"]}
    if (
        len(pesos) != 15
        or any(not math.isfinite(p) or p <= 0 for p in pesos.values())
        or not math.isclose(sum(pesos.values()), 1, abs_tol=1e-9)
    ):
        raise ValueError("Se requieren quince pesos positivos que sumen uno")
    notas = {}
    for fila in filas:
        if fila["aptitud"] != "cumple" and not (
            mode == ACADEMIC_MODE and fila["aptitud"] == "inconcluso"
        ):
            raise ValueError("La sensibilidad requiere admisibilidad previa")
        detalle = {d["criterio"]: d for d in fila["detalle"]}
        if (
            len(detalle) != len(fila["detalle"])
            or set(detalle) != set(pesos)
            or any(
                not math.isclose(detalle[k]["peso"], p, abs_tol=1e-12)
                for k, p in pesos.items()
            )
        ):
            raise ValueError("Pesos distintos entre candidaturas")
        notas[fila["espacio_id"]] = {k: detalle[k]["nota_o_intervalo"] for k in pesos}
        for pair in notas[fila["espacio_id"]].values():
            if (
                not isinstance(pair, list)
                or len(pair) != 2
                or any(
                    isinstance(v, bool)
                    or not isinstance(v, (int, float))
                    or not math.isfinite(v)
                    or not 0 <= v <= 100
                    for v in pair
                )
                or pair[0] > pair[1]
            ):
                raise ValueError("Intervalo de nota inválido")
        calculada = cotas(pesos, notas[fila["espacio_id"]])
        if any(
            not math.isclose(a, b, abs_tol=1e-9)
            for a, b in zip(calculada, fila["intervalo_balance_0_100"], strict=True)
        ):
            raise ValueError("La cota recalculada no reproduce el balance")
    return pesos, notas


def dominantes(intervalos):
    """Identifica separación estricta sin ordenar por cotas inferiores."""
    if len(intervalos) < 2:
        return []
    return [
        k
        for k, par in intervalos.items()
        if all(par[0] > otro[1] for j, otro in intervalos.items() if j != k)
    ]


def sensibilidad(pesos, notas):
    """Explora ±10 y ±20 % sin introducir una preferencia por ninguna ubicación."""
    if len(notas) < 2:
        return {
            "estado": "no_calculable",
            "motivo": "Se requieren al menos dos candidaturas comparables en el modo declarado.",
            "casos": [],
            "resumen": {"casos": 0},
        }
    base = {k: cotas(pesos, n) for k, n in notas.items()}
    casos = []
    for criterio in pesos:
        for cambio in CAMBIOS:
            nuevos = perturbar(pesos, criterio, cambio)
            actual = {k: cotas(nuevos, n) for k, n in notas.items()}
            casos.append(
                {
                    "criterio": criterio,
                    "variacion": cambio,
                    "peso_perturbado": nuevos[criterio],
                    "pesos": nuevos,
                    "cotas": actual,
                    "dominantes": dominantes(actual),
                }
            )
    return {
        "estado": "calculada",
        "regla": "Variar un peso y reescalar el resto; separación solo por cotas disjuntas, sin punto medio ni elección forzada.",
        "escenario_base": {"cotas": base, "dominantes": dominantes(base)},
        "casos": casos,
        "resumen": {
            "casos": len(casos),
            "casos_con_separacion_estricta": sum(bool(c["dominantes"]) for c in casos),
        },
    }


def sensibilidad_logistica(pesos, notas, matrix):
    """Sustituye solo la nota logística por escenario y reparto común de arcos."""
    if len(notas) < 2 or matrix is None:
        return {"estado": "no_calculable", "casos": []}
    criterion = "Integración Logística"
    if criterion not in pesos:
        raise ValueError("Falta el criterio de Integración Logística")
    parcels = {r["espacio_id"]: r for r in matrix["parcelas"]}
    if len(parcels) != len(matrix["parcelas"]) or set(notas) - set(parcels):
        raise ValueError("Identidades logísticas incompletas o duplicadas")
    evidence = {}
    for identity in notas:
        entries = [
            e
            for e in parcels[identity]["evidencia_criterios"]
            if e["criterio"] == criterion
        ]
        if len(entries) != 1:
            raise ValueError("Se requiere una medida logística actual por candidatura")
        measure = entries[0]["medida"]
        scenarios = {s["escenario"]: s for s in measure["escenarios"]}
        if len(scenarios) != 2 or set(scenarios) != {"BASE", "DESTINO_EUROPEO"}:
            raise ValueError("Se requieren BASE y DESTINO_EUROPEO")
        for scenario in scenarios.values():
            arc_notes = scenario["notas_por_arco"]
            distances = scenario["arcos_km"]
            if (
                len(arc_notes) != 3
                or len(distances) != 3
                or any(
                    isinstance(v, bool)
                    or not isinstance(v, (int, float))
                    or not math.isfinite(v)
                    or not 0 <= v <= 100
                    for v in arc_notes
                )
            ):
                raise ValueError("Tres notas válidas por arco requeridas")
            if any(
                isinstance(v, bool)
                or not isinstance(v, (int, float))
                or not math.isfinite(v)
                or v < 0
                for v in distances
            ):
                raise ValueError("Distancias logísticas inválidas")
            expected = sum(
                a * w for a, w in zip(arc_notes, (0.25, 0.25, 0.5), strict=True)
            )
            if not math.isclose(expected, scenario["nota_referencia"], abs_tol=1e-9):
                raise ValueError("La referencia logística no reproduce sus arcos")
        base = scenarios["BASE"]["nota_referencia"]
        if any(
            not math.isclose(v, base, abs_tol=1e-9) for v in notas[identity][criterion]
        ):
            raise ValueError(
                "La matriz debe usar BASE puntual, sin mezclar sensibilidad"
            )
        evidence[identity] = scenarios
    cases = []
    for scenario_name in ("BASE", "DESTINO_EUROPEO"):
        for destination_weight in (0.25, 0.5, 0.75):
            arc_weights = [(1 - destination_weight) / 2] * 2 + [destination_weight]
            grades, intervals = {}, {}
            for identity, row in notas.items():
                scenario = evidence[identity][scenario_name]
                grade = sum(
                    a * w
                    for a, w in zip(
                        scenario["notas_por_arco"], arc_weights, strict=True
                    )
                )
                changed = {**row, criterion: [grade, grade]}
                intervals[identity] = cotas(pesos, changed)
                grades[identity] = {
                    "arcos_km": scenario["arcos_km"],
                    "notas_por_arco": scenario["notas_por_arco"],
                    "nota_logistica": grade,
                }
            cases.append(
                {
                    "escenario": scenario_name,
                    "pesos_arcos_origen_origen_destino": arc_weights,
                    "detalle": grades,
                    "cotas": intervals,
                    "dominantes": dominantes(intervals),
                }
            )
    return {
        "estado": "calculada",
        "regla": "Tres notas de arco actuales; varía únicamente el reparto logístico interno. Quince pesos y demás intervalos intactos, sin puntos medios.",
        "fuente": MATRIX,
        "casos": cases,
    }


def calcular(balance, matrix=None):
    """Contrasta las notas y conserva el juicio declarado, sin generar otro ganador."""
    pesos, notas = cargar_balance(balance)
    return {
        "estado": "sensibilidad_sin_eleccion_forzada",
        "modo": balance.get("modo", STRICT_MODE),
        "alcance": balance.get("alcance"),
        "emplazamiento_elegido": balance.get("emplazamiento_elegido"),
        "origen_eleccion": "juicio_academico_registrado_en_balance"
        if balance.get("emplazamiento_elegido")
        else None,
        "pendientes_de_admisibilidad": balance.get("pendientes_de_admisibilidad", []),
        "sensibilidad": sensibilidad(pesos, notas),
        "sensibilidad_logistica": sensibilidad_logistica(pesos, notas, matrix),
    }


def sensibilidad_juicios(config, notas):
    """Cambia un juicio a cada vecino de la escala y vuelve a comprobar CR."""
    from calcular_ahp_criterios import ponderar

    escala = sorted({*range(1, 10), *(1 / i for i in range(2, 10))})
    casos = []
    matrices = [("grupos", config["juicios_grupos"])] + [
        (g["id"], g["juicios"]) for g in config["grupos"]
    ]
    for nombre, juicios in matrices:
        for i, juicio in enumerate(juicios):
            index = min(
                range(len(escala)), key=lambda j: abs(escala[j] - juicio["valor"])
            )
            for j in (index - 1, index + 1):
                if not 0 <= j < len(escala):
                    continue
                changed = deepcopy(config)
                target = (
                    changed["juicios_grupos"]
                    if nombre == "grupos"
                    else next(
                        g["juicios"] for g in changed["grupos"] if g["id"] == nombre
                    )
                )
                target[i]["valor"] = escala[j]
                case = {
                    "matriz": nombre,
                    "par": [juicio["izquierda"], juicio["derecha"]],
                    "original": juicio["valor"],
                    "variado": escala[j],
                }
                try:
                    result = ponderar(changed)
                except ValueError as exc:
                    case.update(estado="rechazado_por_consistencia", motivo=str(exc))
                else:
                    intervals = {k: cotas(result["pesos"], n) for k, n in notas.items()}
                    case.update(
                        estado="calculado",
                        pesos=result["pesos"],
                        cotas=intervals,
                        dominantes=dominantes(intervals),
                    )
                casos.append(case)
    return {
        "regla": "Un juicio por vez, vecino inmediato de la escala reciproca 1--9. Rechazar CR>0.10; no reparar matrices para obtener una candidatura.",
        "casos": casos,
    }


def main():
    """Calcula y guarda la sensibilidad del balance."""
    balance = _datos_sqlite.load(ROOT / BALANCE)
    resultado = calcular(
        balance,
        _datos_sqlite.load(ROOT / MATRIX),
    )
    direct = balance.get("ponderacion", {}).get("metodo") == "ponderacion_directa"
    dependencies = [BALANCE, MATRIX, Path(__file__).relative_to(ROOT).as_posix()]
    if not direct:
        source = "data/emplazamiento/juicios-ahp.json"
        _, notas = cargar_balance(balance)
        resultado["sensibilidad_juicios"] = sensibilidad_juicios(
            _datos_sqlite.load(ROOT / source), notas
        )
        dependencies.extend([source, "src/ponderacion_ahp.py"])
    resultado["escenario_produccion"] = balance["escenario_produccion"]
    resultado["huellas_sha256"] = {
        p: hashlib.sha256(_datos_sqlite.read_bytes(ROOT / p)).hexdigest()
        for p in dependencies
    }
    _datos_sqlite.save(
        ROOT / (SALIDA_DIRECTA if direct else SALIDA),
        resultado,
        indent=2,
        ensure_ascii=False,
        encoding="utf-8",
        suffix="\n",
    )


if __name__ == "__main__":
    main()
