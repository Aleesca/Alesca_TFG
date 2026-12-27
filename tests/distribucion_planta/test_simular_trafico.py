import pytest

import simular_trafico as trafico


@pytest.fixture(scope="module")
def red():
    return trafico.Red(), trafico.flujos()


def test_paralelo_2_admite_dos_vehiculos_y_retrasa_el_tercero(red):
    r, _ = red
    assert trafico.modo_tramo("TRUNK-CIG-M", r.ancho["TRUNK-CIG-M"], "alterno") == "paralelo_2"
    # Dos vehículos solapados en sentido contrario no entran en conflicto.
    assert trafico.conflicto([(10.0, 20.0, 1)], 15.0, 18.0, -1, "paralelo_2") == 0.0
    # En el mismo sentido se respeta la separación mínima PASO_NODO_S.
    assert (
        trafico.conflicto([(10.0, 20.0, 1)], 11.0, 18.0, 1, "paralelo_2")
        == 10.0 + trafico.PASO_NODO_S
    )
    assert trafico.conflicto([(10.0, 20.0, 1)], 14.0, 18.0, 1, "paralelo_2") == 0.0
    # Un tercer vehículo solapado espera hasta que baje la concurrencia por debajo de 2.
    assert (
        trafico.conflicto([(10.0, 20.0, 1), (12.0, 25.0, -1)], 15.0, 18.0, 1, "paralelo_2") == 20.0
    )
    assert (
        trafico.conflicto([(10.0, 20.0, 1), (12.0, 25.0, -1)], 5.0, 15.0, -1, "paralelo_2") == 20.0
    )
    # Intervalos consecutivos que solo se tocan no superan capacidad 2.
    assert trafico.conflicto([(0.0, 10.0, 1), (10.0, 20.0, -1)], 5.0, 15.0, -1, "paralelo_2") == 0.0
    # Un bloqueo peatonal sigue impidiendo el paso.
    assert trafico.conflicto([(10.0, 20.0, 0)], 15.0, 18.0, 1, "paralelo_2") == 20.0


def test_paso_alterno_deja_pasar_el_mismo_sentido_y_frena_el_contrario():
    ocupado = [(10.0, 20.0, 1)]
    assert trafico.conflicto(ocupado, 15.0, 18.0, 1, "alterno") == 0.0
    assert trafico.conflicto(ocupado, 15.0, 18.0, -1, "alterno") == 20.0
    assert trafico.conflicto(ocupado, 15.0, 18.0, 1, "exclusivo") == 20.0


def test_el_vacio_vuelve_por_trunk_mid1_sin_usar_el_paso_de_carretilla(red):
    r, f = red
    # La puerta de 2 m entre OP-IN y ALM-ENT es el único punto de OP-IN fuera de TRUNK-DIV-W.
    puerta = {p for puntos, _ in r.ports[trafico.op_in.OP_IN] for p in puntos} - r.points[
        "TRUNK-DIV-W"
    ]
    rutas = trafico.rutas_de(r, f["base"], vacios=True)
    assert len(puerta) == 1
    for fid in trafico.CON_VACIO:
        visitados = {n for nodos, _ in rutas[fid] for n in nodos}
        assert r.acceso["vacios"] in visitados and not puerta & visitados


def test_con_las_maniobras_de_ficha_la_flota_basta_tras_un_corte_y_a_1_4_m_s(red):
    r, f = red
    # Tras un corte entran 390 bastidores al día en vez de 327.
    for llenos in (1.0, 390 / 327):
        carga = trafico.carga_con_vacios(r, f, llenos)
        # El vehículo con las separaciones de OP-IN no pasa de 1,4 m/s.
        for caso in ("sin_encadenar", "sin_encadenar_1_4_m_s"):
            for sub in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ"):
                assert carga[caso][sub]["activos_necesarios"] <= f["activos"][sub]


def test_una_espera_menor_que_el_redondeo_del_reloj_no_cuelga_la_simulacion(red, monkeypatch):
    r, f = red
    rutas = trafico.rutas_de(r, f["base"], vacios=True)
    grupos = {fid: grupo for fid, grupo, *_ in f["base"]}
    turnos = iter(range(10_000))
    conflicto = trafico.conflicto

    def con_limite(*datos):
        assert next(turnos, None) is not None, "la espera no termina"
        return conflicto(*datos)

    monkeypatch.setattr(trafico, "conflicto", con_limite)
    # La segunda salida alcanza a la primera a falta de un retraso que el reloj no puede sumar.
    tabla = [(131018.14343904293, "C-03"), (131031.39923139625, "C-04")]
    _, retencion, _, _ = trafico.simular(
        r,
        {fid: rutas[fid] for _, fid in tabla},
        grupos,
        tabla,
        f["activos"],
        modo="alterno",
        peatones=[],
    )
    assert len(retencion["C-04"]) == 1
