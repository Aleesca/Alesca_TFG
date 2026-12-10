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
    assert _partida(modelo, "ALM_5N_RETRACTIL")["tarifa_eur"] == 34228
    assert (_partida(modelo, "CUL01_CELDA")["cantidad"], _partida(modelo, "CUL01_CELDA")["tarifa_eur"]) == (7, 9500)
    assert (_partida(modelo, "TALLER_AL_HORIZ")["cantidad"], _partida(modelo, "TALLER_FE_HORIZ")["cantidad"]) == (4, 5)
    assert _partida(modelo, "TALLER_AL_HORIZ")["tarifa_eur"] == 137025
    assert modelo["capex_lectura_eur"] == pytest.approx(2173558.33)
    assert modelo["amortizacion_eur_ano"]["tripulado_residual"] == 4080
    assert modelo["amortizacion_eur_ano"]["total"] == pytest.approx(217355.83)
    assert sum(modelo["amortizacion_eur_ano"][k] for k in ("vehiculos", "estanterias", "tripulado_residual")) == pytest.approx(modelo["amortizacion_eur_ano"]["total"])
    assert modelo["capex_min_eur"] < modelo["capex_lectura_eur"] < modelo["capex_max_eur"]
    assert modelo["licencia_eur_ano"] == pytest.approx(68803.58)
    assert modelo["ahorro_laboral_eur_ano"] == pytest.approx(1290550.8)
    assert modelo["efecto_neto_eur_ano"] == pytest.approx(1086809.72)
    assert modelo["sensibilidades"]["margenes_separados"]["delta_fisicos"] == 1
    assert modelo["sensibilidades"]["estres"]["delta_fisicos"] == 2
    assert modelo["sensibilidades"]["sin_reserva_fisica"]["delta_fisicos"] == -5


def test_censo():
    censo = mod.calcular_censo(23)
    assert censo == datos.load(mod.CENSO)
    assert censo["es_demanda"] is False
    assert censo["kw_si_un_punto_por_vehiculo"] == 138
