import pytest

from dimensionar_cobertura import comprobar_traza


def test_comprobacion_detecta_persona_duplicada():
    with pytest.raises(AssertionError, match="simultanea"):
        comprobar_traza(
            [
                {"recurso": "R", "persona": 0, "inicio_s": 0, "fin_s": 10},
                {"recurso": "R", "persona": 0, "inicio_s": 5, "fin_s": 15},
            ]
        )
