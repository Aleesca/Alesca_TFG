import pytest
import calcular_costes_maquinaria_cnc as mod


def test_capex_cnc_base():
    modelo = mod.calcular_modelo(mod._leer_entradas())
    assert modelo["totales_base"]["total_bloque_4_2a"]["capex_eur"] == pytest.approx(7304745.0)


def test_complementos_no_valoran_reserva():
    entradas = mod._leer_entradas()
    complementos = mod.calcular_modelo(entradas)["complementos_4_2a"]
    partidas = complementos["partidas"]
    assert partidas["instalacion"]["unidades"] == 51
    assert set(partidas["instalacion"]["componentes"]) == {"montaje", "puesta_en_marcha"}
    assert partidas["op20"]["unidades"] == 1
    assert partidas["configuracion_vmc"]["unidades"] == 13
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
    assert montaje["recorrido_z_utilizado_mm"] == 210
    assert montaje["limites"]["L2000"]["margen_superior_retirada_mm"] == 257.9
    for maquina in ("VF-6/40", "VF-6/50"):
        assert montaje["limites"][maquina]["margen_superior_retirada_mm"] > 0
    puente = complementos["sensibilidad_puente_no_incluido"]
    assert puente["voladizo_lateral_caja_centrada_mm"] == 27.6
    assert puente["margen_mesa_hrt310_mm"] < 0
    assert 0 < puente["margen_mesa_sin_placa_mm"] < giro["hipotesis_a_centrado_en_ancho_z_cero"]["margen_mesa_mm"]
    assert puente["capex_eur"]["min"] == 439470.78  # Descuenta los 37 contrapuntos.


def test_fresa_de_tapa_cabe_en_el_atc_de_serie():
    atc = mod.calcular_modelo(mod._leer_entradas())["complementos_4_2a"]["cribado_atc_tap_01"]
    for margen in ("margen_diametral_posiciones_alternas_mm", "margen_longitud_mm",
                   "margen_masa_sin_plaquitas_kg"):
        assert atc[margen] > 0
    assert atc["rpm_planeado"] < atc["rpm_maxima_fresa"]
    assert min(atc["holgura_xy_d1_zapata_mm"].values()) > 0
