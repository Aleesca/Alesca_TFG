import pytest

import almacen_datos as datos
import calcular_costes_maquinaria_cnc as mod


def test_resultado_publicado_coincide():
    publicado = datos.load(mod.DESTINO)
    publicado.pop("fuentes")  # La publicación añade las referencias al modelo.
    assert publicado == mod.calcular_modelo(mod._leer_entradas())


def test_complementos_amortizan_el_capex_conciliado():
    entradas = mod._leer_entradas()
    complementos = mod.calcular_modelo(entradas)["complementos_4_2a"]
    partidas = complementos["partidas"]
    assert set(partidas["instalacion"]["componentes"]) == {"montaje", "puesta_en_marcha"}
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
    montaje = giro["montaje_indexado"]
    bases = montaje["limite_bases_coaxiales"]
    assert bases["margen_lateral_y_mm"] == 0 < bases["separacion_libre_minima_mm"]
    bridas = montaje["bridas_de_estudio"]
    assert bridas["holgura_marco_sobre_cierre_mm"] > 0
    assert bridas["placa_extremo_bajo_cierre_mm"] > 0
    assert bridas["separacion_x_placa_base_mm"] > 0
    assert (
        bridas["radio_giro_marco_mm"]
        < complementos["sensibilidad_puente_no_incluido"]["radio_caja_apoyada_en_eje_mm"]
    )
    axial = montaje["margenes_axiales_x_mm"]
    assert all(
        0 < b < h for b, h in zip(axial["bridas"], axial["herramienta_en_pasada"], strict=True)
    )
    divisor = montaje["divisor_derecho"]
    assert divisor["separacion_bridas_mm"] > 0
    assert divisor["separacion_herramienta_mm"] > 0
    for maquina in ("L2000", "VF-6/40", "VF-6/50"):
        assert montaje["limites"][maquina]["margen_superior_retirada_mm"] > 0
    puente = complementos["sensibilidad_puente_no_incluido"]
    assert puente["voladizo_lateral_caja_centrada_mm"] > 0
    assert puente["margen_mesa_hrt310_mm"] < 0
    assert (
        0
        < puente["margen_mesa_sin_placa_mm"]
        < giro["hipotesis_a_centrado_en_ancho_z_cero"]["margen_mesa_mm"]
    )


def test_fresa_de_tapa_cabe_en_el_atc_de_serie():
    atc = mod.calcular_modelo(mod._leer_entradas())["complementos_4_2a"]["cribado_atc_tap_01"]
    for margen in (
        "margen_diametral_posiciones_alternas_mm",
        "margen_longitud_mm",
        "margen_masa_con_plaquitas_kg",
    ):
        assert atc[margen] > 0
    assert atc["rpm_planeado"] < atc["rpm_maxima_fresa"]
    assert min(atc["holgura_xy_d1_zapata_mm"].values()) > 0


def test_puente_pluma_y_verificacion_hrt450_reproducibles():
    comp = mod.calcular_modelo(mod._leer_entradas())["complementos_4_2a"]
    partidas = comp["partidas"]
    assert partidas["puente_cul_a"]["unidades"] == 19
    assert partidas["pluma_carga_cul_a"]["unidades"] == 19
    assert partidas["pluma_carga_cul_a"]["fecha_consulta"] == "2026-12-27"
    assert comp["sensibilidad_puente_no_incluido"]["unidades"] == 18

    hrt = comp["cribado_geometrico_cul_01_3"]["montaje_indexado"]["verificacion_divisor_hrt450"]
    assert hrt["masa_externa_stallion_48in_completo_kg"] <= hrt["carga_max_con_apoyo_hrt450_kg"]
    assert hrt["par_indexado_stallion_48in_Nm"] <= hrt["par_max_husillo_hrt450_Nm"]
    assert hrt["par_corte_max_FS2_eje_A_Nm"] == max(
        hrt["pares_corte_FS2_eje_A_por_fase_Nm"].values()
    )
    assert hrt["par_corte_max_FS2_eje_A_Nm"] <= hrt["par_freno_conservador_hrt450_Nm"]
    assert hrt["cumple_masa_par_y_freno"] is True
