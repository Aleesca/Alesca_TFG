"""Identidades salariales, cotización TGSS, dotación y reproducibilidad del Bloque 2."""

import math

import pytest

import almacen_datos as datos
import calcular_costes_laboral as mod


def _verificar_hoja(item: dict, apertura_h: float, jornada_h: float, ausencia: float, tgss_tipo: float, continuo: bool) -> None:
    p_eq = item["puestos_turno"] * apertura_h / (jornada_h * (1.0 - ausencia))
    esperado_nom = p_eq if continuo else math.ceil(p_eq)
    coste_u = mod._coste_grupo(item["grupo"], jornada_h, tgss_tipo)["coste_empresa_anual"]
    assert item["p_equivalente"] == pytest.approx(p_eq, abs=1e-4)
    assert item["p_nomina"] == pytest.approx(esperado_nom, abs=1e-4)
    assert item["coste_anual_eur"] == pytest.approx(esperado_nom * coste_u, abs=0.01)


def _verificar_estructura_escenario(
    b: dict,
    apertura_h: float,
    jornada_h: float,
    ausencia: float,
    tgss_tipo: float,
    buenas_fam: int,
    buenas_tot: int,
    continuo: bool,
) -> None:
    d = b["directo_por_familia"]
    sd = b["subtotal_directo_planta"]
    ind = b["indirecto_bolsa_planta"]
    si = ind["subtotal_indirecto_planta"]
    tot = b["total_planta"]

    # Ausencia de reparto indirecto por familia
    for bloque_ind in ("manutencion", "mantenimiento", "calidad_metrologia", "utillaje_coordinacion"):
        assert not ({"culata", "tapa", "ciguenal", "coste_eur_pieza_buena"} & set(ind[bloque_ind].keys()))

    # Directos por familia: fórmula P_eq, P_entero, coste independiente y €/pieza buena sobre 300.000
    for fam_item in d.values():
        _verificar_hoja(fam_item, apertura_h, jornada_h, ausencia, tgss_tipo, continuo)
        assert fam_item["coste_eur_pieza_buena"] == pytest.approx(fam_item["coste_anual_eur"] / buenas_fam, abs=0.01)

    assert sd["puestos_turno"] == sum(x["puestos_turno"] for x in d.values())
    assert sd["p_equivalente"] == pytest.approx(sum(x["p_equivalente"] for x in d.values()), abs=1e-3)
    assert sd["p_nomina"] == pytest.approx(sum(x["p_nomina"] for x in d.values()), abs=1e-3)
    assert sd["coste_anual_eur"] == pytest.approx(sum(x["coste_anual_eur"] for x in d.values()), abs=0.02)

    # Indirectos en bolsa de planta por rol/especialidad no intercambiable
    _verificar_hoja(ind["manutencion"], apertura_h, jornada_h, ausencia, tgss_tipo, continuo)
    bloques_ind = [ind["manutencion"], ind["mantenimiento"], ind["calidad_metrologia"], ind["utillaje_coordinacion"]]
    for grupo_ind in (ind["mantenimiento"], ind["calidad_metrologia"], ind["utillaje_coordinacion"]):
        subs = list(grupo_ind["subroles"].values())
        for sub in subs:
            _verificar_hoja(sub, apertura_h, jornada_h, ausencia, tgss_tipo, continuo)
        assert grupo_ind["puestos_turno"] == sum(s["puestos_turno"] for s in subs)
        assert grupo_ind["p_equivalente"] == pytest.approx(sum(s["p_equivalente"] for s in subs), abs=1e-3)
        assert grupo_ind["p_nomina"] == pytest.approx(sum(s["p_nomina"] for s in subs), abs=1e-3)
        assert grupo_ind["coste_anual_eur"] == pytest.approx(sum(s["coste_anual_eur"] for s in subs), abs=0.02)

    assert si["puestos_turno"] == sum(x["puestos_turno"] for x in bloques_ind)
    assert si["p_equivalente"] == pytest.approx(sum(x["p_equivalente"] for x in bloques_ind), abs=1e-3)
    assert si["p_nomina"] == pytest.approx(sum(x["p_nomina"] for x in bloques_ind), abs=1e-3)
    assert si["coste_anual_eur"] == pytest.approx(sum(x["coste_anual_eur"] for x in bloques_ind), abs=0.02)

    assert tot["puestos_turno"] == sd["puestos_turno"] + si["puestos_turno"]
    assert tot["p_equivalente"] == pytest.approx(sd["p_equivalente"] + si["p_equivalente"], abs=1e-3)
    assert tot["p_nomina"] == pytest.approx(sd["p_nomina"] + si["p_nomina"], abs=1e-3)
    assert tot["coste_anual_eur"] == pytest.approx(sd["coste_anual_eur"] + si["coste_anual_eur"], abs=0.02)
    assert tot["ref_agregada_eur_pieza"] == pytest.approx(tot["coste_anual_eur"] / buenas_tot, abs=0.01)


def test_reproducibilidad_dotacion_convenio_tgss_y_sensibilidades():
    calculado = mod.calcular_modelo(mod._leer_entradas())
    assert calculado == datos.load(mod.DESTINO)

    # Identidades de dotación y entradas Nivel 1
    p = calculado["parametros_internos_nivel_1"]
    pt = p["puestos_turno"]
    assert pt["directos"]["culata"] == 44
    assert pt["directos"]["tapa"] == 17
    assert pt["directos"]["ciguenal"] == 17
    assert sum(pt["directos"].values()) == 78 == pt["directos_total"]

    ind = pt["indirectos"]
    assert ind["manutencion"] == 16
    assert ind["mant_mecanico"] + ind["mant_electrico_cnc"] + ind["mant_polivalente"] == 3
    assert ind["calidad_lab_sup03"] + ind["calidad_verificador"] == 2
    assert ind["utillaje_sup04"] + ind["coordinador_turno"] == 2
    assert sum(ind.values()) == 23 == pt["indirectos_total"]
    assert pt["directos_total"] + pt["indirectos_total"] == 101 == pt["total_planta"]

    assert p["apertura_h_anuales"] == pytest.approx(5640.0)
    assert p["buenas_por_familia"] == 300000
    assert p["buenas_totales"] == 900000
    assert p["entradas_planificadas_por_familia"] == 303461
    assert p["mantenimiento_preventivo"]["horas_lv_anuales"] == pytest.approx(4013.5)
    assert p["mantenimiento_preventivo"]["horas_fuera_turno_anuales"] == pytest.approx(4664.0)

    # Parámetros convenio Cuenca 2026 y TGSS 2026
    conv = calculado["parametros_convenio_y_tgss"]
    assert conv["dias_computables_pg_2026"] == pytest.approx(1774.0 / 8.0 + 22.0)
    assert conv["dias_computables_pg_2028"] == pytest.approx(1770.0 / 8.0 + 22.0)
    tgss = conv["tgss_2026"]
    assert tgss["subtotal_ordinaria"] == pytest.approx(0.3065)
    assert tgss["total_empresarial_base_div29"] == pytest.approx(0.3345)
    assert tgss["total_empresarial_sensibilidad_div25"] == pytest.approx(0.3450)
    assert tgss["todos_grupos_dentro_topes_orientativos_2026"] is True
    assert tgss["cotizacion_solidaridad_total_eur"] == 0.0
    assert calculado["encuadre_roles"]["coordinador_turno"]["grupos"] == ["4", "3", "3"]

    # Fórmulas salariales de convenio por grupo (incl. nocturnidad en vacaciones art. 28)
    for g, u in calculado["coste_unitario_por_grupo_2026"].items():
        sb, cc, pg = mod.TABLA_CUENCA_2026[g]
        assert u["nucleo_anual"] == pytest.approx(15.0 * (sb + cc), abs=0.01)
        assert u["plus_grupo"] == pytest.approx(pg * 243.75, abs=0.01)
        assert u["turnicidad"] == pytest.approx(0.10 * sb * 12.0, abs=0.01)
        hora_ord = (u["nucleo_anual"] + u["plus_grupo"]) / 1774.0
        assert u["horas_nocturnas_retribuidas"] == pytest.approx(243.75 * 8.0 / 3.0, abs=1e-4)
        assert u["nocturnidad"] == pytest.approx(650.0 * 0.25 * hora_ord, abs=0.01)
        assert u["bruto_anual"] == pytest.approx(
            u["nucleo_anual"] + u["plus_grupo"] + u["turnicidad"] + u["nocturnidad"], abs=0.01
        )
        assert u["bruto_mensual_prorrateado"] == pytest.approx(u["bruto_anual"] / 12.0, abs=0.01)
        assert u["base_min_ref_mensual_2026"] <= u["bruto_mensual_prorrateado"] <= u["base_max_mensual_2026"]
        assert u["ss_empresa"] == pytest.approx(u["bruto_anual"] * 0.3345, abs=0.01)
        assert u["coste_empresa_anual"] == pytest.approx(u["bruto_anual"] + u["ss_empresa"], abs=0.01)

    # Base a=0
    for esc in mod.ESCENARIOS:
        _verificar_estructura_escenario(
            calculado["totales_base_a0"][esc],
            p["apertura_h_anuales"],
            1774.0,
            0.0,
            mod.TGSS_DIV29,
            p["buenas_por_familia"],
            p["buenas_totales"],
            continuo=False,
        )

    # 6 escenarios de sensibilidad y deltas respecto a base central
    assert len(calculado["sensibilidades"]) == 6
    bc = calculado["totales_base_a0"]["central"]["total_planta"]
    for sens in calculado["sensibilidades"].values():
        sp = sens["parametros"]
        for esc in mod.ESCENARIOS:
            _verificar_estructura_escenario(
                sens["resultados"][esc],
                p["apertura_h_anuales"],
                sp["jornada_h"],
                sp["ausencia_a"],
                sp["tgss_tipo"],
                p["buenas_por_familia"],
                p["buenas_totales"],
                continuo=sp["continuo"],
            )
        sc = sens["resultados"]["central"]["total_planta"]
        assert sens["delta_central_eur_ano"] == pytest.approx(sc["coste_anual_eur"] - bc["coste_anual_eur"], abs=0.01)
        assert sens["delta_central_pct"] == pytest.approx(
            (sc["coste_anual_eur"] - bc["coste_anual_eur"]) / bc["coste_anual_eur"] * 100.0, abs=0.01
        )
        assert sens["delta_central_personas"] == pytest.approx(sc["p_nomina"] - bc["p_nomina"], abs=1e-4)

    # Verificación específica de ETCL 6044 (anualizado x3) y 6061 CLM contraste
    etcl_6044 = calculado["contraste_etcl_clm_no_adoptado"]["tabla_6044_tiempo_trabajo_industria_espana_2025"]["sumas_anuales_h"]
    assert etcl_6044["ETCL2391_horas_pactadas"] == pytest.approx(1982.7)
    assert etcl_6044["horas_pactadas_netas"] == pytest.approx(1774.2)
    assert etcl_6044["ETCL2383_it"] == pytest.approx(113.4)
    assert etcl_6044["horas_ausencias_ampliadas"] == pytest.approx(136.8)
    etcl_clm = calculado["contraste_etcl_clm_no_adoptado"]["tabla_6061_clm_industria"]["ETCL3924_coste_laboral_total"]
    assert etcl_clm["2025_media_4t_eur_mes"] == pytest.approx(3227.90)
    assert etcl_clm["2025_media_4t_eur_ano"] == pytest.approx(38734.83)
