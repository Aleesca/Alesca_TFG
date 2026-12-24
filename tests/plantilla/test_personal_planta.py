from simulacion_estocastica.personal_planta import (
    pico_reserva,
)


def test_pico_sin_falso_solape_en_relevos_de_instante():
    traza = [
        {"recurso": "m", "inicio_s": 0, "fin_s": 10},
        {"recurso": "m", "inicio_s": 10, "fin_s": 20},
    ]
    assert pico_reserva(traza, {"m": 2}) == {"m": 1}
