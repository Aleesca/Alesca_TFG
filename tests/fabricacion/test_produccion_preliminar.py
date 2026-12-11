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


def test_mayores_bandas_no_pueden_conservar_una_disposicion_que_solapa():
    cfg = config()
    cfg["modulos_implantacion_de_estudio"]["bandas_laterales_m"] = [2, 2]
    with pytest.raises(ValueError, match="Solape de módulos"):
        M.study_modules(cfg, {"intervalo_comun_exigente_s": 67.68})


def test_modelos_distintos_no_se_prestan_cotas_servicios_ni_inventan_altura():
    result = M.calculate(config())
    refs = {r["id"]: r for r in result["referencias_espaciales"]}
    haas = refs["HAAS-ST30L"]["servicios_publicados"]
    assert haas["es_carga_conectada"] is False
    assert refs["HAAS-ST30L"]["potencia_conexion_publicada_kva"] is None
    assert refs["CEMB-ZBK200-TA"]["capacidad_publicada"]["longitud_maxima_mm"] is None
    assert refs["CEMB-ZBK300-TA"]["capacidad_publicada"]["longitud_maxima_mm"] == 1500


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
