from motor_manutencion import MotorManutencion, Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica


def paso(nombre, tiempo, piezas=1):
    return det.Paso(nombre, piezas, (det.Suboperacion(nombre, tiempo, 0, 1, nombre),))


def test_reserva_en_vuelo_impide_segundo_viaje_hasta_consumo():
    rutas = {"CUL": (paso("a", 1), paso("b", 10))}
    cadenas = {("CUL", 1): (Tramo("origen", "entrada", "g", 1, 5, 1, 1, 1),)}
    motor = MotorManutencion(
        rutas,
        {"a": 1, "b": 1},
        Politica(),
        cadenas=cadenas,
        flota={"g": 2},
        plazas={"entrada": 1},
        ventana=(0, 50),
    )
    resultado = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    resumen = motor.resumen_manutencion()
    assert resultado.base.terminadas["CUL"] == 2
    assert resumen["pico_reservado"]["entrada"] == 1
    assert resumen["tramos"][("CUL", 1, 0)]["sin_destino_s"] == 6


def test_fases_y_fallo_conservan_piezas_en_transporte():
    from simulacion_estocastica.escenarios import FalloExplicito
    from simulacion_estocastica.personal_planta import FaseAtencion

    rutas = {"CUL": (paso("a", 4), paso("b", 3))}
    cadenas = {("CUL", 1): (Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1),)}
    fases = {
        "a": (FaseAtencion(4, True, "ensayo"),),
        "b": (FaseAtencion(3, False, "ensayo"),),
    }
    motor = MotorManutencion(
        rutas,
        {"a": 1, "b": 1},
        Politica(fallos=(FalloExplicito("a", 0, 1, 2),)),
        cadenas=cadenas,
        flota={"g": 1},
        plazas={"salida": 1, "entrada": 1},
        ventana=(0, 40),
        dotacion={"a": 1, "b": 1},
        fases=fases,
    )
    resultado = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    assert resultado.fallos == 1
    assert resultado.base.terminadas["CUL"] == 2
    assert resultado.base.en_curso == 0


def test_enfriamiento_retiene_plaza_sin_retener_medio():
    rutas = {"CUL": (paso("a", 1), paso("b", 1))}
    cadenas = {
        ("CUL", 1): (
            Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1, espera_destino_s=10),
        )
    }
    motor = MotorManutencion(
        rutas,
        {"a": 1, "b": 1},
        Politica(),
        cadenas=cadenas,
        flota={"g": 1},
        plazas={"entrada": 1},
        ventana=(0, 30),
    )
    resultado = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    resumen = motor.resumen_manutencion()
    assert resultado.base.terminadas["CUL"] == 2
    assert resumen["flota_ocupacion_s"]["g"] == 8
    assert resumen["tramos"][("CUL", 1, 0)]["sin_destino_s"] > 0
