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
    assert giro["posicion_eje_a_en_pieza_mm"] is None
    assert giro["radio_barrido_mm"] is None
    assert giro["margen_mesa_sin_subplaca_mm"] is None
    assert giro["trayectoria_corte_cul_01_3"]["longitud_corte_x_mm"] == 463.5
    montaje = giro["montaje_indexado"]
    assert montaje["recorrido_z_utilizado_mm"] == 410
    assert montaje["limites"]["L2000"]["margen_superior_retirada_mm"] == 57.9
    for maquina in ("VF-6/40", "VF-6/50"):
        assert montaje["limites"][maquina]["margen_superior_retirada_mm"] < 0
    puente = complementos["sensibilidad_puente_no_incluido"]
    assert puente["voladizo_lateral_caja_centrada_mm"] == 27.6
    assert puente["margen_mesa_hrt310_mm"] < 0
    assert 0 < puente["margen_mesa_sin_placa_mm"] < giro["hipotesis_a_centrado_en_ancho_z_cero"]["margen_mesa_mm"]
    assert puente["capex_eur"]["min"] == 439470.78  # Descuenta los 37 contrapuntos.


def test_atc_solo_acredita_masa_parcial():
    atc = mod.calcular_modelo(mod._leer_entradas())["complementos_4_2a"]["cribado_atc_tap_01"]
    assert atc["masa_parcial_sin_tornillos_kg"] == pytest.approx(9.17944)
    assert atc["masa_conjunto_montado_kg"] is None
    assert atc["longitud_conjunto_montado_mm"] is None
    inferior, superior = atc["diametro_barrido_cad_mm"]
    assert atc["diametro_catalogo_dcx_mm"] < inferior <= superior
    assert {m for m, v in atc["margenes_diametrales_mm"].items()
            if v["margen_con_cilindro"] >= 0} == {"VF-6/50"}
