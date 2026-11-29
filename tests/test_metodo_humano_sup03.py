"""Verifica el desglose del método humano (controles, reglajes, OP-20) y SUP-03."""

import pytest

import almacen_datos as datos
from analizar_metodo_humano_sup03 import DESTINO, calcular


def test_metodo_humano_y_sup03_concilian():
    res = calcular()
    assert datos.load(DESTINO) == res

    # 1. Controles de culata (1.500 s)
    cul = res["controles_culata"]
    assert cul["reserva_catalogo_total_s_entrada"] == pytest.approx(1500.0)
    assert cul["atencion_humana_efectiva_total_s_entrada"] == pytest.approx(780.0)
    assert cul["automatico_equipo_total_s_entrada"] == pytest.approx(720.0)
    assert len(cul["operaciones"]) == 9

    # 2. Reglajes (24 grupos)
    reg = res["reglajes_familias"]
    assert reg["total_grupos"] == 24
    assert reg["resumen_por_familia"]["CUL"]["amortizado_total_s_pieza"] == pytest.approx(300.0)
    assert reg["resumen_por_familia"]["TAP"]["amortizado_total_s_pieza"] == pytest.approx(3.3)
    assert reg["resumen_por_familia"]["CIG"]["amortizado_total_s_pieza"] == pytest.approx(16.2)
    assert reg["resumen_por_familia"]["CUL"]["amortizado_humano_s_pieza"] == pytest.approx(247.5)
    assert reg["resumen_por_familia"]["TAP"]["amortizado_humano_s_pieza"] == pytest.approx(2.7)
    assert reg["resumen_por_familia"]["CIG"]["amortizado_humano_s_pieza"] == pytest.approx(13.35)

    # 3. OP-20 y OP-20-RES
    op20 = res["torno_op20"]
    assert op20["unidades_en_servicio"] == 1
    assert op20["ciclo_estacion_s"] == pytest.approx(54.0)
    assert op20["atencion_humana_s"] == pytest.approx(18.0)
    assert op20["transferencia_automatica_cargador_s"] == pytest.approx(12.0)
    assert op20["cargador_definido"]["resuelve_tramo_indeterminado_12s"] is True
    assert op20["reserva_espacial_op20_res"]["superficie_m2"] == pytest.approx(54.53)

    # 4. SUP-03 con 4 lavadoras vigentes y segregación Al/Fe
    sup = res["laboratorio_sup03"]
    assert sup["lavadoras_cul03_vigentes"] == 4
    al = sup["sensibilidad_aluminio_vigente"]
    assert al["muestras_extraccion_culata_max"] == 1015
    assert al["carga_extraccion_culata_h_anuales"] == pytest.approx(253.75)
    assert al["extraccion_al_redondeado_h"] == pytest.approx(506.6)
    assert al["cmm_al_redondeado_h"] == pytest.approx(2528.9)
    assert sup["segregacion_al_fe"]["cabinas_al"] == 1
    assert sup["segregacion_al_fe"]["cabinas_fe"] == 1
    assert sup["resumen_por_equipo"]["CMM"]["equipos_minimos"] == 1
    assert sup["carga_humana_total"]["dotacion_recomendada_sup03_por_turno"] == 1
