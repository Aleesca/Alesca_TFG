"""Leyes de avería por tipo de las máquinas y de los vehículos."""

import numpy as np
import pytest

import calcular_leyes_averia as leyes
import contrastar_disponibilidad_estocastica as cde
from simulador import planta


@pytest.fixture(scope="module")
def registro():
    return leyes.calcular()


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


def test_ley_comun_fija_frecuencia_con_entrega_y_acorta_solo_conjuntos_en_planta(
    registro,
):
    con_ley = (set(planta.entradas()[1]) - cde.RECURSOS_MANUALES) | {
        "control_final_OP140"
    }
    en_planta = set(cde.CONJUNTOS_EN_PLANTA)
    assert set(registro["maquinas"]) == {"A996_medidas", "A990_medidas"}
    for esc_id, objetivo in (("A996_medidas", 0.996), ("A990_medidas", 0.99)):
        maquinas = registro["maquinas"][esc_id]
        assert set(maquinas) == con_ley
        con_mayores = {r: ley for r, ley in maquinas.items() if r != "control_final_OP140"}
        ttfs = {round(ley["media_ttf_h"], 9) for ley in con_mayores.values()}
        assert len(ttfs) == 1
        for recurso, ley in con_mayores.items():
            rutinaria, mayor = ley["tipos"]["rutinaria"], ley["tipos"]["mayor"]
            assert rutinaria == {
                "peso": pytest.approx(1 - registro["centros_publicados"]["parte_mayores"]),
                "media_h": pytest.approx(0.75),
                "sigma": pytest.approx(0.95),
            }
            esperada_h = 8.5 if recurso in en_planta else 32.0
            assert mayor["media_h"] == pytest.approx(esperada_h)
            assert mayor["fija_h"] == pytest.approx(esperada_h)
            assert mayor["sigma"] is None
            if recurso in en_planta:
                assert ley["disponibilidad"] > objetivo
            else:
                assert ley["disponibilidad"] == pytest.approx(objetivo)
            if recurso == "celda_induccion_OP70":
                assert mayor["mecanica"] == 0.0
            else:
                assert "mecanica" not in mayor
        op140 = maquinas["control_final_OP140"]
        assert list(op140["tipos"]) == ["rutinaria"]
        assert op140["disponibilidad"] == pytest.approx(objetivo)


def test_vehiculos_a_disponibilidad_contratada_con_duracion_fija(registro):
    veh = registro["vehiculos"]["ley"]
    assert veh["disponibilidad"] == pytest.approx(0.95)
    for tipo in veh["tipos"].values():
        assert tipo["sigma"] is None
        assert tipo["fija_h"] == pytest.approx(tipo["media_h"])


def test_el_escenario_por_tipos_lleva_al_motor_las_visitas_del_tecnico():
    parque = {
        "horno_revenido_OP80": 3,
        "celda_induccion_OP70": 2,
        "control_final_OP140": 2,
        "recepcion": 1,
    }
    politica = cde._politica_disponibilidad(
        parque, cde.escenario_disponibilidad("A996_medidas")
    )
    assert set(politica.leyes_por_recurso) == {
        "horno_revenido_OP80",
        "celda_induccion_OP70",
        "control_final_OP140",
    }
    rutinaria, mayor = politica.leyes_por_recurso["horno_revenido_OP80"].tipos
    assert rutinaria.trabajo_inicial_s is None
    assert (mayor.trabajo_inicial_s, mayor.trabajo_final_s, mayor.rearranque_s) == (
        0.5 * 3600,
        5 * 3600,
        1.5 * 3600,
    )
    assert mayor.media_reparacion_s == mayor.fija_s == 8.5 * 3600
    assert politica.leyes_por_recurso["celda_induccion_OP70"].tipos[1].mecanica == 0.0
    assert len(politica.leyes_por_recurso["control_final_OP140"].tipos) == 1
    flota = cde.opciones_por_tipo({"Al": 7})
    assert flota["reservas_flota"] == {"Al": (1, 1800.0)}
    assert flota["leyes_flota"]["Al"].tipos[1].nombre == "mayor"
