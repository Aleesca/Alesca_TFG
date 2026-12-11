"""Pares, consistencia y proteccion de la propuesta frente a datos incompletos."""

from pathlib import Path

import pytest

from ponderacion_ahp import resolver_matriz

ROOT = Path(__file__).resolve().parents[2]


def pares(valores):
    return [
        {"izquierda": a, "derecha": b, "valor": v, "justificacion": "Caso artificial"}
        for (a, b), v in zip((("A", "B"), ("A", "C"), ("B", "C")), valores, strict=True)
    ]


def test_perron_de_razones_consistentes_y_reciprocidad():
    r = resolver_matriz(["A", "B", "C"], pares([2, 4, 2]))
    assert list(r["prioridades"].values()) == pytest.approx([4 / 7, 2 / 7, 1 / 7])
    assert r["lambda_max"] == pytest.approx(3)
    assert r["CR"] == pytest.approx(0, abs=1e-12)
    assert r["matriz"][2][0] == 1 / 4


def test_inconsistencia_no_se_repara_silenciosamente():
    with pytest.raises(ValueError, match="inconsistente"):
        resolver_matriz(["A", "B", "C"], pares([9, 1 / 9, 9]))
