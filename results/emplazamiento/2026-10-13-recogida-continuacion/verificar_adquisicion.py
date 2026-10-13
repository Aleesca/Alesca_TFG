"""Audita entradas y huellas de la continuación, sin completar datos ausentes."""
import csv
import hashlib
import json
from pathlib import Path

from openpyxl import load_workbook


def huella(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


root = Path.cwd()
directory = Path(__file__).resolve().parent
plans = {
    'plans/recogida-datos-emplazamiento.md': '6b1408cae40551d5c7be4138ee6c306bc2e3cacd74488b9d31f30b336f7ca1ff',
    'plans/emplazamiento-planta-motorizacion.md': '690464de1c9f0fe5bce897066042d31a711c7b8264ca00000b9aae55f2fd68b3',
}
for path, expected in plans.items():
    assert huella(root/path) == expected, ('plan alterado', path)

book = root/'data/emplazamiento/entradas-ahp.xlsx'
workbook = load_workbook(book)
entries = json.loads((directory/'evaluacion/entradas.json').read_text())
result = json.loads((directory/'evaluacion/resultados.json').read_text())
assert len(workbook.sheetnames) == 13
assert len(entries['hechos']) == 93
assert len({fact['id'] for fact in entries['hechos']}) == 93
for sheet, expected in [('Necesidades', 56), ('Capacidades', 336),
                        ('Datos', 378), ('Admisibilidad', 294), ('Costes', 504),
                        ('Juicios', 19), ('Parques', 6), ('Escenarios', 7)]:
    assert workbook[sheet].max_row - 1 == expected
assert all(workbook['Parametros'][cell].value is None
           for cell in ['B8', 'B11', 'B14', 'B21'])
assert all(row[3].value is None for row in workbook['Juicios'].iter_rows(min_row=2))
assert not any(cell.data_type == 'f' for sheet in workbook for row in sheet for cell in row)
trace = result['trazabilidad']
assert huella(book) == trace['sha256_entrada']
assert huella(root/'src/emplazamiento_ahp.py') == trace['sha256_codigo']
assert huella(root/'uv.lock') == trace['sha256_uv_lock']
assert result['base']['seleccion'] is None
assert len(result['base']['resultados']) == 6
assert all(row['admisibilidad'] == 'inconcluso' for row in result['base']['resultados'])
assert len(result['sensibilidad']) == 21
assert all(row['estabilidad'] == 'inconclusa' for row in result['sensibilidad'])
assert all(flow['horas_anuales'] is None for flow in result['flujos'].values())
cadence = json.loads((directory/'cadencia_objetivo.json').read_text())
assert len(cadence['cadencias']) == 42
assert huella(root/cadence['trazabilidad']['entrada']) == cadence['trazabilidad']['sha256_entrada']
assert huella(directory/'calcular_cadencia_objetivo.py') == cadence['trazabilidad']['sha256_codigo']
tracking = root/'plans/ejecucion/recogida-datos-emplazamiento-lagunas.csv'
with tracking.open(newline='') as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == 1701
keys = {(row['hoja'], row['fila'], row['clave'], row['escenario'], row['espacio']) for row in rows}
assert len(keys) == len(rows)
assert all(row['propietario'] and row['responsable'] and row['proxima_actuacion'] for row in rows)
for path, expected in [('data/cad/Culata.step', 'c8c8e7d12add3f6806c8c93382f3358a73144ba7e21205482dfe0321d89757c0'),
                       ('data/cad/Ciguenal.step', '2bb67adc1265fb585e02bb4009f5fc1c2188bff1022a589fa2304e6762b8b2b1')]:
    assert huella(root/path) == expected, ('CAD alterado', path)
paths = [*plans, 'data/cad/Culata.step', 'data/cad/Ciguenal.step',
         'data/emplazamiento/entradas-ahp.xlsx', 'data/emplazamiento/calendario-2025.json',
         'scripts/calcular_calendario_emplazamiento.py', 'scripts/medir_cad_emplazamiento.py',
         'src/emplazamiento_ahp.py', 'uv.lock', tracking.relative_to(root).as_posix(),
         (directory/'calcular_cadencia_objetivo.py').relative_to(root).as_posix(),
         (directory/'cadencia_objetivo.json').relative_to(root).as_posix()]
output = {
    'sha256': {path: huella(root/path) for path in paths},
    'hechos': 93, 'nuevos_en_esta_continuacion': 34, 'seguimiento_entradas': len(rows),
    'juicios_sin_inferencia': 19, 'escenarios': 7, 'sensibilidades_inconclusas': 21,
    'alternativas_inconclusas': 6, 'seleccion': None,
    'cadencias_nominales_auxiliares': 42,
    'integridad_planes_y_CAD': True, 'claves_duplicadas': 0,
    'limite': 'Auditoría de adquisición parcial. No acredita comparabilidad ni cierra preferencias.'
}
destination = directory/'comprobaciones.json'
destination.write_text(json.dumps(output, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(output, ensure_ascii=False, indent=2))
