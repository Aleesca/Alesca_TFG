import pytest
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.motor import MotorEstocastico
from simulacion_estocastica.personal_planta import FaseAtencion

def _paso(
    recurso: str = "m",
    proceso: float = 30.0,
    piezas: int = 1,
    preparacion: float = 0.0,
    lote: int = 1,
    op_id: str = "op",
):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion(op_id, proceso, preparacion, lote, f"{recurso}:g"),),
    )


def test_fallo_mientras_maquina_espera_personal():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {"op": (FaseAtencion(10.0, True, "manual"),)}
    # 2 máquinas, 1 persona: pieza 0 toma la persona [0, 10), pieza 1 espera [0, ...).
    # La máquina 1 falla en t=3 durante 12 s -> repara [3, 15).
    politica = Politica(fallos=(FalloExplicito("m", 1, 3.0, 12.0),))
    motor = MotorEstocastico(
        rutas, {"m": 2}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.terminadas["CUL"] == 2
    assert res.base.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 20.0}
    assert res.espera_personal_s == {"m": 3.0}
    assert res.peticiones_demoradas == {"m": 1}
    assert res.averia_pieza_s == {("CUL", 1): 12.0}
    assert res.base.intervalos[("CUL", 1)] == (
        ("op", 0.0, 3.0, 1),
        ("op", 15.0, 25.0, 1),
    )

def test_fallo_durante_fase_manual_de_proceso():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {
        "op": (
            FaseAtencion(6.0, True, "manual"),
            FaseAtencion(4.0, False, "auto"),
        )
    }
    politica = Politica(fallos=(FalloExplicito("m", 0, 4.0, 10.0),))
    motor = MotorEstocastico(
        rutas, {"m": 2}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 12.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    # Pieza 1 entra en máquina 1 en t=0, espera [0, 4), toma persona [4, 10), auto [10, 14).
    # Pieza 0 reanuda manual restante (2 s) en t=14 -> [14, 16), auto [16, 20).
    assert res.base.makespan_s == pytest.approx(20.0)


def test_fallo_durante_fase_automatica():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {
        "op": (
            FaseAtencion(2.0, True, "carga"),
            FaseAtencion(8.0, False, "maquinado"),
        )
    }
    politica = Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),))
    motor = MotorEstocastico(
        rutas, {"m": 1}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.proceso_s == {"m": 10.0}
    assert res.reserva_personal_s == {"m": 2.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    assert res.base.makespan_s == pytest.approx(20.0)
    assert res.base.intervalos[("CUL", 0)] == (
        ("op", 0.0, 5.0, 0),
        ("op", 15.0, 20.0, 0),
    )


def test_horizonte_liquida_cola_de_mantenimiento_y_deja_pool_integro():
    rutas = {"CUL": (_paso("m", 20.0),)}
    fases = {"op": (FaseAtencion(20.0, True, "manual"),)}
    motor = MotorEstocastico(
        rutas,
        {"m": 2},
        None,
        Politica(
            fallos=(
                FalloExplicito("m", 0, 5.0, 20.0),
                FalloExplicito("m", 1, 5.0, 20.0),
            ),
            mantenedores=1,
        ),
        horizonte_s=12.0,
        dotacion={"m": 2},
        fases=fases,
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.reparacion_s == pytest.approx(7.0)
    assert res.espera_mantenimiento_s == pytest.approx(7.0)
    assert res.averia_pieza_s == {
        ("CUL", 0): pytest.approx(7.0),
        ("CUL", 1): pytest.approx(7.0),
    }
    assert sorted(motor.libres["m"]) == [0, 1]
    assert not motor.peticiones["m"]
