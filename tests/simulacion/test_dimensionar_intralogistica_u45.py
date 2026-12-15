"""Pruebas integradas de tráfico, cruces y soportes en dimensionar_intralogistica_u45."""

import almacen_datos as datos
from dimensionar_intralogistica_u45 import (
    ENCAJE_COMERCIAL,
    ENCAJE_ESPACIAL,
    SubflotaSpec,
    _mapear_cruces_por_flujo,
    _medir_flujos_u45,
    _simular_cul01_6_enlaces_des,
    _simular_trafico_y_averias_des,
)


def _datos_base_intralogistica():
    encaje_com = datos.load(ENCAJE_COMERCIAL)
    encaje_esp = datos.load(ENCAJE_ESPACIAL)
    apertura_h = 5640.0
    matriz_od = encaje_esp["intralogistica_y_distancias"]["matriz_origen_destino"]
    flujos = _medir_flujos_u45(encaje_com, matriz_od, apertura_h)
    reval_cul01 = encaje_com["layouts"]["U-45"]["revalidacion_local_cul01"]
    return encaje_com, reval_cul01, flujos, apertura_h


def test_mapear_cruces_asigna_cruce_08_a_w03b():
    encaje_com, _, flujos, _ = _datos_base_intralogistica()
    mapa = _mapear_cruces_por_flujo(encaje_com, flujos)

    assert "CR-U-COM-08" in mapa["W-03B"]
    assert "CR-U-COM-07" in mapa["W-03B"]
    assert "CR-U-COM-06" in mapa["Q-S-CUL"]
    assert "CR-U-COM-02" in mapa["Q-S-TAP-CMM"]


def test_cul01_6_enlaces_limita_soportes_y_con_crn_bloquea_solo_dedicado():
    encaje_com, reval_cul01, _, apertura_h = _datos_base_intralogistica()
    res = _simular_cul01_6_enlaces_des(
        encaje_com, reval_cul01, apertura_h, horizonte_h=72.0, semillas=(42,)
    )
    esc = res["escenarios"]
    ded = esc["dedicado_6_enlaces_sin_baja"]
    pool = esc["pool_6_activos_nominal"]

    assert ded["crn_semillas_identicas"] is True
    assert pool["crn_semillas_identicas"] is True
    assert ded["misiones_medias"] == pool["misiones_medias"]

    limites_soportes = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
    for modo in (ded, pool):
        for bahia, max_sop in limites_soportes.items():
            assert modo["ocupacion_max_soportes_2pz"][bahia] <= max_sop
        for oc in modo["ocupacion_max_esp_cunas"].values():
            assert oc <= 3

    assert ded["bloqueo_maquina_bruto_soporte_eventos_max"] > 0
    assert pool["bloqueo_maquina_bruto_soporte_eventos_max"] == 0


def test_trafico_cruce_08_y_acoplamiento_hambre_con_crn():
    encaje_com, _, flujos, apertura_h = _datos_base_intralogistica()
    specs = [
        SubflotaSpec("ALM_5N_RETRACTIL", 4, 1, 2.13, 451734, 95.72, 0.18),
        SubflotaSpec("TALLER_AL_HORIZ", 3, 1, 2.40, 808662, 60.25, 0.25),
        SubflotaSpec("TALLER_FE_HORIZ", 4, 1, 2.79, 935393, 60.63, 0.22),
        SubflotaSpec("TERMICO_OP80", 1, 1, 0.06, 25290, 50.71, 0.12),
        SubflotaSpec("CUL01_CELDA", 6, 1, 3.86, 455196, 171.97, 0.15),
    ]
    res = _simular_trafico_y_averias_des(
        encaje_com, flujos, specs, apertura_h, horizonte_h=72.0, semillas=(42,)
    )
    esc = res["escenarios"]
    nom = esc["nominal_relevo_y_cruces"]
    sens = esc["sensibilidad_cruce_08_cota_w03b"]

    assert res["crn_semillas_identicas"] is True
    assert nom["cruces"]["CR-U-COM-08"]["cruces_medios"] == 0.0
    assert sens["cruces"]["CR-U-COM-08"]["cruces_medios"] > 0.0
    assert (
        sens["cruces"]["CR-U-COM-07"]["cruces_medios"]
        > nom["cruces"]["CR-U-COM-07"]["cruces_medios"]
    )
    for cid in ("CR-U-COM-01", "CR-U-COM-02", "CR-U-COM-03", "CR-U-COM-05", "CR-U-COM-06"):
        assert nom["cruces"][cid]["cruces_medios"] == sens["cruces"][cid]["cruces_medios"]

    assert (
        nom["subflotas"]["TALLER_AL_HORIZ"]["paro_maquina_hambre_h_medio"] > 0.0
        or nom["subflotas"]["TALLER_FE_HORIZ"]["paro_maquina_hambre_h_medio"] > 0.0
    )
