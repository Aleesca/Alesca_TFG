"""Pruebas integradas de tráfico, cruces y soportes en dimensionar_intralogistica."""

import almacen_datos as datos
import distribucion_elegida
from dimensionar_intralogistica import (
    ENCAJE_COMERCIAL,
    ENCAJE_ESPACIAL,
    _medir_flujos,
    _simular_cul01_6_enlaces_des,
)


def _datos_base_intralogistica():
    encaje_com = datos.load(ENCAJE_COMERCIAL)
    encaje_esp = datos.load(ENCAJE_ESPACIAL)
    apertura_h = 5640.0
    matriz_od = encaje_esp["intralogistica_y_distancias"]["matriz_origen_destino"]
    flujos = _medir_flujos(encaje_com, matriz_od, apertura_h)
    reval_cul01 = distribucion_elegida.cargar(encaje_com)["revalidacion_local_cul01"]
    return encaje_com, reval_cul01, flujos, apertura_h


def test_cul01_6_enlaces_limita_soportes_y_con_crn_bloquea_solo_dedicado():
    _, reval_cul01, _, _ = _datos_base_intralogistica()
    res = _simular_cul01_6_enlaces_des(reval_cul01, horizonte_h=72.0, semillas=(42,))
    esc = res["escenarios"]
    ded = esc["dedicado_6_enlaces_sin_baja"]
    pool = esc["pool_6_activos_nominal"]

    assert ded["misiones_medias"] == pool["misiones_medias"]

    limites_soportes = {"CUL-01-BRUTO": 8, "CUL-01-A": 19, "CUL-01-CIERRES": 18}
    for modo in (ded, pool):
        for bahia, max_sop in limites_soportes.items():
            assert modo["ocupacion_max_soportes_2pz"][bahia] <= max_sop
        for oc in modo["ocupacion_max_esp_cunas"].values():
            assert oc <= 3

    assert ded["bloqueo_maquina_bruto_soporte_eventos_max"] > 0
    assert pool["bloqueo_maquina_bruto_soporte_eventos_max"] == 0
