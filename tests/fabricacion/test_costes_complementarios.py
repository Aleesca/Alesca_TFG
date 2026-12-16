import almacen_datos as datos
import calcular_costes_complementarios as mod


def test_el_complemento_no_repite_lo_ya_valorado_ni_anualiza_la_formacion_inicial():
    modelo = mod.calcular()
    partidas = modelo["partidas"]
    recambios, energia = partidas["recambios"], partidas["energia"]
    cierre = datos.load(mod.COSTES / "costes-cierre-plazo-v300000.json")["puente_desde_base_307"]
    for k in mod.ESCENARIOS:
        assert recambios["eur_ano"][k] + recambios["ya_en_bloque_4_4_eur_ano"][k] == recambios["total_planta_eur_ano"][k]
        assert round(energia["eur_ano"][k] + energia["ya_en_cierre_eur_ano"], 2) == energia["total_planta_eur_ano"][k]
        assert modelo["complemento_eur_ano"][k] == round(sum(p["eur_ano"][k] for p in partidas.values()), 2)
    # El tramo combina extremos homólogos y la base parte del cierre adoptado.
    ampliado = modelo["cierre_cov4_ampliado_eur_ano"]
    assert ampliado["min"] < ampliado["base"] < ampliado["max"]
    assert round(ampliado["base"] - modelo["complemento_eur_ano"]["base"], 2) == (
        cierre["cierre_cov4_base"]["eur_ano"]["total_planta"])


def test_garita_continua_y_energia_acotada_por_sus_extremos():
    partidas = mod.calcular()["partidas"]
    acceso = partidas["acceso_y_seguridad"]
    assert acceso["horas_garita_ano"] == {"min": 5640, "base": 8760, "max": 8760}
    assert acceso["auxiliares_camiones"]["base"] == 0
    energia = partidas["energia"]
    assert energia["cnc_unidades"] == 64
    assert energia["cnc_horas_activas"] < 64 * 5640
    # Con todas las cargas el consumo deja la banda IC de la referencia parcial.
    assert energia["consumo_kwh_ano"]["total"]["min"] > 2_000_000
    assert set(energia["tarifa_eur_kwh"].values()) == {0.1336}


def test_resultado_publicado_coincide():
    assert datos.load(mod.DESTINO) == mod.calcular()
