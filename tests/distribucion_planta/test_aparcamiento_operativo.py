"""Verifica la conciliación e invariantes del aparcamiento operativo en U-45."""

import almacen_datos as datos
from calcular_aparcamiento_operativo import DESTINO, calcular


def test_aparcamiento_operativo_u45_concilia_y_mantiene_caja():
    res = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), res)
    assert res["cambia_caja_exterior_u45"] is False

    op = res["escenarios_demanda"]["operativo_base"]
    op100 = res["escenarios_demanda"]["operativo_conservador_alpha_100"]
    assert op100["plazas_totales_requeridas"] >= op["plazas_totales_requeridas"] > 0
    assert (
        op100["plazas_pmr_segun_criterio_proyecto"]
        >= op["plazas_pmr_segun_criterio_proyecto"]
        > 0
    )

    geo = res["geometria_en_plano_banda_sur_u45"]
    assert (
        geo["plazas_totales_trazadas"]
        == geo["plazas_pmr_trazadas"] + geo["plazas_estandar_trazadas"]
    )
    assert geo["plazas_totales_trazadas"] >= op100["plazas_totales_requeridas"]
    assert geo["plazas_pmr_trazadas"] >= op100["plazas_pmr_segun_criterio_proyecto"]
    assert (
        geo["margen_sobre_demanda_operativa_plazas"]
        == geo["plazas_totales_trazadas"] - op["plazas_totales_requeridas"]
    )
    assert (
        geo["margen_sobre_alpha_100_plazas"]
        == geo["plazas_totales_trazadas"] - op100["plazas_totales_requeridas"]
    )

    caja = res["efecto_sobre_caja_parcela"]
    assert caja["caja_sensibilidad_u45_m2"] > caja["caja_base_u45_m2"] > 0
