import math

import pytest
import almacen_datos as datos
import calcular_costes_energia as energia


def test_frontera_de_potencias_y_consumo():
    rutas = (energia.CENSO_CNC, energia.CENSO_ESPECIAL, energia.CENSO_MANUTENCION, energia.RUTA)
    resultado = energia.calcular_modelo(*(datos.load(p) for p in rutas))
    assert resultado['potencia_acometida']['unidades_vmc'] == 50
    assert resultado['potencia_acometida']['potencia_kw'] == 1800
    assert resultado['hipotesis_recarga']['kw_si_un_punto_por_vehiculo'] == 138
    assert resultado['hipotesis_recarga']['es_demanda'] is False
    assert resultado['demanda']['potencia_kw'] is None
    assert resultado['grupos']['recarga_manutencion']['consumo_kwh_ano'] is None
    grupos = resultado['grupos']
    cargas = [c for grupo in grupos.values() for c in grupo['cargas_cuantificadas']]
    assert {c['carga'] for c in cargas} == {'OP-80 calefacción', 'CUL-03 secado'}
    assert not any('husillo' in c['carga'].lower() for c in cargas)
    horno = next(c for c in cargas if c['carga'].startswith('OP-80'))
    assert horno['cestas_ano'] == math.ceil(resultado['programa']['entradas_anuales_por_familia'] / 36)
    assert horno['segundos_por_cesta'] == 4500
    total = resultado['total_alcance_cuantificado']
    assert total['consumo_kwh_ano'] == pytest.approx(sum(c['consumo_kwh_ano'] for c in cargas))
    assert total['banda_consumo_parcial'] == 'IC'
    assert total['tarifa_eur_kwh'] == 0.1631
    assert total['tarifa_eur_kwh'] == resultado['referencia_precio']['precios_por_banda'][total['banda_consumo_parcial']]
    assert total['coste_eur_ano'] == pytest.approx(total['consumo_kwh_ano'] * total['tarifa_eur_kwh'])
