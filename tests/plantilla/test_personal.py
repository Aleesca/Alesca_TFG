"""Verifica atención, calendarios y lotes físicos en el motor de servicios."""

from dataclasses import replace
from itertools import pairwise

import pytest

from simulacion_estocastica.personal import (
    Fase,
    Operacion,
    Persona,
    Trabajo,
    buscar_dotacion,
    simular_personal,
)


def fase(nombre, segundos, manual=True):
    return Fase(nombre, segundos, "servicio" if manual else None, "ensayo sintetico")


def operacion():
    return Operacion("OP", "equipo", 30, (fase("manual", 20), fase("auto", 10, False)))


def personas(cantidad):
    return [Persona(f"P{i}", frozenset({"servicio"})) for i in range(cantidad)]


def trabajos():
    # Dos ciclos independientes sobre equipos distintos; comparten operarios.
    return [Trabajo("a", ("A",)), Trabajo("b", ("B",))]


def test_libera_persona_en_automatico_y_conserva_trabajo():
    operaciones = {
        "A": replace(operacion(), id="A", recurso="a"),
        "B": replace(operacion(), id="B", recurso="b"),
    }
    uno = simular_personal(trabajos(), operaciones, {"a": 1, "b": 1}, personas(1))
    dos = simular_personal(trabajos(), operaciones, {"a": 1, "b": 1}, personas(2))
    assert uno["fin_s"] == 50
    assert uno["trabajo_manual_s"] == dos["trabajo_manual_s"] == 40
    assert uno["espera_manual_maquina_s"] == 20
    assert dos["fin_s"] == 30
    assert uno["traza"][2]["inicio_s"] == 20


def test_ruta_conserva_maquina_entre_operaciones_contiguas():
    op = operacion()
    resultado = simular_personal(
        [Trabajo("a", ("OP", "OP")), Trabajo("b", ("OP",))],
        {"OP": op},
        {"equipo": 1},
        personas(2),
    )
    assert resultado["terminados_s"] == {"a": 60, "b": 90}
    assert resultado["cola_maquina_s"] == 60


def test_preparacion_campana_compartida_no_por_unidad_y_no_duplica_pieza():
    op = replace(
        operacion(),
        preparacion_s=10,
        preparacion_fases=(fase("prep", 10),),
        lote_preparacion=2,
        grupo_preparacion="campana",
    )
    resultado = simular_personal(
        [Trabajo("a", ("OP", "OP")), Trabajo("b", ("OP",))],
        {"OP": op},
        {"equipo": 2},
        personas(2),
    )
    assert sum(t["fase"] == "prep" for t in resultado["traza"]) == 1
    assert resultado["trabajo_manual_s"] == 70


def test_lote_fisico_no_divide_duracion_y_cuenta_productos():
    op = replace(operacion(), piezas_ciclo=36)
    resultado = simular_personal(
        [Trabajo("cesta", ("OP",), piezas=36)],
        {"OP": op},
        {"equipo": 1},
        personas(1),
        horizonte_s=25,
    )
    assert resultado["fin_s"] == 30
    assert resultado["piezas_terminadas"] == 36
    assert resultado["productos_horizonte"] == 0
    assert resultado["wip_horizonte"] == 36
    assert resultado["trabajo_manual_horizonte_s"] == 20
    with pytest.raises(ValueError, match="transformar lote"):
        simular_personal(
            [Trabajo("pieza", ("OP",))], {"OP": op}, {"equipo": 1}, personas(1)
        )


def test_calendario_sin_interrupcion_de_fase_y_corte_de_carga():
    persona = Persona("P", frozenset({"servicio"}), ((0, 15), (30, 60)))
    resultado = simular_personal(
        [Trabajo("a", ("OP",))],
        {"OP": operacion()},
        {"equipo": 1},
        [persona],
        horizonte_s=40,
    )
    assert resultado["fin_s"] == 60
    assert resultado["espera_manual_maquina_s"] == 30
    assert resultado["trabajo_manual_horizonte_s"] == 10
    with pytest.raises(ValueError, match="calendarios"):
        simular_personal(
            [Trabajo("a", ("OP",))],
            {"OP": operacion()},
            {"equipo": 1},
            [replace(persona, calendario=((0, 15),))],
        )


def test_fase_con_dos_personas_exige_ventana_comun():
    op = Operacion("OP", "equipo", 10, (replace(fase("tarea", 10), personas=2),))
    plantilla = [
        Persona("P1", frozenset({"servicio"}), ((0, 15), (30, 50))),
        Persona("P2", frozenset({"servicio"}), ((10, 20), (35, 50))),
    ]
    resultado = simular_personal(
        [Trabajo("a", ("OP",))], {"OP": op}, {"equipo": 1}, plantilla
    )
    assert resultado["fin_s"] == 45
    assert resultado["trabajo_manual_s"] == 20


@pytest.mark.parametrize(
    "op",
    [
        replace(operacion(), ciclo_s=31),
        replace(operacion(), preparacion_s=2),
        replace(operacion(), fases=(replace(fase("x", 30), fuente_o_hipotesis=""),)),
        replace(operacion(), fases=()),
    ],
)
def test_rechaza_fases_incompletas_y_no_suma_manual_sobre_ciclo(op):
    with pytest.raises(ValueError):
        simular_personal(
            [Trabajo("a", ("OP",))], {"OP": op}, {"equipo": 1}, personas(1)
        )


def test_rechaza_habilitacion_ausente():
    with pytest.raises(ValueError, match="habilitacion"):
        simular_personal(
            [Trabajo("a", ("OP",))], {"OP": operacion()}, {"equipo": 1}, []
        )


def test_busqueda_enumera_mismo_caso_hasta_plazo_y_no_finge_solucion():
    operaciones = {
        "A": replace(operacion(), id="A", recurso="a"),
        "B": replace(operacion(), id="B", recurso="b"),
    }
    resultado = buscar_dotacion(
        trabajos(), operaciones, {"a": 1, "b": 1}, {"servicio"}, maximo=3, plazo_s=35
    )
    assert resultado["dotacion"] == 2
    assert [c["resultado"]["fin_s"] for c in resultado["casos"]] == [50, 30]
    imposible = buscar_dotacion(
        trabajos(), operaciones, {"a": 1, "b": 1}, {"servicio"}, maximo=3, plazo_s=29
    )
    assert imposible["dotacion"] is None


def test_busqueda_reconoce_dotacion_incapaz_de_tarea_bipersonal():
    op = Operacion("OP", "equipo", 10, (replace(fase("tarea", 10), personas=2),))
    resultado = buscar_dotacion(
        [Trabajo("a", ("OP",))],
        {"OP": op},
        {"equipo": 1},
        {"servicio"},
        maximo=3,
        plazo_s=10,
    )
    assert resultado["dotacion"] == 2
    assert resultado["casos"][0]["resultado"] is None


def test_conservacion_y_ausencia_de_solapes_en_tareas_de_servicio():
    op = operacion()
    tareas = [Trabajo(f"T{i:02d}", ("OP",), llegada_s=i * 3) for i in range(30)]
    resultado = simular_personal(tareas, {"OP": op}, {"equipo": 3}, personas(2))
    assert resultado["piezas_terminadas"] == 30
    assert resultado["trabajo_manual_s"] == 600
    assert resultado["wip_horizonte"] == 0
    for persona in personas(2):
        tramos = sorted(
            (t["inicio_s"], t["fin_s"])
            for t in resultado["traza"]
            if persona.id in t["personas"]
        )
        assert all(a[1] <= b[0] for a, b in pairwise(tramos))
    for maquina in range(3):
        tramos = sorted(
            (t["inicio_s"], t["fin_s"])
            for t in resultado["traza"]
            if t["maquina"] == maquina
        )
        assert all(a[1] <= b[0] for a, b in pairwise(tramos))
