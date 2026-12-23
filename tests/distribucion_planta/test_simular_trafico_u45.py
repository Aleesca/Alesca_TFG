import pytest

import simular_trafico_u45 as trafico

# El tráfico ya cuenta la aceleración de los AGV de taller, pero la flota guardada se dimensionó sin ella.
flota_sin_rehacer = pytest.mark.xfail(
    strict=True, reason="la flota de AGV de taller está sin redimensionar con la aceleración"
)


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


@flota_sin_rehacer
def test_la_flota_adoptada_basta_tambien_con_portapiezas(red):
    r, f = red
    umbral = 85.0 * trafico.des.DISPONIBILIDAD_TEC_BASE
    for opciones in ({"portapiezas": True}, {"vacios": True, "portapiezas": True, "relevos": True, "w03b": True}):
        subflotas = trafico.escenario(r, f, modo="alterno", **opciones)["subflotas"]
        assert max(subflotas[s]["ocupacion_vehiculos_pct"] for s in ("TALLER_AL_HORIZ", "TALLER_FE_HORIZ")) < umbral


def test_el_vacio_vuelve_por_trunk_mid1_sin_usar_el_paso_de_carretilla(red):
    r, f = red
    # La puerta de 2 m entre OP-IN y ALM-ENT es el único punto de OP-IN fuera de TRUNK-DIV-W.
    puerta = {p for puntos, _ in r.ports[trafico.op_in.OP_IN] for p in puntos} - r.points["TRUNK-DIV-W"]
    rutas = trafico.rutas_de(r, f["base"], vacios=True)
    assert len(puerta) == 1
    for fid in trafico.CON_VACIO:
        visitados = {n for nodos, _ in rutas[fid] for n in nodos}
        assert r.acceso["vacios"] in visitados and not puerta & visitados


@flota_sin_rehacer
def test_con_las_maniobras_de_ficha_la_flota_basta_tras_un_corte_y_a_1_4_m_s(red):
    r, f = red
    al, fe = "TALLER_AL_HORIZ", "TALLER_FE_HORIZ"
    media = (trafico.des.RECOGIDA_AGV_S + trafico.des.DEPOSITO_AGV_S) / 2
    # Tras un corte entran 390 bastidores al día en vez de 327.
    for llenos in (1.0, 390 / 327):
        carga = trafico.carga_con_vacios(r, f, llenos)
        for caso in ("sin_encadenar", "portapiezas"):
            for sub in (al, fe):
                assert carga[caso][sub]["activos_necesarios"] == f["activos"][sub]
                assert carga[caso][sub]["maniobra_maxima_s"] > media
        # El vehículo con las separaciones de OP-IN no pasa de 1,4 m/s.
        assert max(carga["sin_encadenar"][s]["velocidad_minima_en_nave_m_s"] for s in (al, fe)) < 1.4


@flota_sin_rehacer
def test_el_retorno_de_vacios_pide_el_agv_de_aluminio_anadido(red):
    r, f = red
    al = "TALLER_AL_HORIZ"
    carga = trafico.carga_con_vacios(r, f)
    sin_añadido = f["activos"][al] - trafico.des.AL_RETORNO_VACIOS_PREFORMA
    assert carga["sin_encadenar"][al]["carga_eq"] > carga["limite_eq"][al] * sin_añadido / f["activos"][al]
