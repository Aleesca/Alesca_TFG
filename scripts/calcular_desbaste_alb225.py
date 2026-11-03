"""Escenario académico de desbaste con reserva; corte, carga y tiempo trazables."""
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'data/fabricacion/recorrido-alb225-paso-18-fusion.json'
d=json.loads(path.read_text(encoding='utf-8-sig'))
p=d['parametros_barrido'];rows=p['filas_z_mm'];tips=p['punta_abs_y_mm']
assert max(np.diff(rows))<1.8000001 and tips==[91.5,91.0,90.7]
assert p['base_planeada_z0']
mount=json.loads((ROOT/'data/fabricacion/recorrido-alb225-fusion.json').read_text(encoding='utf-8-sig'))
fixture=json.loads((ROOT/'data/fabricacion/amarre-laterales-fusion.json').read_text(encoding='utf-8-sig'))
assert fixture['equilibrio']['eleccion']['cumple']
compliance=mount['criba_parametrica']['flexion']['compliance_mm_N']/.5
R=2.5;n=5000;teeth=2;feed=100
layers=[];previous=92.
for tip in tips:
    ap=previous-tip
    theta_max=math.acos(1-ap/R)
    theta=np.linspace(0,theta_max,20001)
    # Modelo escalar neutro Kienzle por meridiano de esfera: h=fz*sin(theta).
    # Fase de máximo espesor en toda la arista: aproximación, no medición.
    b=R/ math.cos(math.radians(25))*float(np.trapezoid(np.sin(theta)**.75,theta))
    fz=feed/(n*teeth)
    ft=700*fz**.75*b
    force=ft*teeth*2
    delta=force*compliance
    allowance=tip-90
    limit=.8*(allowance-.2)
    layers.append({'punta_abs_y_mm':tip,'ap_mm':ap,'reserva_nominal_mm':allowance,
        'diametro_efectivo_max_mm':2*math.sqrt(2*R*ap-ap*ap),
        'Ft_un_diente_modelo_N':ft,'envolvente_resultante_hipotesis_N':force,
        'flexion_modelo_mm':delta,'criterio_flexion_mm':limit,'cumple_modelo':delta<=limit})
    previous=tip
assert all(r['cumple_modelo'] for r in layers)
assert max(r['envolvente_resultante_hipotesis_N'] for r in layers)<240
assert max(r['envolvente_resultante_hipotesis_N']*R/1000 for r in layers)<20


def duration(length,speed,accel=100.):
    v=speed/60
    return length/v+v/accel if length>=v*v/accel else 2*math.sqrt(length/accel)


cut_segments=[510.]*len(rows)+list(np.diff(rows))
end_x=-50 if len(rows)%2 else -560
return_length=math.hypot(end_x+560,rows[-1]-rows[0])
park_start=math.hypot(-560+325,rows[0]-35)
park_end=math.hypot(end_x+325,rows[-1]-35)
normal_segments=[]
for i,tip in enumerate(tips):
    normal_segments.extend([(400 if i==0 else 200)-tip,(400 if i==len(tips)-1 else 200)-tip])
cut=2*len(tips)*sum(duration(float(L),feed) for L in cut_segments)
normal=2*sum(duration(L,300) for L in normal_segments)
returns=2*(len(tips)-1)*duration(return_length,3000)
parking=2*(duration(park_start,3000)+duration(park_end,3000))
ops=json.loads((ROOT/'data/fabricacion/operaciones-estudio.json').read_text(encoding='utf-8-sig'))
op=next(o for o in ops['operaciones'] if o['id']=='CUL-01.3')
aux=dict(op['auxiliares_s']);aux['indexado_B']=20
process=cut+normal+returns+parking+aux['aproximacion']+aux['cambios']+20
residence=process+aux['manipulacion']+aux['control']
setup=op['preparacion_s_lote']/op['lote']
assert process>cut and residence>process
for r in d['resultados']:
    assert all(a['interseccion_mm3']==0 for a in r['acceso_continuo'])
    assert all(a['invasion_final_mm3']<.001 for a in r['estados'])
    r['retirada_total_mm3']=sum(s['retirada_incremental_mm3'] for s in r['estados'])
    r['retirada_banda_mm3']=r['reserva_banda_inicial_mm3']-r['reserva_banda_restante_mm3']
    r['diferencia_balance_BRep_mm3']=r['retirada_banda_mm3']-r['retirada_total_mm3']
    assert r['retirada_banda_mm3']>0 and abs(r['diferencia_balance_BRep_mm3'])<20
    assert abs(sum(x['reserva_mm3'] for x in r['reserva_por_dominio'])-r['reserva_banda_restante_mm3'])<.001
assert d['estado_global']['capas_encadenadas_ambos_lados']
assert abs(d['estado_global']['volumen_inicial_mm3']-d['estado_global']['volumen_final_mm3']-
    sum(r['retirada_total_mm3'] for r in d['resultados']))<.001
d['escenario_corte']={
    'estado':'propuesta_academica_condicionada_por_modelo_no_receta_validada',
    'script':'scripts/calcular_desbaste_alb225.py',
    'fuentes':[
        {'catalogo_id':'da9454dbb6521a10e7091e0180b55b8904826032b900a445f3bbe253b5ff646c',
         'url':'https://go.ns-tool.com/l/135401/2023-12-25/6hpfkh','pagina_impresa':35,'pagina_pdf':18,
         'lectura':'Tabla conjunta ALB225 y ALB225-DLC; R2.5, corte3.5, cuello50, L/D>=10: n5000,vf1500,ap0.5,ae1.8; A2017/A5052/A7075. Emulsion soluble recomendada.'},
        {'catalogo_id':'cf47b9250e195875fd128c4442f5093009658d22f350f00e702be6978bcff724',
         'url':'https://cdn.walter-tools.com/files/sitecollectiondocuments/downloads/global/manuals/en-gb/technical-compendium-general-2024-en.pdf',
         'pagina_impresa':'F9','pagina_pdf':11,'lectura':'N4/N5: fundicion aluminio<12%Si endurecida y fundicion>=12%Si: kc1.1=700N/mm2,mc0.25. Geometria de corte neutra, valores tipicos.'}],
    'material':'AlSi7MgCu0.5 T5 vigente. Se usa categoria Walter de fundicion endurecida; no se sustituye por A356 ni por material aditivo.',
    'eleccion':{'n_rpm':n,'vf_mm_min':feed,'fz_mm_diente':feed/(n*teeth),
        'paso_max_mm':1.8,'capas_ap_mm':[r['ap_mm'] for r in layers],
        'reserva_min_nominal_mm':.7,'refrigeracion':'Fluido soluble segun recomendacion NS; concentracion no prescrita.'},
    'transferencia':'RPM, ap y paso parten de tabla conjunta; vf se reduce por calculo de carga/flexion del voladizo70, manteniendo RPM. Es eleccion de ingenieria para fundicion T5 y otro fz, no recomendacion NS para esta aleacion. No se aplica la velocidad1500 como resultado de pieza.',
    'modelo_fuerza':'dFt=kc1.1*(fz*sin(theta))^(1-mc)*R*dtheta/cos25, theta0..acos(1-ap/R). Dos dientes con maxima fase simultanea y factor2 adicional de resultante: hipotesis de envolvente de estudio, no vector de pico demostrado. Omite coeficientes de filo, radio de filo, arado, desgaste, piel e interrupciones reales.',
    'modelo_flexion':{'compliance_mm_N':compliance,'E_hipotesis_N_mm2':600000,
        'I_efectivo_fraccion_cilindro':.5,
        'criterio':'delta_modelo<=0.8*(reserva_nominal-0.2mm). La reserva0.2 es margen de diseno; factorI0.5 y factorfuerza2 son sensibilidades elegidas, no cotas acreditadas por fabricante. No predice error final ni estabilidad dinamica.'},
    'capas':layers,
    'amarre':'Resultante estimada menor que limite mas restrictivo240N del CUL-LAT-DESB; par a radio2.5mm menor20Nm. Compatibilidad condicional al modelo de fuerza, no acreditacion de fuerzas reales.',
    'acabado':{'cresta_geometrica_max_mm':R-math.sqrt(R*R-(1.8/2)**2),
        'alcance':'Desbaste con reserva: no acredita Ra1.6 ni acabado. Resto BRep por lado incluye reserva, crestas y bordes; no asignarlo entero a EDM.'}}
d['tiempo_escenario']={
    'longitud_barrido_mm':2*len(tips)*sum(cut_segments),'longitud_normal_mm':2*sum(normal_segments),
    'longitud_enlaces_retorno_mm':2*(len(tips)-1)*return_length,
    'longitud_estacionamiento_mm':2*(park_start+park_end),
    'componentes_s':{'barrido':cut,'normal':normal,'retorno':returns,'estacionamiento':parking},
    'velocidades_hipotesis_mm_min':{'normal':300,'retorno_y_estacionamiento':3000},
    'aceleracion_hipotesis_mm_s2':100,
    'auxiliares_s':aux,'procedencia_auxiliares':'Aproximacion inicial/escape120, cambio12, manipulacion180,control180 y preparacion1200 de CUL-01.3; se reutilizan como hipotesis. Indexado20 nuevo supuesto explicito. No son tiempos medidos.',
    'proceso_s':process,'residencia_s':residence,'preparacion_amortizada_s':setup,
    'ocupacion_con_preparacion_s':residence+setup,
    'limites':'Desde estacionamiento y400 hasta estacionamiento final, ambas caras; giro sin soltar, un lote1. Aproximacion inicial/escape120 es provision adicional desde cambio herramienta a estacionamiento, no duplica normales calculadas. Barrido incluye aire. Parada en cada segmento con perfil triangular/trapezoidal. No sumar a78h ni sustituir CUL-01.3: cobertura es parcial y conserva reserva.'}
d['continuacion_por_dominio']={
    'recto':{'operacion':'Semiacabado y acabado tras este desbaste, sobre residuo BRep delimitado. Conservar montaje y referencias; no presuponer plano terminado.', 'tiempo_s':None},
    'inclinado_previo':{'operacion':'Completar desbaste y acabado con orientacion propia; no trasladar acceso del HDC recto a35grados.','tiempo_s':None},
    'resto_banda':{'operacion':'Descomponer bordes, radios y transiciones sobre inventario geometrico; EDM solo al residuo de esquina que corresponda.','tiempo_s':None},
    'alcance':'Volumen por dominio en resultados; cajas disjuntas recto/inclinado y resto por diferencia. Solo bandas nominales2mm; reservas fuera de ellas siguen en inventario global. Ningun tiempo pendiente se toma como cero.'}
path.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'filas':len(rows),'capas':layers,'proceso_h':process/3600,
    'residencia_h':residence/3600,'ocupacion_con_preparacion_h':(residence+setup)/3600,
    'reserva_restante_mm3':[r['reserva_banda_restante_mm3'] for r in d['resultados']]},indent=2))
