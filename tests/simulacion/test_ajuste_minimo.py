"""Criterio de riesgo, corte a 5.640 h y elección del refuerzo."""

import pytest

from dimensionar_ajuste_minimo import (
    ESPECIFICACIONES,
    REPARTOS_MEC,
    SEMILLAS,
    clave_de,
    criterio_riesgo,
    evaluar,
    horas_de_presencia,
    probabilidad_insuficiente,
    resumir_familia,
    seleccionar,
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
    llegadas = [0.0, 10.0, reapertura, reapertura + 10.0]
    fines = [15.0, 25.0, reapertura + 15.0, reapertura + 25.0]
    fila = resumir_familia(list(zip(range(4), llegadas, fines, strict=True)), pausa, 5 / 3600, 4)
    assert fila["retraso_flujo_h"]["max"] == pytest.approx(15 / 3600)
    assert fila["h_liberacion_cupo"] == pytest.approx(50 / 3600)


def _trayectoria(
    criterio, *, en_curso=0, sin_admitir=0, cadencia=54.0, mant="cov3", **caso
):
    """Trayectoria sintética con su estado al corte de 5.640 h."""
    familias = {}
    for f in FAMILIAS:
        cupo = criterio["cupos_liberadas"][f]
        entradas = cupo - sin_admitir
        familias[f] = {
            "entradas_admitidas": cupo,
            "entradas_hasta_corte": entradas,
            "liberadas_hasta_corte": entradas - en_curso,
            "h_ultima_entrada": 5630.0,
            "h_liberacion_cupo": 5645.0 if en_curso or sin_admitir else 5636.0,
            "retraso_flujo_h": {"plazo": 4.0, "max": 5.0},
        }
    return {
        "cadencia_pz_h": cadencia,
        "mantenimiento": mant,
        "reparto_mec": caso.get("reparto", REPARTOS_MEC[0]),
        "semilla": caso.get("semilla", SEMILLAS[0]),
        "familias": familias,
    }


def test_corte_con_trabajo_en_curso_no_acredita_la_entrega(criterio):
    res = evaluar(_trayectoria(criterio, en_curso=200, sin_admitir=30), criterio)
    cig = res["por_familia"]["CIG"]
    assert cig["deficit_liberadas"] == 230
    assert not res["cupo_completo"]
    assert res["probabilidad_conjunta_objetivo"] is None
    # Reponer las existencias resuelve las 200 en curso, no las 30 sin admitir.
    assert cig["deficit_con_existencias_repuestas"] == 30


def test_se_elige_el_menor_refuerzo_que_cumple_en_todas_las_replicas(criterio):
    casos = [(r, s) for r in REPARTOS_MEC for s in SEMILLAS]
    alternativas = (
        # Sin refuerzo, pero falla en un caso: no es elegible.
        (54.0, "cov3", casos, casos[-1]),
        # Sin técnicos añadidos aunque corra más que la siguiente.
        (54.2, "cov3", casos, None),
        (54.0, "cov4", casos, None),
        # Cumple, pero le faltan réplicas.
        (54.1, "cov3", casos[:1], None),
    )
    trayectorias = {}
    for cadencia, mant, probados, falla in alternativas:
        for reparto, semilla in probados:
            trayectorias[cadencia, mant, reparto, semilla] = _trayectoria(
                criterio,
                en_curso=1 if (reparto, semilla) == falla else 0,
                cadencia=cadencia,
                mant=mant,
                reparto=reparto,
                semilla=semilla,
            )
    elegida = seleccionar(trayectorias, criterio)["equilibrada"]
    assert (elegida["cadencia_pz_h"], elegida["mantenimiento"]) == (54.2, "cov3")


def test_resultado_publicado_entrega_con_el_preventivo_completo(criterio):
    import almacen_datos as datos
    from dimensionar_ajuste_minimo import DESTINO
    from simulador.planta import MANTENIMIENTOS

    informe = datos.load(DESTINO)
    assert set(informe["des_anual"]) == {clave_de(e) for e in ESPECIFICACIONES}
    previsto = informe["ventanas_sin_produccion"]["preventivo_trasladable_h"]
    for t in informe["des_anual"].values():
        trasladado = MANTENIMIENTOS[t["mantenimiento"]]["preventivo_trasladado"]
        assert t["preventivo_ejecutado_h"] == pytest.approx(
            0.0 if trasladado else previsto, abs=0.5
        )
    elegida = informe["seleccion"]["equilibrada"]
    for caso in elegida["casos"]:
        clave = clave_de(
            (
                elegida["cadencia_pz_h"],
                elegida["mantenimiento"],
                caso["reparto_mec"],
                caso["semilla"],
            )
        )
        res = evaluar(informe["des_anual"][clave], criterio)
        assert res["cumple"]
        assert res["probabilidad_conjunta_objetivo"] >= 0.95
