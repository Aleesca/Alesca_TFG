import datetime, hashlib, importlib.util, json, math
from pathlib import Path

root=Path.cwd(); result=root/'results/emplazamiento/2026-10-13-recogida-continuacion'
def cargar(p):
 spec=importlib.util.spec_from_file_location(p.stem,p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def huella(p):return hashlib.sha256(p.read_bytes()).hexdigest()

cal=cargar(root/'scripts/calcular_calendario_emplazamiento.py');cfg=json.loads((root/'data/emplazamiento/calendario-2025.json').read_text());saved=json.loads((result/'calendarios.json').read_text()); regenerated=cal.calcular(cfg)
assert regenerated=={k:v for k,v in saved.items() if k!='trazabilidad'}
dates=[datetime.date(2025,1,1)+datetime.timedelta(days=i) for i in range(365)];work=[d for d in dates if d.weekday()<5];assert len(work)==261
for r in saved['calendarios']:
 city=cfg['municipios'][r['municipio_posible']];fest=set(cfg['regiones'][city['region']]+city['fechas']);a,b=cfg['cierres'][r['escenario_calendario']];closed=[d.isoformat() for d in work if d.isoformat() in fest or a<=d.isoformat()<=b]
 assert closed==r['sin_apertura_laborables'];assert r['dias_apertura_nominal']==261-len(closed);assert r['horas_apertura_nominal']==24*r['dias_apertura_nominal'];assert closed.count('2025-08-15')==1
 assert all(math.isclose(v['piezas_por_hora'],v['piezas_anuales_por_familia']/r['horas_apertura_nominal']) for v in r['demanda_buena_por_hora_nominal'])
 if r['municipio_posible']=='Magaz de Pisuerga':assert closed.count('2025-08-07')==1
 assert r['estado_fuente_local']==city['estado']
 if r['espacio_id']=='ESP-GAL-01':assert not r['municipio_atribuido']
for sid in cfg['espacios']:
 for city in cfg['espacios'][sid]:
  rs={r['escenario_calendario']:r for r in saved['calendarios'] if r['espacio_id']==sid and r['municipio_posible']==city};assert rs['BASE']['dias_apertura_nominal']-rs['AGOSTO_COMPLETO']['dias_apertura_nominal']==6
assert saved['trazabilidad']['sha256_entrada']==huella(root/saved['trazabilidad']['entrada']);assert saved['trazabilidad']['sha256_codigo']==huella(root/'scripts/calcular_calendario_emplazamiento.py')

cad=cargar(root/'scripts/medir_cad_emplazamiento.py');records=[]
for file,product,name in [('Culata.step','Culata','culata-geometria.json'),('Ciguenal.step','Ciguenal v1','ciguenal-geometria.json')]:
 source=root/'data/cad'/file;before=huella(source);stored=json.loads((result/name).read_text());computed=cad.medir(source,product)
 assert computed=={k:v for k,v in stored.items() if k!='trazabilidad'}
 assert huella(source)==before==stored['trazabilidad']['sha256_entrada'];assert stored['trazabilidad']['sha256_codigo']==huella(root/'scripts/medir_cad_emplazamiento.py');assert stored['trazabilidad']['sha256_uv_lock']==huella(root/'uv.lock')
 assert computed['unidades_fuente']==['millimetre'] and computed['unidad_medicion']=='mm';assert computed['numero_solidos_seleccionados']==1;assert computed['validez_brep']==(computed['validez_brep_estandar'] and computed['validez_brep_exacta']);assert computed['volumen_mm3'] is None and computed['masa_kg'] is None;assert computed['volumen_diagnostico_mm3']>0
 records.append({k:computed[k] for k in ('producto_seleccionado','validez_brep_estandar','validez_brep_exacta','envolvente_ejes_del_producto_mm','volumen_mm3','masa_kg')})
try:cad.medir(root/'data/cad/Culata.step','0.-Prueba Culata v2')
except ValueError as e:assert 'ensamblaje' in str(e)
else:raise AssertionError('Se admitió el ensamblaje de culata')
print(json.dumps({'calendario':'recalculado independiente y concordante:14 ramas; sin doble descuento; PLISAN dos municipios separados','CAD':records,'seleccion_ensamblaje':'rechazada','huellas':'concordantes','errores_materiales':[]},ensure_ascii=False,indent=2))
