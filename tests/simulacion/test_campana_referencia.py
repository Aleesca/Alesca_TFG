"""Ventana de 540 entradas por familia del caso de referencia."""

import math

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import (
    PIEZAS_POR_FAMILIA,
    RECURSOS_CULATA_CERRADOS,
    amarre_turnmill_continuo,
    caso_referencia,
    correr,
    fallo_centro_culata,
    flujos_por_familia,
    grupos_de,
    lanzar,
    llegadas_de,
    politica_de,
    precedencias_cumplidas,
    replicas_necesarias,
    residencia_serie_culata,
    wip_por_familia,
)
from simulacion_estocastica.escenarios import (
    HIPOTESIS_CV_CICLO_ALTA,
    HIPOTESIS_CV_CICLO_BAJA,
)
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.resultados import critico_ic95


@pytest.fixture(scope="module")
def referencia():
    caso = caso_referencia()
    llegadas = llegadas_de(caso)
    esperado = det.simular(caso["rutas"], caso["parque"], llegadas, comprobar=True)
    obtenido = lanzar(caso, politica_de(caso, "R0"), 1, comprobar=True)[0]
    return caso, esperado, obtenido


def test_la_ventana_cierra_los_lotes_cortos_y_no_los_de_campana():
    assert PIEZAS_POR_FAMILIA % 20 == 0
    assert PIEZAS_POR_FAMILIA % 4 == 0
    assert PIEZAS_POR_FAMILIA % 36 == 0
    assert PIEZAS_POR_FAMILIA % 200 != 0
    assert PIEZAS_POR_FAMILIA % 1000 != 0
    assert PIEZAS_POR_FAMILIA * 3 <= 54_000


def test_mas_de_dieciocho_mil_por_familia_no_cabe():
    caso = caso_referencia()
    assert len(llegadas_de(caso, 9000)) == 3
    with pytest.raises(ValueError):
        ejecutar(
            caso["rutas"],
            caso["parque"],
            [
                det.Llegadas(familia, 18_001, caso["intervalo_s"])
                for familia in det.FAMILIAS
            ],
        )


@pytest.mark.slow
def test_r0_repite_el_determinista_y_vacia_la_ventana(referencia):
    caso, esperado, obtenido = referencia
    assert obtenido.base.intervalos == esperado.intervalos
    assert obtenido.base.proceso_s == esperado.proceso_s
    assert obtenido.base.preparacion_s == esperado.preparacion_s
    assert obtenido.base.bloqueo_s == esperado.bloqueo_s
    assert obtenido.base.makespan_s == esperado.makespan_s
    assert obtenido.base.terminadas == dict.fromkeys(det.FAMILIAS, PIEZAS_POR_FAMILIA)
    assert obtenido.base.en_curso == 0
    assert obtenido.fallos == 0
    assert obtenido.reparacion_s == 0
    for recurso in RECURSOS_CULATA_CERRADOS:
        assert obtenido.base.segundos_por_pieza(recurso, PIEZAS_POR_FAMILIA) == (
            pytest.approx(caso["carga_modelo_s"][recurso])
        )


@pytest.mark.slow
def test_r0_conserva_precedencias_amarre_y_cestas(referencia):
    caso, _esperado, obtenido = referencia
    assert precedencias_cumplidas(obtenido, caso["rutas"])
    assert amarre_turnmill_continuo(obtenido)
    tapas = grupos_de(obtenido, "TAP", "TAP-03")
    hornos = grupos_de(obtenido, "CIG", "OP-80")
    assert len(tapas) == PIEZAS_POR_FAMILIA // 4
    assert len(hornos) == PIEZAS_POR_FAMILIA // 36
    assert all(len(piezas) == 4 for piezas in tapas.values())
    assert all(len(piezas) == 36 for piezas in hornos.values())


@pytest.mark.slow
def test_el_wip_medio_repite_la_suma_de_estancias(referencia):
    caso, _esperado, obtenido = referencia
    wip = wip_por_familia(obtenido, caso["intervalo_s"])
    flujos = flujos_por_familia(obtenido, caso["intervalo_s"])
    for familia in det.FAMILIAS:
        assert wip[familia] == pytest.approx(
            PIEZAS_POR_FAMILIA * flujos[familia] / obtenido.base.makespan_s
        )


def test_el_fallo_sale_de_la_residencia_y_de_la_carga():
    caso = caso_referencia()
    fallo = fallo_centro_culata(caso)
    assert fallo.recurso == "centro_culata"
    assert fallo.unidad == 0
    assert fallo.inicio_s == pytest.approx(residencia_serie_culata(caso))
    assert fallo.reparacion_s == pytest.approx(caso["carga_modelo_s"]["centro_culata"])
    assert fallo.inicio_s == pytest.approx(3854.874)
    assert fallo.reparacion_s == pytest.approx(2684.874)


@pytest.mark.slow
def test_s3_termina_la_ventana_y_cuenta_un_fallo():
    caso = caso_referencia()
    resultado = lanzar(caso, politica_de(caso, "S3"), 1, comprobar=True)[0]
    assert resultado.base.terminadas == dict.fromkeys(det.FAMILIAS, PIEZAS_POR_FAMILIA)
    assert resultado.base.en_curso == 0
    assert resultado.fallos == 1
    assert resultado.reparacion_s == pytest.approx(
        caso["carga_modelo_s"]["centro_culata"]
    )
    assert resultado.espera_mantenimiento_s == 0


@pytest.mark.slow
def test_una_replica_de_cada_coeficiente_conserva_las_piezas():
    caso = caso_referencia()
    for escenario, coeficiente in (
        ("S1", HIPOTESIS_CV_CICLO_BAJA),
        ("S2", HIPOTESIS_CV_CICLO_ALTA),
    ):
        politica = politica_de(caso, escenario)
        assert politica.cv_proceso == coeficiente
        assert politica.cv_preparacion == 0
        resultado = lanzar(caso, politica, 1, comprobar=True)[0]
        assert resultado.base.terminadas == dict.fromkeys(
            det.FAMILIAS, PIEZAS_POR_FAMILIA
        )
        assert resultado.base.en_curso == 0
        assert resultado.fallos == 0


@pytest.mark.slow
def test_la_campana_sembrada_mantiene_el_resultado_publicado():
    tabla = correr()
    assert tabla["replicas"] == 12
    assert tabla["familia_diseno"] == "CIG"
    assert tabla["precision_alcanzada"] is True
    assert tabla["r0"].base.makespan_s == pytest.approx(44059.85003351337, abs=0.0005)
    assert tabla["flujo_r0"] == pytest.approx(
        {
            "CUL": 4250.265353419385,
            "TAP": 1125.5988883860118,
            "CIG": 8685.242067461535,
        }
    )
    assert tabla["estimacion_s1"]["CIG"].media == pytest.approx(8778.44740858925)
    assert tabla["estimacion_s2"]["CIG"].media == pytest.approx(9332.612547343508)
    assert tabla["proporcion_s1"] == pytest.approx(
        {"CUL": 0.0, "TAP": 0.25, "CIG": 1.0 / 6.0}
    )
    assert tabla["proporcion_s2"] == pytest.approx(
        {"CUL": 0.25, "TAP": 0.0, "CIG": 1.0 / 6.0}
    )
    assert tabla["recuperacion"]["CUL"].deficit_final == 0
    assert tabla["recuperacion"]["TAP"].deficit_final == 0
    assert tabla["recuperacion"]["CIG"].deficit_final == 0
    assert tabla["recuperacion"]["CUL"].ritmo_s == pytest.approx(7200.279175623886)
    assert tabla["recuperacion"]["TAP"].ritmo_s is None
    assert tabla["recuperacion"]["CIG"].ritmo_s is None
    assert tabla["recuperacion"]["CUL"].absorcion_s == pytest.approx(9500.80883182353)
    assert tabla["recuperacion"]["TAP"].absorcion_s == pytest.approx(6625.439193088052)
    assert tabla["recuperacion"]["CIG"].absorcion_s == pytest.approx(10822.335009309269)
    assert tabla["s3"].reparacion_s == pytest.approx(2684.874)


def test_la_regla_de_replicas_respeta_el_piloto_y_el_tope():
    assert replicas_necesarias(0, 100) == 8
    assert replicas_necesarias(10, 100) == 18
    assert critico_ic95(18) * 10 / math.sqrt(18) <= 5
    assert critico_ic95(17) * 10 / math.sqrt(17) > 5
    assert replicas_necesarias(1_000_000, 1) == 128
