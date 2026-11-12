import math

import pytest

from calcular_verificaciones_cig02e import (
    calcular,
    friccion_cilindrica,
    reacciones_transversales,
)


@pytest.mark.parametrize("x", [-658.7, -372, 70])
@pytest.mark.parametrize("fuerza", [-4000, 2000])
def test_equilibrio_de_fuerzas_y_momentos_con_voladizos(x, fuerza):
    a, b = -617.5, -127.5
    r1, r2 = reacciones_transversales(a, b, x, fuerza)
    assert math.isclose(r1 + r2, -fuerza, abs_tol=1e-9)
    assert math.isclose(r1 * a + r2 * b + fuerza * x, 0, abs_tol=1e-7)
    if x < a or x > b:
        assert r1 * r2 < 0


def test_axial_y_par_consumen_la_misma_friccion():
    # Triángulo 3-4-5 N: capacidad = demanda no deja reserva.
    limite = friccion_cilindrica(50, 0.1, 10, 0.03, 4)
    assert limite["utilizacion_global"] == 1
    assert not limite["reserva_global_ideal"]
    assert friccion_cilindrica(50, 0.1, 10, 0.03, 0)["reserva_global_ideal"]
    assert friccion_cilindrica(50, 0.1, 10, 0, 4)["reserva_global_ideal"]


@pytest.mark.parametrize(
    "valores",
    [
        (0, 0.1, 10, 1, 1),
        (10, -1, 10, 1, 1),
        (10, 0.1, 0, 1, 1),
        (10, 0.1, 1, math.nan, 1),
    ],
)
def test_rechaza_entradas_no_fisicas(valores):
    with pytest.raises(ValueError):
        friccion_cilindrica(*valores)


def test_la_criba_no_reutiliza_el_par_C6_ni_cierra_transferencia():
    result = calcular()
    brida, nariz = result["escenarios"]
    assert math.isclose(brida["par_solo_corte_hipotetico_Nm"], 308)
    assert math.isclose(nariz["par_solo_corte_hipotetico_Nm"], 68)
    assert all(not s["reserva_global_ideal"] for s in brida["sensibilidad_friccion"])
    assert math.isclose(
        brida["sensibilidad_friccion"][0]["capacidad_solo_par_Nm"], 48.45
    )
    t = result["transferencia_nominal"]
    assert math.isclose(t["residuo_cadena_nominal_mm"], 0, abs_tol=1e-10)
    assert t["incertidumbre_transferencia_mm"] is None
    assert t["limite_axial_mm"] is None
    assert t["aceptacion"] is None
