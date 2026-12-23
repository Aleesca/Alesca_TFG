import math

import calcular_costes_laboral as mod


def test_dos_medias_jornadas_de_distintos_roles_no_comparten_nomina():
    entradas = mod._leer_entradas()
    # 221 turnos completos: los que caben en la jornada anual de una persona.
    apertura = mod.J_2026 // 8 * 8
    entradas["apertura_h_anuales"] = apertura / 2
    entradas["puestos_turno"]["directos"] = {"culata": 1, "tapa": 1, "ciguenal": 0}
    central = mod.calcular_modelo(entradas)["totales_base_a0"]["central"]
    directo = central["subtotal_directo_planta"]
    assert directo["p_equivalente"] < 1
    assert directo["p_nomina"] == 2
    entradas["apertura_h_anuales"] = apertura
    completa = mod.calcular_modelo(entradas)["totales_base_a0"]["central"]
    assert directo["coste_anual_eur"] == completa["subtotal_directo_planta"]["coste_anual_eur"]


def test_la_nomina_reparte_turnos_completos_sin_pasar_de_la_jornada():
    entradas = mod._leer_entradas()
    turnos = entradas["apertura_h_anuales"] / 8
    central = mod.calcular_modelo(entradas)["totales_base_a0"]["central"]
    for rol in central["directo_por_familia"].values():
        assert math.ceil(rol["puestos_turno"] * turnos / rol["p_nomina"]) * 8 <= mod.J_2026
