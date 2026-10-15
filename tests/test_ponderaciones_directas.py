"""Conservación de la importancia recibida al cambiar de jerarquía."""

import runpy
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
calcular = runpy.run_path(
    str(REPO / "scripts/calcular_ponderaciones_emplazamiento.py")
)["calcular"]


def test_priorities_are_allocated_once_and_unknowns_keep_their_weight():
    texto = (REPO / "data/emplazamiento/mis_valoraciones.md").read_text(
        encoding="utf-8-sig"
    )
    result = calcular(texto)
    assert result["suma_valoraciones"] == 10
    assert result["masa_admisibilidad"] == pytest.approx(0.01942)
    assert sum(result["pesos_indicadores"].values()) == pytest.approx(1)
    assert result["pesos_indicadores"]["L-01"] == pytest.approx(1.4078 / 9.8058)
    assert result["pesos_indicadores"]["E-01"] == pytest.approx(4.2718 / 9.8058)
    assert len(result["correspondencia"]) == 15
    with pytest.raises(ValueError, match="duplicada"):
        calcular(texto + "\nDemanda local\t0.9709\n")
    with pytest.raises(ValueError, match="quince"):
        calcular(texto.replace("Demanda local\t0.9709", "Otro factor\t0.9709"))
