"""Comprobaciones integrales del cierre técnico, mecánico y documental de la culata (Opción 2)."""

from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[2]


def test_particion_817_caras_cobertura_y_ligamentos():
    """Todas las 817 caras F000..F816 de CUL-E-02 quedan cubiertas sin solapes, con ligamentos y holguras positivos."""
    cobertura = _datos_sqlite.load(
        ROOT / "data/definicion-piezas/resultados/cobertura-caras-cylinder-head.json"
    )
    assert cobertura["total_caras"] == 817
    assert cobertura["conteo_superficies"] == {
        "Plane": 448,
        "Cylinder": 335,
        "Cone": 4,
        "Torus": 30,
        "Otras": 0,
    }
    assert cobertura["recuento_por_tratamiento"] == {
        "Mecanizada_completa": 67,
        "Mecanizada_parcial_juntas_laterales": 2,
        "Conservada_bruto_total": 748,
    }
    caras = [c for sub in cobertura["subzonas"] for c in sub["caras"]]
    assert len(caras) == 817
    assert len(set(caras)) == 817
    assert set(caras) == {f"F{idx:03d}" for idx in range(817)}

    dist = cobertura["geometria_CUL_4_distribucion"]
    assert dist["cantidad_caras"] == 14
    assert len(dist["caras"]) == 14

    lig = cobertura["ligamentos_criticos_CUL_2"]
    assert lig["minimo_entre_cajas_mm"] >= 16.0
    assert lig["minimo_caja_a_plano_inferior_mm"] >= 4.5
    assert lig["minimo_caja_a_distribucion_CUL4_mm"] >= 60.0

    holg = cobertura["holguras_herramientas_OCCT"]
    assert (
        holg["CUL_01_3_laterales_D63"]["colisiones_cabeza_cuello_porta_husillo_mm3"]
        == 0.0
    )
    assert holg["CUL_01_3_laterales_D63"]["reserva_fuera_barrido_mm3"] == 0.0
    assert (
        holg["CUL_01_4_distribucion_D5_pinza_D12_holgura_axial_sobre_PF_CUL_J_mm"]
        >= 11.0
    )
    assert all(
        item["holgura_pinza_D12_guias_a_cuerpo_mm"] >= 17.0
        for item in holg["CUL_01_5G_guias_holgura_pinza_D12_8_ejes"]
    )


def test_criterios_19_y_normativa_culata_consistente():
    """Los 19 criterios de culata (incluyendo Ra de cierres/distribución, ISO 13715 e ISO 16232) son consistentes."""
    requisitos = _datos_sqlite.load(
        ROOT
        / "data/definicion-piezas/resultados/requisitos-completos-cylinder-head.json"
    )
    crit = {c["id"]: c for c in requisitos["criterios_mecanizado_y_entrega"]}
    assert len(crit) == 19
    assert crit["CUL_cierres_Ra"]["limite"] == 1.6
    assert crit["CUL_distribucion_Ra"]["limite"] == 0.8
    assert crit["CUL_interfaces_Ra"]["limite"] == 0.8
    assert crit["CUL_aristas_rebaba"]["limites"] == [-0.2, 0.0]
    assert crit["CUL_limpieza_residuo"]["limite"] == 5.0
    assert requisitos["material_estudio"].startswith("AlSi7MgCu0.5 T5")
    assert (
        "identificador_aenor"
        not in requisitos["marco_tolerancias_bruto_y_ajustes"][
            "ajustes_diametrales_ISO_286_2"
        ]
    )

    estudio = _datos_sqlite.load(ROOT / "data/fabricacion/estudio-fabricacion.json")
    crit_estudio = {
        c["id"]: c
        for c in estudio["aceptacion"]["criterios"]
        if c["id"].startswith("CUL_")
    }
    assert len(crit_estudio) == 19
    assert set(crit_estudio) == set(crit)
