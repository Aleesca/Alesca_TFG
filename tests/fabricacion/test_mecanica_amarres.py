"""Independent mechanics checks; do not mirror fixture parameter values."""

import math

import numpy as np
import pytest

import mecanica_secciones_amarres as mechanics


def loop_circle(radius, center=(0, 0)):
    angles = np.linspace(0, 2 * math.pi, 721)
    return {
        "yz_mm": np.column_stack(
            (radius * np.cos(angles) + center[0], radius * np.sin(angles) + center[1])
        ).tolist()
    }


def test_torsion_circle_and_annulus():
    """Exact free-boundary solutions; an inner hole must not be grounded."""
    outer, inner = 10.0, 5.0
    solid = mechanics.torsion_section([loop_circle(outer)], 0.5)
    tube = mechanics.torsion_section([loop_circle(outer), loop_circle(inner)], 0.5)
    assert solid["J_mm4"] == pytest.approx(15707.9633, rel=0.02)
    assert tube["J_mm4"] == pytest.approx(14726.2156, rel=0.025)
    assert tube["componentes_raster"] == 1


def test_square_convergence_and_translation():
    """Saint-Venant square J=0.140577 a^4, independent of section origin."""
    square = {"yz_mm": [[0, 0], [20, 0], [20, 20], [0, 20]]}
    coarse = mechanics.torsion_section([square], 2.0)
    fine = mechanics.torsion_section([square], 0.5)
    exact = 22492.3224
    assert abs(fine["J_mm4"] - exact) < abs(coarse["J_mm4"] - exact)
    assert fine["J_mm4"] == pytest.approx(exact, rel=0.003)
    translated = {"yz_mm": (np.array(square["yz_mm"]) + [100, -70]).tolist()}
    moved = mechanics.torsion_section([translated], 0.5)
    assert moved["J_mm4"] == pytest.approx(fine["J_mm4"], rel=1e-8)


def test_disconnected_gauges_and_scaling():
    left = loop_circle(5, (-10, 0))
    right = loop_circle(5, (10, 0))
    separate = mechanics.torsion_section([left, right], 0.5)
    one = mechanics.torsion_section([left], 0.5)
    assert separate["componentes_raster"] == 2
    assert separate["J_mm4"] == pytest.approx(2 * one["J_mm4"], rel=1e-7)


def test_amarre_culata_carga_axial_relevo_y_piezas():
    """Regresión: envolvente axial en cierres, presión global con relevo, fases de carga/descarga y piezas."""
    import almacen_datos as datos
    import calcular_estudio_fabricacion as est

    fusion_sha = datos.digest(est.ROOT / datos.load(est.ROOT / est.DATA)["fuentes"]["fusion"])
    res = est.calculate(fusion_sha)
    util = res["util_culata"]
    cierres = next(f for f in util["fases"] if f["montaje"] == "CUL cierres")
    assert cierres["corte_normal_aplicado_N"] == 600.0
    assert cierres["corte_normal_despegue_FS2_N"] > 600.0
    assert cierres["sin_perdida_contacto_en_modelo"]
    # La presión máxima global debe cubrir también la fase de relevo.
    max_relevo = max(f.get("relevo", {}).get("presion_max_MPa", 0.0) for f in util["fases"])
    assert util["presion_media_max_apoyo_MPa"] >= max_relevo

    piezas = util["piezas_util"]
    assert piezas["bisagra_brida_baja"]["cumple_ec3_repartido"] is True
    assert (
        piezas["bisagra_brida_baja"]["von_mises_carga_puntual_L4_MPa"]
        > piezas["bisagra_brida_baja"]["von_mises_ec3_MPa"]
    )
    assert piezas["bisagra_brida_baja"]["cumple_carga_puntual_L4"] is False
    assert (
        piezas["bisagra_montante_abatible"]["von_mises_carga_puntual_L4_MPa"]
        > piezas["bisagra_montante_abatible"]["von_mises_ec3_MPa"]
    )
    assert piezas["bases_apoyos_A"]["sigma_tornillo_base_M6_MPa"] > 0
    assert piezas["tornillos_marco"]["fuerza_residual_junta_N"] > 0

    relevo = util["relevo_bridas"]
    assert relevo["relevo_intermedio_s"]["cumple_4xM10"]
    assert relevo["carga_inicial_s"]["cumple"]
    assert relevo["descarga_inversa_s"]["cumple_fijacion_rapida"]
    assert not relevo["descarga_inversa_s"]["cumple_4xM10"]

    rig = datos.load("data/definicion-piezas/resultados/rigidez-amarres.json")
    pos = rig["culata_posiciones_reales"]
    for c in pos["casos"]:
        assert c["forma_total_con_local_mm"] == pytest.approx(
            c["forma_total_viga_mm"] + c["flecha_local_saliente_mm"], abs=2e-6
        )
    assert pos["resumen"]["todos_cumplen_cuota_desbaste_FS2"] == all(
        c["cumple_cuota_desbaste_FS2"] for c in pos["casos"]
    )
    vib = rig["vibracion_marco_y_montantes"]
    assert not vib["montante_abatible"]["solapa_fundamental_cierres"]
    assert vib["montante_abatible"]["solapa_armonicos_1x_3x_cierres"]
