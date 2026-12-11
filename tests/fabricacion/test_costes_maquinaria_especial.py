"""Reproducibilidad y límites del Bloque 4.2b."""
from fractions import Fraction

import almacen_datos as datos
import calcular_costes_maquinaria_especial as mod


def test_resultados_guardados():
    entradas = mod.leer_entradas()
    assert datos.load(mod.DESTINO) == mod.calcular_modelo(entradas)
    assert datos.load(mod.DESTINO_CENSO) == mod.calcular_censo_electrico(entradas)


def test_parque_y_amortizacion():
    e = mod.leer_entradas()
    assert sum(e['parque'].values()) == 28
    assert e['programa']['buenas_por_familia'] == 300000
    assert e['programa']['apertura_h_anuales'] == 5640
    modelo = mod.calcular_modelo(e)
    for resultado in [modelo['base']] + [s['resultado'] for s in modelo['sensibilidades'].values()]:
        coef = Fraction(resultado['coeficiente_exacto'])
        lineas = resultado['lineas']
        assert resultado['total']['capex_eur'] == sum(x['capex_eur'] for x in lineas)
        assert resultado['total']['amortizacion_anual_eur'] == round(sum(x['amortizacion_anual_eur'] for x in lineas), 2)
        for linea in lineas:
            assert linea['capex_eur'] == linea['unidades'] * linea['unitario_eur']
            assert linea['amortizacion_anual_eur'] == round(float(Fraction(str(linea['capex_eur'])) * coef), 2)
        assert lineas[0]['unidades'] == 2
        assert resultado['familias']['ciguenal']['alcance_parcial'] is True
        assert resultado['familias']['ciguenal']['coste_eur_pieza_buena'] == round(lineas[0]['amortizacion_anual_eur'] / e['programa']['buenas_por_familia'], 2)
        assert 'coste_eur_pieza_buena' not in resultado['total']
        assert all('coste_eur_pieza_buena' not in x for x in lineas[1:])
    assert {x['modelo'] for x in modelo['base']['lineas']}.isdisjoint(x['modelo'] for x in modelo['contrastes_no_adoptados'])
    assert modelo['base']['total']['capex_eur'] == 2 * mod.PRECIO_HAAS_ST30L_EUR + 3999 + 4357 + 3000 + 10748
    op100 = modelo['base']['lineas'][0]
    assert 'contrapunto' in op100['limites'] and 'pinzas' in op100['limites']
    assert '113' not in next(f['valor'] for f in modelo['fuentes'] if f['id'] == 'ST30-FICHA')
    for s in modelo['sensibilidades'].values():
        for campo, delta in [('capex_eur', 'delta_capex_eur'), ('amortizacion_anual_eur', 'delta_amortizacion_anual_eur')]:
            assert s[delta] == round(s['resultado']['total'][campo] - modelo['base']['total'][campo], 2)


def test_censo():
    censo = mod.calcular_censo_electrico(mod.leer_entradas())
    for equipo in censo['equipos']:
        assert all(equipo[k] is None for k in mod.CAMPOS_ENERGIA_PENDIENTES)
    resumen = censo['resumen']
    assert resumen == {'calefaccion_op80_kw': 288, 'husillo_max_op100_kw': 44.8, 'husillo_mollart_kw': 22.5, 'cortadora_kw': 3}
    assert all(eq['incluir_en_suma'] is False and eq['potencia_acometida_kw'] is None for eq in censo['equipos'])
    op100 = next(eq for eq in censo['equipos'] if eq['id'] == 'OP-100')
    assert op100['aire_comprimido'] is None
    cul = next(eq for eq in censo['equipos'] if eq['id'] == 'CUL-03')
    assert cul['componentes_kw']['vacio_opcional'] == 7.5
    op70 = next(eq for eq in censo['equipos'] if eq['id'] == 'OP-70')
    assert op70['salida_mf_kw_min'] == 120 and op70['salida_mf_kw_max'] == 1500
    assert op70['incluir_en_suma'] is False
