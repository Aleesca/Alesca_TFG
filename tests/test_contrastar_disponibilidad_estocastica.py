"""Pruebas del contraste estocástico de disponibilidad en reloj nominal."""

from __future__ import annotations

import pytest

import contrastar_disponibilidad_estocastica as cde
from simulacion_estocastica.campana import caso_referencia


def test_takt_nominal_entradas_sin_doble_descuento():
    assert cde.TAKT_NOMINAL_ENTRADAS_S == pytest.approx(5640 * 3600 / 303461)
    assert cde.TAKT_NOMINAL_ENTRADAS_S > 66.9


def test_recursos_manuales_incluye_siete_puestos_sin_averia_cnc():
    assert "metrologia_culata" in cde.RECURSOS_MANUALES
    assert len(cde.RECURSOS_MANUALES) == 7


def test_parque_estatico_996_conserva_manuales_y_reduce_equipos():
    caso = caso_referencia()
    p_base = caso["parque"]
    p_996 = cde.parque_estatico_maquinas(caso, 0.996)
    for rec in cde.RECURSOS_MANUALES:
        assert p_996[rec] == p_base[rec]
    assert sum(p_996.values()) < sum(p_base.values())
    assert p_996["centro_culata"] == 41
    assert p_996["lavadora_culata"] == 4
    assert p_996["metrologia_culata"] == 12


def test_rutas_y_parques_comerciales_dedicados():
    caso = caso_referencia()
    rutas_com = cde.rutas_comerciales_dedicadas(caso)
    recursos_cul = [paso.recurso for paso in rutas_com["CUL"]]
    assert recursos_cul[1:4] == ["CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"]
    assert rutas_com["TAP"][1].suboperaciones[0].proceso_s == pytest.approx(310.072)

    parques = cde.parques_comerciales_dedicados(caso)
    totales_esperados = {
        "U50_historico": 125,
        "U45_COM": 116,
        "U45_COM_OP20_2": 117,
        "U45_COM_TAP01_6": 117,
        "U44_COM_CULA_18": 115,
        "U42_compacto": 113,
    }
    assert {k: sum(v.values()) for k, v in parques.items()} == totales_esperados
    assert parques["U45_COM"]["metrologia_culata"] == 12
    assert parques["U45_COM"]["centro_tapa"] == 5
    assert parques["U45_COM"]["torno_pistas_OP20"] == 1


def test_escenarios_definen_base_996_zf_980_y_estres_950():
    por_id = {e["id"]: e for e in cde.ESCENARIOS_DISPONIBILIDAD}
    assert por_id["A996_base"]["disponibilidad_objetivo"] == pytest.approx(0.996)
    assert por_id["A980_ZF"]["disponibilidad_objetivo"] == pytest.approx(0.980)
    assert por_id["A950_estres"]["disponibilidad_objetivo"] == pytest.approx(0.950)
    for esc_id in ("A996_base", "A980_ZF", "A950_estres"):
        esc = por_id[esc_id]
        a_teorica = esc["mttf_op_s"] / (esc["mttf_op_s"] + esc["mttr_s"])
        assert a_teorica == pytest.approx(esc["disponibilidad_objetivo"])
