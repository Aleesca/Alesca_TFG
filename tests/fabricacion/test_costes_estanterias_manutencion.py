"""Comprobaciones de la estimación de Nivel 3 del bloque 4.3."""

import pytest

import almacen_datos as datos
import calcular_costes_estanterias_manutencion as mod


def _partida(modelo, partida_id):
    return next(p for p in modelo["partidas"] if p["id"] == partida_id)


def test_lectura_envolvente_y_efecto():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo == datos.load(mod.DESTINO)
    ent, pt = _partida(modelo, "estanterias_alm_ent"), _partida(modelo, "estanterias_alm_pt")
    assert (ent["cantidad"], pt["cantidad"]) == (1280, 4860)
    assert ent["importe_eur"] == pytest.approx(80853.33)
    assert pt["importe_eur"] == pytest.approx(306990.00)
    assert modelo["estanterias_altura"]["decision"] == "no_extrapolada"
    assert modelo["estanterias_altura"]["ocasion"]["decision"] == "no_adoptada"
    assert modelo["estanterias_altura"]["ocasion"]["eur_por_m"] == pytest.approx(127.27)
    assert _partida(modelo, "ALM_5N_RETRACTIL")["tarifa_eur"] == 34228
    assert _partida(modelo, "TERMICO_OP80")["tarifa_eur"] == 30000
    assert (_partida(modelo, "TALLER_AL_HORIZ")["cantidad"], _partida(modelo, "TALLER_FE_HORIZ")["cantidad"]) == (4, 5)
    assert _partida(modelo, "TALLER_AL_HORIZ")["tarifa_eur"] == 137025
    assert _partida(modelo, "tripulado_residual")["importe_min_eur"] == pytest.approx(31998)
    celda = modelo["no_adoptadas"][0]
    assert (celda["cantidad"], celda["tarifa_eur"], celda["importe_eur"]) == (7, 9500, 0.0)
    assert modelo["vehiculos_con_tarifa"] == 16
    assert modelo["capex_lectura_eur"] == pytest.approx(1893008.33)
    assert modelo["amortizacion_eur_ano"]["tripulado_residual"] == 4080
    assert modelo["amortizacion_eur_ano"]["total"] == pytest.approx(189300.83)
    assert sum(modelo["amortizacion_eur_ano"][k] for k in ("vehiculos", "estanterias", "tripulado_residual")) == pytest.approx(modelo["amortizacion_eur_ano"]["total"])
    assert modelo["capex_min_eur"] < modelo["capex_lectura_eur"] < modelo["capex_max_eur"]
    assert modelo["licencia_eur_ano"] == pytest.approx(47863.36)
    assert modelo["ahorro_laboral_eur_ano"] == pytest.approx(1290550.8)
    assert modelo["contraste_tripulado"]["parque_fisico"] == "no_dimensionado"
    assert modelo["contraste_tripulado"]["capex_eur"] is None
    assert modelo["coste_anual_automatizado_valorado_eur"] == pytest.approx(194299.86)
    assert modelo["efecto_neto_eur_ano"] == pytest.approx(1096250.94)
    assert modelo["sensibilidades"]["margenes_separados"]["delta_fisicos"] == 1
    assert modelo["sensibilidades"]["estres"]["delta_fisicos"] == 2
    assert modelo["sensibilidades"]["sin_reserva_fisica"]["delta_fisicos"] == -5


def test_sensibilidades_y_clasificacion():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo["clasificacion_amortizacion"]["estanterias"] == "mobiliario"
    renting = modelo["renting_sensibilidad"]
    assert renting["principal_eur"] == modelo["capex_lectura_eur"]
    assert renting["cuota_eur_ano"] == pytest.approx(224758.91)
    assert renting["intereses_totales_eur"] == pytest.approx(354580.76)
    escenarios = modelo["sensibilidades"]
    assert (escenarios["carga_oportunidad_20pct"]["delta_fisicos"], escenarios["carga_oportunidad_20pct"]["delta_eur"]) == (1, 137025)
    assert (escenarios["pool_almacen"]["delta_fisicos"], escenarios["pool_almacen"]["delta_eur"]) == (-1, -34228)
    assert (escenarios["taller_portacargas_separados"]["delta_fisicos"], escenarios["taller_portacargas_separados"]["delta_eur"]) == (3, 411075)
    assert (escenarios["refuerzo_celda"]["delta_fisicos"], escenarios["refuerzo_celda"]["delta_eur"]) == (2, 0)
    assert (escenarios["reserva_compartida_fe_termico"]["delta_eur_si_mir"], escenarios["reserva_compartida_fe_termico"]["delta_eur_si_mp2000"]) == (-137025, -30000)


def test_censo():
    censo = mod.calcular_censo(23)
    assert censo == datos.load(mod.CENSO)
    assert censo["es_demanda"] is False
    assert censo["incluye_celda_sin_tarifa_adoptada"] is True
    assert censo["kw_si_un_punto_por_vehiculo"] == 138
