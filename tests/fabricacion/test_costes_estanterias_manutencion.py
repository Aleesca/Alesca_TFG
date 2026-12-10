"""Comprobaciones del cierre de Nivel 3 del bloque 4.3."""

import pytest

import almacen_datos as datos
import calcular_costes_estanterias_manutencion as mod


def _id(modelo, partida_id):
    return next(p for p in modelo["partidas"] if p["id"] == partida_id)


def test_lectura_envolvente_y_efecto():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo == datos.load(mod.DESTINO)
    assert modelo["estimacion_nivel_3_cerrada"] is True
    ent, pt = _id(modelo, "estanterias_alm_ent"), _id(modelo, "estanterias_alm_pt")
    assert ent["cantidad"] == 1280 and pt["cantidad"] == 4860
    assert ent["importe_eur"] == pytest.approx(80853.33)
    assert pt["importe_eur"] == pytest.approx(306990.00)
    assert _id(modelo, "ALM_5N_RETRACTIL")["tarifa_lectura_eur"] == 34228
    assert _id(modelo, "CUL01_CELDA")["fuente"] == "T150"
    assert _id(modelo, "CUL01_CELDA")["cantidad"] == 7
    assert _id(modelo, "TALLER_AL_HORIZ")["cantidad"] == 4
    assert _id(modelo, "TALLER_FE_HORIZ")["cantidad"] == 5
    assert _id(modelo, "TALLER_AL_HORIZ")["tarifa_lectura_eur"] == 137025
    assert modelo["capex_lectura_eur"] == pytest.approx(2173558.33)
    assert modelo["capex_min_eur"] < modelo["capex_lectura_eur"] < modelo["capex_max_eur"]
    assert all(p["importe_eur"] == 0 and p["entra_en_estimacion"] is False for p in modelo["fuera_de_estimacion"])
    assert modelo["licencia_fms_anual"]["entra_en_capex"] is False
    assert modelo["licencia_fms_anual"]["importe_eur_ano"] == pytest.approx(68803.58)
    assert modelo["renting_financiero"]["delta_principal_amortizable_eur"] == 0
    laboral = modelo["contraste_laboral"]
    assert laboral["ahorro_anual_eur"] == pytest.approx(1290550.8)
    assert laboral["efecto_neto_eur_ano"] == pytest.approx(1086809.72)
    assert modelo["sensibilidades_flota"]["margenes_separados"]["delta_fisicos"] == 1
    assert modelo["sensibilidades_flota"]["estres"]["delta_fisicos"] == 2
    assert modelo["sensibilidades_flota"]["sin_reserva_fisica"]["delta_fisicos"] == -5


def test_censo_y_renting():
    censo = mod.calcular_censo(23)
    assert censo == datos.load(mod.CENSO)
    assert censo["potencia_total_kw"] is None
    assert censo["hipotesis_un_punto_48v_6kw"]["es_demanda"] is False
    assert censo["hipotesis_un_punto_48v_6kw"]["potencia_agregada_kw"] == 138
    assert mod.amortizacion(None, 0.1) is None
    with pytest.raises(ValueError):
        mod.renting_financiero(1000, [550], -1)
