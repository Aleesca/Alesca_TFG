import pytest
import calcular_costes_emplazamiento_nave as mod


def test_capex_planta_central():
    total = mod.calcular_modelo(mod._leer_entradas())["totales_planta_base"]["central"]["capex_eur"]["total_planta"]
    assert total == pytest.approx(20710817.55)
