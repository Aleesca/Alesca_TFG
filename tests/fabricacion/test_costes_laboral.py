"""Identidades salariales, cotización TGSS, dotación y reproducibilidad del Bloque 2."""

import math

import pytest

import almacen_datos as datos
import calcular_costes_laboral as mod


def _check_hoja(item: dict, factor: float, j_h: float, tgss: float, continuo: bool) -> None:
    p_eq = item["puestos_turno"] * factor
    p_nom = p_eq if continuo else math.ceil(p_eq)
    coste_u = mod._coste_grupo(item["grupo"], j_h, tgss)["coste_empresa_anual"]
    assert item["p_equivalente"] == pytest.approx(p_eq, abs=1e-4)
    assert item["p_nomina"] == pytest.approx(p_nom, abs=1e-4)
    assert item["coste_anual_eur"] == pytest.approx(p_nom * coste_u, abs=0.01)


def test_reproducibilidad_convenio_dotacion_y_sensibilidades():
    calc = mod.calcular_modelo(mod._leer_entradas())
    publicado = datos.load(mod.DESTINO)
    assert {k: v for k, v in calc.items() if k != "fuentes_internas_sha256"} == {
        k: v for k, v in publicado.items() if k != "fuentes_internas_sha256"
    }

    p = calc["parametros_internos_nivel_1"]
    pt = p["puestos_turno"]
    assert pt["directos"] == {"culata": 44, "tapa": 17, "ciguenal": 17}
    assert sum(pt["directos"].values()) == 78 and sum(pt["indirectos"].values()) == 9
    assert p["apertura_h_anuales"] == 5640.0 and p["buenas_por_familia"] == 300000
    assert p["mantenimiento_preventivo_h"] == {"lv_anuales": 4148.5, "fuera_turno_bloque_4_4": 4844.0}

    tgss = calc["parametros_tgss_2026"]
    assert tgss["total_div29"] == pytest.approx(0.3345)
    assert tgss["total_div25"] == pytest.approx(0.3450)
    assert tgss["todos_dentro_topes"] is True

    # Fórmulas Cuenca 2026 (incl. nocturnidad en vacaciones art. 28)
    for g, u in calc["coste_unitario_por_grupo_2026"].items():
        sb, cc, pg = mod.TABLA_CUENCA_2026[g]
        assert u["nucleo_anual"] == pytest.approx(15.0 * (sb + cc), abs=0.01)
        assert u["plus_grupo"] == pytest.approx(pg * 243.75, abs=0.01)
        assert u["turnicidad"] == pytest.approx(0.10 * sb * 12.0, abs=0.01)
        assert u["nocturnidad"] == pytest.approx(650.0 * 0.25 * (u["nucleo_anual"] + u["plus_grupo"]) / 1774.0, abs=0.01)
        assert u["bruto_anual"] == pytest.approx(u["nucleo_anual"] + u["plus_grupo"] + u["turnicidad"] + u["nocturnidad"], abs=0.01)
        assert u["coste_empresa_anual"] == pytest.approx(u["bruto_anual"] * 1.3345, abs=0.02)

    # Base a = 0 %: directos por familia e indirectos en bolsa sin reparto
    factor_base = 5640.0 / 1774.0
    for esc in mod.ESCENARIOS:
        b = calc["totales_base_a0"][esc]
        d, sd, ind, tot = b["directo_por_familia"], b["subtotal_directo_planta"], b["indirecto_bolsa_planta"], b["total_planta"]
        si = ind["subtotal_indirecto_planta"]
        for fam in d.values():
            _check_hoja(fam, factor_base, 1774.0, mod.TGSS_DIV29, continuo=False)
            assert fam["coste_eur_pieza_buena"] == pytest.approx(fam["coste_anual_eur"] / 300000, abs=0.01)
        _check_hoja(ind["manutencion"], factor_base, 1774.0, mod.TGSS_DIV29, continuo=False)
        for grp in ("mantenimiento", "calidad_metrologia", "utillaje_coordinacion"):
            assert not ({"culata", "tapa", "ciguenal", "coste_eur_pieza_buena"} & set(ind[grp]))
            for sub in ind[grp]["subroles"].values():
                _check_hoja(sub, factor_base, 1774.0, mod.TGSS_DIV29, continuo=False)
            assert ind[grp]["coste_anual_eur"] == pytest.approx(sum(s["coste_anual_eur"] for s in ind[grp]["subroles"].values()), abs=0.02)
        assert sd["coste_anual_eur"] == pytest.approx(sum(x["coste_anual_eur"] for x in d.values()), abs=0.02)
        assert si["coste_anual_eur"] == pytest.approx(sum(ind[k]["coste_anual_eur"] for k in mod.INDIRECTOS), abs=0.02)
        assert tot["coste_anual_eur"] == pytest.approx(sd["coste_anual_eur"] + si["coste_anual_eur"], abs=0.02)
        assert tot["ref_agregada_eur_pieza"] == pytest.approx(tot["coste_anual_eur"] / 900000, abs=0.01)

    # Sensibilidades: totales y deltas frente a base central (incluye residual 3 conductores)
    assert len(calc["sensibilidades"]) == 7
    bc = calc["totales_base_a0"]["central"]["total_planta"]
    assert bc["p_nomina"] == 285 and bc["coste_anual_eur"] == pytest.approx(8177552.42)
    assert calc["contraste_escenario_tripulado_anterior"]["central"]["ahorro_anual_manutencion_eur"] == pytest.approx(1290550.80)
    assert calc["contraste_escenario_tripulado_anterior"]["central"]["reduccion_personas_nomina"] == 44
    for sens in calc["sensibilidades"].values():
        sp = sens["parametros"]
        e_eval = mod._leer_entradas()
        if sp.get("manutencion_puestos_turno") is not None:
            e_eval = {**e_eval, "puestos_turno": {**e_eval["puestos_turno"], "indirectos": {**e_eval["puestos_turno"]["indirectos"], "manutencion": sp["manutencion_puestos_turno"]}}}
        assert sens["resultados"] == mod._evaluar(e_eval, sp["jornada_h"], sp["ausencia_a"], sp["tgss_tipo"], sp["continuo"], detallado=False)
        sc = sens["resultados"]["central"]
        assert sens["delta_central_eur_ano"] == pytest.approx(sc["coste_anual_eur"] - bc["coste_anual_eur"], abs=0.01)
        assert sens["delta_central_personas"] == pytest.approx(sc["p_nomina"] - bc["p_nomina"], abs=1e-4)

    # ETCL anualizado x3 y contraste CLM
    etcl = calc["contraste_etcl_no_adoptado"]
    assert etcl["tabla_6044_industria_espana_2025"]["sumas_anuales_h"]["horas_pactadas_netas"] == pytest.approx(1774.2)
    assert etcl["tabla_6061_clm_industria"]["ETCL3924_coste_laboral_total"]["2025_media_4t_eur_ano"] == pytest.approx(38734.83)
