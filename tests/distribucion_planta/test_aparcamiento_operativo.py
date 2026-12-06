"""Verifica la demanda operativa de aparcamiento, plazas PMR y trazado en U-45."""

import pytest

import almacen_datos as datos
from calcular_aparcamiento_operativo import DESTINO, calcular


def test_aparcamiento_operativo_u45_concilia_y_mantiene_caja():
    res = calcular()
    assert datos.load(DESTINO) == res
    assert res["cambia_caja_exterior_u45"] is False

    op = res["escenarios_demanda"]["operativo_base"]
    assert op["plantilla_taller_por_turno"] == 101
    assert op["reparto_modal_alpha"] == pytest.approx(0.85)
    assert op["plazas_totales_requeridas"] == 228
    assert op["plazas_pmr_segun_criterio_proyecto"] == 7

    op100 = res["escenarios_demanda"]["operativo_conservador_alpha_100"]
    assert op100["plazas_totales_requeridas"] == 264
    assert op100["plazas_pmr_segun_criterio_proyecto"] == 8

    geo = res["geometria_en_plano_banda_sur_u45"]
    assert geo["plazas_totales_trazadas"] == 274
    assert geo["plazas_pmr_trazadas"] == 9
    assert geo["plazas_estandar_trazadas"] == 265
    assert geo["zonas_transferencia_fila_1"] == 5
    assert geo["ancho_modulos_pmr_fila_1_m"] == pytest.approx(27.30)
    assert geo["superficie_bruta_banda_m2"] == pytest.approx(8492.0)
    assert geo["margen_sobre_demanda_operativa_plazas"] == 46
    assert geo["margen_sobre_alpha_100_plazas"] == 10

    caja = res["efecto_sobre_caja_parcela"]
    assert caja["caja_base_u45_m2"] == pytest.approx(44151.2)
    assert caja["caja_sensibilidad_u45_m2"] == pytest.approx(46652.8)
