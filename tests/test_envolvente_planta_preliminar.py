"""La suma conceptual no acredita encaje ni convierte datos ausentes en ceros."""

import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "envolvente", ROOT / "scripts/calcular_envolvente_planta_preliminar.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def entradas():
    return [
        json.loads((ROOT / p).read_text())
        for p in (
            "data/emplazamiento/envolvente-planta-preliminar.json",
            "results/emplazamiento/almacenamiento-preliminar.json",
        )
    ]


def test_programa_comun_sin_umbral_por_parcela_ni_aptitud_inventada():
    cfg, almacen = entradas()
    res = M.calcular(cfg, almacen)
    ref = res["escenario_referencia_entregas_continuadas"]
    assert res["resumen_bloques_A"]["intervalo_A_m2"] == [2640, 4290]
    assert ref["superficie_planta_total_intervalo_m2"] == [7451.06, 9101.06]
    assert ref["suma_aritmetica_cubierto_y_exterior_m2"] == [10651.06, 13901.06]
    assert len(ref["contraste_parcelas"]) == 7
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
