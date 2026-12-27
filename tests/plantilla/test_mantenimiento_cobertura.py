from itertools import pairwise

import pytest

from simular_cobertura_turno import (
    HORAS_ANUALES,
    TURNO_S,
    _pausas_anuales_3_tecnicos_h,
    _simular_mantenimiento_anual,
    _simular_misma_cola_especialidades,
    _ventanas_pausa_mantenimiento,
)


def test_apoyo_externo_limita_la_espera_sin_perder_fallos_ni_preventivo():
    # Cuatro averías mecánicas a la vez, de 10 h: solo hay mecánico y polivalente.
    fallos = [(0.0, 36_000.0, 0.0)] * 4
    res = _simular_misma_cola_especialidades(
        fallos, 705.0, 1.0, "preventivo_compartido", HORAS_ANUALES * 3600, 100.0, 1800.0
    )

    assert res["intervenciones_externas"] == 2
    assert res["espera_p95_correctivo_min"] <= 30
    assert res["fallos_atendidos"] == 4
    assert res["preventivo_ejecutado_h"] + res["preventivo_diferido_h"] == 705.0


def test_ventanas_10_20_10_caben_para_6_tecnicos_sin_solapes():
    servs = [("mec", 0), ("elec", 0)] + [("poli", i) for i in range(4)]
    ventanas = _ventanas_pausa_mantenimiento(servs, "10_20_10")
    bloques = []
    for sv in servs:
        assert sum(fin - ini for ini, fin in ventanas[sv]) == pytest.approx(2400.0)
        for ini, fin in ventanas[sv]:
            assert 40 * 60 <= ini < fin <= TURNO_S - 40 * 60
            bloques.append((ini, fin))
    bloques.sort()
    assert all(a[1] <= b[0] for a, b in pairwise(bloques))


def test_cobertura_continua_atiende_en_franja_de_pausa_y_no_descuenta_horas():
    assert _pausas_anuales_3_tecnicos_h(705, "continua") == 0.0
    assert _pausas_anuales_3_tecnicos_h(705, "10_20_10") == pytest.approx(1410.0)
    assert _pausas_anuales_3_tecnicos_h(705, "20min") == pytest.approx(705.0)
    with pytest.raises(ValueError, match="modo_pausas"):
        _pausas_anuales_3_tecnicos_h(705, "invalido")

    # Dos fallos mecánicos simultáneos al inicio de la pausa de mec (t = 2 h):
    # con 1+1+1, poli toma uno y el otro espera 10 min sin relevistas frente a 0 con cobertura continua.
    fallos_dos = [(2.0 * 3600.0, 600.0, 0.0), (2.0 * 3600.0, 600.0, 0.0)]
    pausa_sin_rel = _simular_misma_cola_especialidades(
        fallos_dos,
        0.0,
        1.0,
        "preventivo_compartido",
        4.0 * 3600.0,
        100.0,
        modo_pausas="10_20_10",
    )
    continua = _simular_misma_cola_especialidades(
        fallos_dos,
        0.0,
        1.0,
        "preventivo_compartido",
        4.0 * 3600.0,
        100.0,
        modo_pausas="continua",
    )
    assert pausa_sin_rel["espera_media_correctivo_min"] == pytest.approx(5.0)
    assert continua["espera_media_correctivo_min"] == 0.0
    assert pausa_sin_rel["fallos_atendidos"] == 2
    assert continua["fallos_atendidos"] == 2


def _utilizacion_media(modo):
    # Cola siempre llena (3 llegadas/h de 2 h con 3 técnicos): solo las pausas dejan libre a un técnico.
    dias = 30
    fallos = [(k * 1200.0, 7200.0, 0.1 if k % 2 else 0.9) for k in range(dias * 72)]
    r = _simular_misma_cola_especialidades(
        fallos, 0.0, 0.5, "preventivo_compartido", dias * 86400.0, 100.0, modo_pausas=modo
    )
    return (
        r["utilizacion_mecanico_pct"]
        + r["utilizacion_electrico_pct"]
        + r["utilizacion_polivalente_pct"]
    ) / 3


def test_una_averia_que_cubre_la_franja_de_pausa_no_absorbe_el_descanso():
    # Sin relevistas cada técnico pierde sus 40 min por turno (91,7 % de 480 min) aunque la pausa
    # llegue en plena reparación; si se absorbiera, la utilización saturada se acercaría al 100 %.
    assert _utilizacion_media("continua") > 99.0
    assert _utilizacion_media("10_20_10") == pytest.approx(100 * (480 - 40) / 480, abs=0.4)


def test_mantenimiento_anual_lee_escenarios_disponibilidad_con_viaje_integrado():
    plan_prev = {
        "horas_lv_anuales": 1000.0,
        "horas_fuera_turno_anuales": 500.0,
        "horas_totales_anuales": 1500.0,
    }
    res = _simular_mantenimiento_anual({"torno_pistas_OP20": 79}, 192.5, plan_prev)
    techo = res["conciliacion_y_refuerzo_disponibilidad"]["techo_matematico_a980"]
    assert techo["mttf_op_h"] == pytest.approx(196.0)
    assert techo["mttr_entrada_min"] == pytest.approx(240.0)
    assert techo["techo_teorico_con_desp_pct"] == pytest.approx(98.0)
    assert res["escenarios"]["A996_base"]["disponibilidad_entrada_pct"] == pytest.approx(99.6)
    assert res["escenarios"]["A980_ZF"]["disponibilidad_entrada_pct"] == pytest.approx(98.0)
