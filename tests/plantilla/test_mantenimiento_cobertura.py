import almacen_datos as datos
from simular_cobertura_turno_u45 import (
    DESTINO,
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


def test_refuerzo_mantenimiento_y_conciliacion_calendario():
    mant = datos.load(DESTINO, pointer="/mantenimiento/conciliacion_y_refuerzo_disponibilidad")
    conc = mant["conciliacion_calendario_y_cargas"]
    assert conc["preventivo_interno_lv_h"] == 4148.5
    assert conc["preventivo_fuera_turno_bloque_4_4_h"] == 4844.0
    assert conc["preventivo_total_104_activos_h"] == 8992.5

    ref = mant["refuerzo_para_98pct"]
    assert ref["refuerzo_5_tecnicos_1_1_3_prev_fuera_turno"]["con_mttr_45m_incluye_desp_pct"][
        "alcanza_98pct_en_todos_repartos"
    ]
    assert ref["refuerzo_6_tecnicos_1_1_4_prev_interno"]["con_mttr_45m_incluye_desp_pct"][
        "alcanza_98pct_en_todos_repartos"
    ]
