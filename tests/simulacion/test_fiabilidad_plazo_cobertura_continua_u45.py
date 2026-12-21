"""Pruebas unitarias y nivel 0 de la campaña de fiabilidad en cobertura continua."""

from __future__ import annotations

import math

import pytest

import ensayar_fiabilidad_plazo_cobertura_continua_u45 as campana
import modelo_rechazo_produccion as rechazo


def test_clopper_pearson_inferior_exacto():
    # Caso k = 0, n = 59, alpha = 0.05 -> 0.05^(1/59) = 0.9504917...
    r0 = campana.clopper_pearson_inferior(0, 59, 0.05)
    assert math.isclose(r0, 0.05 ** (1.0 / 59.0), rel_tol=1e-12)
    assert r0 >= 0.95

    # Caso k > 0 satisface P(Bin(n, q_U) <= k) = alpha con q_U = 1 - R_L
    r1 = campana.clopper_pearson_inferior(1, 59, 0.05)
    assert math.isclose(rechazo.binomial_cdf(1, 59, 1.0 - r1), 0.05, abs_tol=1e-10)
    assert r1 < r0

    r5 = campana.clopper_pearson_inferior(5, 59, 0.05)
    assert math.isclose(rechazo.binomial_cdf(5, 59, 1.0 - r5), 0.05, abs_tol=1e-10)
    assert r5 < r1

    assert campana.clopper_pearson_inferior(59, 59, 0.05) == 0.0
    with pytest.raises(ValueError):
        campana.clopper_pearson_inferior(-1, 59)


def test_limite_wilks_95_95():
    muestra = [40.0 + i * 0.1 for i in range(59)]
    muestra[17] = 12.5
    wilks = campana.limite_wilks_inferior(muestra, 0.95)
    assert wilks["n"] == 59
    assert wilks["limite_inferior_margen_h"] == 12.5
    assert wilks["confianza_alcanzada"] >= 0.95
    assert math.isclose(wilks["confianza_alcanzada"], 1.0 - 0.95**59, rel_tol=1e-12)


def test_bloque_b_no_contamina_cotas_bloque_a():
    semillas = campana.SEMILLAS_BLOQUE_A
    casos_a = {}
    hist_casos = {}
    for i, s in enumerate(semillas):
        clave = f"c54.5_cov4_r100_s{s}_bajas"
        casos_a[clave] = {
            "regimen_pausas": "cobertura_continua",
            "cumple": True,
            "margen_h": 20.0 + i * 0.5,
            "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
            "cabe_alm_ent": True,
            "espera_alm_ent_max": 120,
            "cola_cul02_max": 4,
            "espera_mantenimiento_h": 2400.0,
        }
        hist_casos[clave] = {"margen_h": 18.0 + i * 0.5}

    # Añade un registro extra de Bloque B al histórico y comprueba que solo se usan las 59 de A
    hist_casos["c54.5_cov4_r100_s20263244_bajas"] = {"margen_h": 10.5}
    resumen_a = campana.construir_resumen_bloque_a(casos_a, hist_casos)
    assert resumen_a["n_semillas"] == 59
    assert resumen_a["incumplimientos"] == 0
    assert resumen_a["limite_tolerancia_wilks_95_95"]["limite_inferior_margen_h"] == 20.0
    assert math.isclose(resumen_a["cota_inferior_clopper_pearson_95"], 0.05 ** (1.0 / 59.0))
    assert math.isclose(resumen_a["contraste_pareado_vs_historico_59"]["correlacion"]["pearson"], 1.0)
    assert math.isclose(resumen_a["contraste_pareado_vs_historico_59"]["correlacion"]["spearman"], 1.0)

    # Si se intenta colar una semilla del Bloque B en casos_a, falla explícitamente
    casos_contaminados = {**casos_a, "c54.5_cov4_r100_s20263244_bajas": {**next(iter(casos_a.values())), "cumple": False, "margen_h": -5.0}}
    with pytest.raises(RuntimeError, match="Bloque A inconsistente"):
        campana.construir_resumen_bloque_a(casos_contaminados, hist_casos)


def test_regla_decision_predeclarada():
    a_ok = {"n_semillas": 59, "incumplimientos": 0, "distribucion_margen_h": {"min": 12.0}}
    a_cola = {"n_semillas": 59, "incumplimientos": 0, "distribucion_margen_h": {"min": 4.9}}
    a_fallo = {"n_semillas": 59, "incumplimientos": 1, "distribucion_margen_h": {"min": -2.0}}
    b_ok = {"peores_historicas_fuera_a": {"x": {"cumple": True}}, "contraste_r70_peores_a": {"y": {"cumple": True}}}
    b_fallo = {"peores_historicas_fuera_a": {"x": {"cumple": False}}, "contraste_r70_peores_a": {"y": {"cumple": True}}}

    assert campana.evaluar_regla_decision(a_ok, b_ok)["regla_predeclarada"] == "cierre_directo"
    assert campana.evaluar_regla_decision(a_cola, b_ok)["regla_predeclarada"] == "revision_cola_extrema"
    assert campana.evaluar_regla_decision(a_ok, b_fallo)["regla_predeclarada"] == "revision_cola_extrema"
    assert campana.evaluar_regla_decision(a_fallo, b_ok)["regla_predeclarada"] == "incumplimiento"


def test_cupos_para_eta_exacto():
    cupos = campana.cupos_para_eta(0.985)
    for f, n in cupos.items():
        destructivas = campana.piloto.muestras_destructivas(f, n)
        assert math.floor(n * 0.985) - destructivas >= 300_000
        assert math.floor((n - 1) * 0.985) - campana.piloto.muestras_destructivas(f, n - 1) < 300_000


def test_nivel0_extremo_a_extremo(monkeypatch):
    almacen_mem = {}
    orig_load = campana.datos.load
    monkeypatch.setattr(campana.datos, "save", lambda k, v, **kw: almacen_mem.__setitem__(k, v))
    monkeypatch.setattr(
        campana.datos,
        "load",
        lambda k, **kw: almacen_mem[k] if k in almacen_mem else orig_load(k, **kw),
    )
    monkeypatch.setattr(campana.datos, "unlink", lambda k: almacen_mem.pop(k))

    informe = campana.ejecutar_nivel0()
    assert informe["nivel0"] is True
    assert informe["fila"]["regimen_pausas"] == "cobertura_continua"
    assert not almacen_mem


def test_politica_nominal_identica_a_canonica():
    _, parque, _, _ = campana.ensayo.configurar_entradas(
        campana.diseno.DOTACION, campana.diseno.ZONA_POR_RECURSO, semilla=campana.SEMILLA_INICIAL
    )
    pol_campana = campana._politica_parametrizada(
        parque, a_t=campana.A_T_NOMINAL, cv_proceso=campana.CV_NOMINAL
    )
    pol_canonica = campana.ensayo._preparar_politica(parque)
    assert pol_campana.cv_proceso == pol_canonica.cv_proceso
    assert pol_campana.mantenedores == pol_canonica.mantenedores
    assert set(pol_campana.leyes_por_recurso) == set(pol_canonica.leyes_por_recurso)
    for rec, ley_a in pol_campana.leyes_por_recurso.items():
        ley_b = pol_canonica.leyes_por_recurso[rec]
        assert ley_a.media_ttf_s == ley_b.media_ttf_s == 132300.0
        assert ley_a.media_reparacion_s == ley_b.media_reparacion_s
        assert ley_a.max_fallos_por_unidad == ley_b.max_fallos_por_unidad
        assert ley_a.reloj == ley_b.reloj


def test_equivalencia_p_u_desde_cupo():
    criterio = campana.ajuste.criterio_riesgo()
    eq = campana.equivalencia_p_u_desde_cupo(criterio["cupos_liberadas"]["CIG"])
    assert math.isclose(eq["p_u_equivalente"], criterio["p_U"], abs_tol=1e-4)
    assert math.isclose(eq["rendimiento_cota_equivalente"], 1.0 - eq["p_u_equivalente"], rel_tol=1e-12)
