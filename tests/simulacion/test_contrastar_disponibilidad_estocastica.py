"""Parque estático al 99,6 % y escenarios de disponibilidad técnica."""

import pytest

import contrastar_disponibilidad_estocastica as cde
from simulacion_determinista import simulacion_determinista as det


def test_parque_estatico_996_conserva_manuales_y_reduce_equipos():
    caso = det.construir_referencia()
    p_996 = cde.parque_estatico_maquinas(caso, 0.996)
    for rec in cde.RECURSOS_MANUALES:
        assert p_996[rec] == caso["parque"][rec]
    assert sum(p_996.values()) < sum(caso["parque"].values())
    assert p_996["centro_culata"] == 41


def test_escenarios_disponibilidad_son_fuente_unica_con_reparacion_lognormal():
    ids = tuple(e["id"] for e in cde.ESCENARIOS_DISPONIBILIDAD)
    assert ids == ("R0_nominal", "A996_base", "A996_largas", "A980_ZF")

    base = cde.escenario_disponibilidad("A996_base")
    largas = cde.escenario_disponibilidad("A996_largas")
    peor = cde.escenario_disponibilidad("A980_ZF")
    assert base["mttf_op_s"] == pytest.approx(186.75 * 3600)
    assert (base["mttr_s"], base["sigma_reparacion"]) == (2700.0, 0.95)
    assert largas["mttf_op_s"] == pytest.approx(996.0 * 3600)
    assert (largas["mttr_s"], largas["sigma_reparacion"]) == (14400.0, 1.0)
    assert peor["mttf_op_s"] == pytest.approx(196.0 * 3600)
    assert (peor["mttr_s"], peor["sigma_reparacion"]) == (14400.0, 1.0)

    pol = cde._politica_disponibilidad({"m": 1, "recepcion": 1}, base)
    assert set(pol.leyes_por_recurso) == {"m"}
    assert pol.leyes_por_recurso["m"].sigma_reparacion == 0.95

    with pytest.raises(KeyError):
        cde.escenario_disponibilidad("A950_estres")
