import pytest

import calcular_costes_cierre_plazo as mod


@pytest.fixture(scope="module")
def entradas():
    return mod.leer_entradas()


@pytest.fixture(scope="module")
def modelo(entradas):
    return mod.calcular_modelo(entradas)


def test_puente_reconcilia_exacto_desde_base_y_307(entradas, modelo):
    puente = modelo["puente_desde_base_307"]
    base_cons = entradas["consolidado"]["consolidacion"]["base_valorada"]["fabricacion_en_planta_total"]["eur_ano"]
    assert puente["base_valorada"]["eur_ano"] == base_cons
    assert puente["base_con_307_hito_1"]["eur_ano"]["total_planta"] == 111358223.53

    pasos = puente["pasos_puente"]
    assert pasos["2_preformas_reserva_plazo"]["eur_ano"]["total_planta"] > 0.0
    assert pasos["3_transformacion_adicional"]["membranas_sup03_bloque_4_4"]["delta_eur_ano"] == 0.0
    assert pasos["4_refuerzo_mantenimiento_cov4"]["eur_ano"]["comun_planta"] == (
        entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"]["costes"]["central"]["incremento_eur"]
    )
    assert pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["aparcamiento_y_vestuarios_eur"] == 0.0
    assert pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["cola_cul02_fase_1_riesgo_09"]["capex_eur"] is None

    # Suma exacta de capas en cierre_cov4_base.
    capas = puente["capas_cierre_cov4_base"]
    for col in mod.COLUMNAS:
        assert round(capas["capa_1_preformas"][col] + capas["capa_2_transformacion"][col], 2) == (
            puente["cierre_cov4_base"]["eur_ano"][col]
        )


def test_tabla_comparativa_invariante_y_sin_prorrateo(modelo):
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}
    cov4 = tabla["cierre_cov4_base"]
    cov3 = tabla["cierre_cov3_vent_contraste"]
    assert cov4["cumple_plazo"] is True
    assert cov3["cumple_plazo"] is False
    assert sum(cov3["deficit_100pct_mecanico_piezas"].values()) > 0

    # Orden coherente min <= base <= max y comun_planta sin prorrateo en ningún denominador.
    for col in mod.COLUMNAS:
        assert (
            cov4["intervalo_min_max"]["min"]["eur_ano"][col]
            <= cov4["eur_ano"][col]
            <= cov4["intervalo_min_max"]["max"]["eur_ano"][col]
        )
    for fila in tabla.values():
        assert round(sum(fila["eur_ano"][f] for f in mod.FAMILIAS) + fila["eur_ano"]["comun_planta"], 2) == (
            fila["eur_ano"]["total_planta"]
        )
        for den in ("principal_300000", "informativo_esperadas_eta"):
            assert fila["eur_pieza_buena"][den]["comun_planta"] is None
            assert fila["eur_pieza_buena"][den]["total_planta"] is None
            for fam in mod.FAMILIAS:
                assert fila["eur_pieza_buena"][den][fam] <= fila["eur_pieza_buena"]["principal_300000"][fam]


def test_sustituciones_cov4_monotonas_y_reconciliadas(entradas, modelo):
    sust = modelo["sustituciones_ausencias_cov4"]
    comp = entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]
    lab_sens = entradas["costes"]["laboral"]["sensibilidades"]
    prev_tot = modelo["tabla_comparativa_eur_pieza_buena"][0]["eur_ano"]["total_planta"]
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}

    for clave in ("1_absentismo_it_pactadas_5_72pct", "2_absentismo_it_neta_6_39pct", "3_ausencias_ampliadas_neta_7_71pct"):
        s = sust[clave]
        assert s["personas_cov4"] == comp[clave]["personas_cov4"]
        assert s["delta_sobre_cov4_a0_eur_ano_central"]["total_planta"] == lab_sens[clave]["delta_central_eur_ano"]
        fila = tabla[f"cierre_cov4_{clave}"]
        assert fila["eur_ano"]["total_planta"] > prev_tot
        prev_tot = fila["eur_ano"]["total_planta"]


def test_ocupacion_laboral_medida_fase_1_cuadra_con_nomina_directa(modelo):
    ocu = modelo["ocupacion_laboral_medida_fase_1"]
    med = ocu["medido_fase_1_cov4_sin_cota_cul02"]
    val = med["valoracion_nomina_directa_eur_ano"]
    assert val["total"] == ocu["referencia_nomina_directa_eur_ano"]
    assert val["marchas"] > 0.0
    assert med["horas_medias"]["pausa_h"] == 18565.0
    assert val["pausas"] == ocu["anterior_estatico_consolidado"]["pausas_reglamentarias_eur_ano"]
