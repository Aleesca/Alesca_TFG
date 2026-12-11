from piloto_integrado_u45 import (
    PAUSA_S,
    MotorPiloto,
)
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import Politica
from simulacion_estocastica.personal_planta import fases_reserva


def paso(nombre):
    return det.Paso(nombre, 1, (det.Suboperacion(nombre, 10, 0, 1, nombre),))


def test_reloj_operativo_se_congela_al_bloquear_descarga():
    from motor_manutencion import Tramo
    from simulacion_estocastica.escenarios import RELOJ_OPERATIVO, LeyFallo

    class MuestrasFijas:
        valores = iter((35.0, 5.0, 100.0, 5.0))

        def exponential(self, media):
            return next(self.valores)

    class MotorConTraza(MotorPiloto):
        def _fallar(self, *args):
            self.instante_fallo = self.ahora
            super()._fallar(*args)

    rutas = {"CUL": (paso("a"), paso("b"))}
    motor = MotorConTraza(
        rutas,
        {"a": 1, "b": 1},
        Politica(leyes_por_recurso={"a": LeyFallo(1, 1, reloj=RELOJ_OPERATIVO)}),
        rng_fallos=MuestrasFijas(),
        cadenas={("CUL", 1): (Tramo("salida", "entrada", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1},
        plazas={"salida": 1},
        ventana=(0, 800),
        dotacion={"a": 1, "b": 1},
        fases=fases_reserva(rutas),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 4, 0)], comprobar=True)
    assert res.fallos == 1
    assert motor.instante_fallo == 115
    assert res.base.terminadas["CUL"] == 4


def test_cola_finita_propaga_bloqueo_sin_rebasar_limite():
    from motor_manutencion import Tramo

    rutas = {
        "CUL": (
            det.Paso("a", 1, (det.Suboperacion("a", 5, 0, 1, "a"),)),
            det.Paso("b", 1, (det.Suboperacion("b", 50, 0, 1, "b"),)),
        )
    }
    motor = MotorPiloto(
        rutas,
        {"a": 1, "b": 1},
        Politica(),
        dotacion={"a": 1, "b": 1},
        fases=fases_reserva(rutas),
        cadenas={("CUL", 1): (Tramo("a:sal", "b:ent", "g", 1, 1, 1, 0, 0),)},
        flota={"g": 1},
        plazas={},
        cola_max={"b": 1},
        ventana=(0, 500),
        desplazamientos={},
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 5, 0)], comprobar=True)
    assert res.base.terminadas["CUL"] == 5
    assert motor.pico_cola_recurso["b"] <= 1
    assert motor.recursos["a"].bloqueo_s > 0


def test_despachar_personal_evita_bloqueo_cabeza_de_cola_antes_de_pausa():
    rutas_prueba = {
        "CUL": (det.Paso("larga", 1, (det.Suboperacion("larga", 100, 0, 1, "larga"),)),),
        "TAP": (det.Paso("corta", 1, (det.Suboperacion("corta", 5, 0, 1, "corta"),)),),
    }
    inicio_pausa = 2 * 3600
    # Dos recursos comparten 1 operario; llega primero la fase larga (no cabe en 10 s antes de pausa)
    # y 1 s después la corta (5 s, sí cabe antes de la pausa).
    motor = MotorPiloto(
        rutas_prueba,
        {"larga": 1, "corta": 1},
        Politica(),
        dotacion={"G": 1},
        grupo_por_recurso={"larga": "G", "corta": "G"},
        fases=fases_reserva(rutas_prueba),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, inicio_pausa + PAUSA_S + 200),
        desplazamientos={
            "distancias_entre_recursos_m": {"larga": {"corta": 0}, "corta": {"larga": 0}}
        },
        auditorias={},
    )
    res = motor.correr(
        [
            det.Llegadas("CUL", 1, 0, inicio_pausa - 10),
            det.Llegadas("TAP", 1, 0, inicio_pausa - 9),
        ],
        comprobar=True,
    )
    assert res.salidas_piezas["TAP"][0][2] == inicio_pausa - 4
    assert res.salidas_piezas["CUL"][0][2] == inicio_pausa + PAUSA_S + 100
