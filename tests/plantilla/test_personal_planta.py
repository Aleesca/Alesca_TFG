from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.personal_planta import (
    MotorPersonal,
    fases_reserva,
    pico_reserva,
)


def test_espera_de_persona_retiene_maquina_y_concilia_residencia():
    op = det.Suboperacion("op", 10, 0, 1, "grupo")
    rutas = {"CUL": (det.Paso("m", 1, (op,)),)}
    motor = MotorPersonal(rutas, {"m": 2}, {"m": 1}, fases_reserva(rutas))
    resultado = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    assert resultado.makespan_s == 20
    assert resultado.proceso_s["m"] == 20
    assert motor.espera_personal_s["m"] == 10
    assert resultado.espera_media_s["CUL"] == 0
    assert resultado.intervalos[("CUL", 1)][0][1:3] == (0, 20)


def test_pico_sin_falso_solape_en_relevos_de_instante():
    traza = [
        {"recurso": "m", "inicio_s": 0, "fin_s": 10},
        {"recurso": "m", "inicio_s": 10, "fin_s": 20},
    ]
    assert pico_reserva(traza, {"m": 2}) == {"m": 1}
