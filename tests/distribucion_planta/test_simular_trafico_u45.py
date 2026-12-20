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
