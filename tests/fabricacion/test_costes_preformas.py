import pytest

import calcular_costes_preformas as preformas


@pytest.mark.parametrize("familia", ["culata", "tapa_culata", "ciguenal"])
def test_sensibilidad_del_metal_no_revaloriza_la_transformacion(familia):
    coste = preformas.estimar(familia, 10, [2, 3], 1, 1, 1000, 990)
    base = coste["base"]
    banda = coste["sensibilidad"]["metal_y_rendimiento"]
    assert coste["min"]["eur_ano"] <= banda["min"]["eur_ano"] < base["eur_ano"]
    assert base["eur_ano"] < banda["max"]["eur_ano"] <= coste["max"]["eur_ano"]
    for extremo in banda.values():
        for concepto, valor in base["desglose_eur_preforma"].items():
            if concepto != "metal_exw":
                assert extremo["desglose_eur_preforma"][concepto] == valor
