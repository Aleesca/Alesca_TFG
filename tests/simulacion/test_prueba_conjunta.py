import pytest

import ensayar_prueba_conjunta as conjunta
from corte_anual import politica_nominal
from simulacion_estocastica.muestreo import flujos
from simulador import planta


def test_el_corte_electrico_para_y_reanuda_todas_las_maquinas_a_la_vez():
    rutas, parque, takt, opciones = planta.entradas(semilla=20263041)
    inicio, duracion = 5 * 3600.0, 3600.0
    unidades = [(r, i) for r, n in parque.items() for i in range(n)]
    opciones |= {
        "corte_electrico": (inicio, duracion),
        "paradas_fijadas": tuple((r, i, inicio, duracion) for r, i in unidades),
    }
    resumen, _, _ = conjunta.piloto._correr(
        (rutas, parque, takt, opciones), 600, politica_nominal(parque), next(flujos(20263041, 1))
    )
    hechas = resumen["paradas_fijadas_hechas"]
    assert sorted(p[:2] for p in hechas) == sorted(unidades)
    # Con cuatro técnicos para más de cien máquinas, esperarlos alargaría el corte varias horas.
    # Solo acaba más tarde la que ya estaba averiada o la que seguía bloqueada con su pieza.
    puntuales = [p for p in hechas if p[3] == pytest.approx(inicio + duracion)]
    assert len(puntuales) > 0.9 * len(unidades)
    assert min(p[3] for p in hechas) == pytest.approx(inicio + duracion)


def _fila(**cambios):
    """Año que cumple todas las condiciones de la aceptación conjunta, salvo ``cambios``."""
    return {
        "margen_h": conjunta.fiab.cota_semanal_h() + 0.01,
        "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
        "cabe_almacen": True,
        "alm_ent": {
            "liberados_min_culata": 0,
            "liberados_min_tapa": 5,
            "ocupados_max_conjunto": 661,
        },
        **cambios,
    }


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({}, True),
        ({"margen_h": conjunta.fiab.cota_semanal_h()}, False),
        ({"margen_h": None}, False),
        ({"deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 1}}, False),
        ({"cabe_almacen": False}, False),
        ({"alm_ent": {"liberados_min_culata": 40, "liberados_min_tapa": -1}}, False),
    ],
)
def test_la_aceptacion_conjunta_exige_todas_las_condiciones(cambios, esperado):
    assert conjunta.acepta(_fila(**cambios)) is esperado


@pytest.mark.parametrize(
    ("margenes", "elegido", "usado"),
    [
        ({"5+2": 25, "3+3": 40, "4+3": 40}, "5+2", [5, 2]),
        ({"5+2": 15, "3+3": 25, "4+3": 40}, "3+3", [3, 3]),
        ({"5+2": 15, "3+3": 10, "4+3": 25}, "4+3", [4, 3]),
        # Ninguno supera la cota: las emergencias van sobre el de mayor margen.
        ({"5+2": 12, "3+3": 10, "4+3": 15}, None, [4, 3]),
    ],
)
def test_solo_se_pasa_al_reparto_siguiente_si_falla_el_anterior(margenes, elegido, usado):
    filas = [
        _fila(
            caso=caso,
            # Los años con la disponibilidad exigente no deciden, aunque todos incumplan.
            margen_h=-50.0
            if caso["a_t"] == conjunta.EXIGENTE
            else margenes[conjunta.personal.nombre(caso["zonas"])]
            + (caso["semilla"] != conjunta.SEMILLAS[-1]),
        )
        for caso in conjunta.casos_base()
    ]
    eleccion = conjunta.elegir(filas)
    assert eleccion["elegido"] == elegido
    assert eleccion["para_emergencias"] == usado
    assert eleccion["semilla_critica"] == conjunta.SEMILLAS[-1]
