"""Comprueba que las fichas del cigüeñal consumen los datos vigentes."""

import math

import almacen_datos as datos


def test_ficha_excentrica_coincide_con_cierre_de_tiempos():
    operations = datos.load("data/fabricacion/operaciones-estudio.json")
    operation = next(item for item in operations["operaciones"] if item["id"] == "CIG-02M")
    closure = datos.load("data/fabricacion/comprobacion-montaje-excentrico.json")
    closure = closure["cierre_areas_B_D_E_F"]["area_F_secuencia_y_tiempos"]["cuatro_munequillas_CIG_02M"]
    for key in ("residencia_premecanizado_D60_6_s_pieza", "residencia_con_acabado_D60_0_s_pieza"):
        assert math.isclose(operation["desarrollo_estudio_CIG_02M"][key], closure[key])
    assert "alternativa excluida" in operations["propuesta_geometrica_area_A"]["intervencion"]


def test_sensibilidad_d450_declara_su_profundidad_de_partida():
    process = datos.load("data/fabricacion/soluciones-procesos-posteriores.json")
    table = process["rectificado"]["d450_si_la_profundidad_termica_fuera_la_capa"]
    for row in table["filas"]:
        expected = row["profundidad_de_partida_mm"] - row["retraso_de_la_dureza_respecto_de_lo_austenizado_mm"] - 0.45
        assert math.isclose(row["d450_tras_retiro_max_mm"], expected, abs_tol=0.001)
        assert row["cumple_2mm"] == (expected >= 2.0)
