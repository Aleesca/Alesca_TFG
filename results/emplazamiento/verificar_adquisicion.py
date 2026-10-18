"""Comprueba la instantánea y el inventario documental de esta campaña."""
import csv
import hashlib
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

directory = Path(__file__).resolve().parent
root = directory.parents[2]
model = json.loads((directory / 'entradas.json').read_text())
result = json.loads((directory / 'resultados.json').read_text())
gaps_path = root / 'plans/ejecucion/recogida-datos-emplazamiento-lagunas.csv'
with gaps_path.open(newline='') as stream:
    gaps = list(csv.DictReader(stream))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

expected_plans = {
    'plans/recogida-datos-emplazamiento.md':
        '6b1408cae40551d5c7be4138ee6c306bc2e3cacd74488b9d31f30b336f7ca1ff',
    'plans/emplazamiento-planta-motorizacion.md':
        '690464de1c9f0fe5bce897066042d31a711c7b8264ca00000b9aae55f2fd68b3',
}
for path, expected in expected_plans.items():
    assert digest(root / path) == expected, f'Plan cerrado alterado: {path}'
assert digest(root/'data/emplazamiento/entradas-ahp.xlsx') == result['trazabilidad']['sha256_entrada']
assert digest(root/'src/emplazamiento_ahp.py') == result['trazabilidad']['sha256_codigo']
assert digest(root/'uv.lock') == result['trazabilidad']['sha256_uv_lock']
assert len(model['parques']) == 6 and len(model['escenarios']) == 7
assert len(model['juicios']) == 19
assert all(r['preferido'] is None and r['intensidad'] is None and r['justificacion'] is None
           for r in model['juicios'])
assert all(r['minimo'] is None and r['maximo'] is None for r in model['necesidades'])
assert all(r['valor'] is None for r in model['datos'])
assert all(r['estado'] == 'inconcluso' for r in model['admisibilidad'])
assert sum(r['valor'] is not None for r in model['capacidades']) == 42
assert sum(r['inicial'] is not None and r['anual'] is not None for r in model['costes']) == 21
assert not any(r['concepto'] == 'ayudas' for r in model['costes'])
assert result['base']['seleccion'] is None
assert len(result['sensibilidad']) == 21
assert all(r['seleccion'] is None and r['estabilidad'] == 'inconclusa'
           for r in result['sensibilidad'])
assert all(r['admisibilidad'] == 'inconcluso' and r['total'] is None
           for r in result['base']['resultados'])

mapped = {'Necesidades': 'necesidades', 'Capacidades': 'capacidades',
          'Admisibilidad': 'admisibilidad', 'Datos': 'datos', 'Costes': 'costes',
          'Juicios': 'juicios', 'Escenarios': 'escenarios', 'Escalas': 'escalas'}
for sheet, key in mapped.items():
    selected = [r for r in gaps if r['hoja'] == sheet]
    assert len(selected) == len(model[key]), (sheet, 'cobertura incompleta')
    assert {int(r['fila']) for r in selected} == set(range(2, len(model[key])+2))
assert len({(r['hoja'], r['fila'], r['clave'], r['escenario'], r['espacio']) for r in gaps}) == len(gaps)
assert all(r['propietario'] and r['dependencia'] and r['responsable'] and r['proxima_actuacion'] for r in gaps)
for r in gaps:
    assert (root/r['propietario'].split('#')[0]).is_file(), r['propietario']

facts = {r['id']: r for r in model['hechos']}
new_facts = [r for r in model['hechos'] if r['id'].startswith('HR-')]
assert len(new_facts) == 19
assert all(r['fuente'].startswith('https://') and r['consulta'] and r['fecha_dato']
           and r['unidad'] and r['limite'] for r in new_facts)
parts = [facts[f'HR-ARA-02-{i:02}']['valor'] for i in range(1,5)]
total = round(sum(parts), 2)
assert total == 9520.59
assert facts['HR-ARA-02-03']['valor'] != facts['HR-ARA-02-10']['valor']

def weekdays(first, last):
    current = first
    count = 0
    while current <= last:
        count += current.weekday() < 5
        current += timedelta(days=1)
    return count

calendar_options = []
for year, first_day, last_day in [(2026, 3, 23), (2027, 2, 22)]:
    first, last = date(year, 8, first_day), date(year, 8, last_day)
    assert (last-first).days == 20 and first.weekday() == 0 and last.weekday() == 6
    calendar_options.append({'año': year, 'inicio_propuesto': first.isoformat(),
        'fin_propuesto': last.isoformat(), 'laborables_brutos_cierre': weekdays(first,last),
        'laborables_brutos_agosto': weekdays(date(year,8,1),date(year,8,31)),
        'adoptado': False, 'festivos_y_cobertura': 'pendientes'})

print(json.dumps({
    'estado': 'adquisición parcial; comprobaciones conformes',
    'inventario_entradas': len(gaps),
    'inventario_por_hoja': dict(Counter(r['hoja'] for r in gaps)),
    'sha256_inventario': digest(gaps_path),
    'sha256_planes': expected_plans,
    'hechos_nuevos': len(new_facts),
    'suma_desglose_GTI_m2': {'entradas': parts, 'suma': total},
    'diferencia_oficinas_GTI_m2': round(facts['HR-ARA-02-10']['valor']-facts['HR-ARA-02-03']['valor'],2),
    'opciones_calendario_sin_adoptar': calendar_options,
    'seleccion': result['base']['seleccion'],
    'sensibilidades_inconclusas': len(result['sensibilidad']),
}, ensure_ascii=False, indent=2))
