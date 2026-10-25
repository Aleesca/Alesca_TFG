"""Pares, consistencia y proteccion de la propuesta frente a datos incompletos."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from ponderacion_ahp import ponderar, resolver_matriz

ROOT = Path(__file__).resolve().parents[1]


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


def test_no_acepta_pares_ausentes_repetidos_ni_preferencias_sin_motivo():
    for p in (pares([1, 1, 1])[:2], pares([1, 1, 1]) * 2):
        with pytest.raises(ValueError):
            resolver_matriz(["A", "B", "C"], p)
    p = pares([1, 1, 1])
    p[0]["justificacion"] = ""
    with pytest.raises(ValueError, match="justificacion"):
        resolver_matriz(["A", "B", "C"], p)
    with pytest.raises(ValueError, match="escala"):
        resolver_matriz(["A", "B", "C"], pares([1.5, 1, 1]))


def test_jerarquia_conserva_criterios_y_reduce_prioridad_demanda():
    config = json.loads(
        (ROOT / "data/emplazamiento/juicios-ahp.json").read_text(encoding="utf-8")
    )
    r = ponderar(config)
    assert len(r["pesos"]) == 15
    assert sum(r["pesos"].values()) == pytest.approx(1)
    assert 0 < r["pesos"]["Demanda local"] < 0.09709
    assert all(m["CR"] <= 0.1 for m in r["matrices_locales"].values())
    bad = deepcopy(config)
    bad["grupos"][1]["criterios"][0] = bad["grupos"][0]["criterios"][0]
    with pytest.raises(ValueError):
        ponderar(bad)
