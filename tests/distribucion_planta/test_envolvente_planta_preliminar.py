"""La suma conceptual no acredita encaje ni convierte datos ausentes en ceros."""

import copy
import importlib.util
from pathlib import Path

import pytest

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "envolvente", ROOT / "scripts/distribucion_planta/calcular_envolvente_planta_preliminar.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def entradas():
    return [
        _datos_sqlite.load(ROOT / p)
        for p in (
            "data/emplazamiento/envolvente-planta-preliminar.json",
            "data/emplazamiento/resultados/almacenamiento-preliminar.json",
        )
    ]


def test_programa_comun_sin_umbral_por_parcela_ni_aptitud_inventada():
    cfg, almacen = entradas()
    res = M.calcular(cfg, almacen)
    ref = res["escenario_referencia_entregas_continuadas"]
    assert res["resumen_bloques_A"]["intervalo_A_m2"] == [4075.72, 6003.78]
    assert ref["subtotal_cubierto_conocido_intervalo_m2"] == [8886.78, 10814.84]
    assert ref["subtotal_conocido_y_exterior_intervalo_m2"] == [12086.78, 15614.84]
    assert ref["superficie_planta_total_intervalo_m2"] is None
    assert ref["suma_aritmetica_cubierto_y_exterior_m2"] is None
    assert not ref["programa_interior_completo"]
    assert ref["operacion_recepcion_expedicion_m2"] is None
    assert len(ref["contraste_parcelas"]) == 3
    assert all(p["admisibilidad"] == "inconcluso" for p in ref["contraste_parcelas"])
    assert res["sintesis_cribado"]["minimo_industrial_acreditado_m2"] is None
    assert res["sintesis_cribado"]["emplazamiento_elegido"] is None
    assert res["sensibilidad_entregas_interrumpidas"][
        "superficie_almacen_m2"
    ] == pytest.approx(885.48)


def test_techo_desconocido_no_se_sustituye_por_toda_la_parcela():
    cfg, almacen = entradas()
    cfg = copy.deepcopy(cfg)
    cfg["techos_parcelas_para_contraste"][0]["techo_ocupacion_planta_baja_m2"] = None
    row = M.calcular(cfg, almacen)["escenario_referencia_entregas_continuadas"][
        "contraste_parcelas"
    ][0]
    assert row["techo_efectivo_planta_baja_m2"] is None
    assert row["supera_comprobacion_escalar_escenario_compacto"] is None
    assert row["admisibilidad"] == "inconcluso"


def test_niveles_cambian_programa_inicial_sin_absorberse_como_crecimiento():
    cfg, almacen = entradas()
    res = M.calcular(cfg, almacen)
    variantes = {
        r["niveles_incluido_suelo"]: r
        for r in res["sensibilidad_niveles_misma_politica"]
    }
    assert set(variantes) == {1, 2, 3}
    assert variantes[3]["incremento_almacen_sobre_referencia_m2"] == 0
    assert variantes[2]["incremento_almacen_sobre_referencia_m2"] > 0
    for fila in variantes.values():
        assert fila["bastidores_por_familia"] == 1607
        assert fila["subtotal_cubierto_conocido_intervalo_m2"][1] == pytest.approx(
            fila["superficie_almacen_m2"] + 6003.78, abs=0.01
        )
        assert all(
            p["admisibilidad"] == "inconcluso" for p in fila["contraste_parcelas"]
        )


def test_plantilla_contiene_funciones_conectadas_y_mide_la_circulacion():
    cfg, almacen = entradas()
    plantillas = M.calcular(cfg, almacen)["plantillas_distribucion"]["variantes"]
    base, desfavorable = plantillas
    assert base["caja_interior_m"] == pytest.approx([110.3, 98.2])
    assert base["superficie_SUP_02_con_WIP_m2"] == pytest.approx(958.06)
    assert base["superficie_funciones_y_circulacion_m2"] == pytest.approx(9679.12)
    assert desfavorable["superficie_funciones_y_circulacion_m2"] == pytest.approx(
        12023.48
    )
    for variante in plantillas:
        assert variante["contenidos_sin_solape_y_circulacion_conectada"]
        assert all(variante["conexiones_a_circulacion"].values())
        assert not variante["capacidad_productiva_y_maniobras_validadas"]
        assert variante["superficie_interior_no_asignada_m2"] > 0
        assert not variante["programa_vigente_representado"]
        assert variante["ampliacion_remanente_programa_vigente_m2"] is None
    # La circulación se dimensiona de nuevo al cambiar el rectángulo de almacén.
    assert (
        desfavorable["superficie_SUP_02_con_WIP_m2"]
        > base["superficie_SUP_02_con_WIP_m2"]
    )


def test_no_se_admite_una_circulacion_oculta_en_el_total_de_SUP02():
    cfg, almacen = entradas()
    next(
        r
        for r in cfg["programa_antecedente_distribuido"]["bloques_funcionales_A"]
        if r["id"] == "SUP-02"
    )["superficie_estandar_m2"] = 380
    with pytest.raises(ValueError, match="circulación y WIP"):
        M.calcular(cfg, almacen)


def test_stock_sustituye_antigua_mezcla_sin_sumar_950_y_operacion_ND():
    cfg, almacen = entradas()
    res = M.calcular(cfg, almacen)
    stock = next(r for r in cfg["bloques_funcionales_A"] if r["id"] == "SUP-01-07")
    assert stock["superficie_minima_m2"] == stock["superficie_estandar_m2"] == 2085.72
    operations = res["operacion_recepcion_expedicion"]
    assert operations["superficie_minima_m2"] is None
    assert operations["superficie_estandar_m2"] is None
    diagnostic = res["diagnostico_programa_vigente"]
    assert diagnostic["incremento_minimo_sobre_antiguo_holgado_m2"] == 1135.72
    assert diagnostic["superficie_interior_total_m2"] is None
    assert not diagnostic["programa_vigente_distribuido"]
    assert diagnostic["ampliacion_remanente_programa_vigente_m2"] is None
    for row in res["escenario_referencia_entregas_continuadas"]["contraste_parcelas"]:
        assert row["supera_comprobacion_escalar_escenario_holgado"] is None


def test_sensibilidad_un_nivel_de_entrada_cambia_subtotal_y_no_suma_otro_almacen():
    cfg, almacen = entradas()
    res = M.calcular(cfg, almacen)
    one = next(
        row
        for row in res["sensibilidad_stock_entrada_y_vacios"]
        if row["stock_entrada_y_vacios"]["cobertura_jornadas"] == 2
        and row["stock_entrada_y_vacios"]["niveles_incluido_suelo"] == 1
    )
    assert one["stock_entrada_y_vacios"]["superficie_m2"] == 3793.5
    assert one["subtotal_cubierto_conocido_intervalo_m2"] == [10594.56, 12522.62]
    assert one["superficie_planta_total_intervalo_m2"] is None


def test_rechaza_reintroducir_950_m2_sobre_stock_como_si_todo_fuera_operacion():
    cfg, almacen = entradas()
    block = next(r for r in cfg["bloques_funcionales_A"] if r["id"] == "SUP-01-07")
    block["superficie_estandar_m2"] += 950
    with pytest.raises(ValueError, match="Stock de entrada/vacíos desfasado"):
        M.calcular(cfg, almacen)


def test_plantilla_rechaza_el_solape_si_se_comprime_la_caja():
    cfg, _ = entradas()
    with pytest.raises(ValueError, match="Solape|fuera"):
        M.plantilla_distribucion(
            {"lados_m": [50, 20], "niveles_incluido_suelo": 3},
            cfg["plantilla_distribucion"],
        )


def test_no_oculta_reservas_negativas_ni_desgloses_incoherentes():
    cfg, almacen = entradas()
    cfg["bloques_funcionales_A"][0]["superficie_minima_m2"] = -1
    with pytest.raises(ValueError, match="inválida"):
        M.calcular(cfg, almacen)
    cfg, almacen = entradas()
    cfg["requerimiento_exterior_maniobra_camiones"]["zonas_exteriores"][0][
        "superficie_minima_m2"
    ] += 10
    with pytest.raises(ValueError, match="subtotales"):
        M.calcular(cfg, almacen)
