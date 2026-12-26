"""Leyes de avería por tipo de las máquinas y de los vehículos."""

import numpy as np
import pytest

import calcular_leyes_averia as leyes
import contrastar_disponibilidad_estocastica as cde
from simulador import planta


@pytest.fixture(scope="module")
def maquinas():
    ocupacion = dict.fromkeys((*leyes.CENTROS, *leyes.COMPARABLES), 0.6)
    base, real, _ = leyes.calcular_maquinas(leyes.calcular_centro(), ocupacion)
    return [base, real]


def test_cola_de_la_lognormal_coincide_con_una_muestra():
    media, desviacion, limite = 4.04, 13.44, 8.0
    varianza = np.log1p((desviacion / media) ** 2)
    muestra = np.random.default_rng(1).lognormal(
        np.log(media) - varianza / 2, np.sqrt(varianza), 2_000_000
    )
    cola = muestra[muestra > limite]
    probabilidad, primero, _ = leyes._momentos_cola(media, desviacion, limite)
    assert probabilidad == pytest.approx(cola.size / muestra.size, rel=0.01)
    assert primero / probabilidad == pytest.approx(cola.mean(), rel=0.02)


def test_todas_las_maquinas_tienen_ley_en_los_dos_escenarios(maquinas):
    con_ley = (set(planta.entradas()[1]) - cde.RECURSOS_MANUALES) | {
        "control_final_OP140"
    }
    assert [set(leyes_escenario) for leyes_escenario in maquinas] == [con_ley] * 2


def test_la_linea_real_solo_cambia_la_frecuencia_publicada(maquinas):
    base, real = maquinas
    for recurso, ley in base.items():
        assert ley["disponibilidad"] == pytest.approx(0.996)
        assert real[recurso]["tipos"].keys() == ley["tipos"].keys()
        if "mayor" in ley["tipos"] and recurso not in leyes.CENTROS:
            por_hora = [
                x[recurso]["tipos"]["mayor"]["peso"] / x[recurso]["media_ttf_h"]
                for x in (base, real)
            ]
            assert por_hora[0] == pytest.approx(por_hora[1])


def test_las_medidas_acortan_las_mayores_sin_cambiar_su_frecuencia():
    parque = planta.entradas()[1]
    real, medidas = (
        cde._politica_disponibilidad(
            parque, cde.escenario_disponibilidad(e)
        ).leyes_por_recurso
        for e in ("linea_real", "real_medidas")
    )
    for recurso, ley in real.items():
        con_medidas = medidas[recurso]
        assert con_medidas.media_ttf_s == ley.media_ttf_s
        assert [t.peso for t in con_medidas.tipos] == [t.peso for t in ley.tipos]
        assert con_medidas.tipos[0] == ley.tipos[0]
        if len(ley.tipos) == 1:
            continue
        horas = con_medidas.tipos[1].media_reparacion_s / 3600
        assert horas < ley.tipos[1].media_reparacion_s / 3600
        assert (horas == leyes.LIMITE_MAYOR_H + leyes.TRAER_CONJUNTO_H) == (
            recurso in cde.CONJUNTOS_EN_PLANTA
        )


def test_el_escenario_por_tipos_lleva_al_motor_las_visitas_del_tecnico():
    parque = {"horno_revenido_OP80": 3, "recepcion": 1}
    politica = cde._politica_disponibilidad(
        parque, cde.escenario_disponibilidad("linea_real")
    )
    assert set(politica.leyes_por_recurso) == {"horno_revenido_OP80"}
    rutinaria, mayor = politica.leyes_por_recurso["horno_revenido_OP80"].tipos
    assert rutinaria.trabajo_inicial_s is None
    assert (mayor.trabajo_inicial_s, mayor.trabajo_final_s, mayor.rearranque_s) == (
        0.5 * 3600,
        5 * 3600,
        1.5 * 3600,
    )
    flota = cde.opciones_por_tipo({"Al": 7})
    assert flota["reservas_flota"] == {"Al": (1, 1800.0)}
    assert flota["leyes_flota"]["Al"].tipos[1].nombre == "mayor"
