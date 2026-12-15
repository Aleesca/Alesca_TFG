from simular_cobertura_turno_u45 import (
    HORAS_ANUALES,
    _simular_misma_cola_especialidades,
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
