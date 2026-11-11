import math

from calcular_cajeras_arrastre import calcular


def test_un_diente_transmite_todo_el_par_en_radio_conservador():
    result = calcular()
    assert math.isclose(
        result["fuerza_un_diente_N"] * result["radio_minimo_contacto_mm"],
        1000 * result["par_C6_registrado_Nm"],
    )
    assert math.isclose(result["presion_media_un_diente_MPa"], 26.91075896580484)
    assert result["resistencia_diente_acreditada"] is None
    assert result["aceptacion_contacto_real"] is None


def test_holgura_de_montaje_no_se_confunde_con_cuota_de_fase():
    result = calcular()
    assert (
        result["juego_angular_entre_flancos_grados"]
        > result["cuota_ajuste_fase_grados"]
    )
    assert (
        result["holgura_tangencial_total_mm"]
        > result["arco_a_60mm_para_cuota_ajuste_mm"]
    )


def test_radio_y_volumen_no_presuponen_esquinas_vivas():
    result = calcular()
    assert result["cumple_criterio_D_no_mayor_1_5_R"]
    assert result["longitud_flanco_recto_mm"] == 14
    assert math.isclose(result["volumen_teorico_una_cajera_mm3"], 228.41150082346218)
    assert result["volumen_teorico_una_cajera_mm3"] < 20 * 8 * 1.5


def test_limites_de_estudio_mantienen_holgura_bajo_errores_indicados():
    spec = calcular()["definicion_estudio_diente"]
    assert all(
        math.isclose(actual, expected)
        for actual, expected in zip(
            spec["holgura_total_maestro_min_max_mm"], [0.04, 0.08], strict=True
        )
    )
    assert math.isclose(spec["holgura_minima_flanco_de_otro_diente_mm"], 0.125)
    assert math.isclose(spec["holgura_fondo_minima_mm"], 0.20)
