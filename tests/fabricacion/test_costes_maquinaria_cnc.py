import pytest
import calcular_costes_maquinaria_cnc as mod


def test_capex_cnc_base():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo["totales_base"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(7304745.0)
