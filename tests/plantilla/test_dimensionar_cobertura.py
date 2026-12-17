import pytest

from dimensionar_cobertura import calcular_cobertura, comprobar_traza


def test_comprobacion_detecta_persona_duplicada():
    with pytest.raises(AssertionError, match="simultanea"):
        comprobar_traza(
            [
                {"recurso": "R", "persona": 0, "inicio_s": 0, "fin_s": 10},
                {"recurso": "R", "persona": 0, "inicio_s": 5, "fin_s": 15},
            ]
        )


@pytest.mark.parametrize("piezas", [180, 540.0])
def test_ventana_exige_exactamente_540_piezas_enteras(piezas):
    with pytest.raises(ValueError, match="ventana"):
        calcular_cobertura(piezas)
