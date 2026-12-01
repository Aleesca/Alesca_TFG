"""Pruebas de integracion CP-SAT con datos sinteticos identificados como tales.

Ningun caso de este archivo lee registros de planta, rutas, escenarios ni
decisiones operativas del estudio. Todas las entradas son sinteticas y acotadas
para verificar la conexion tecnica de OR-Tools, la validacion explicita y la
distincion de estados del solver.
"""

from __future__ import annotations

import math

import pytest

ortools = pytest.importorskip(  # noqa: TID251
    "ortools", reason="requiere uv run --group optimizacion"
)
from ortools.sat.python import cp_model

from asignacion_cpsat import clasificar_estado, resolver_asignacion

DATOS_SINTETICOS_OPTIMOS = {
    "elementos": ["ELEM-SINT-1", "ELEM-SINT-2", "ELEM-SINT-3"],
    "recursos": {"REC-SINT-A": 2, "REC-SINT-B": 1},
    # Enfoque voraz sobre ELEM-SINT-1 elegiria REC-SINT-A (coste 1), pero el
    # optimo global asigna ELEM-SINT-1 -> REC-SINT-B (4) y los otros dos a
    # REC-SINT-A (3 + 2), sumando 9 frente a 1 + 3 + 10 = 14.
    "opciones": [
        {"elemento": "ELEM-SINT-1", "recurso": "REC-SINT-A", "coste": 1},
        {"elemento": "ELEM-SINT-1", "recurso": "REC-SINT-B", "coste": 4},
        {"elemento": "ELEM-SINT-2", "recurso": "REC-SINT-A", "coste": 3},
        {"elemento": "ELEM-SINT-3", "recurso": "REC-SINT-A", "coste": 2},
        {"elemento": "ELEM-SINT-3", "recurso": "REC-SINT-B", "coste": 10},
    ],
}


def test_asignacion_sintetica_optima_respeta_capacidad_y_coste_global():
    resultado = resolver_asignacion(
        DATOS_SINTETICOS_OPTIMOS["elementos"],
        DATOS_SINTETICOS_OPTIMOS["recursos"],
        DATOS_SINTETICOS_OPTIMOS["opciones"],
        tiempo_limite_s=2.0,
        num_trabajadores=1,
    )
    assert resultado["estado"] == "OPTIMAL"
    assert resultado["es_factible"] is True
    assert resultado["es_optimo"] is True
    assert resultado["asignaciones"] == {
        "ELEM-SINT-1": "REC-SINT-B",
        "ELEM-SINT-2": "REC-SINT-A",
        "ELEM-SINT-3": "REC-SINT-A",
    }
    assert resultado["coste_total"] == 9
    assert isinstance(resultado["coste_total"], int)
    assert resultado["mejor_cota"] == pytest.approx(9.0)
    assert resultado["numero_elementos"] == 3
    assert resultado["numero_recursos"] == 2
    assert resultado["numero_opciones"] == 5


def test_asignacion_sintetica_infactible_por_capacidad():
    resultado = resolver_asignacion(
        ["ELEM-SINT-1", "ELEM-SINT-2", "ELEM-SINT-3"],
        {"REC-SINT-A": 1, "REC-SINT-B": 1},
        [
            {"elemento": "ELEM-SINT-1", "recurso": "REC-SINT-A", "coste": 1},
            {"elemento": "ELEM-SINT-2", "recurso": "REC-SINT-A", "coste": 2},
            {"elemento": "ELEM-SINT-3", "recurso": "REC-SINT-B", "coste": 3},
        ],
    )
    assert resultado["estado"] == "INFEASIBLE"
    assert resultado["es_factible"] is False
    assert resultado["es_optimo"] is False
    assert resultado["asignaciones"] is None
    assert resultado["coste_total"] is None
    assert resultado["mejor_cota"] is None


def test_asignacion_sintetica_infactible_por_compatibilidad_con_capacidad_sobrante():
    resultado = resolver_asignacion(
        ["ELEM-SINT-1", "ELEM-SINT-2"],
        {"REC-SINT-A": 1, "REC-SINT-B": 5},
        [
            {"elemento": "ELEM-SINT-1", "recurso": "REC-SINT-A", "coste": 1},
            {"elemento": "ELEM-SINT-2", "recurso": "REC-SINT-A", "coste": 1},
        ],
    )
    assert resultado["estado"] == "INFEASIBLE"
    assert resultado["es_factible"] is False
    assert resultado["es_optimo"] is False
    assert resultado["asignaciones"] is None


def test_clasificacion_distingue_todos_los_estados_cpsat():
    esperados = {
        cp_model.OPTIMAL: ("OPTIMAL", True, True),
        cp_model.FEASIBLE: ("FEASIBLE", True, False),
        cp_model.INFEASIBLE: ("INFEASIBLE", False, False),
        cp_model.MODEL_INVALID: ("MODEL_INVALID", False, False),
        cp_model.UNKNOWN: ("UNKNOWN", False, False),
    }
    for codigo, (nombre, factible, optimo) in esperados.items():
        clasificado = clasificar_estado(codigo)
        assert clasificado == {
            "estado": nombre,
            "es_factible": factible,
            "es_optimo": optimo,
        }

    for invalido in (True, False, 999, "OPTIMAL"):
        with pytest.raises(ValueError, match="Estado de solver"):
            clasificar_estado(invalido)


def test_modelo_invalido_real_se_distingue_de_infactible():
    modelo_invalido = cp_model.CpModel()
    modelo_invalido.new_int_var(5, 1, "var_sintetica_invalida")
    codigo = cp_model.CpSolver().solve(modelo_invalido)
    assert clasificar_estado(codigo) == {
        "estado": "MODEL_INVALID",
        "es_factible": False,
        "es_optimo": False,
    }


def test_wrapper_distingue_feasible_unknown_y_model_invalid(monkeypatch):
    class _ParametrosStub:
        num_workers = 0
        max_time_in_seconds = 0.0

    class _SolverStub:
        def __init__(self, estado_forzado):
            self.parameters = _ParametrosStub()
            self._estado = estado_forzado
            self.best_objective_bound = 5.0

        def solve(self, _modelo):
            return self._estado

        def boolean_value(self, var):
            return var.name in {
                "x[ELEM-SINT-1,REC-SINT-A]",
                "x[ELEM-SINT-2,REC-SINT-A]",
                "x[ELEM-SINT-3,REC-SINT-B]",
            }

    monkeypatch.setattr(cp_model, "CpSolver", lambda: _SolverStub(cp_model.FEASIBLE))
    factible = resolver_asignacion(
        DATOS_SINTETICOS_OPTIMOS["elementos"],
        DATOS_SINTETICOS_OPTIMOS["recursos"],
        DATOS_SINTETICOS_OPTIMOS["opciones"],
    )
    assert factible["estado"] == "FEASIBLE"
    assert factible["es_factible"] is True
    assert factible["es_optimo"] is False
    assert factible["asignaciones"] == {
        "ELEM-SINT-1": "REC-SINT-A",
        "ELEM-SINT-2": "REC-SINT-A",
        "ELEM-SINT-3": "REC-SINT-B",
    }
    assert factible["coste_total"] == 14
    assert factible["mejor_cota"] == 5.0

    for codigo, nombre in (
        (cp_model.UNKNOWN, "UNKNOWN"),
        (cp_model.MODEL_INVALID, "MODEL_INVALID"),
    ):
        monkeypatch.setattr(cp_model, "CpSolver", lambda c=codigo: _SolverStub(c))
        no_resuelto = resolver_asignacion(
            DATOS_SINTETICOS_OPTIMOS["elementos"],
            DATOS_SINTETICOS_OPTIMOS["recursos"],
            DATOS_SINTETICOS_OPTIMOS["opciones"],
        )
        assert no_resuelto["estado"] == nombre
        assert no_resuelto["es_factible"] is False
        assert no_resuelto["es_optimo"] is False
        assert no_resuelto["asignaciones"] is None
        assert no_resuelto["coste_total"] is None
        assert no_resuelto["mejor_cota"] is None


@pytest.mark.parametrize(
    ("elementos", "recursos", "opciones", "kwargs", "exc"),
    [
        (
            [],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (
            "E1",
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            TypeError,
        ),
        (
            ["E1", "E1"],
            {"R1": 2},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (
            [" E1"],
            {"R1": 1},
            [{"elemento": " E1", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (["E1"], {}, [{"elemento": "E1", "recurso": "R1", "coste": 1}], {}, ValueError),
        (
            ["E1"],
            {"R1": -1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": True},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            TypeError,
        ),
        (
            ["E1"],
            {"R1": 1.0},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            TypeError,
        ),
        (["E1"], {"R1": 1}, [], {}, ValueError),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1"}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1, "extra": 0}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E2", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R2", "coste": 1}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [
                {"elemento": "E1", "recurso": "R1", "coste": 1},
                {"elemento": "E1", "recurso": "R1", "coste": 2},
            ],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1.5}],
            {},
            TypeError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": False}],
            {},
            TypeError,
        ),
        (
            ["E1", "E2"],
            {"R1": 2},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {"tiempo_limite_s": 0},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {"tiempo_limite_s": math.nan},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {"tiempo_limite_s": True},
            TypeError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {"num_trabajadores": 0},
            ValueError,
        ),
        (
            ["E1"],
            {"R1": 1},
            [{"elemento": "E1", "recurso": "R1", "coste": 1}],
            {"num_trabajadores": True},
            TypeError,
        ),
    ],
)
def test_rechaza_entradas_invalidas(elementos, recursos, opciones, kwargs, exc):
    with pytest.raises(exc):
        resolver_asignacion(elementos, recursos, opciones, **kwargs)
