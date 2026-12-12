import pytest
import calcular_costes_maquinaria_cnc as mod


def test_capex_cnc_base():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo["totales_base"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(7304745.0)


def test_complementos_no_valoran_atc_ni_reserva():
    entradas = mod._leer_entradas()
    complementos = mod.calcular_modelo(entradas)["complementos_4_2a"]
    partidas = complementos["partidas"]
    assert partidas["compatibilidad_atc_tap"]["capex_eur"] is None
    assert partidas["entrega_instalacion"]["unidades"] == 51
    assert partidas["op20"]["unidades"] == 1
    for extremo in ("min", "max"):
        capex = complementos["total_conciliado_capex_eur"][extremo]
        cuota = complementos["total_conciliado_amortizacion_anual_eur"][extremo]
        assert cuota == pytest.approx(capex * 0.12, abs=0.005)


def test_giro_culata_con_hrt450_es_un_cribado_no_una_validacion():
    complementos = mod.calcular_modelo(mod._leer_entradas())["complementos_4_2a"]
    giro = complementos["cribado_geometrico_cul_01_3"]
    assert giro["diametro_barrido_mm"] == pytest.approx(411.83, abs=0.01)
    assert giro["margen_mesa_sin_subplaca_mm"] == pytest.approx(86.19, abs=0.01)
    assert "faltan" in giro["estado"]
