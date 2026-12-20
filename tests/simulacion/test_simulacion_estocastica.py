"""Contraste del paquete estocástico con el motor determinista y casos pequeños."""

import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.personal_planta import fases_reserva
from simulacion_estocastica.resultados import deficit_maximo, recuperacion


def test_la_absorcion_descarta_empates_transitorios_y_agrupa_salidas_simultaneas():
    nominal = [1, 2, 4, 4, 6]
    parada = [2, 2, 5, 5, 6]
    assert deficit_maximo(nominal, parada, 2, 4) == 0
    assert deficit_maximo(nominal, parada, 2) == 2
    assert recuperacion(nominal, parada, t_reparacion=2, intervalo_s=1).absorcion_s == 5
    assert (
        recuperacion(nominal, parada[:-1], t_reparacion=2, intervalo_s=1).absorcion_s
        is None
    )


def _paso(recurso, proceso, piezas=1):
    sub = det.Suboperacion("op", proceso, 0.0, 1, recurso)
    return det.Paso(recurso, piezas, (sub,))


def test_variacion_nula_repite_el_determinista():
    rutas = {"CUL": (_paso("a", 5), _paso("b", 10, piezas=2))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 4, 3)]
    paradas = [det.Parada("a", 4, 6)]
    esperado = det.simular(rutas, parque, llegadas, paradas, comprobar=True)
    (obtenido,) = ejecutar(rutas, parque, llegadas, paradas=paradas, comprobar=True)
    assert obtenido.base == esperado
    assert obtenido.fallos == 0


def test_reanudar_una_fase_no_acorta_el_ciclo_de_la_siguiente_pieza():
    rutas = {"CUL": (_paso("m", 10),)}
    (resultado,) = ejecutar(
        rutas,
        {"m": 1},
        [det.Llegadas("CUL", 2, 0)],
        dotacion={"m": 1},
        fases=fases_reserva(rutas),
        politica=Politica(fallos=(FalloExplicito("m", 0, 3, 5),)),
        comprobar=True,
    )
    assert [fin for _, _, fin in resultado.salidas_piezas["CUL"]] == [15, 25]
    assert resultado.reserva_personal_s["m"] == 20


def test_el_fallo_en_el_instante_de_fin_no_toma_otra_pieza():
    resultado = ejecutar(
        {"CUL": (_paso("m", 5),)},
        {"m": 1},
        [det.Llegadas("CUL", 2, 0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),)),
        comprobar=True,
    )[0]
    assert [resultado.base.intervalos["CUL", i][-1][2] for i in (0, 1)] == [5, 20]
    assert resultado.reparacion_s == 10


def test_rechaza_mezcla_de_ley_y_fallos_explicitos():
    with pytest.raises(ValueError):
        ejecutar(
            {"CUL": (_paso("m", 8),)},
            {"m": 1},
            [det.Llegadas("CUL", 1, 0)],
            politica=Politica(
                ley=LeyFallo(100.0, 10.0),
                fallos=(FalloExplicito("m", 0, 1.0, 1.0),),
            ),
        )


def test_el_fallo_interrumpe_y_conserva_el_proceso():
    rutas = {"CUL": (_paso("m", 8),)}
    resultado = ejecutar(
        rutas,
        {"m": 1},
        [det.Llegadas("CUL", 1, 0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 3.0, 10.0),)),
        comprobar=True,
    )[0]
    assert resultado.base.proceso_s == {"m": 8}
    assert resultado.reparacion_s == 10
    assert resultado.espera_mantenimiento_s == 0
    tramos = resultado.base.intervalos[("CUL", 0)]
    assert tramos[0][1] == 0
    assert tramos[0][2] == 3
    assert tramos[-1][2] == 18


def test_el_destino_parado_en_vuelo_no_pierde_la_pieza():
    resultado = ejecutar(
        {"CUL": (_paso("a", 1), _paso("b", 10))},
        {"a": 1, "b": 1},
        [det.Llegadas("CUL", 1, 0)],
        cola_max={"b": 0},
        politica=Politica(
            transporte_s=5.0,
            medios=1,
            fallos=(FalloExplicito("b", 0, 2.0, 10.0),),
        ),
        comprobar=True,
    )[0]
    assert resultado.base.intervalos["CUL", 0][-1][2] == 22
    assert resultado.reparacion_s == 10


def test_reloj_operativo_congela_en_libre_y_separa_recursos():
    # Máquina 'a' trabaja 1 s cada 100 s (1% utilización); 'b' sin ley de fallo.
    rutas = {"CUL": (_paso("a", 1.0), _paso("b", 1.0))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 50, 100.0)]
    res_op, res_pared = (
        ejecutar(
            rutas,
            parque,
            llegadas,
            politica=Politica(leyes_por_recurso={"a": LeyFallo(10.0, 2.0, 50, reloj)}),
            semilla=20261116,
            comprobar=True,
        )[0]
        for reloj in ("operativo", "pared")
    )
    assert res_op.fallos_por_recurso["b"] == 0
    assert res_op.reparacion_por_recurso_s["b"] == 0.0
    assert sum(res_op.fallos_por_recurso.values()) == res_op.fallos
    assert sum(res_op.reparacion_por_recurso_s.values()) == pytest.approx(
        res_op.reparacion_s
    )
    assert sum(res_op.espera_mantenimiento_por_recurso_s.values()) == pytest.approx(
        res_op.espera_mantenimiento_s
    )
    # Con 50 s operativos y MTTF=10 s, el reloj operativo falla ~5 veces (<=15),
    # mientras que el reloj de pared sobre 5.000 s alcanza el tope de 50 fallos.
    assert 1 <= res_op.fallos <= 15
    assert res_pared.fallos == 50
    # El reloj operativo no debe adelantar makespan_s por eventos obsoletos futuros.
    ultimo_fin = max(
        tramo[2] for ops in res_op.base.intervalos.values() for tramo in ops
    )
    assert res_op.base.makespan_s == pytest.approx(ultimo_fin)


@pytest.mark.parametrize("fallo", [False, True])
@pytest.mark.parametrize("instante", [5, 10])
def test_interrupcion_antes_o_al_inicio_del_trabajo_manual(fallo, instante):
    from simulacion_estocastica.motor import MotorEstocastico

    class MotorConTraslado(MotorEstocastico):
        def _seleccionar_persona(self, grupo, nombre, indice):
            return min(self.libres[grupo]), 10.0

    rutas = {"CUL": (_paso("m", 8),)}
    fallos = (FalloExplicito("m", 0, instante, 10),) if fallo else ()
    motor = MotorConTraslado(
        rutas, {"m": 1}, None, Politica(fallos=fallos),
        horizonte_s=instante + int(fallo), dotacion={"m": 1}, fases=fases_reserva(rutas),
    )
    resultado = motor.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    intervalos = [(t["inicio_s"], t["fin_s"]) for t in resultado.traza_personal]
    assert intervalos == ([(10, 10)] if instante == 10 else [])
    assert resultado.reserva_personal_s["m"] == 0
    assert resultado.base.proceso_s["m"] == 0
