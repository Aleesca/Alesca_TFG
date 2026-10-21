"""Balances analiticos y proteccion de las hipotesis del predimensionado."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "produccion_preliminar", ROOT / "scripts/calcular_produccion_preliminar.py"
)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def config():
    """Carga las entradas funcionales sin modificarlas."""
    return json.loads((ROOT / M.CONFIG).read_text(encoding="utf-8"))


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
    cadence = json.loads((ROOT / cfg["fuentes_entrada"]["cadencia"]).read_text())
    cadence["cadencias"].pop()
    ids = [r["id"] for r in json.loads((ROOT / M.REGISTER).read_text())["inmuebles"]]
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
    assert len(cap["por_inmueble"]) == 4
    assert cap["intervalo_municipal_min_max_s"] == pytest.approx([67.68, 67.968])
    assert [
        r["maximo_t_sobre_b_r_s"] for r in cap["frontera_generica"]
    ] == pytest.approx([67.68, 135.36, 203.04])
    assert result["lavado_ciguenal"][
        "fraccion_efectiva_minima_requerida"
    ] == pytest.approx(300000 / (5640 * 90))
    refs = {r["id"]: r for r in result["referencias_espaciales"]}
    assert refs["KOMATSU-GPM240"]["huella_referencia_m2"] == pytest.approx(25.6)
    assert refs["ALFING-FLEX1.5"]["huella_referencia_m2"] == pytest.approx(42.9)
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
