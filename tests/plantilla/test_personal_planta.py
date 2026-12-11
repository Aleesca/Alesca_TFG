from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.personal_planta import MotorPersonal, fases_reserva, pico_reserva

def paso(recurso="m", proceso=30, piezas=1, preparacion=0, lote=1):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion("op", proceso, preparacion, lote, "grupo"),),
    )

def test_espera_de_persona_retiene_maquina_y_concilia_residencia():
    rutas = {"CUL": (paso(proceso=10),)}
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
