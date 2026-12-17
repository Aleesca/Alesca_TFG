import calcular_costes_laboral as mod


def test_dos_medias_jornadas_de_distintos_roles_no_comparten_nomina():
    entradas = mod._leer_entradas()
    entradas["apertura_h_anuales"] = mod.J_2026 / 2
    entradas["puestos_turno"]["directos"] = {"culata": 1, "tapa": 1, "ciguenal": 0}
    central = mod.calcular_modelo(entradas)["totales_base_a0"]["central"]
    directo = central["subtotal_directo_planta"]
    assert directo["p_equivalente"] == 1
    assert directo["p_nomina"] == 2
    entradas["apertura_h_anuales"] = mod.J_2026
    completa = mod.calcular_modelo(entradas)["totales_base_a0"]["central"]
    assert directo["coste_anual_eur"] == completa["subtotal_directo_planta"]["coste_anual_eur"]
