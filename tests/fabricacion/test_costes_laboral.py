import pytest
import calcular_costes_laboral as mod


def test_total_central():
    total = mod.calcular_modelo(mod._leer_entradas())["totales_base_a0"]["central"]["total_planta"]
    assert total["p_nomina"] == 289
    assert total["coste_anual_eur"] == pytest.approx(8291395.14)
