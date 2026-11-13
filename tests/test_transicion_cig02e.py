"""Comprueba el diagnóstico geométrico, sin validar un proceso de corte."""

import math

import pytest

from calcular_transicion_cig02e import (
    angulo_interior_desde_arco,
    calcular,
    esquina_redondeada,
)


def test_arco_exterior_no_es_angulo_interior_del_rombo():
    assert angulo_interior_desde_arco(125) == 55
    assert angulo_interior_desde_arco(55) == 125


def test_volumen_contra_integracion_directa():
    rho, radius, n = 0.79375, 16, 20000
    # Integración independiente por coronas: altura residual fuera del círculo.
    step = rho / n
    volume = 0.0
    for i in range(n):
        v = (i + 0.5) * step
        width = rho - math.sqrt(rho * rho - (v - rho) ** 2)
        volume += 2 * math.pi * (radius + v) * width * step
    result = esquina_redondeada(rho, radius)
    assert result["volumen_revolucion_ideal_mm3"] == pytest.approx(volume, abs=1e-5)
    assert result["distancia_en_bisectriz_mm"] == pytest.approx(
        math.hypot(
            result["desviacion_por_coordenada_mm"],
            result["desviacion_por_coordenada_mm"],
        )
    )


@pytest.mark.parametrize("rho,r", [(0, 16), (-1, 16), (0.8, 0), (float("nan"), 16)])
def test_rechaza_radios_invalidos(rho, r):
    with pytest.raises(ValueError):
        esquina_redondeada(rho, r)


def test_cad_y_propuesta_se_mantienen_condicionales():
    result = calcular()  # Contrasta huellas CAD reales con la evidencia guardada.
    arc = result["arco_candidato"]
    assert all(c["en_arco"] for c in arc["contactos"].values())
    assert arc["angulo_interior_tangentes_grados"] == pytest.approx(55)
    profile = result["perfil_continuo_ideal"]
    rho = arc["radio_mm"]
    # Continuidad del enlace convexo con el final del cono y comienzo de cara.
    end = profile["cono_centro_extremos_x_r_mm"][-1]
    assert end == pytest.approx([-76 + rho / math.sqrt(2), 30 + rho / math.sqrt(2)])
    assert profile["cara_centro_x_mm"] == pytest.approx(-76 + rho)
    assert profile["parada_radio_centro_conservando_R17_mm"] - rho == pytest.approx(17)
    assert (
        result["separacion_axial_condicional"][
            "hasta_apoyo_R323_terminado_en_menos805_mm"
        ]
        > 0
    )
    assert result["separacion_axial_condicional"][
        "hasta_collar_R345_mm"
    ] == pytest.approx(0.267516007566826)
    assert result["estado"] == "propuesta_parcial_no_adoptada"


def test_arrastre_y_stock_inicial_no_quedan_aceptados():
    result = calcular()
    assert (
        result["diagnostico_nariz_contra_cono_H4"][
            "penetracion_radial_en_sobremetal_mm"
        ]
        > 1.6
    )
    assert result["separacion_axial_condicional"]["aceptacion_con_tolerancias"] is None
    cone = result["cargas_locales_hipoteticas"][0]
    assert not cone["criba_solo_par_una_motriz_50porciento"][-1][
        "reserva_solo_par_ideal"
    ]
    front = next(
        c
        for c in result["cargas_locales_hipoteticas"]
        if c["tramo"] == "Bprima_preparada"
    )
    assert front["punto_hipotetico_x_r_mm"] == pytest.approx([73, 18])
    assert sum(front["reacciones_tangenciales_N"]) == pytest.approx(-4000)
    assert front["reacciones_tangenciales_N"][1] == pytest.approx(-5636.734693877551)
