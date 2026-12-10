"""Verifica la validación de aforos, aparatos y relevo de SUP-08."""

import almacen_datos as datos
from validar_sup08 import DESTINO, calcular


def test_sup08_validado_sin_ampliacion():
    res = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), res)
    assert res["requiere_redibujo_sup08_o_u45"] is False
    assert res["superficie_sup08_m2"]["total_construido"] == 2400.0
    ct = res["contraste_plantilla_turno"]
    assert ct["operativo_u45_por_turno"] == 87
    assert ct["holgura_plazas_por_turno"] == 21
    rel = res["conciliacion_relevo"]
    assert rel["operativo_relevo_completo"] == 174
    assert rel["envolvente_relevo_completo"] == 216
    assert rel["concilia_banda_programa_180_210"] is True
    pb = res["aforos_y_recintos_pb"]
    assert pb["vestuarios"]["cumple"] is True
    assert pb["aparatos_70H_30M"]["duchas"]["cumple"] is True
    assert pb["aparatos_70H_30M"]["aseos_y_lavabos"]["cumple"] is True
    assert pb["aparatos_50H_50M"]["duchas"]["cumple"] is True
    assert pb["aparatos_50H_50M"]["aseos_y_lavabos"]["cumple"] is True
    assert pb["comedor_y_office"]["cumple"] is True
    assert pb["accesos_y_nucleo"]["cumple"] is True
