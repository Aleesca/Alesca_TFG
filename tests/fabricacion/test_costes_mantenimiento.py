import almacen_datos as datos
import calcular_costes_mantenimiento as mantenimiento


def test_resultado_publicado_coincide():
    assert datos.load(mantenimiento.DESTINO) == mantenimiento.calcular()


def test_sensibilidades_separan_concentracion_y_renovacion():
    modelo = mantenimiento.calcular()
    sensibilidad = modelo["sensibilidades_independientes"]
    concentracion = sensibilidad["concentracion_taladrina_5_a_10_pct"]
    volumen = sensibilidad["volumenes_taladrina_2_a_3"]
    assert concentracion["base_eur_ano"] == volumen["base_eur_ano"]
    assert concentracion["delta_eur_ano"] > volumen["delta_eur_ano"] > 0
    assert (
        sensibilidad["vida_filtro_5_a_3_anos"]["base_eur_ano"]
        < modelo["escenarios"]["min"]["partidas"]["repuestos"]["eur_ano"]
    )


def test_membranas_segregadas_y_margen_para_blancos():
    modelo = mantenimiento.calcular()
    filtros = modelo["membranas_sup03"]
    diario, turno = (filtros["escenarios"][k] for k in ("diario", "por_turno"))
    for escenario in modelo["escenarios"].values():
        assert escenario["partidas"]["membranas_sup03"]["eur_ano"] == diario["eur_ano_pet"]
    reinicio = filtros["escenarios"]["rearranques_tarancon"]
    assert (
        reinicio["delta_4_4_eur_ano"]
        < 0
        == diario["delta_4_4_eur_ano"]
        < turno["delta_4_4_eur_ano"]
    )
    assert diario["saldo_margen_eventos_h"] > 0 > turno["saldo_margen_eventos_h"]
