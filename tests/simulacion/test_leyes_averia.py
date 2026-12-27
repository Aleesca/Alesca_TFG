"""Leyes de avería por tipo de las máquinas y de los vehículos."""

import numpy as np
import pytest

import calcular_leyes_averia as leyes
from simulador import planta


def test_cola_de_la_lognormal_coincide_con_una_muestra():
    media, desviacion, limite = 4.04, 13.44, 8.0
    varianza = np.log1p((desviacion / media) ** 2)
    muestra = np.random.default_rng(1).lognormal(
        np.log(media) - varianza / 2, np.sqrt(varianza), 2_000_000
    )
    cola = muestra[muestra > limite]
    probabilidad = leyes._probabilidad_cola(media, desviacion, limite)
    assert probabilidad == pytest.approx(cola.size / muestra.size, rel=0.01)


def test_la_planta_promedia_la_disponibilidad_objetivo():
    parque = planta.entradas()[1]
    for escenario, objetivo in (("A990_medidas", 0.99), ("A980_medidas", 0.98)):
        maquinas = dict(leyes.calcular()["maquinas"][escenario])
        # El control final no tiene averías mayores y cumple el objetivo por su cuenta.
        control = maquinas.pop("control_final_OP140")
        assert control["disponibilidad"] == pytest.approx(objetivo)
        (entre_averias_h,) = {round(ley["media_ttf_h"], 9) for ley in maquinas.values()}
        reparacion_h = np.average(
            [ley["media_reparacion_h"] for ley in maquinas.values()],
            weights=[parque[r] for r in maquinas],
        )
        assert entre_averias_h / (entre_averias_h + reparacion_h) == pytest.approx(objetivo)
