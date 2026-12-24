import pytest

import ensayar_prueba_conjunta as conjunta
from dimensionar_ajuste_minimo import politica_nominal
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
        "margen_h": conjunta.COTA_SEMANAL_H + 0.01,
        "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
        "cabe_almacen": True,
        "alm_ent": {"liberados_min_culata": 0, "liberados_min_tapa": 5, "ocupados_max_conjunto": 661},
        **cambios,
    }


def test_la_cota_semanal_sale_del_registro_de_paradas():
    assert conjunta.COTA_SEMANAL_H == 21.6


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({}, True),
        ({"margen_h": conjunta.COTA_SEMANAL_H}, False),
        ({"margen_h": None}, False),
        ({"deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 1}}, False),
        ({"cabe_almacen": False}, False),
        ({"alm_ent": {"liberados_min_culata": 40, "liberados_min_tapa": -1}}, False),
    ],
)
def test_la_aceptacion_conjunta_exige_todas_las_condiciones(cambios, esperado):
    assert conjunta.acepta(_fila(**cambios)) is esperado


def test_con_un_generador_por_rol_solo_cambian_las_bajas_de_ciguenal():
    a, b = (conjunta.bajas_turnos(z, 20263021, crn_por_rol=True) for z in conjunta.REPARTOS_CRN)

    def bajas(turnos, clave, grupos):
        return [{g: t[clave].get(g, 0) for g in grupos} for t in turnos]

    diseno, mantenimiento = conjunta.diseno, conjunta.prog.ROLES_MANTENIMIENTO
    assert len(a) == len(b) == 705
    for grupos in (mantenimiento, diseno.GRUPOS_AL):
        propias = bajas(a, "bajas_sin_polivalencia", grupos)
        assert any(any(t.values()) for t in propias)
        assert propias == bajas(b, "bajas_sin_polivalencia", grupos)
    # El motor usa las bajas tras las cesiones: mantenimiento no cede ni recibe a nadie.
    assert bajas(a, "bajas_con_polivalencia", mantenimiento) == bajas(b, "bajas_con_polivalencia", mantenimiento)
    assert bajas(a, "bajas_sin_polivalencia", diseno.GRUPOS_CIG) != bajas(
        b, "bajas_sin_polivalencia", diseno.GRUPOS_CIG
    )


def test_la_diferencia_emparejada_resta_cada_semilla_y_da_el_intervalo_t():
    deltas = dict(zip(conjunta.SEMILLAS, (1.0, 2.0, 3.0), strict=True))
    casos = {
        c["clave"]: {
            "caso": c,
            "margen_h": c["semilla"] % 100 + (deltas[c["semilla"]] if c["zonas"] == [4, 3] else 0.0),
            "acepta_conjunta": c["zonas"] == [4, 3],
        }
        for c in conjunta.casos_crn()
    }
    assert len(casos) == 12
    for fila in conjunta.comparar_crn(casos).values():
        assert fila["media_h"] == pytest.approx(2.0)
        # t(0,975; 2 gl) = 4,303 y desviación 1 h con n = 3.
        assert fila["ic95_h"] == pytest.approx([2 - 4.303 / 3**0.5, 2 + 4.303 / 3**0.5])
        assert fila["aceptados"] == {"4+2": 0, "4+3": 3}


def test_con_menos_disponibilidad_cul03_respalda_menos_a_tap03():
    parque = planta.entradas()[1]

    def parada_s(disponibilidad):
        paradas = conjunta.paradas_emergencia("TAP03_48h_con_CUL03", parque, disponibilidad)
        return sum(p[3] for p in paradas["paradas_extra"])

    assert parada_s(None) < parada_s(conjunta.EXIGENTE) < conjunta.AVERIA_TAP03_H * 3600


@pytest.mark.parametrize(
    ("margenes", "elegido", "usado"),
    [
        ({"4+2": 25, "3+3": 40, "4+3": 40}, "4+2", [4, 2]),
        ({"4+2": 20, "3+3": 25, "4+3": 40}, "3+3", [3, 3]),
        ({"4+2": 20, "3+3": 10, "4+3": 25}, "4+3", [4, 3]),
        # Ninguno supera la cota: las emergencias van sobre el de mayor margen al 98 %.
        ({"4+2": 12, "3+3": 10, "4+3": 15}, None, [4, 3]),
    ],
)
def test_solo_se_pasa_al_reparto_siguiente_si_falla_el_anterior(margenes, elegido, usado):
    filas = [
        _fila(
            caso=caso,
            # Al 99,6 % todos cumplen: basta un año al 98 % para rechazar el reparto.
            margen_h=50.0
            if caso["a_t"] > conjunta.EXIGENTE
            else margenes[conjunta.personal.nombre(caso["zonas"])] + (caso["semilla"] != 20263021),
        )
        for caso in conjunta.casos_base()
    ]
    eleccion = conjunta.elegir(filas)
    assert eleccion["elegido"] == elegido
    assert eleccion["para_emergencias"] == usado
    assert eleccion["semilla_critica"] == 20263021
