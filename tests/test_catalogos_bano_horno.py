"""Comprobaciones de cobertura y de límites de los equipos de estudio."""

import copy
import importlib.util
import math
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1] / "scripts/calcular_catalogos_bano_horno.py"
)
SPEC = importlib.util.spec_from_file_location("catalogos", SCRIPT)
catalogos = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalogos)


def test_cone_bound_contains_dense_surface_and_rejects_a_narrow_cone():
    angle, visible = catalogos.cono_necesario(32.3, 36, 100)
    required = 0
    for i in range(1001):
        delta = math.pi / 4 * i / 1000
        required = max(
            required,
            2
            * math.degrees(
                math.atan2(
                    math.hypot(36, 32.3 * math.sin(delta)),
                    132.3 - 32.3 * math.cos(delta),
                )
            ),
        )
    assert angle == pytest.approx(required, abs=1e-5)
    assert visible and 40 < angle < 90
    _, visible_too_close = catalogos.cono_necesario(32.3, 36, 1)
    assert not visible_too_close


def test_shelf_total_does_not_hide_insufficient_single_shelf_capacity():
    oven = copy.deepcopy(catalogos.leer(catalogos.CONFIG)["horno"])
    assert catalogos.ajuste_horno(oven, 32.881)["cumple_camara_y_carga_por_balda"]
    oven["capacidad_balda_kg"] = 30
    assert oven["capacidad_total_kg"] > 32.881
    assert not catalogos.ajuste_horno(oven, 32.881)["cumple_camara_y_carga_por_balda"]
    oven["capacidad_balda_kg"] = 50
    oven["camara_H_W_D_mm"][2] = 700
    assert not catalogos.ajuste_horno(oven, 32.881)["cumple_camara_y_carga_por_balda"]


def test_combined_guide_load_rejects_standard_carriage_and_excess_cantilever():
    axis = copy.deepcopy(catalogos.leer(catalogos.CONFIG)["eje"])
    assert catalogos.carga_guia(axis, 32.881, 0.25)["cumple_carga_combinada_catalogo"]
    axis["My_max_Nm"] = axis["Mz_max_Nm"] = 320
    assert not catalogos.carga_guia(axis, 32.881, 0.25)[
        "cumple_carga_combinada_catalogo"
    ]
    axis["My_max_Nm"] = axis["Mz_max_Nm"] = 640
    axis["envolvente_posicion_carga_m"]["x"] = 0.7
    assert not catalogos.carga_guia(axis, 32.881, 0.25)[
        "cumple_carga_combinada_catalogo"
    ]


def test_complete_configuration_separates_catalog_checks_from_thermal_guarantees():
    result = catalogos.calcular(
        catalogos.leer(catalogos.CONFIG),
        catalogos.leer(catalogos.SOLUTIONS),
        catalogos.leer(catalogos.GEOMETRY),
    )
    shower = result["ducha"]
    assert (
        shower["caudal_inferior_con_reserva_L_min"]
        > shower["caudal_termico_requerido_L_min"]
    )
    assert all(z["cumple_cono_ideal"] for z in shower["zonas"])
    assert shower["holgura_min_cuerpos_a_caja_global_mm"] > 6
    assert 35 < shower["cota_retorno_medio_C_inicio_30_7_sin_enfriador"] < 40
    assert result["manipulacion"]["cumple_limite_par_eje"]
    assert result["manipulacion"]["cumple_limite_par_adaptador"]
    interface = result["manipulacion"]["interfaz_motor_adaptador"]
    assert interface["coinciden_codigos_publicados"]
    assert not interface["combinacion_homologada_acreditada"]
    assert not result["manipulacion"][
        "condiciones_instalacion_motor_verificadas_fisicamente"
    ]
    assert result["manipulacion"]["margen_par_nominal_motor_Nm"] > 0
    assert result["escenario_carrera_catalogo"][
        "cambio_sobre_R_base_s"
    ] == pytest.approx(8)
    assert not result["escenario_carrera_catalogo"]["adoptado_como_R_base"]
    assert not result["horno"][
        "uniformidad_a_temperatura_proceso_garantizada_por_esta_ficha"
    ]
