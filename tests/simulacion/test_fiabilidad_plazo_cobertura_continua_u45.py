"""Pruebas unitarias y nivel 0 de la campaña de fiabilidad en cobertura continua."""

from __future__ import annotations

import copy
import json
import math
from concurrent.futures import Future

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


def _casos_sinteticos(margenes_a, margenes_hist):
    casos_a, hist = {}, {}
    for s, m_a, m_h in zip(campana.SEMILLAS_BLOQUE_A, margenes_a, margenes_hist, strict=True):
        clave = campana.plazo.clave_caso(campana.REPARTO_NOMINAL, s, True)
        casos_a[clave] = {
            "regimen_pausas": "cobertura_continua",
            "cumple": True,
            "margen_h": m_a,
            "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
            "cabe_alm_ent": True,
            "espera_alm_ent_max": 100,
            "cola_cul02_max": 4,
            "espera_mantenimiento_h": 2000.0,
        }
        hist[clave] = {"margen_h": m_h}
    return casos_a, hist


def test_resumen_bloque_a_ks_exacto_y_ecdf_delta_con_signo():
    n = len(campana.SEMILLAS_BLOQUE_A)
    margenes = [20.0 + 0.5 * i for i in range(n)]
    historico = [32.0] * n  # delta_i = -12 + 0.5 i, de -12 a +17 h
    casos_a, hist = _casos_sinteticos(margenes, historico)
    hist["c54.5_cov4_r100_s20263244_bajas"] = {"margen_h": 10.5}

    resumen = campana.construir_resumen_bloque_a(casos_a, hist)

    par = resumen["contraste_pareado_vs_historico_59"]
    ecdf_delta = par["delta_margen_h"]["ecdf_prob_le_umbral_h"]
    assert list(ecdf_delta) == [str(u) for u in campana.DELTA_ECDF_UMBRALES_H]
    assert ecdf_delta["-20"] == 0.0
    assert math.isclose(ecdf_delta["-10"], 5 / n)  # deltas -12, -11,5, -11, -10,5 y -10
    assert ecdf_delta["30"] == 1.0
    # El histórico constante en 32 h: la ECDF del bloque A va 25/59 por debajo de 32 h.
    esperado = {"d_max": 1.0 - 25 / n, "en_valor_h": 32.0}
    assert par["ks_exacto_vs_hist_59"] == pytest.approx(esperado)
    assert resumen["contraste_ecdf_vs_historico_299"]["ks_exacto_vs_hist_299"] == pytest.approx(esperado)


def test_ks_dos_muestras_exacto():
    assert campana.ks_dos_muestras([1, 2, 3, 4], [3, 4, 5, 6]) == {"d_max": 0.5, "en_valor_h": 2.0}
    assert campana.ks_dos_muestras([1, 2], [3, 4]) == {"d_max": 1.0, "en_valor_h": 2.0}
    assert campana.ks_dos_muestras([3, 1, 2], [2, 3, 1])["d_max"] == 0.0
    # Tamaños distintos y empates: en 1 h, 2/3 frente a 1/4; en 2 h ambas valen 1.
    ks = campana.ks_dos_muestras([1, 1, 2], [1, 2, 2, 2])
    assert ks["d_max"] == pytest.approx(2 / 3 - 1 / 4)
    assert ks["en_valor_h"] == 1.0
    with pytest.raises(ValueError):
        campana.ks_dos_muestras([], [1.0])


def test_correlaciones_pareadas_empates_y_signo_negativo():
    inversa = campana.correlaciones_pareadas([1, 2, 3, 4, 5], [10, 8, 6, 4, 2])
    assert inversa["pearson"] == pytest.approx(-1.0)
    assert inversa["spearman"] == pytest.approx(-1.0)
    # Rangos medios con empates: rx = (1; 2,5; 2,5; 4), ry = (4; 1,5; 1,5; 3).
    empates = campana.correlaciones_pareadas([1, 2, 2, 3], [9, 5, 5, 7])
    assert empates["spearman"] == pytest.approx(-1 / 3)
    assert empates["pearson"] == pytest.approx(-2 / math.sqrt(22))
    # Monótona no lineal: Spearman 1 y Pearson menor que 1; serie constante: 0 sin dividir por cero.
    curva = campana.correlaciones_pareadas([1, 2, 3, 4], [1, 4, 9, 16])
    assert curva["spearman"] == pytest.approx(1.0)
    assert curva["pearson"] < 1.0
    assert campana.correlaciones_pareadas([1, 1, 1], [1, 2, 3]) == {"pearson": 0.0, "spearman": 0.0}
    with pytest.raises(ValueError):
        campana.correlaciones_pareadas([1, 2], [1, 2, 3])


def test_checkpoint_huella_coincide_y_discrepa(tmp_path, monkeypatch):
    ruta = tmp_path / "checkpoint.jsonl"
    campana._anexar_checkpoint(ruta, "A", "k1", {"margen_h": 1.0})
    campana._anexar_checkpoint(ruta, "B1", "k2", {"margen_h": 2.0})
    registro = json.loads(ruta.read_text(encoding="utf-8").splitlines()[0])
    assert registro["huella_config"] == campana.huella_configuracion()
    assert campana._cargar_checkpoint(ruta) == {("A", "k1"): {"margen_h": 1.0}, ("B1", "k2"): {"margen_h": 2.0}}

    sin_huella = {k: v for k, v in registro.items() if k != "huella_config"}
    ruta.write_text(json.dumps(sin_huella) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="huella"):
        campana._cargar_checkpoint(ruta)

    ruta.write_text(json.dumps({**registro, "huella_config": "0" * 64}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="huella"):
        campana._cargar_checkpoint(ruta)

    # Cambiar cualquier entrada de la configuración cambia la huella (y deja obsoleto el checkpoint).
    original = campana.huella_configuracion()
    try:
        monkeypatch.setattr(campana, "CV_NOMINAL", campana.CV_NOMINAL + 0.01)
        campana.huella_configuracion.cache_clear()
        assert campana.huella_configuracion() != original
    finally:
        monkeypatch.undo()
        campana.huella_configuracion.cache_clear()
    assert campana.huella_configuracion() == original


class _PoolSincrono:
    """Sustituye al ProcessPoolExecutor ejecutando cada tarea en el momento."""

    def submit(self, fn, tarea):
        futuro = Future()
        futuro.set_result(fn(tarea))
        return futuro


def _equilibrios_con_margen(monkeypatch, margen, m0=1.2):
    def worker(tarea):
        fila = {"margen_h": margen(tarea), "cumple": True, "espera_alm_ent_max": 0, "duracion_s": 0.0}
        return {"bloque": tarea["bloque"], "clave": tarea["clave"], "fila": fila}

    monkeypatch.setattr(campana, "_simular_tarea_worker", worker)
    resultado, _ = campana._buscar_equilibrios_bloque_c(
        _PoolSincrono(), campana.SEMILLA_INICIAL, {"margen_h": m0}, {}, None
    )
    return resultado["A_T"]


@pytest.mark.parametrize("raiz", [0.968, 0.972])
def test_biseccion_conserva_intervalo_con_cambio_de_signo(monkeypatch, raiz):
    # A_T lineal; CV y eta quedan siempre positivos (sin cruce). El punto medio 0,970
    # cae a menos de TOL_MARGEN_EQUILIBRIO_H de cero, con signo positivo o negativo.
    def margen(t):
        return 100.0 * (t["a_t"] - raiz) if t["bloque"] == "C_AT" else 1.2

    at = _equilibrios_con_margen(monkeypatch, margen)
    ylo, yhi = at["margen_en_intervalo_h"]
    lo, hi = at["intervalo_final"]
    medio = next(p for p in at["curva_sensibilidad"] if p["valor"] == pytest.approx(0.97))
    assert 0.0 < abs(medio["margen_h"]) <= campana.TOL_MARGEN_EQUILIBRIO_H
    assert ylo <= 0.0 < yhi
    assert lo < raiz < hi
    assert hi - lo == pytest.approx(0.005)
    assert at["valor_equilibrio_estimado"] == pytest.approx(raiz)


def test_salto_grande_no_monotono_no_interpola_raiz(monkeypatch):
    def margen(t):
        if t["bloque"] != "C_AT":
            return 1.2
        return 25.0 if t["a_t"] < 0.97 else -1.0

    at = _equilibrios_con_margen(monkeypatch, margen, m0=1.0)
    assert at["cruce_en_rango_valido"] is True
    assert at["curva_monotona"] is False
    assert at["valor_equilibrio_estimado"] is None
    assert at["margen_en_intervalo_h"] == [25.0, -1.0]
    assert "observacion" in at


def test_colapso_en_rejilla_deja_margen_none_sin_raiz_interpolada(monkeypatch):
    def margen(t):
        if t["bloque"] != "C_AT":
            return 1.2
        return None if t["a_t"] < 0.97 else 100.0 * (t["a_t"] - 0.968)

    at = _equilibrios_con_margen(monkeypatch, margen)
    assert {"valor": 0.965, "margen_h": None} in at["curva_sensibilidad"]
    assert at["curva_monotona"] is True
    assert at["intervalo_final"] == [0.965, 0.97]
    assert at["margen_en_intervalo_h"][0] is None
    assert at["valor_equilibrio_estimado"] is None


def test_worker_colapso_de_agosto_solo_es_dato_en_bloque_c(monkeypatch):
    assert issubclass(campana.ajuste.ColapsoCierreAgostoError, RuntimeError)

    def colapsa(*args, **kwargs):
        raise campana.ajuste.ColapsoCierreAgostoError("La línea no vació antes de terminar el cierre de agosto")

    monkeypatch.setattr(campana.ajuste, "correr_calendario", colapsa)
    tarea = {"bloque": "C_AT", "clave": "x", "reparto": 1.0, "semilla": campana.SEMILLA_INICIAL, "a_t": 0.965}
    fila = campana._simular_tarea_worker(tarea)["fila"]
    assert fila["margen_h"] is None
    assert fila["cumple"] is False
    assert fila["colapso_antes_agosto"] is True
    assert fila["a_t"] == 0.965

    with pytest.raises(campana.ajuste.ColapsoCierreAgostoError):
        campana._simular_tarea_worker({**tarea, "bloque": "A"})

    # Un RuntimeError ajeno no se confunde con el colapso aunque mencione el cierre de agosto.
    def otro_error(*args, **kwargs):
        raise RuntimeError("fallo del cierre de agosto en otro punto")

    monkeypatch.setattr(campana.ajuste, "correr_calendario", otro_error)
    with pytest.raises(RuntimeError, match="otro punto") as info:
        campana._simular_tarea_worker(tarea)
    assert not isinstance(info.value, campana.ajuste.ColapsoCierreAgostoError)


def _turno(sin, con):
    return {"bajas_sin_polivalencia": sin, "bajas_con_polivalencia": con}


def test_plano_0_detecta_diferencias_inducidas_en_bajas():
    base = [_turno({"CUL": 1}, {"mant_mec": 1, "lavado": 2}), _turno({}, {})]
    assert campana.contar_diferencias_bajas(base, copy.deepcopy(base)) == (0, 0, 0)

    solo_mant = copy.deepcopy(base)
    solo_mant[0]["bajas_con_polivalencia"]["mant_mec"] = 0
    assert campana.contar_diferencias_bajas(base, solo_mant) == (0, 1, 1)

    grupo_ausente = copy.deepcopy(base)
    del grupo_ausente[0]["bajas_con_polivalencia"]["mant_mec"]
    assert campana.contar_diferencias_bajas(base, grupo_ausente) == (0, 1, 1)

    no_mant = copy.deepcopy(base)
    no_mant[1] = _turno({"CUL": 2}, {"lavado": 1})
    assert campana.contar_diferencias_bajas(base, no_mant) == (1, 1, 0)

    with pytest.raises(ValueError):
        campana.contar_diferencias_bajas(base, base[:1])


def test_resumen_estres_existente_no_duplica_casos_crudos(monkeypatch):
    def caso(m):
        return {
            "margen_h": m, "cumple": True, "deficit_liberadas": {"CUL": 0},
            "espera_alm_ent_max": 5, "cabe_alm_ent": True,
        }

    ausencias = {
        "escenarios": {"e1": {"duracion_larga": 30}},
        "reparto_mecanico": 0.7,
        "casos": {"e1_s1": caso(10.0), "e1_s2": caso(12.0), "otro_s1": caso(99.0)},
    }

    def carga(ruta, *, pointer="", **opciones):
        if ruta == campana.DESTINO_AUSENCIAS:
            return ausencias
        if pointer == "/margen_por_corte":
            return {"36h": {"casos": 7, "margen_criterio_min_h": 12.2}}
        return {
            "c54.5_cov4_r100_s20261132_bajas_j200_36h": {"margen_criterio_h": 13.9},
            "c54.5_cov4_r100_s20261132_bajas_j30_25h+j200_25h": {"margen_criterio_h": 0.58},
        }

    monkeypatch.setattr(campana.datos, "load", carga)
    resumen = campana._resumen_estres_existente()

    esc = resumen["ausencias_fuera_sorteo_independiente"]["e1"]
    assert "casos" not in esc
    assert (esc["n_semillas"], esc["margen_min_h"], esc["margen_max_h"]) == (2, 10.0, 12.0)
    assert esc["todas_cumplen"] and esc["deficit_todos_cero"] and esc["todas_caben_alm_ent"]
    assert set(resumen["fuentes_sqlite"]) == {"ausencias", "reposicion_cortes", "reposicion_doble_corte"}
    assert resumen["cortes_suministro"]["un_corte_36h"]["casos"] == 7
