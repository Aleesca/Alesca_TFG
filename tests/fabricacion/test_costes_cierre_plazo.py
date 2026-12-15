import pytest

import almacen_datos as datos
import calcular_costes_cierre_plazo as mod


@pytest.fixture(scope="module")
def entradas():
    return mod.leer_entradas()


@pytest.fixture(scope="module")
def modelo(entradas):
    return mod.calcular_modelo(entradas)


def test_puente_y_denominadores_propios(entradas, modelo):
    puente = modelo["puente_desde_base_307"]
    base_cons = entradas["consolidado"]["consolidacion"]["base_valorada"]["fabricacion_en_planta_total"]["eur_ano"]
    assert puente["base_valorada"]["eur_ano"] == base_cons
    assert puente["base_con_307_hito_1"]["eur_ano"]["total_planta"] == 111358223.53

    # Cada fila histórica del puente usa sus propias buenas esperadas, no las del cierre.
    assert puente["base_valorada"]["eur_pieza_buena"]["informativo_esperadas_eta"]["ciguenal"] == 143.08
    assert puente["base_con_307_hito_1"]["eur_pieza_buena"]["informativo_esperadas_eta"]["ciguenal"] == 143.07

    pasos = puente["pasos_puente"]
    assert pasos["2_preformas_reserva_plazo"]["eur_ano"]["total_planta"] > 0.0
    assert pasos["3_transformacion_adicional"]["membranas_sup03_bloque_4_4"]["delta_eur_ano"] == 0.0
    assert pasos["4_refuerzo_mantenimiento_cov4"]["eur_ano"]["comun_planta"] == (
        entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]["base_sin_ausencias"]["costes"]["central"]["incremento_eur"]
    )
    assert pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["aparcamiento_y_vestuarios_eur"] == 0.0
    assert pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["cola_cul02_fase_1_riesgo_09"]["capex_eur"] is None

    capas = puente["capas_cierre_cov4_base"]
    for col in mod.COLUMNAS:
        assert round(capas["capa_1_preformas"][col] + capas["capa_2_transformacion"][col], 2) == (
            puente["cierre_cov4_base"]["eur_ano"][col]
        )


def test_tabla_comparativa_y_servicios_origen(modelo):
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}
    cov4 = tabla["cierre_cov4_base"]
    cov3 = tabla["cierre_cov3_vent_contraste"]
    assert cov4["casos_cumplen"] == "6/6"
    assert sum(cov3["deficit_100pct_mecanico_piezas"].values()) > 0
    assert cov3["contraste_tarifa_75_eur_h_bloque_completo_sobre_base"]["total_planta"] > (
        cov3["contraste_tarifa_75_eur_h_solo_traslado_sobre_base"]["total_planta"]
    )

    for col in mod.COLUMNAS:
        assert (
            cov4["intervalo_min_max"]["min"]["eur_ano"][col]
            <= cov4["eur_ano"][col]
            <= cov4["intervalo_min_max"]["max"]["eur_ano"][col]
        )

    serv_cig = modelo["conciliaciones"]["alcance_proveedor_riesgos_24_y_32"]["preformas_origen_vs_recepcion_interna_riesgo_24"]["ciguenal_cierre"]
    assert serv_cig["certificado_3_1_eur_ano"] == 18240.0
    assert serv_cig["total_eur_ano"] == 6870847.46


def test_sustituciones_cov4_uniformes_y_monotonas(entradas, modelo):
    sust = modelo["sustituciones_ausencias_cov4"]
    comp = entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]
    lab_sens = entradas["costes"]["laboral"]["sensibilidades"]
    prev_tot = modelo["tabla_comparativa_eur_pieza_buena"][0]["eur_ano"]["total_planta"]
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}

    for clave in ("1_absentismo_it_pactadas_5_72pct", "2_absentismo_it_neta_6_39pct", "3_ausencias_ampliadas_neta_7_71pct"):
        s = sust[clave]
        assert s["metodo_desglose_rec_al"] == "mayor_resto_discreto_sobre_nomina_al"
        assert s["personas_cov4"] == comp[clave]["personas_cov4"]
        # Se iguala porque mant_polivalente permanece en 7 personas hasta 7,71 %.
        assert s["delta_sobre_cov4_a0_eur_ano_central"]["total_planta"] == lab_sens[clave]["delta_central_eur_ano"]
        fila = tabla[f"cierre_cov4_{clave}"]
        assert fila["cumple_plazo"] is None
        assert fila["condicionado_a_cobertura_efectiva_cov4"] is True
        assert fila["eur_ano"]["total_planta"] > prev_tot
        prev_tot = fila["eur_ano"]["total_planta"]


def test_resultado_publicado_en_sqlite_coincide(modelo):
    publicado = datos.load(mod.DESTINO)
    assert publicado == modelo
