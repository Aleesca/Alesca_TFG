import pytest

import almacen_datos as datos
import calcular_costes_energia as energia


def test_frontera_de_potencias_y_consumo():
    rutas = (energia.CENSO_CNC, energia.CENSO_ESPECIAL, energia.CENSO_MANUTENCION, energia.RUTA)
    cnc, especial, manutencion, ruta = (datos.load(p) for p in rutas)
    resultado = energia.calcular_modelo(cnc, especial, manutencion, ruta)
    assert resultado["potencia_acometida"]["unidades_vmc"] == 50
    assert resultado["potencia_acometida"]["potencia_kw"] == 1800
    assert resultado["hipotesis_recarga"]["es_demanda"] is False
    assert resultado["demanda"]["potencia_kw"] is None
    assert resultado["grupos"]["recarga_manutencion"]["consumo_kwh_ano"] is None
    grupos = resultado["grupos"]
    cargas = [c for grupo in grupos.values() for c in grupo["cargas_cuantificadas"]]
    assert {c["carga"] for c in cargas} == {"OP-80 calefacción", "CUL-03 secado"}
    horno = next(c for c in cargas if c["carga"].startswith("OP-80"))
    assert horno["segundos_por_cesta"] == 4500
    total = resultado["total_alcance_cuantificado"]
    assert total["consumo_kwh_ano"] == pytest.approx(sum(c["consumo_kwh_ano"] for c in cargas))
    assert total["banda_consumo_parcial"] == "IC"
    assert total["tarifa_eur_kwh"] == resultado["referencia_precio"]["precios_por_banda"]["IC"]

    # La pieza 37 obliga a calentar una segunda cesta aunque vaya casi vacía.
    ruta["programa"]["entradas_anuales_hipotesis"] = 37
    corto = energia.calcular_modelo(cnc, especial, manutencion, ruta)
    cargas = corto["grupos"]["maquinaria_especial_y_auxiliares"]["cargas_cuantificadas"]
    assert next(c for c in cargas if c["carga"].startswith("OP-80"))["cestas_ano"] == 2
    parcial = corto["total_alcance_cuantificado"]
    assert parcial["banda_consumo_parcial"] == "IA"
    assert parcial["tarifa_eur_kwh"] != total["tarifa_eur_kwh"]
    assert 0 < parcial["coste_eur_ano"] < total["coste_eur_ano"]
