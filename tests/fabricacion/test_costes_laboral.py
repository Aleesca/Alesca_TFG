import pytest
import calcular_costes_laboral as mod


def test_total_central():
    total = mod.calcular_modelo(mod._leer_entradas())["totales_base_a0"]["central"]["total_planta"]
    assert total["p_nomina"] == 285
    assert total["coste_anual_eur"] == pytest.approx(8177552.42)
