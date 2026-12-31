import pytest

import sensibilidades_motor_des as sens
from cerrar_capacidad import capacidad_estatica
from simulador import motor, planta


def test_la_planta_base_opera_sin_reglaje_periodico_y_conserva_los_tiempos_de_cambio():
    rutas, _, _, opciones = planta.entradas()
    assert all(
        sub.lote_preparacion == 0
        for ruta in rutas.values()
        for paso in ruta
        for sub in paso.suboperaciones
    )
    op60_110 = [
        sub
        for paso in rutas["CIG"]
        if paso.recurso == "centro_taladrado_OP60_110"
        for sub in paso.suboperaciones
    ]
    assert opciones["campanas"] == {"centro_taladrado_OP60_110": 48}
    assert all(sub.preparacion_s > 0 for sub in op60_110)


def test_los_lotes_historicos_siguen_reproducibles_sin_alterar_la_base():
    rutas_20 = planta.entradas(lote_reglaje=sens.LOTE_HISTORICO_20)[0]
    assert all(
        sub.lote_preparacion == 20 for paso in rutas_20["CUL"] for sub in paso.suboperaciones
    )
    assert all(
        sub.lote_preparacion == 1000
        for familia in ("TAP", "CIG")
        for paso in rutas_20[familia]
        for sub in paso.suboperaciones
    )
    rutas_1000 = planta.entradas(lote_reglaje=1000)[0]
    assert all(
        sub.lote_preparacion == 1000
        for ruta in rutas_1000.values()
        for paso in ruta
        for sub in paso.suboperaciones
    )


def test_cambio_de_amarre_sin_lote_periodico_cobra_el_entrante_y_verifica_una_vez():
    ruta = (
        motor.Paso("c", 1, (motor.Suboperacion("bruto", 10, 100, 0, "bruto"),)),
        motor.Paso("b", 1, (motor.Suboperacion("b", 1, 0, 0, "b"),)),
        motor.Paso("c", 1, (motor.Suboperacion("fino", 60, 250, 0, "fino"),)),
    )
    res = motor.simular(
        {"CUL": ruta},
        {"c": 3, "b": 1},
        [motor.Llegadas("CUL", 12, 0)],
        campanas={"c": 4},
        comprobar=True,
    )
    # Solo el tercer centro cambia una vez de bruto a fino y paga la preparación entrante (250 s).
    assert res.preparacion_s["c"] == pytest.approx(250.0)


def test_consumidores_estaticos_admiten_lote_preparacion_cero():
    res = capacidad_estatica(planta.entradas(), {"base": 0.996}, 0.85)
    assert res["cuello_por_familia"]


def test_lavado_tapa_en_cul03_usa_ciclos_operativos_y_doble_cambio_en_alternancias():
    # Con disponibilidad nominal y mínima (98 %), el excedente operativo de 4 cámaras cubre la tapa.
    assert planta.lavado_tapa_en_cul03() == pytest.approx(1.0)
    assert planta.lavado_tapa_en_cul03(planta.DISPONIBILIDAD_MINIMA) == pytest.approx(1.0)
    # A disponibilidad menor se observa el descuento de ida y vuelta de cuna (2 * CAMBIO_CUNA_H).
    esperado = (
        (4 * 0.95 - 54.5 * 200.0 / 3600)
        * (1 - 2 * planta.CAMBIO_CUNA_H / (planta.COLA_CUL03 / (54.5 - 3 * 3600 * 0.95 / 200.0)))
        / (54.5 * 53.75 / 3600)
    )
    assert planta.lavado_tapa_en_cul03(0.95) == pytest.approx(esperado)
