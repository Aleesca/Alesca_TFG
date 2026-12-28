"""Reproducción de una avería y su efecto sobre la misma cesta."""

from dataclasses import replace

import pytest
from ayudas_motor import paso

from simulador import motor


@pytest.mark.parametrize(
    ("indice", "cantidad", "fallo", "reparacion", "decision", "fin"),
    [
        (3, 4, 620, 20, "reanudar", 830),
        (3, 4, 650, 20, "repetir", 2680),
        (1, 1, 1400, 1800, "reanudar", 3312.858),
    ],
)
def test_ciclo_interrumpido(indice, cantidad, fallo, reparacion, decision, fin):
    from simulador import planta

    rutas = planta.rutas_dedicadas(planta.det.construir_referencia())
    fases = planta.adaptar_fases(planta.leer_catalogo(), rutas)
    etapa = rutas["TAP"][indice]
    maquina = etapa.recurso
    op = etapa.suboperaciones[0].id

    def ejecutar(eventos):
        return motor.simular(
            {"TAP": (etapa,)},
            {maquina: 1},
            [motor.Llegadas("TAP", cantidad, 0)],
            politica=motor.Politica(fallos=(motor.FalloExplicito(maquina, 0, fallo, reparacion),)),
            turno_s=28800,
            solape_relevo_s=600,
            cadenas={},
            ventana=(0, 5000),
            comprobar=True,
            dotacion={maquina: 1},
            fases={op: fases[op]},
            cuarentena_interrumpidos_s={"lavadora_tapa": planta.CUARENTENA_S}
            if indice == 3
            else {},
            registrar_eventos=eventos,
        )

    r = ejecutar(True)
    assert replace(r, eventos={}) == ejecutar(False)
    (incidente,) = r.eventos["incidentes"]
    assert incidente["piezas"] == list(range(cantidad))
    assert incidente["decision"] == decision
    assert (incidente["inicio_s"], incidente["reparacion_s"], incidente["fin_s"]) == (
        fallo,
        fallo,
        fallo + reparacion,
    )
    assert {t for _, _, t in r.salidas_piezas["TAP"]} == {fin}
    if op == "TAP-01":
        antes, despues = [f for f in r.eventos["fases"] if f["fase"] == 10]
        assert (antes["fin_s"], despues["inicio_s"]) == (fallo, fallo + reparacion)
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
