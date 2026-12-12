import pytest

import calcular_costes_mantenimiento as mantenimiento


def test_preventivo_completo_y_subtotal_del_parque_valorado():
    for escenario in mantenimiento.calcular()["escenarios"].values():
        partidas = escenario["partidas"]
        horas = partidas["preventivo_externo"]["lineas"]
        assert sum(linea["cantidad_anual"] for linea in horas.values()) == 4844
        diferencia = escenario["eur_ano"] - escenario["solo_equipos_con_capex_eur_ano"]
        assert diferencia == pytest.approx(horas["sin_capex"]["eur_ano"] + partidas["lavado"]["eur_ano"])
        assert partidas["repuestos"]["lineas"]["aceite_hrt450_l"]["unidades"] == 37
        assert partidas["portaherramientas"]["lineas"]["bot"]["unidades"] == 3
