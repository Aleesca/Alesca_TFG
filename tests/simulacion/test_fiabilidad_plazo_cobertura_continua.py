"""Cotas, regla de decisión y búsqueda del equilibrio de la campaña de fiabilidad."""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor

import pytest

import ensayar_fiabilidad_plazo_cobertura_continua as campana
import modelo_rechazo_produccion as rechazo


def test_cupos_para_eta_exacto():
    cupos = campana.cupos_para_eta(0.985)
    for f, n in cupos.items():
        destructivas = campana.piloto.muestras_destructivas(f, n)
        assert math.floor(n * 0.985) - destructivas >= 300_000
        assert (
            math.floor((n - 1) * 0.985) - campana.piloto.muestras_destructivas(f, n - 1) < 300_000
        )


def test_equivalencia_p_u_desde_cupo():
    criterio = campana.ajuste.criterio_riesgo()
    eq = campana.equivalencia_p_u_desde_cupo(criterio["cupos_liberadas"]["CIG"])
    assert math.isclose(eq["p_u_equivalente"], criterio["p_U"], abs_tol=1e-4)


@pytest.mark.parametrize("fallos", [1, 5])
def test_la_cota_exacta_de_fiabilidad_deja_el_riesgo_en_la_cola_binomial(fallos):
    cota = campana.clopper_pearson_inferior(fallos, 59, 0.05)
    assert rechazo.binomial_cdf(fallos, 59, 1 - cota) == pytest.approx(0.05)


@pytest.mark.parametrize(
    ("incumplimientos", "margen_h", "cabe_alm_pt", "cumple_contraste", "regla"),
    [
        (0, 25.0, True, True, "cierre_plazo_y_alm_pt_pendiente_alm_ent"),
        # Quedan menos de 8 h tras la parada semanal, o falla el otro reparto de averías.
        (0, 24.0, True, True, "revision_cola_extrema"),
        (0, 25.0, True, False, "revision_cola_extrema"),
        (0, 25.0, False, True, "incumplimiento"),
        (1, 25.0, True, True, "incumplimiento"),
    ],
)
def test_regla_de_decision(incumplimientos, margen_h, cabe_alm_pt, cumple_contraste, regla):
    bloque_a = {
        "n_semillas": 59,
        "incumplimientos": incumplimientos,
        "distribucion_margen_h": {"min": margen_h},
        "verificacion_capacidad_interna": {"todas_caben_alm_pt_325": cabe_alm_pt},
    }
    bloque_b = {"contraste_reparto_peores_a": {"x": {"cumple": cumple_contraste}}}
    decision = campana.evaluar_regla_decision(bloque_a, bloque_b, cota_semanal_h=16.1)
    assert decision["regla_predeclarada"] == regla


def test_no_se_reanuda_una_campana_guardada_con_otra_planta(tmp_path, monkeypatch):
    ruta = tmp_path / "checkpoint.jsonl"
    campana._anexar_checkpoint(ruta, "A", "k", {"margen_h": 1.0})
    assert campana._cargar_checkpoint(ruta) == {("A", "k"): {"margen_h": 1.0}}
    monkeypatch.setattr(campana.planta, "CUARENTENA_S", campana.planta.CUARENTENA_S + 1)
    campana.huella_configuracion.cache_clear()
    with pytest.raises(ValueError, match="huella"):
        campana._cargar_checkpoint(ruta)
    campana.huella_configuracion.cache_clear()


@pytest.mark.parametrize(
    ("margen", "intervalo", "raiz"),
    [
        (lambda a_t: 100 * (a_t - 0.968), [0.96, 0.97], 0.968),
        (lambda a_t: 100 * (a_t - 0.972), [0.97, 0.98], 0.972),
        # Un salto grande o un colapso de la línea no permiten interpolar la raíz.
        (lambda a_t: 25.0 if a_t < 0.97 else -1.0, [0.9696875, 0.97], None),
        (lambda a_t: None if a_t < 0.97 else 100 * (a_t - 0.968), [0.96, 0.97], None),
    ],
)
def test_la_disponibilidad_de_equilibrio_queda_entre_dos_margenes_de_signo_contrario(
    monkeypatch, margen, intervalo, raiz
):
    def simular(tarea):
        margen_h = margen(tarea["a_t"]) if tarea["bloque"] == "C_AT" else 1.2
        fila = {"margen_h": margen_h, "cumple": True, "espera_alm_ent_max": 0, "duracion_s": 0.0}
        return {**tarea, "fila": fila}

    monkeypatch.setattr(campana, "_simular_tarea_worker", simular)
    with ThreadPoolExecutor(1) as pool:
        resultado, _ = campana._buscar_equilibrios_bloque_c(
            pool, campana.SEMILLA_INICIAL, {"margen_h": margen(0.996)}, {}, None
        )
    assert resultado["A_T"]["intervalo_final"] == pytest.approx(intervalo)
    assert resultado["A_T"]["valor_equilibrio_estimado"] == (raiz and pytest.approx(raiz))
