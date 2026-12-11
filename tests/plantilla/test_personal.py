from dataclasses import replace
from simulacion_estocastica.personal import Fase, Operacion, Persona, Trabajo, buscar_dotacion, simular_personal

def fase(nombre, segundos, manual=True):
    return Fase(nombre, segundos, "servicio" if manual else None, "ensayo sintetico")

def operacion():
    return Operacion("OP", "equipo", 30, (fase("manual", 20), fase("auto", 10, False)))

def personas(cantidad):
    return [Persona(f"P{i}", frozenset({"servicio"})) for i in range(cantidad)]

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
