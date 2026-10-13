"""Contrasta las instantáneas antes y después de confirmar el año del caso."""
import csv
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path

directory=Path(__file__).resolve().parent
root=directory.parents[2]
previous=directory.parent/'2026-10-13-recogida-datos'
before=json.loads((previous/'entradas.json').read_text())
after=json.loads((directory/'entradas.json').read_text())
old_result=json.loads((previous/'resultados.json').read_text())
result=json.loads((directory/'resultados.json').read_text())
digest=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert before['parametros']['calendario_estado']=='Año, fechas locales y relevos pendientes'
before['parametros']['calendario_estado']='2025 confirmado; cierre, festivos locales y relevos pendientes'
assert before==after, 'Cambios de entradas fuera de la confirmación del año'
assert old_result['base']==result['base'] and old_result['sensibilidad']==result['sensibilidad']
for name in ('dias_anuales','horas_productivas_turno','disponibilidad_efectiva','oee_diseno'):
    assert after['parametros'][name] is None
assert result['base']['seleccion'] is None and len(result['sensibilidad'])==21
assert all(r['seleccion'] is None and r['estabilidad']=='inconclusa' for r in result['sensibilidad'])
for file,field in [('data/emplazamiento/entradas-ahp.xlsx','sha256_entrada'),
                   ('src/emplazamiento_ahp.py','sha256_codigo'),('uv.lock','sha256_uv_lock')]:
    assert digest(root/file)==result['trazabilidad'][field]
plans={'plans/recogida-datos-emplazamiento.md':'6b1408cae40551d5c7be4138ee6c306bc2e3cacd74488b9d31f30b336f7ca1ff',
       'plans/emplazamiento-planta-motorizacion.md':'690464de1c9f0fe5bce897066042d31a711c7b8264ca00000b9aae55f2fd68b3'}
for file,expected in plans.items():
    assert digest(root/file)==expected, 'Plan cerrado alterado'
gaps_path=root/'plans/ejecucion/recogida-datos-emplazamiento-lagunas.csv'
with gaps_path.open(newline='') as stream:
    gaps=list(csv.DictReader(stream))
assert len(gaps)==1699
year=[r for r in gaps if r['hoja']=='Soporte sin celda' and r['clave']=='año calendario']
assert len(year)==1 and year[0]['estado']=='confirmado_usuario' and not year[0]['campos_pendientes']
start,end=date(2025,8,1),date(2025,8,21)
dates=[start+timedelta(days=i) for i in range((end-start).days+1)]
assert len(dates)==21 and sum(d.weekday()<5 for d in dates)==15 and date(2025,8,15) in dates
print(json.dumps({'estado':'confirmación del año comprobada; política de parada pendiente',
    'cambio_de_entradas':'Solo Parametros.calendario_estado',
    'resultado_base_y_sensibilidad_conservados':True,'seleccion':None,
    'inventario':len(gaps),'sha256_inventario':digest(gaps_path),
    'sha256_planes':plans,'sha256_libro':result['trazabilidad']['sha256_entrada'],
    'ventana_propuesta_sin_adoptar':{'inicio':start.isoformat(),'fin':end.isoformat(),
        'dias_naturales':len(dates),'lunes_viernes_brutos':15,'festivos_locales_y_cobertura':'pendientes'}},
    ensure_ascii=False,indent=2))
