import pytest

import almacen_datos as datos
import calcular_costes_complementarios as mod


@pytest.fixture(scope="module")
def modelo():
    return mod.calcular()


def test_el_complemento_no_repite_lo_ya_valorado_ni_anualiza_la_formacion_inicial(modelo):
    partidas = modelo["partidas"]
    recambios, energia = partidas["recambios"], partidas["energia"]
    cierre = datos.load(mod.COSTES / "costes-cierre-plazo-v300000.json")["puente_desde_base_307"]
    for k in mod.ESCENARIOS:
        assert recambios["eur_ano"][k] + recambios["ya_en_bloque_4_4_eur_ano"][k] == pytest.approx(
            recambios["total_planta_eur_ano"][k]
        )
        assert (
            round(energia["eur_ano"][k] + energia["ya_en_cierre_eur_ano"], 2)
            == energia["total_planta_eur_ano"][k]
        )
        assert modelo["complemento_eur_ano"][k] == round(
            sum(p["eur_ano"][k] for p in partidas.values()), 2
        )
    # El tramo combina extremos homólogos y la base parte del cierre adoptado.
    ampliado = modelo["cierre_cov4_ampliado_eur_ano"]
    assert ampliado["min"] < ampliado["base"] < ampliado["max"]
    assert (
        round(ampliado["base"] - modelo["complemento_eur_ano"]["base"], 2)
        == (cierre["cierre_cov4_base"]["eur_ano"]["total_planta"])
    )


def test_la_rotacion_cubre_los_tres_turnos_sin_superar_la_jornada(modelo):
    acceso = modelo["partidas"]["acceso_y_seguridad"]
    n, jornada = acceso["vigilantes_en_rotacion"], acceso["jornada_convenio_h"]
    assert (n - 1) * jornada < acceso["horas_ano"] <= n * jornada


def test_un_vigilante_cubre_el_peor_escenario_de_llegadas(modelo):
    peor = modelo["partidas"]["acceso_y_seguridad"]["peor_escenario"]
    # El escenario combinado supera las 30 citas y aun así el puesto no se satura.
    assert peor["solo_entrada"]["camiones_dia_max"] > 30
    assert (
        peor["solo_entrada"]["ocupacion_vigilante_pct"]
        < peor["entrada_y_salida"]["ocupacion_vigilante_pct"]
        < 50
    )


def test_la_energia_usa_la_banda_del_consumo_total(modelo):
    energia = modelo["partidas"]["energia"]
    total, tarifa = energia["consumo_kwh_ano"]["total"], energia["tarifa_eur_kwh"]
    assert (
        energia["consumo_kwh_ano"]["cnc"]["min"]
        < energia["consumo_kwh_ano"]["cnc"]["base"]
        < energia["consumo_kwh_ano"]["cnc"]["max"]
    )
    for k in mod.ESCENARIOS:
        assert round(total[k] * tarifa[k], 2) == energia["total_planta_eur_ano"][k]
        assert total[k] > energia["consumo_kwh_ano"]["referencia_parcial"][k]


def test_el_plus_de_domingos_no_saca_ninguna_base_de_topes():
    grupos = datos.load(mod.COSTES / "costes-laboral-v300000.json")["coste_unitario_por_grupo_2026"]
    assert max(
        g["bruto_mensual_prorrateado"] for g in grupos.values()
    ) + mod.PLUS_DOMINGOS_FESTIVOS_EUR_MES <= (mod.laboral.BASE_MAX_2026)


def test_resultado_publicado_coincide(modelo):
    assert datos.load(mod.DESTINO) == modelo
