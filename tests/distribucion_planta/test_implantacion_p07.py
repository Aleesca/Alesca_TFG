"""Regresiones de capacidad y convivencia en la ampliación de plantilla."""

import comprobar_trafico_p07 as trafico
import contrastar_presencia_p07 as presencia
import redistribuir_sup08_p07 as superficies


def test_una_ducha_ocupada_retrasa_la_salida_y_retiene_en_vestuario():
    libre = presencia.cola_duchas(2, (0,), 0, capacidad=2)
    cola = presencia.cola_duchas(2, (0,), 0, capacidad=1)
    assert libre["espera_max_min"] == 0
    assert cola["max_personas_esperando_vestuario"] == 1
    assert cola["ultima_salida_min"] > libre["ultima_salida_min"]


def test_escalonar_no_resuelve_la_falta_de_taquillas_ni_el_reparto_sanitario():
    caso = superficies.calcular()["casos"]["10"]["tripulado_3_residuales_4_almacen"]
    assert caso["taquillas"]["margen"] < 0
    relevo = caso["relevo"]
    assert relevo["coincidencia"]["variantes"]["incremental"]["margen_total_m2"] < 0
    ocho = relevo["ocho_grupos"]["variantes"]
    assert ocho["incremental"]["margen_total_m2"] > 0
    assert ocho["incremental"]["reasignacion_minima_m2"] > 0
    # Al contar toda la huella de taquillas, ocho grupos tampoco caben en la superficie actual.
    assert ocho["completa"]["ampliacion_minima_m2"] > 0


def test_la_retirada_manual_comparte_el_fondo_de_saco_con_las_dos_familias():
    flujos = trafico.calcular()["tramos"]["TRUNK-DIV-W"]["flujos"]
    assert "W-02" in flujos["Manual"]
    assert "L-01" in flujos["Al"]
    assert "L-03A" in flujos["Fe"]
