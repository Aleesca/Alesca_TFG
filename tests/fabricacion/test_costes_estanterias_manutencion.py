"""Comprobaciones del alcance y de la reproducción del bloque 4.3."""

import pytest

import almacen_datos as datos
import calcular_costes_estanterias_manutencion as mod


def test_resultados_y_limites():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo == datos.load(mod.DESTINO)
    assert modelo["bloque_completo"] is False
    excluidas = [p for p in modelo["partidas"] if p["estado"] in {"sin_tarifa_adoptable", "fuera_de_base"}]
    assert excluidas and all(p["importe_eur"] is None for p in excluidas)
    suelo = {p["id"]: p for p in modelo["partidas"] if p["estado"] == "comparable_nivel_3"}
    assert set(suelo) == {"TALLER_AL_HORIZ", "TALLER_FE_HORIZ"}
    assert suelo["TALLER_AL_HORIZ"]["cantidad"] == 4
    assert suelo["TALLER_FE_HORIZ"]["cantidad"] == 5
    assert all(p["tarifa_adoptable_eur"] == 137025 and p["fuente"] == "MIR1200" for p in suelo.values())
    assert modelo["total_planta_adoptable_eur"] is None
    assert modelo["capex_autonomo_eur"] is None
    assert modelo["capex_comparable_nivel_3_eur"] == pytest.approx(1233225)
    assert modelo["capex_comparable_nivel_3_eur"] == pytest.approx(sum(p["importe_eur"] for p in suelo.values()))
    assert modelo["desglose_subflotas"]["delta_fisicos"] == 0
    estanterias = [p for p in modelo["partidas"] if p["id"].startswith("estanterias_")]
    assert [p["id"] for p in estanterias] == ["estanterias_alm_ent", "estanterias_alm_pt"]
    assert all(p["importe_eur"] is None and p["comparable_no_aplicado"]["precio_neto_eur"] == 379
               and p["comparable_no_aplicado"]["altura_mm"] == 2500 for p in estanterias)
    assert modelo["licencia_fms_anual"]["entra_en_capex"] is False
    assert modelo["contraste_laboral"]["efecto_neto_contra_inversion_agv"] is None
    assert modelo["lis"]["amortizacion_eur_ano"]["vehiculos"] is None
    assert modelo["lis"]["amortizacion_eur_ano"]["vehiculos_comparable_nivel_3"] == pytest.approx(123322.50)
    assert next(p["fuente_no_aplicada"] for p in modelo["partidas"] if p["id"] == "fms_rcs") == "BOSCH-AMS"
    assert modelo["licencia_fms_anual"]["fuente"] == "ESD-AMS-ANUAL"
    assert modelo["lis"]["amortizacion_eur_ano"]["estanterias"] is None
    assert modelo["lis"]["amortizacion_eur_ano"]["software"] is None
    assert mod.amortizacion(None, 0.1) is None
    assert mod.amortizacion(1000, 0.1) == 100
    assert modelo["contraste_tripulado_solo_unitario_eur"]["contrapesada"]["central"] == 22650
    assert modelo["contraste_tripulado_solo_unitario_eur"]["transpaleta"]["central"] == 1445
    assert len(modelo["contraste_tripulado_solo_unitario_eur"]["retractiles_fuentes_sin_central"]) == 2


def test_censo_y_renting():
    censo = mod.calcular_censo()
    assert censo == datos.load(mod.CENSO)
    assert censo["potencia_total_kw"] is None
    assert all(e["cantidad"] is None for e in censo["equipos"])
    assert [e["potencias_ficha_kw"] for e in censo["equipos"]] == [[2, 4, 6], [3, 6, 9], [6.6]]
    assert mod.renting_financiero(1000, [550, 550], None) is None
    assert mod.renting_financiero(1000, [550, 550], 0)["carga_financiera_total_eur"] == 100
    with pytest.raises(ValueError):
        mod.renting_financiero(1000, [550], -1)
