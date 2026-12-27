import pytest

import simular_trafico as trafico


@pytest.fixture(scope="module")
def red():
    return trafico.Red(), trafico.flujos()


def test_solo_el_troncal_de_6_m_admite_paso_en_paralelo(red):
    r, _ = red
    paralelos = [
        p for p, ancho in r.ancho.items() if trafico.modo_tramo(p, ancho, "alterno") == "paralelo_2"
    ]
    assert paralelos == ["TRUNK-CIG-M"]
    assert trafico.modo_tramo("TRUNK-AL-C", 5.0, "exclusivo") == "exclusivo"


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


def test_resumir_exporta_retencion_en_origen_por_flujo(red):
    r, f = red
    res = trafico.escenario(r, f, modo="alterno")
    assert set(res) >= {
        "subflotas",
        "ocupacion_pasillos_pct",
        "flujos_mas_retenidos",
        "retencion_en_origen_por_flujo",
    }
    por_flujo = res["retencion_en_origen_por_flujo"]
    esperados = {fid for fid, *_ in f["base"]}
    assert set(por_flujo) == esperados
    claves = {"media_s", "p95_s", "max_s", "misiones_por_replica", "misiones_retenidas_pct"}
    for stats in por_flujo.values():
        assert set(stats) == claves


def test_flujos_extra_vacio_sin_maniobra(red):
    r, f = red
    pts = sorted(r.points["TRUNK-CIG-M"])
    extra = [("APROX-Al-TEST", "Al", pts[0], pts[-1], 2000)]
    rutas = trafico.rutas_vacio_extra(r, extra)
    assert len(rutas["APROX-Al-TEST"]) == 1
    assert rutas["APROX-Al-TEST"][0][1] == 0.0
    assert trafico.maniobras("APROX-Al-TEST") == (0.0, 0.0)
    res = trafico.escenario(r, f, modo="alterno", flujos_extra=extra)
    assert "APROX-Al-TEST" in res["retencion_en_origen_por_flujo"]


def test_paso_alterno_deja_pasar_el_mismo_sentido_y_frena_el_contrario():
    ocupado = [(10.0, 20.0, 1)]
    assert trafico.conflicto(ocupado, 15.0, 18.0, 1, "alterno") == 0.0
    assert trafico.conflicto(ocupado, 15.0, 18.0, -1, "alterno") == 20.0
    assert trafico.conflicto(ocupado, 15.0, 18.0, 1, "exclusivo") == 20.0


def test_el_paso_alterno_no_empeora_al_exclusivo_en_la_retencion(red):
    r, f = red
    alterno = trafico.escenario(r, f, modo="alterno")["subflotas"]
    exclusivo = trafico.escenario(r, f, modo="exclusivo")["subflotas"]
    for s in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ"):
        assert alterno[s]["retencion_en_origen_p95_s"] <= exclusivo[s]["retencion_en_origen_p95_s"]


def test_la_flota_adoptada_basta_tambien_con_portapiezas(red):
    r, f = red
    umbral = 85.0 * trafico.des.DISPONIBILIDAD_TEC_BASE
    for opciones in (
        {"portapiezas": True},
        {"vacios": True, "portapiezas": True, "relevos": True, "w03b": True},
    ):
        subflotas = trafico.escenario(r, f, modo="alterno", **opciones)["subflotas"]
        assert (
            max(
                subflotas[s]["ocupacion_vehiculos_pct"]
                for s in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ")
            )
            < umbral
        )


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
