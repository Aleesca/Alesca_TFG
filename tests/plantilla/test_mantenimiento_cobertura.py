import pytest

from simular_cobertura_turno_u45 import (
    HORAS_ANUALES,
    TURNO_S,
    _pausas_anuales_3_tecnicos_h,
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
    assert all(a[1] <= b[0] for a, b in zip(bloques, bloques[1:]))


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
        fallos_dos, 0.0, 1.0, "preventivo_compartido", 4.0 * 3600.0, 100.0,
        modo_pausas="10_20_10",
    )
    continua = _simular_misma_cola_especialidades(
        fallos_dos, 0.0, 1.0, "preventivo_compartido", 4.0 * 3600.0, 100.0,
        modo_pausas="continua",
    )
    assert pausa_sin_rel["espera_media_correctivo_min"] == pytest.approx(5.0)
    assert continua["espera_media_correctivo_min"] == 0.0
    assert pausa_sin_rel["fallos_atendidos"] == 2
    assert continua["fallos_atendidos"] == 2
