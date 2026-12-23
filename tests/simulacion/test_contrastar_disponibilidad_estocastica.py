"""Parque estático al 99,6 %: los puestos manuales no se descuentan."""

import contrastar_disponibilidad_estocastica as cde
from simulacion_determinista import simulacion_determinista as det


def test_parque_estatico_996_conserva_manuales_y_reduce_equipos():
    caso = det.construir_referencia()
    p_996 = cde.parque_estatico_maquinas(caso, 0.996)
    for rec in cde.RECURSOS_MANUALES:
        assert p_996[rec] == caso["parque"][rec]
    assert sum(p_996.values()) < sum(caso["parque"].values())
    assert p_996["centro_culata"] == 41
