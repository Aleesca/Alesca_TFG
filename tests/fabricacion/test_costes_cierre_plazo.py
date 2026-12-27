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
    base_cons = entradas["consolidado"]["consolidacion"]["base_valorada"][
        "fabricacion_en_planta_total"
    ]["eur_ano"]
    assert puente["base_valorada"]["eur_ano"] == base_cons

    pasos = puente["pasos_puente"]
    assert pasos["2_preformas_reserva_plazo"]["eur_ano"]["total_planta"] > 0.0
    assert pasos["3_transformacion_adicional"]["membranas_sup03_bloque_4_4"]["delta_eur_ano"] == 0.0
    assert (
        pasos["4_refuerzo_mantenimiento_cov4"]["eur_ano"]["comun_planta"]
        == (
            entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"][
                "base_sin_ausencias"
            ]["costes"]["central"]["incremento_eur"]
        )
    )
    assert (
        pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["aparcamiento_y_vestuarios_eur"]
        == 0.0
    )
    assert (
        pasos["5_modificaciones_equipos_obra_cov4"]["detalle"]["buffers_culata"]["capex_eur"]
        is None
    )

    capas = puente["capas_cierre_cov4_base"]
    for col in mod.COLUMNAS:
        assert (
            round(capas["capa_1_preformas"][col] + capas["capa_2_transformacion"][col], 2)
            == (puente["cierre_cov4_base"]["eur_ano"][col])
        )


def test_tabla_comparativa_y_servicios_origen(modelo):
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}
    cov4 = tabla["cierre_cov4_base"]
    cov3 = tabla["cierre_cov3_vent_contraste"]
    assert cov4["peor_margen_h"] > 0
    assert cov3["cumple_plazo"] is None
    assert sum(cov3["deficit_100pct_mecanico_piezas"].values()) > 0
    assert (
        cov3["contraste_tarifa_75_eur_h_bloque_completo_sobre_base"]["total_planta"]
        > (cov3["contraste_tarifa_75_eur_h_solo_traslado_sobre_base"]["total_planta"])
    )

    for col in mod.COLUMNAS:
        assert (
            cov4["intervalo_min_max"]["min"]["eur_ano"][col]
            <= cov4["eur_ano"][col]
            <= cov4["intervalo_min_max"]["max"]["eur_ano"][col]
        )


def test_sustituciones_cov4_valoran_todas_las_personas_del_cuadrante(entradas, modelo):
    sust = modelo["sustituciones_ausencias_cov4"]
    comp = entradas["costes"]["comparativa_mant"]["plantilla_y_coste_incremental_cov4"]
    prev_tot = modelo["tabla_comparativa_eur_pieza_buena"][0]["eur_ano"]["total_planta"]
    tabla = {f["id"]: f for f in modelo["tabla_comparativa_eur_pieza_buena"]}

    for clave in (
        "1_absentismo_it_pactadas_5_72pct",
        "2_absentismo_it_neta_6_39pct",
        "3_ausencias_ampliadas_neta_7_71pct",
    ):
        s = sust[clave]
        assert s["personas_cov4"] == comp[clave]["personas_cov4"]
        fila = tabla[f"cierre_cov4_{clave}"]
        assert fila["cumple_plazo"] is None
        assert fila["condicionado_a_cobertura_efectiva_cov4"] is True
        assert fila["eur_ano"]["total_planta"] > prev_tot
        prev_tot = fila["eur_ano"]["total_planta"]


def test_ocupacion_del_reparto_sin_bajas_y_espera_en_almacen_con_bajas(modelo):
    ocupacion = modelo["ocupacion_laboral_medida"]
    assert ocupacion["por_grupo"]["lavado_culata"]["horas_medias"]["pausa_h"] == 0
    bajas = modelo["criterio_entrega"]["contraste_con_bajas"]
    assert bajas["cumplen_plazo"] == bajas["caben_alm_ent"] == bajas["casos"] > 0
    assert bajas["pico_espera_alm_ent_piezas"] <= bajas["margen_neto_alm_ent_piezas"]


def test_resultado_publicado_en_sqlite_coincide(modelo):
    publicado = datos.load(mod.DESTINO)
    assert publicado == modelo
