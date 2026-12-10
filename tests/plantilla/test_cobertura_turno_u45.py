"""Verifica la simulación DES de cobertura real por turno sobre U-45 comercial."""

import pytest

import almacen_datos as datos
from simular_cobertura_turno_u45 import CAUDAL_OBJETIVO_PZ_H, DESTINO, calcular


def test_cobertura_turno_u45_concilia_y_cumple_caudal():
    res = datos.load(DESTINO)

    # Perfil operativo recomendado: polivalente_78 (78 directos) + 9 indirectos = 87 <= 108
    sim_pol78 = res["simulaciones_directos"]["polivalente_78_con_relevo_pausas"]
    assert sim_pol78["puestos_directos"] == 78
    assert sim_pol78["terminadas_por_familia"] == {"CUL": 540, "TAP": 540, "CIG": 540}
    for fam, caudal in sim_pol78["caudal_realizado_pz_h"].items():
        assert caudal >= CAUDAL_OBJETIVO_PZ_H, f"{fam} por debajo del caudal objetivo"

    # Sin correturnos (polivalente_72), CUL cae por debajo del objetivo por pausas/desplazamientos
    sim_pol72 = res["simulaciones_directos"]["polivalente_72_turno_real"]
    assert sim_pol72["caudal_realizado_pz_h"]["CUL"] < CAUDAL_OBJETIVO_PZ_H

    # Parque físico compartido y dotación tripulada residual.
    intra = res["intralogistica_conciliada"]
    assert intra["modelo_vigente"] == "intralogistica_automatizada_agv_amr_con_residual_tripulado"
    assert intra["parque_unico_agv_amr_3_turnos"]["activos_base"] == 18
    assert intra["parque_unico_agv_amr_3_turnos"]["standby_fisico"] == 5
    assert intra["parque_unico_agv_amr_3_turnos"]["fisicos_totales"] == 23
    assert intra["antecedente_tripulado"]["total_conductores_turno_anterior"] == 16
    assert intra["total_conductores_turno_base"] == 2
    assert intra["total_conductores_turno_sensibilidad_residual"] == 3

    mant = res["mantenimiento"]
    assert res["desplazamientos_u45"]["distancia_media_sup01_a_maquinas_m"] == 115.48
    assert res["desplazamientos_u45"]["tiempo_desplazamiento_mantenedor_ida_vuelta_s"] == 192.5
    assert mant["especialidades_por_turno"]["total"] == 3
    assert mant["plan_preventivo_estimado"]["activos_totales"] == 104
    assert mant["plan_preventivo_estimado"]["medios_manutencion"] == 25
    assert mant["plan_preventivo_estimado"]["horas_lv_anuales"] == 4148.5
    assert mant["plan_preventivo_estimado"]["horas_fuera_turno_anuales"] == 4844.0
    assert mant["escenarios"]["A980_ZF"]["maquinas_electromecanicas"] == 79
    assert mant["escenarios"]["A980_ZF"]["utilizacion_total_pct"] < 85.0
    contraste = mant["contraste_misma_cola_especialidades_preventivo"]["escenarios"]
    assert contraste["A996_base"]["preventivo_protegido"]["100_0"]["cumplimiento_preventivo_pct"] == 100.0
    assert contraste["A980_ZF"]["correctivo_prioritario_np"]["50_50"]["preventivo_diferido_h"] > 0.0
    assert contraste["A980_ZF"]["preventivo_protegido"]["100_0"]["fallos_pendientes_cierre"] > 0

    perfil = res["resumen_plantilla_turno"]["perfil_operativo_recomendado"]
    assert perfil["directos_por_turno"] == 78
    assert perfil["indirectos_por_turno"] == 9
    assert perfil["total_taller_por_turno"] == 87
    assert perfil["antecedente_tripulado_total_turno"] == 101
    assert perfil["encaja_en_sup08_108"] is True
    assert perfil["holgura_frente_a_108"] == 21


@pytest.mark.slow
def test_reproducibilidad_cobertura_turno_u45():
    publicada = datos.load(DESTINO)
    calculada = calcular()
    assert {k: v for k, v in publicada.items() if k != "fuentes_sha256"} == {
        k: v for k, v in calculada.items() if k != "fuentes_sha256"
    }
