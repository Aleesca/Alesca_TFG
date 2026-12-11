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


def test_no_se_admite_una_circulacion_oculta_en_el_total_de_SUP02():
    cfg, almacen = entradas()
    next(
        r
        for r in cfg["programa_antecedente_distribuido"]["bloques_funcionales_A"]
        if r["id"] == "SUP-02"
    )["superficie_estandar_m2"] = 380
    with pytest.raises(ValueError, match="circulación y WIP"):
        M.calcular(cfg, almacen)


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
