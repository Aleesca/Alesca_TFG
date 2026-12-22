import pytest

import ensayar_prueba_conjunta_u45 as conjunta
from ensayar_capacidad_reparto_u45 import _preparar_politica, configurar_entradas
from reparto_u45 import DOTACION, ZONA_POR_RECURSO
from simulacion_estocastica.muestreo import flujos


def test_el_corte_electrico_para_y_reanuda_todas_las_maquinas_a_la_vez(monkeypatch):
    rutas, parque, takt, opciones = configurar_entradas(DOTACION, ZONA_POR_RECURSO, semilla=20263041)
    inicio, duracion = 5 * 3600.0, 3600.0
    unidades = [(r, i) for r, n in parque.items() for i in range(n)]
    opciones |= {
        "corte_electrico": (inicio, duracion),
        "paradas_fijadas": tuple((r, i, inicio, duracion) for r, i in unidades),
    }
    monkeypatch.setattr(conjunta.piloto, "MotorPiloto", conjunta.MotorCorteElectrico)
    resumen, _, _ = conjunta.piloto._correr(
        (rutas, parque, takt, opciones), 600, _preparar_politica(parque), next(flujos(20263041, 1))
    )
    hechas = resumen["paradas_fijadas_hechas"]
    assert sorted(p[:2] for p in hechas) == sorted(unidades)
    # Con cuatro técnicos para más de cien máquinas, esperarlos alargaría el corte varias horas.
    # Solo acaba más tarde la que ya estaba averiada o la que seguía bloqueada con su pieza.
    puntuales = [p for p in hechas if p[3] == pytest.approx(inicio + duracion)]
    assert len(puntuales) > 0.9 * len(unidades)
    assert min(p[3] for p in hechas) == pytest.approx(inicio + duracion)


@pytest.mark.parametrize(
    ("margenes", "elegido", "usado"),
    [
        ({"3+3": 25, "4+2": 40, "4+3": 40}, "3+3", [3, 3]),
        ({"3+3": 20, "4+2": 25, "4+3": 40}, "4+2", [4, 2]),
        ({"3+3": 20, "4+2": 10, "4+3": 25}, "4+3", [4, 3]),
        # Ninguno supera la cota: las emergencias van sobre el de mayor margen al 98 %.
        ({"3+3": 12, "4+2": 10, "4+3": 15}, None, [4, 3]),
    ],
)
def test_solo_se_pasa_al_reparto_siguiente_si_falla_el_anterior(margenes, elegido, usado):
    filas = [
        {
            "caso": caso,
            "deficit_liberadas": {"CIG": 0},
            "cabe_almacen": True,
            # Al 99,6 % todos cumplen: basta un año al 98 % para rechazar el reparto.
            "margen_h": 50.0
            if caso["a_t"] > conjunta.EXIGENTE
            else margenes[conjunta.personal.nombre(caso["zonas"])] + (caso["semilla"] != 20263021),
        }
        for caso in conjunta.casos_base()
    ]
    eleccion = conjunta.elegir(filas)
    assert eleccion["elegido"] == elegido
    assert eleccion["para_emergencias"] == usado
    assert eleccion["semilla_critica"] == 20263021
