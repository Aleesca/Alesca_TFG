"""Verifica la ventana publicada y la contabilidad de la espera de personal."""

import pytest

import almacen_datos as datos
from contrastar_fases_atencion import DESTINO, calcular


@pytest.mark.slow
def test_contraste_publicado_reproduce_la_ventana():
    resultado = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), resultado)
    escenarios = resultado["escenarios"]
    referencia = escenarios["H-RES-01"]
    assert referencia["puestos"] == 116
    assert referencia["fin_s"] == pytest.approx(44059.850034, rel=0, abs=1e-6)
    for nombre, puestos in (
        ("fases_grupos_dedicados", 86),
        ("sensibilidad_polivalencia_por_familia", 72),
        ("sensibilidad_una_persona_menos_en_centro_culata", 85),
    ):
        escenario = escenarios[nombre]
        assert escenario["puestos"] == puestos
        assert escenario["terminadas"] == {"CUL": 540, "TAP": 540, "CIG": 540}
        assert escenario["en_curso_final"] == 0
        assert escenario["terminadas_al_corte"] == {"CUL": 477, "TAP": 523, "CIG": 413}
        assert escenario["fin_s"] == pytest.approx(referencia["fin_s"], rel=0, abs=1e-6)
        for familia in referencia["terminadas"]:
            componentes = (
                escenario["sobre_recurso_sin_espera_personal_medio_s_pieza"][familia]
                + escenario["espera_personal_media_s_pieza"][familia]
                + escenario["espera_fuera_de_recurso_media_s_pieza"][familia]
            )
            assert escenario["estancia_media_s_pieza"][familia] == pytest.approx(
                componentes
            )
    assert (
        escenarios["fases_grupos_dedicados"]["espera_personal_por_peticion_total_s"]
        == 0
    )
    polivalencia = escenarios["sensibilidad_polivalencia_por_familia"]
    assert polivalencia["dotacion"] == {
        "recepcion_comun": 7,
        "CUL": 37,
        "TAP": 12,
        "CIG": 16,
    }
    assert polivalencia["espera_personal_por_peticion_total_s"] == 0
    reducido = escenarios["sensibilidad_una_persona_menos_en_centro_culata"]
    assert reducido["espera_personal_por_peticion_total_s"] == pytest.approx(556.197505)
    assert reducido["peticiones_demoradas"] == 125
    assert reducido["espera_personal_media_s_pieza"]["CUL"] > 0
