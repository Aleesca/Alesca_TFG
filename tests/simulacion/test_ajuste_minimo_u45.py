"""Criterio de riesgo, conciliación del corte y palancas del ajuste mínimo."""

import pytest

from dimensionar_ajuste_minimo_u45 import (
    ESPECIFICACIONES,
    HORAS_REJILLA,
    criterio_riesgo,
    evaluar,
    horas_de_presencia,
    palancas,
    probabilidad_insuficiente,
    resumir_familia,
)

FAMILIAS = ("CUL", "TAP", "CIG")


@pytest.fixture(scope="module")
def criterio():
    return criterio_riesgo()


def test_presupuesto_de_plazo_no_consume_de_nuevo_el_cinco_por_ciento(criterio):
    assert criterio["riesgo_conjunto_acotado"] <= criterio["alpha_total"]
    # Sin reserva de plazo se recuperan los cupos del programa vigente.
    assert criterio["cupos_sin_reserva_de_plazo"] == {
        "CUL": 303461,
        "TAP": 303461,
        "CIG": 303768,
    }
    for f, cupo in criterio["cupos_liberadas"].items():
        alpha = criterio["alpha_rechazo_por_familia"]
        assert probabilidad_insuficiente(f, cupo, criterio["p_U"]) <= alpha
        assert probabilidad_insuficiente(f, cupo - 1, criterio["p_U"]) > alpha


def test_vaciado_de_agosto_cuenta_como_presencia_y_el_cierre_no():
    pausa = (100 * 3600.0, 604 * 3600.0)
    assert horas_de_presencia(99 * 3600.0, pausa, 4.0) == 99
    assert horas_de_presencia(102 * 3600.0, pausa, 4.0) == 102
    assert horas_de_presencia(604 * 3600.0, pausa, 4.0) == 104


def test_retraso_de_flujo_no_incluye_el_cierre():
    pausa = (20.0, 20.0 + 504 * 3600.0)
    reapertura = pausa[1]
    fila = resumir_familia(
        [15.0, 25.0, reapertura + 15.0, reapertura + 25.0], 10.0, pausa, 5 / 3600, 4
    )
    assert fila["retraso_flujo_h"]["max"] == pytest.approx(15 / 3600)
    assert fila["h_liberacion_cupo"] == pytest.approx(50 / 3600)


def _trayectoria(criterio, *, en_curso, sin_admitir):
    """Trayectoria sintética con el mismo estado en toda la rejilla horaria."""
    familias = {}
    for f in FAMILIAS:
        cupo = criterio["cupos_liberadas"][f]
        entradas = cupo - sin_admitir
        familias[f] = {
            "entradas_admitidas": cupo,
            "entradas_hasta_h": [entradas] * len(HORAS_REJILLA),
            "liberadas_hasta_h": [entradas - en_curso] * len(HORAS_REJILLA),
            "h_ultima_entrada": 5630.0,
            "h_liberacion_cupo": 5645.0,
            "retraso_flujo_h": {"plazo": 4.0, "max": 5.0},
        }
    return {"alternativa": "A", "mantenimiento": "A980_ZF", "familias": familias}


def test_corte_con_trabajo_en_curso_no_acredita_la_entrega(criterio):
    res = evaluar(
        _trayectoria(criterio, en_curso=200, sin_admitir=30), 5640.0, criterio
    )
    cig = res["por_familia"]["CIG"]
    assert cig["entradas"] == cig["liberadas_en_plazo"] + cig["en_curso_al_corte"]
    assert cig["deficit_liberadas"] == 230
    assert not res["cupo_completo"]
    assert res["probabilidad_conjunta_minima"] is None


def test_vaciado_ciclico_resuelve_solo_el_trabajo_en_curso(criterio):
    res = palancas(_trayectoria(criterio, en_curso=200, sin_admitir=30), criterio)
    cig = res["palanca_1_vaciado_ciclico"]["CIG"]
    assert cig["resuelve_en_curso_pz"] == 200
    assert cig["deficit_residual_pz"] == 30
    # Se libera a las 5.645 h: cinco horas sobre el año ocupan un turno.
    assert res["palanca_2_horas"]["turnos_adicionales"] == 1


def test_resultado_publicado_concilia_y_la_minima_entrega(criterio):
    import almacen_datos as datos
    from dimensionar_ajuste_minimo_u45 import DESTINO

    informe = datos.load(DESTINO)
    assert set(informe["des_anual"]) == {f"{a}_{m}" for a, m in ESPECIFICACIONES}
    minima = informe["seleccion"]["minima"]
    trayectoria = informe["des_anual"][
        f"{minima['alternativa']}_{minima['mantenimiento']}"
    ]
    res = evaluar(trayectoria, minima["horas"], criterio)
    assert res["cupo_completo"]
    assert res["probabilidad_conjunta_minima"] >= 0.95
    for fila in res["por_familia"].values():
        assert fila["entradas"] == (
            fila["liberadas_en_plazo"] + fila["en_curso_al_corte"]
        )
