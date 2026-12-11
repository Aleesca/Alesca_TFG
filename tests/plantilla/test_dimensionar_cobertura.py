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

@pytest.mark.parametrize("piezas", [None, True, 0, 179, 180, 181, 9000, 9001])
def test_rechaza_ventanas_que_no_cierran_lotes(piezas):
    with pytest.raises(ValueError, match="ventana"):
        calcular_cobertura(piezas)
