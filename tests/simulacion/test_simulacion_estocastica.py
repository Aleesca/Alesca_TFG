"""Contraste del paquete estocástico con el motor determinista y casos pequeños."""


import pytest

from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import (
    FalloExplicito,
    LeyFallo,
    Politica,
)
from simulacion_estocastica.experimentos import (
    ejecutar,
)


def _paso(recurso, proceso, piezas=1, preparacion=0.0, lote=1):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion("op", proceso, preparacion, lote, f"{recurso}:g"),),
    )


def _fines(resultado, familia="CUL"):
    fines = []
    identificador = 0
    while (familia, identificador) in resultado.intervalos:
        fines.append(resultado.intervalos[(familia, identificador)][-1][2])
        identificador += 1
    return fines


def test_variacion_nula_repite_el_determinista():
    rutas = {"CUL": (_paso("a", 5), _paso("b", 10, piezas=2))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 4, 3)]
    paradas = [det.Parada("a", 4, 6)]
    esperado = det.simular(rutas, parque, llegadas, paradas, comprobar=True)
    obtenido = ejecutar(
        rutas,
        parque,
        llegadas,
        paradas=paradas,
        semilla=7,
        replicas=2,
        comprobar=True,
    )
    assert obtenido[0].base.intervalos == esperado.intervalos
    assert obtenido[0].fallos == 0


def test_el_fallo_en_el_instante_de_fin_no_toma_otra_pieza():
    resultado = ejecutar(
        {"CUL": (_paso("m", 5),)},
        {"m": 1},
        [det.Llegadas("CUL", 2, 0)],
        politica=Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),)),
        comprobar=True,
    )[0]
    assert _fines(resultado.base) == [5, 20]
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
    assert _fines(resultado.base) == [18]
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
    assert _fines(resultado.base) == [22]
    assert resultado.reparacion_s == 10


def test_reloj_operativo_congela_en_libre_y_separa_recursos():
    # Máquina 'a' trabaja 1 s cada 100 s (1% utilización); 'b' sin ley de fallo.
    rutas = {"CUL": (_paso("a", 1.0), _paso("b", 1.0))}
    parque = {"a": 1, "b": 1}
    llegadas = [det.Llegadas("CUL", 50, 100.0)]
    ley_op = LeyFallo(
        media_ttf_s=10.0, media_reparacion_s=2.0, max_fallos_por_unidad=50, reloj="operativo"
    )
    ley_pared = LeyFallo(
        media_ttf_s=10.0, media_reparacion_s=2.0, max_fallos_por_unidad=50, reloj="pared"
    )
    res_op = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(leyes_por_recurso={"a": ley_op}, mantenedores=1),
        semilla=20261116,
        replicas=1,
        comprobar=True,
    )[0]
    res_pared = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(leyes_por_recurso={"a": ley_pared}, mantenedores=1),
        semilla=20261116,
        replicas=1,
        comprobar=True,
    )[0]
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
