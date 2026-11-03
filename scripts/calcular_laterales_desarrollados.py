"""Tiempos CNC con enlaces sobre vacíos BRep comprobados y término EDM explícito."""
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/'data/fabricacion'/name).read_text(encoding='utf-8-sig'))


rough=read('recorrido-alb225-paso-18-fusion.json')
finish=read('recorrido-alb225-estandar-fusion.json')
geometry=read('reserva-objetivo-laterales-fusion.json')
edm=read('comprobacion-edm-laterales.json')
regions=geometry['regiones_aire_acreditadas']
assert regions and all(r['interseccion_preforma_mm3']==0 for r in regions)
assert abs(finish['estado_global']['volumen_final_mm3']-geometry['volumen_antes_EDM_mm3'])<.001


def duration(length,feed):
    if length<1e-10:return 0.
    v=feed/60
    return length/v+v/100 if length>=v*v/100 else 2*math.sqrt(length/100)


def segment(a,b,feed,side):
    axis=0 if a[0]!=b[0] else 1
    other=1-axis
    lo,hi=sorted((a[axis],b[axis]));length=hi-lo
    intervals=[]
    for region in regions:
        if region['lado']!=side:continue
        lower,upper=region['centros_xz_mm']
        if lower[other]<=a[other]<=upper[other]:
            l,h=max(lo,lower[axis]),min(hi,upper[axis])
            if h>l:intervals.append((l,h))
    union=[]
    for l,h in sorted(intervals):
        if union and l<=union[-1][1]:union[-1]=(union[-1][0],max(h,union[-1][1]))
        else:union.append((l,h))
    times=[];cursor=lo
    for l,h in union:
        times.extend([duration(l-cursor,feed),duration(h-l,3000)])
        cursor=h
    times.append(duration(hi-cursor,feed))
    baseline=duration(length,feed);split=sum(times)
    use_split=split<baseline
    return {'longitud_mm':length,'aire_acreditado_mm':sum(h-l for l,h in union),
        'aire_acelerado_mm':sum(h-l for l,h in union) if use_split else 0.,
        'barrido_sin_segmentar_s':baseline,'barrido_segmentado_s':split if use_split else baseline,
        'fracciones_enlace_aire':len(union) if use_split else 0}


records=[]
for name,data in [('desbaste',rough),('estandar',finish)]:
    for row in data['resultados']:
        side=row['lado']
        selected=row['estados'] if name=='desbaste' else row['estados'][3:]
        for state in selected:
            tip=state['punta_abs_y_mm']
            if name=='desbaste':
                rows=data['parametros_barrido']['filas_z_mm'];x0,x1=data['parametros_barrido']['centros_x_mm']
                feed=rough['escenario_corte']['eleccion']['vf_mm_min']
            else:
                rows=state['filas_z_mm'];x0,x1=state['centros_x_mm']
                entry=next(x for x in data['propuesta_parcial']['capas'] if x['lado']==side and abs(x['punta_abs_y_mm']-tip)<1e-8)
                feed=entry['vf_mm_min']
            nodes=[]
            for i,z in enumerate(rows):nodes.extend([(x,z) for x in ((x0,x1) if i%2==0 else (x1,x0))])
            entries=[segment(a,b,feed,side) for a,b in zip(nodes,nodes[1:])]
            record={'fase':name,'lado':side,'punta_abs_y_mm':tip,'vf_corte_mm_min':feed,
                **{k:sum(e[k] for e in entries) for k in entries[0]}}
            if name=='estandar':assert abs(record['barrido_sin_segmentar_s']-entry['barrido_s'])<.001
            records.append(record)
rough_base=sum(r['barrido_sin_segmentar_s'] for r in records if r['fase']=='desbaste')
rough_new=sum(r['barrido_segmentado_s'] for r in records if r['fase']=='desbaste')
finish_base=sum(r['barrido_sin_segmentar_s'] for r in records if r['fase']=='estandar')
finish_new=sum(r['barrido_segmentado_s'] for r in records if r['fase']=='estandar')
assert abs(rough_base-rough['tiempo_escenario']['componentes_s']['barrido'])<.001
saving=rough_base+finish_base-rough_new-finish_new
assert saving>0
residence=rough['tiempo_escenario']['residencia_s']+finish['propuesta_parcial']['tiempo_adicional']['residencia_incremental_s']-saving
setup=rough['tiempo_escenario']['preparacion_amortizada_s']+finish['propuesta_parcial']['tiempo_adicional']['preparacion_incremental_s']
out={'script':'scripts/calcular_laterales_desarrollados.py',
    'entradas':{'desbaste':'data/fabricacion/recorrido-alb225-paso-18-fusion.json',
        'semiacabado_acabado':'data/fabricacion/recorrido-alb225-estandar-fusion.json',
        'vacios':'data/fabricacion/reserva-objetivo-laterales-fusion.json#/regiones_aire_acreditadas',
        'edm':'data/fabricacion/comprobacion-edm-laterales.json'},
    'segmentacion':{'regiones_acreditadas':len(regions),'capas':records,
        'metodo':'Interseccion exacta de cada segmento X/Z con union de subrectangulos de centros comprobados vacios frente a preforma; todo estado por sustraccion queda contenido. Acelerar a3000mm/min solo dentro de union, sin mover trayectoria. Parada exacta en cada frontera, aceleracion100mm/s2. Si subdividir tarda mas, conservar avance original en ese segmento.',
        'margen':'Caja de vacio incluye radio3.1 y |Y|90.0005..105. Radio incorpora0.6mm transversal de sensibilidad sobre esfera2.5; la holgura normal se contrasta con cada modelo de corte. Cuello/mango/HDC siguen cubiertos por su comprobacion continua global. No extrapolar a toda boca ni a todo hueco del final.'},
    'CNC_conocido':{'barrido_desbaste_s':rough_new,'barrido_estandar_s':finish_new,
        'residencia_secuencial_s':residence,'preparacion_amortizada_s':setup,
        'ocupacion_incluyendo_preparacion_s':residence+setup,
        'cambios_controles_y_normal':'Se conservan los auxiliares, secuencia de tres cambios, un giro sin soltar, estacionamientos y preparaciones de las fuentes; no se cuentan dos veces ni se descuentan por simultaneidad.'},
    'continuacion':{'expresion_trabajo_secuencial':'T_CNC_ocupacion_con_preparacion + T_EDM_laterales',
        'T_EDM_laterales_s':None,
        'planificacion_EDM':'data/fabricacion/comprobacion-edm-laterales.json#/planificacion_temporal',
        'retorno_EDM_a_cierres':{'duracion_s':900,'recurso':'manipulacion',
            'estado':'Hipotesis de transferencia tras control final EDM y antes de cargar para CUL-01.2; no ocupa generador ni se incluye en residencia EDM.',
            'criterio':'Los90s de manipulacion de CUL-01.2 conservan carga/apriete locales del siguiente montaje, no este transporte entre recursos. Contar retorno una vez en alternativa de ruta; no añadirlo tambien a los283min de EDM.'},
        'regla':'Residencia lateral=CNC residencia+EDM residencia parametrica sin colas. Reserva EDM=su residencia+su preparacion amortizada. Fabricacion/control electrodos es recurso separado desconocido. No sumar trabajo de varios recursos como residencia ni interpretar None como cero.',
        'geometria':'Cuatro poses EDM con planos y rebajesR6 incorporados al objetivo, mas retirada de acceso contada una vez. Destino de caras adyacentes en cobertura-adyacentes-laterales-fusion.json; no atribuir corte ni tiempo a paredes conservadas.'},
    'estado':'escenario_academico_condicionado_CNC_mas_EDM_con_dependencia_tecnologica_explicita'}
(ROOT/'data/fabricacion/tiempos-laterales-desarrollados.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'regiones':len(regions),'capas':len(records),'residencia_CNC_h':residence/3600,
    'ocupacion_CNC_con_preparacion_h':(residence+setup)/3600,'longitud_aire_acelerada_mm':sum(r['aire_acelerado_mm'] for r in records)},indent=2))
