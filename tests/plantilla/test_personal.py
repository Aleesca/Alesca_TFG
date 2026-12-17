from simulacion_estocastica.personal import (
    Fase,
    Operacion,
    Persona,
    Trabajo,
    simular_personal,
)


def test_preparacion_campana_compartida_no_por_unidad_y_no_duplica_pieza():
    op = Operacion(
        "OP",
        "equipo",
        30,
        (Fase("manual", 20, "servicio", "ensayo"), Fase("auto", 10, None, "ensayo")),
        preparacion_s=10,
        preparacion_fases=(Fase("prep", 10, "servicio", "ensayo"),),
        lote_preparacion=2,
        grupo_preparacion="campana",
    )
    resultado = simular_personal(
        [Trabajo("a", ("OP", "OP")), Trabajo("b", ("OP",))],
        {"OP": op},
        {"equipo": 2},
        [Persona(nombre, frozenset({"servicio"})) for nombre in ("P1", "P2")],
    )
    assert sum(t["fase"] == "prep" for t in resultado["traza"]) == 1
    assert resultado["trabajo_manual_s"] == 70


def test_fase_con_dos_personas_exige_ventana_comun():
    op = Operacion(
        "OP", "equipo", 10, (Fase("tarea", 10, "servicio", "ensayo", personas=2),)
    )
    plantilla = [
        Persona("P1", frozenset({"servicio"}), ((0, 15), (30, 50))),
        Persona("P2", frozenset({"servicio"}), ((10, 20), (35, 50))),
    ]
    resultado = simular_personal(
        [Trabajo("a", ("OP",))], {"OP": op}, {"equipo": 1}, plantilla
    )
    assert resultado["fin_s"] == 45
    assert resultado["trabajo_manual_s"] == 20
