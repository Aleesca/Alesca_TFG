"""Fija la envolvente del redibujo comercial de I-50."""

import importlib.util
import sys
from math import isclose
from pathlib import Path

import almacen_datos as datos
import calcular_encaje_espacial_iu as iu

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "encaje_comercial", ROOT / "scripts/calcular_encaje_comercial.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _entradas():
    canon = iu.load_canonical_inputs()
    programa = iu._build_program_dedicado_50(iu.build_spatial_program(canon))
    referencia = datos.load(MODULE.ENCAJE, pointer="/solucion_cul01_dedicado_50")
    config = canon["datos"]["data/emplazamiento/almacenamiento-preliminar.json"]["disposicion"]
    return referencia["layouts"]["I-50"], programa, config


def test_el_pasillo_de_cribado_conserva_la_envolvente():
    base, programa, config = _entradas()
    for niveles in (4, 5):
        layout, resumen, _ = MODULE.trazar(base, programa, config, niveles)
        assert layout["superficie_bruta_m2"] == 29250.0
        assert (layout["largo_m"], layout["ancho_m"]) == (234.0, 125.0)
        assert resumen["separacion_minima_bloques_al_fe_m"] >= 5
        lavado = next(b for b in layout["elementos"] if b["id"] == "CUL-03")
        troncal = next(b for b in layout["elementos"] if b["id"] == "TRUNK-E")
        assert isclose(
            iu._side_coverage(lavado, [troncal], "S"), lavado["ancho_m"], abs_tol=1e-9
        )


def test_el_pasillo_de_3_6_m_sigue_por_encima_de_los_techos():
    base, programa, config = _entradas()
    techos = iu.analyze_siting_and_height(iu.load_canonical_inputs())["contraste_parcelas_finalistas"]
    for niveles in (4, 5):
        layout, _, _ = MODULE.trazar(
            base, programa, config, niveles, MODULE.PASILLO_SENSIBILIDAD
        )
        assert layout["superficie_bruta_m2"] == 28500.0
        margenes = MODULE.margen_ocupacion(layout, techos)
        assert margenes["ESP-ARA-01"] == -3859.75
        assert margenes["ESP-ARA-03"] == -3170.25
