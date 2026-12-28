"""Reproducción de una avería y su efecto sobre la misma cesta."""

from dataclasses import replace

import pytest
from ayudas_motor import paso

from simulador import motor


@pytest.mark.parametrize(
    ("fallo", "decision", "fin"), [(620, "reanudar", 830), (650, "repetir", 2680)]
)
def test_cesta_interrumpida(fallo, decision, fin):
    from simulador import planta

    rutas = planta.rutas_dedicadas(planta.det.construir_referencia())
    fases = planta.adaptar_fases(planta.leer_catalogo(), rutas)
    maquina = "lavadora_tapa"

    def ejecutar(eventos):
        return motor.simular(
            {"TAP": (rutas["TAP"][3],)},
            {maquina: 1},
            [motor.Llegadas("TAP", 4, 0)],
            politica=motor.Politica(fallos=(motor.FalloExplicito(maquina, 0, fallo, 20),)),
            turno_s=28800,
            solape_relevo_s=600,
            cadenas={},
            ventana=(0, 5000),
            comprobar=True,
            dotacion={maquina: 1},
            fases={"TAP-03": fases["TAP-03"]},
            cuarentena_interrumpidos_s={maquina: planta.CUARENTENA_S},
            registrar_eventos=eventos,
        )

    r = ejecutar(True)
    assert replace(r, eventos={}) == ejecutar(False)
    (incidente,) = r.eventos["incidentes"]
    assert incidente["piezas"] == list(range(4))
    assert incidente["decision"] == decision
    assert (incidente["inicio_s"], incidente["reparacion_s"], incidente["fin_s"]) == (
        fallo,
        fallo,
        fallo + 20,
    )
    assert {t for _, _, t in r.salidas_piezas["TAP"]} == {fin}
    assert len({f["ciclo"] for f in r.eventos["fases"]}) == (2 if decision == "repetir" else 1)


def test_misiones_no_reutilizan_la_identidad_del_viaje():
    r = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={("CUL", 1): (motor.Tramo("o", "d", "g", 1, 5, 1, 1, 1),)},
        flota={"g": 1},
        plazas={"d": 1},
        ventana=(0, 50),
        registrar_eventos=True,
        comprobar=True,
    )
    viajes = r.eventos["misiones"]
    assert [(v["id"], v["piezas"], v["vehiculo"]) for v in viajes] == [
        (0, [0], None),
        (1, [1], None),
    ]
    assert viajes[0]["recogida_s"] == 2
    assert viajes[0]["entrega_s"] == 8
    assert viajes[0]["retorno_s"] == 9
