"""Contrasta cobertura y servicios sin convertir escenarios en plantilla."""

import pytest

from dimensionar_cobertura import calcular_cobertura, comprobar_traza


@pytest.fixture(scope="module")
def cobertura():
    return calcular_cobertura()


def test_cobertura_reproduce_flujo_y_no_libera_nomina(cobertura):
    contraste = cobertura["contraste"]
    assert contraste["terminadas"] == dict.fromkeys(("CUL", "TAP", "CIG"), 540)
    assert contraste["en_curso"] == 0
    assert contraste["fin_con_personal_s"] == pytest.approx(
        contraste["fin_referencia_s"], rel=0, abs=1e-8
    )
    assert contraste["espera_personal_s"] == 0
    entrada = cobertura["plantilla_entrada"]
    assert entrada["lista_para_motor_determinista_personal"]
    assert entrada["lista_para_motor_estocastico_con_personal"]
    assert entrada["personas_simultaneas_reservadas"] == sum(
        r["personas"] for r in entrada["recursos"]
    )
    assert cobertura["nomina"]["personas"] is None


def test_mantenimiento_solo_resuelve_los_eventos_ensayados(cobertura):
    simple, doble = cobertura["mantenimiento"]["escenarios"]
    assert simple["minimo_cero_espera_en_escenario"] == 1
    assert doble["minimo_cero_espera_en_escenario"] == 2
    uno, dos = doble["casos"]
    assert uno["espera_mantenimiento_s"] == pytest.approx(
        dos["reparacion_activa_s"] / 2
    )
    assert dos["espera_mantenimiento_s"] == 0
    assert uno["reparacion_activa_s"] == dos["reparacion_activa_s"]
    assert cobertura["mantenimiento"]["dotacion_industrial"] is None


def test_transporte_conserva_demanda_y_no_adopta_flota(cobertura):
    transporte = cobertura["transporte"]
    casos = transporte["casos"]
    # 21 enlaces, 540 piezas de cada familia en grupos hipotéticos de cuatro.
    assert {c["misiones"] for c in casos} == {21 * 540 // 4}
    assert [c["reserva_conductor_h"] for c in casos] == pytest.approx(
        [21 * 540 / 4 * s / 3600 for s in (30, 60, 120)]
    )
    picos = [c["pico_medios_y_conductores_sin_espera"] for c in casos]
    assert picos == sorted(picos)
    assert transporte["dotacion_adoptada"] is None
    assert "scripts/simulacion/simulacion_estocastica/personal.py" in cobertura["fuentes_sha256"]


def test_comprobacion_detecta_persona_duplicada():
    with pytest.raises(AssertionError, match="simultanea"):
        comprobar_traza(
            [
                {"recurso": "R", "persona": 0, "inicio_s": 0, "fin_s": 10},
                {"recurso": "R", "persona": 0, "inicio_s": 5, "fin_s": 15},
            ]
        )


@pytest.mark.parametrize("piezas", [None, True, 0, 179, 180, 181, 9000, 9001])
def test_rechaza_ventanas_que_no_cierran_lotes(piezas):
    with pytest.raises(ValueError, match="ventana"):
        calcular_cobertura(piezas)
