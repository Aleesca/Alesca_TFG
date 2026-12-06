"""Balances analiticos y proteccion de las hipotesis del predimensionado."""

import importlib.util
import sys
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "produccion_preliminar", ROOT / "scripts/fabricacion/calcular_produccion_preliminar.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def config():
    """Carga las entradas funcionales sin modificarlas."""
    return _datos_sqlite.load(ROOT / M.CONFIG)


def test_balance_analitico_lotes_y_paralelismo():
    # 300000 piezas en 6000 h: 50/h. Cada recurso entrega 6 cada 240 s: 90/h.
    assert M.required_fraction(240, 6, 1, 72) == pytest.approx(50 / 90)
    assert M.required_fraction(240, 6, 2, 72) == pytest.approx(50 / 180)
    # Una exigencia fisicamente imposible no se satura en uno.
    assert M.required_fraction(100, 1, 1, 72) > 1


@pytest.mark.parametrize("cycle", [0, -1, float("nan"), float("inf")])
def test_intervalo_invalido(cycle):
    with pytest.raises(ValueError):
        M.required_fraction(cycle, 1, 1, 72)


def test_rechaza_recurso_fraccionario():
    with pytest.raises(TypeError):
        M.required_fraction(60, 1, 1.5, 72)


def test_cadencia_no_puede_perder_un_inmueble():
    cfg = config()
    cadence = _datos_sqlite.load(ROOT / cfg["fuentes_entrada"]["cadencia"])
    ids = [r["espacio_id"] for r in cadence["cadencias"]]
    cadence["cadencias"].pop()
    with pytest.raises(ValueError, match="inmuebles vigentes"):
        M.capacity_frontier(cadence, ids, [1, 2, 3])


def test_lavado_declarado_desfasado_se_rechaza():
    cfg = config()
    next(r for r in cfg["bloques_ciguenal"] if r["id"] == "CIG-06")[
        "piezas_por_salida"
    ] = 12
    with pytest.raises(ValueError, match="lavado desfasada"):
        M.calculate(cfg)


def test_referencia_comun_y_huellas_sin_totales_ficticios():
    result = M.calculate(config())
    cap = result["capacidad"]
    assert {r["espacio_id"]: r["horas_nominales"] for r in cap["por_inmueble"]} == {
        "ESP-AND-01": 5640,
        "ESP-CLM-01": 5664,
        "ESP-EXT-01": 5640,
        "ESP-CLM-02": 5664,
    }
    assert cap["intervalo_municipal_min_max_s"] == pytest.approx([67.68, 67.968])
    assert [
        r["maximo_t_sobre_b_r_s"] for r in cap["frontera_generica"]
    ] == pytest.approx([67.68, 135.36, 203.04])
    assert result["lavado_ciguenal"][
        "fraccion_efectiva_minima_requerida"
    ] == pytest.approx(300000 / (5640 * 90))
    refs = {r["id"]: r for r in result["referencias_espaciales"]}
    assert refs["KOMATSU-GPM240"]["huella_referencia_m2"] == pytest.approx(25.6)
    assert "ALFING-FLEX1.5" not in refs
    assert refs["JUNKER-JUCRANK6S"]["huella_referencia_m2"] == pytest.approx(15.375)
    assert all(r["superficie_celula_completa_m2"] is None for r in refs.values())
    assert result["dotacion_total_maquinas"] is None
    assert result["superficie_total_produccion_m2"] is None
    assert result["oee_adoptado"] is None
    assert not result["planta_dimensionada"]


def test_giro_no_se_compara_con_lados_individuales_de_caja():
    cfg = config()
    ref = next(r for r in cfg["referencias_geometricas"] if r["id"] == "KOMATSU-GPM240")
    # Limite artificial para reproducir el falso positivo de comparar 152 y160 con190.
    ref["diametro_giro_publicado_mm"] = 190
    result = M.calculate(cfg)
    screen = next(
        r for r in result["referencias_espaciales"] if r["id"] == "KOMATSU-GPM240"
    )["cribado_caja_ciguenal"]
    assert screen["bajo_limite_longitud"]
    assert screen["diagonal_caja_transversal_mm"] > 220
    assert not screen["bajo_limite_giro_con_eje_supuesto"]


def test_modulos_explican_bandas_y_cantidad_sin_asignar_ciclo_real():
    result = M.study_modules(config(), {"intervalo_comun_exigente_s": 67.68})
    refs = {r["referencia"]: r for r in result["modulos_por_funcion"]}
    assert refs["MAG-SPECHT450DUO"]["modulo_dimensiones_m"] == pytest.approx(
        [6.1, 8.15]
    )
    assert refs["MAG-SPECHT450DUO"]["potencia_conectada_publicada_kva"] == 40
    assert refs["KOMATSU-GPM240"]["modulo_dimensiones_m"] == pytest.approx([9.4, 8])
    assert "ALFING-FLEX1.5" not in refs
    assert refs["JUNKER-JUCRANK6S"]["modulo_dimensiones_m"] == pytest.approx(
        [7.1, 7.75]
    )
    for ref in refs.values():
        assert ref["intervalo_de_salida_adoptado_s"] is None
        assert [
            r["maximo_t_sobre_b_r_s"] for r in ref["cantidades_de_estudio"]
        ] == pytest.approx([67.68, 135.36, 203.04])
    variant = result["variante_tres_por_funcion"]
    assert variant["superficie_modulos_dispuestos_m2"] == pytest.approx(390.675)
    assert variant["envolvente_rectangular_m"] == pytest.approx([35.3, 23.25])
    assert variant["modulos_sin_solape"]
    assert not variant["dotacion_completa_de_ciguenal"]
    assert not variant["capacidad_acreditada"]
    assert variant["superficie_cuerpos_documentados_m2"] == pytest.approx(122.925)
    assert variant["superficie_bandas_de_proyecto_en_modulos_m2"] == pytest.approx(
        267.75
    )
    assert variant["superficie_intersticios_de_caja_m2"] == pytest.approx(430.05)
    assert variant["circulacion_troncal_adicional_contada_m2"] == 0


def test_bandas_compartidas_separan_cuerpo_servicio_y_hipotesis_sin_sumar_pasillos():
    result = M.study_modules(config(), {"intervalo_comun_exigente_s": 67.68})
    refs = {r["referencia"]: r for r in result["modulos_por_funcion"]}
    mag = refs["MAG-SPECHT450DUO"]["cantidades_de_estudio"]
    assert [r["potencia_conectada_publicada_para_n_recursos_kva"] for r in mag] == [
        40,
        80,
        120,
    ]
    assert [
        r["sensibilidad_banda_lateral_compartida"]["superficie_banco_m2"] for r in mag
    ] == pytest.approx([49.715, 87.205, 124.695])
    crank = [
        refs[key]["cantidades_de_estudio"][-1]
        for key in ("KOMATSU-GPM240", "JUNKER-JUCRANK6S")
    ]
    assert sum(
        r["sensibilidad_banda_lateral_compartida"]["superficie_banco_m2"] for r in crank
    ) == pytest.approx(343.425)
    assert all(
        r["potencia_conectada_publicada_para_n_recursos_kva"] is None for r in crank
    )


def test_bancos_compactos_giran_el_tercero_sin_sumar_vacio_como_demanda():
    alternative = M.study_modules(config(), {"intervalo_comun_exigente_s": 67.68})[
        "alternativa_bancos_compactos_ciguenal"
    ]
    one, two, three = alternative["variantes"]
    assert two["caja_dimensiones_m"] == pytest.approx([25.05, 12.7])
    assert three["caja_dimensiones_m"] == pytest.approx([32.95, 18.3])
    assert three["superficie_bancos_m2"] == pytest.approx(343.425)
    assert three["superficie_caja_m2"] == pytest.approx(602.985)
    assert three["superficie_intersticios_m2"] == pytest.approx(259.56)
    for variant in (one, two, three):
        assert not variant["resto_ruta_capacidad_y_trayectorias_validadas"]
        rectangles = [row["caja_m"] for row in variant["bancos"]]
        for i, (x, y, x2, y2) in enumerate(rectangles):
            for u, v, u2, v2 in rectangles[i + 1 :]:
                assert (
                    min(x2, u2) - max(x, u) <= 1e-6 or min(y2, v2) - max(y, v) <= 1e-6
                )


def test_mayores_bandas_no_pueden_conservar_una_disposicion_que_solapa():
    cfg = config()
    cfg["modulos_implantacion_de_estudio"]["bandas_laterales_m"] = [2, 2]
    with pytest.raises(ValueError, match="Solape de módulos"):
        M.study_modules(cfg, {"intervalo_comun_exigente_s": 67.68})


def test_referencia_parcial_de_lavado_no_rellena_servicios_de_planta():
    services = config()["necesidades_servicios"]
    assert services["referencia_parcial_no_adoptada"]["potencia_nominal_kw"] == [56, 75]
    assert services["potencia_conectada_planta_kw"] is None
    assert services["aporte_agua_planta_m3_h"] is None
    assert services["efluente_industrial_m3_h"] is None
    assert services["residuos_kg_dia"] is None


def test_modelos_distintos_no_se_prestan_cotas_servicios_ni_inventan_altura():
    result = M.calculate(config())
    refs = {r["id"]: r for r in result["referencias_espaciales"]}
    haas = refs["HAAS-ST30L"]["servicios_publicados"]
    assert haas["potencia_husillo_kw"] == 22.4
    assert haas["es_carga_conectada"] is False
    assert haas["electricidad"]["potencia_conectada_kva"] is None
    assert haas["electricidad"]["intensidad_plena_carga_baja_a"] == 70
    assert haas["deposito_refrigerante_l"] == 208
    assert haas["deposito_es_reposicion_o_purga"] is False
    assert haas["aire"]["es_agua_de_proceso"] is False
    assert haas["agua_proceso"] is None
    assert refs["HAAS-ST30L"]["potencia_conexion_publicada_kva"] is None
    assert (
        refs["HAAS-ST30LY-SERVICIOS"]["servicios_publicados"]["deposito_refrigerante_l"]
        == 208
    )
    assert refs["HAAS-ST30LY-SERVICIOS"]["huella_referencia_m2"] is None
    assert refs["CEMB-ZBK200-TA"]["capacidad_publicada"]["longitud_maxima_mm"] is None
    assert refs["CEMB-ZBK300-TA"]["huella_referencia_m2"] is None
    assert refs["CEMB-ZBK300-TA"]["capacidad_publicada"]["longitud_maxima_mm"] == 1500
    assert refs["CEMB-ZBK200-TA"]["dimensiones_cuerpo_m"] == [2.9, 1.8, 2.55]
    assert refs["CEMB-ZBK200-TA"]["potencia_conexion_publicada_kva"] is None
    mollart = refs["MOLLART-DRILLSPRINT-LD1-750"]
    assert mollart["dimensiones_cuerpo_m"] == [3, 1.5, None]
    assert mollart["potencia_conexion_publicada_kva"] is None
    assert mollart["servicios_publicados"]["electricidad"]["intensidad_nominal_a"] == 64
    assert refs["MOLLART-DRILLSPRINT-LD1-750"]["huella_referencia_m2"] == 4.5
    assert refs["LPW-POWERJET960-T3-TRIPLE"]["huella_referencia_m2"] is None
    assert refs["LPW-POWERJET960-T3-TRIPLE"]["potencia_conexion_publicada_kva"] is None


def test_rutas_2_y_3_recursos_usan_bancos_compartidos_y_residuo_aritmetico():
    result = M.calculate(config())
    routes = result["auditoria_rutas_estudio"]
    cul2, cul3 = routes["culata"]["escenarios"]
    cig2, cig3 = routes["ciguenal"]["escenarios"]

    assert [
        cul2["superficie_suma_bancos_con_referencia_m2"],
        cul3["superficie_suma_bancos_con_referencia_m2"],
    ] == pytest.approx([87.205, 124.695])
    assert [
        cul2["residuo_aritmetico_sin_ubicacion_m2"],
        cul3["residuo_aritmetico_sin_ubicacion_m2"],
    ] == pytest.approx([632.795, 595.305])
    assert [
        cig2["superficie_suma_bancos_con_referencia_m2"],
        cig3["superficie_suma_bancos_con_referencia_m2"],
    ] == pytest.approx([409.687, 577.15])
    assert [
        cig2["residuo_aritmetico_sin_ubicacion_m2"],
        cig3["residuo_aritmetico_sin_ubicacion_m2"],
    ] == pytest.approx([690.313, 522.85])
    assert not cig2["residuo_es_disponible"]
    assert cig2["lavado"]["superficie_m2"] is None
    assert cig2["lavado"]["potencia_conectada"] is None
    assert cig2["lavado"]["caudales"] is None
    assert not routes["capacidad_acreditada"]

    stages = {
        stage["referencia"]: stage for stage in cig2["etapas_con_modulo_de_referencia"]
    }
    assert stages["KOMATSU-GPM240"]["banco_dimensiones_m"] == pytest.approx([17.3, 8.0])
    assert stages["JUNKER-JUCRANK6S"]["recursos"] == 2
    assert "apoyos principales y muñequillas" in stages["JUNKER-JUCRANK6S"]["etapa"]


def test_lavado_culata_ecocflex_es_solo_cribado_axial_no_veredicto_absoluto():
    routes = M.calculate(config())["auditoria_rutas_estudio"]
    screening = routes["culata"]["comparador_lavado"]

    assert (
        screening["mayor_cota_producto_mm"]
        > screening["mayor_dimension_pieza_publicada_mm"]
    )
    assert screening["cribado_axial_supera_mayor_dimension_publicada"]
    assert not screening["compatibilidad_confirmada"]
    assert screening["no_contabilizada_como_huella_aplicable"]
    assert (
        "no es una declaración de incompatibilidad absoluta"
        in screening["limite"].lower()
    )
