import almacen_datos as datos
import calcular_costes_energia as energia


def test_frontera_de_potencias_y_consumo():
    cnc, especial, manutencion = (datos.load(p) for p in (energia.CENSO_CNC, energia.CENSO_ESPECIAL, energia.CENSO_MANUTENCION))
    resultado = energia.calcular_modelo(cnc, especial, manutencion)
    vmc = [e for e in cnc["equipos"] if e["incluir_en_suma_base"] and e["potencia_acometida_base_sin_opciones_kw"] is not None]
    assert sum(e["unidades_base"] for e in vmc) == 50
    assert {e["potencia_acometida_base_sin_opciones_kw"] for e in vmc} == {36}
    assert resultado["potencia_acometida"]["potencia_kw"] == 1800
    assert list(resultado["potencias_componentes"]["maquinaria_especial_resumen_kw"].values()) == [288, 44.8, 22.5, 3]
    assert resultado["hipotesis_recarga"]["kw_si_un_punto_por_vehiculo"] == 138
    assert resultado["hipotesis_recarga"]["es_demanda"] is False
    assert resultado["demanda"]["potencia_kw"] is None
    assert resultado["grupos"]["recarga_manutencion"]["consumo_kwh_ano"] is None
    assert all(g["cargas_cuantificadas"] == [] and g["consumo_kwh_ano"] is None for g in resultado["grupos"].values())
    assert resultado["total_alcance_cuantificado"]["consumo_kwh_ano"] is None
    assert resultado["total_alcance_cuantificado"]["coste_eur_ano"] is None
    assert resultado["total_alcance_cuantificado"]["tarifa_eur_kwh"] is None
    assert resultado["referencia_publica_no_aplicada"]["aplicada"] is False
    assert resultado["referencia_publica_no_aplicada"]["valor"] == 0.1604
