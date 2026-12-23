import pytest

import simular_trafico_u45 as trafico


@pytest.fixture(scope="module")
def red():
    return trafico.Red(), trafico.flujos()


def test_solo_el_troncal_de_6_m_admite_paso_en_paralelo(red):
    r, _ = red
    libres = [p for p, ancho in r.ancho.items() if trafico.modo_tramo(p, ancho, "alterno") == "libre"]
    assert libres == ["TRUNK-CIG-M"]
    assert trafico.modo_tramo("TRUNK-AL-C", 5.0, "exclusivo") == "exclusivo"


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


def test_los_portapiezas_obligan_a_cuatro_vehiculos_de_aluminio(red):
    r, f = red
    umbral = 85.0
    sin = trafico.escenario(r, f, modo="alterno")["subflotas"]["TALLER_AL_HORIZ"]
    tres = trafico.escenario(r, f, modo="alterno", portapiezas=True)["subflotas"]["TALLER_AL_HORIZ"]
    cuatro = trafico.escenario(r, f, modo="alterno", portapiezas=True, al=4)["subflotas"]["TALLER_AL_HORIZ"]
    assert sin["ocupacion_vehiculos_pct"] < umbral < tres["ocupacion_vehiculos_pct"]
    assert cuatro["ocupacion_vehiculos_pct"] < umbral


def test_el_vacio_vuelve_por_trunk_mid1_sin_usar_el_paso_de_carretilla(red):
    r, f = red
    # La puerta de 2 m entre OP-IN y ALM-ENT es el único punto de OP-IN fuera de TRUNK-DIV-W.
    puerta = {p for puntos, _ in r.ports[trafico.op_in.OP_IN] for p in puntos} - r.points["TRUNK-DIV-W"]
    rutas = trafico.rutas_de(r, f["base"], vacios=True)
    assert len(puerta) == 1
    for fid in trafico.CON_VACIO:
        visitados = {n for nodos, _ in rutas[fid] for n in nodos}
        assert r.acceso["vacios"] in visitados and not puerta & visitados


def test_el_reparto_de_l01_evita_otro_agv_y_admite_calles_lentas_en_recuperacion(red):
    r, f = red
    al, fe = "TALLER_AL_HORIZ", "TALLER_FE_HORIZ"
    # Tras un corte entran 390 bastidores al día en vez de 327.
    normal, recuperacion = trafico.carga_con_vacios(r, f), trafico.carga_con_vacios(r, f, 390 / 327)
    assert recuperacion["encadenado"][al]["activos_necesarios"] == f["activos"][al] + 1
    for caso in (normal["reparto_sin_encadenar"], normal["reparto"], recuperacion["reparto"]):
        for sub in (al, fe):
            assert caso[sub]["activos_necesarios"] == f["activos"][sub]
            assert caso[sub]["velocidad_minima_en_calles_m_s"] <= 0.5


def test_repartir_l01_no_cambia_el_trabajo_total(red):
    carga = trafico.carga_con_vacios(*red)
    total = [sum(s["carga_eq"] for s in carga[c].values()) for c in ("encadenado", "reparto")]
    assert total[0] == pytest.approx(total[1], abs=2e-4)


def test_con_portapiezas_un_agv_mas_de_aluminio_basta_tambien_en_recuperacion(red):
    r, f = red
    al, fe = "TALLER_AL_HORIZ", "TALLER_FE_HORIZ"
    for llenos in (1.0, 390 / 327):
        caso = trafico.carga_con_vacios(r, f, llenos)["portapiezas_con_4_al"]
        assert caso[al]["activos_necesarios"] == f["activos"][al] + 1
        assert caso[fe]["activos_necesarios"] == f["activos"][fe]
        # El vehículo con las separaciones de OP-IN no pasa de 1,4 m/s.
        assert max(caso[s]["velocidad_minima_en_nave_m_s"] for s in (al, fe)) < 1.3
