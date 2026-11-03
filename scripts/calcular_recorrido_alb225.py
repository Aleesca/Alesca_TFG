"""Magnitudes del recorrido parcial; no asigna condiciones de corte no demostradas."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT/'data/fabricacion/recorrido-alb225-fusion.json'
data = json.loads(path.read_text(encoding='utf-8'))
source = json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8'))
for row in data['resultados']:
    assert all(p['interseccion_mm3']==0 for p in row['acceso_continuo'])
    original = next(r['reserva_mm3'] for r in source['dominios'] if r['lado']==row['lado'] and r['dominio']=='banda_completa')
    row['retirada_banda_mm3'] = original-row['reserva_banda_restante_mm3']
    row['retirada_total_mm3'] = sum(s['retirada_incremental_mm3'] for s in row['estados'])
    # La diferencia booleana de banda y la de cuerpo no son idénticas numéricamente.
    row['diferencia_balance_brep_mm3'] = row['retirada_banda_mm3']-row['retirada_total_mm3']
    assert 0 < row['retirada_banda_mm3'] < original
    assert all(s['invasion_final_mm3']<0.001 for s in row['estados'])
data['definicion'] = {
    'centros_x_mm':[-560,-50], 'filas_z_mm':[7.5+2.5*i for i in range(23)],
    'punta_abs_y_mm':[91.5,91,90.5,90.001], 'radio_mm':2.5,
    'secuencia':'Cada capa comienza en x=-560,z=7,5 y termina en x=-50,z=62,5; 23 segmentos X y 22 enlaces Z en corte. Retirar normal hasta punta |y|=200; retorno diagonal al inicio a esa cota; aproximar normal a la capa siguiente. Invertir montaje para lado opuesto.',
    'envolvente':'Distancias desde punta: corte 0..3,5; cuello contenido en Ø5 hasta 50; transición y mango contenidos en Ø6 entre 50 y 60; HAIMER contenido en Ø16 desde 60 a 220; adaptador/frente de husillo supuesto Ø100 de 220 a 320. Cajas contienen también retirada hasta punta |y|=200. No se comprueba el resto de máquina.',
    'sujecion':'Salida de punta 60 mm e inserción nominal 40 mm de herramienta de 100 mm: hipótesis geométrica. Confirmar profundidad de alojamiento, longitud efectiva de agarre y plano axial HAIMER; no se acredita montaje comercial ensamblable. Ø16 es cota superior asumida del cuerpo completo, Ø9 es nariz.',
    'cobertura':'Cápsulas BRep de esfera barrida sobre todos los segmentos, incluidas uniones. Retirada normal en extremos permanece dentro de cápsulas de la capa más profunda y del espacio exterior; parte no activa libre frente a preforma implica libre frente a estados que solo pierden material. El amarre no está incluido.',
    'acabado':'Paso 2,5 deja cresta esférica teórica 2,5-sqrt(2,5²-1,25²)=0,334936 mm, más separación nominal 0,001 mm; desbaste parcial sin garantía Ra. Residuos son sólidos reconstruibles como preforma menos barridos, restringidos a banda menos final; incluyen bordes y crestas. No se asignan enteros a EDM.',
    'balance':'Diferencias de pocos mm³ entre booleanas de cuerpo y de banda se conservan explícitas; no representan incertidumbre metrológica. No redondear a residuo cero.'}
cut = 2*4*(23*510+22*2.5)
axial = 2*2*sum(200-y for y in data['definicion']['punta_abs_y_mm'])
rapid = 2*3*math.hypot(510,55)
data['calculo'] = {'longitud_barrido_mm':cut,'longitud_normal_mm':axial,'longitud_retorno_exterior_mm':rapid,
    'tiempo_s':f'60*({cut}/vf_barrido + {axial}/vf_normal + {rapid}/v_retorno) + T_aceleraciones + T_montajes_controles',
    'unidades':'Avances en mm/min. T en segundos. Longitud de barrido incluye corte al aire en huecos: no se descuentan intervalos no segmentados.',
    'cargas':'Para cada capa, Q_media=V_incremental*vf_barrido/11785 en mm³/min; P_media=kc_efectivo*Q_media/60000 en W si kc en N/mm². No deduce picos, fuerza normal o axial ni momentos de amarre. Con vc efectivo en m/min, Ft_media=60*P_media/vc. Radio efectivo cambia durante contacto; no sustituirlo por Ø5 sin justificar.',
    'pendientes':'Obtener condiciones de ALB225 sin DLC para AlSi7Mg, kc efectivo y contacto por diente; confirmar agarre, adaptador y husillo reales; verificar amarre durante barridos y reorientación. No se asignan valores de carga a los casos existentes ni duración numérica a CUL-01.3.'}
if 'montaje_directo_hdc' in data:
    mounting = data['montaje_directo_hdc']
    axial = mounting['eleccion_axial']
    official = mounting['cotas_oficiales']
    assert official['E_insercion_min_mm'] < axial['insercion_mm'] < official['H_insercion_max_mm']
    assert axial['salida_punta_mm'] + axial['insercion_mm'] == 100
    assert axial['gauge_desde_punta_mm'] == axial['salida_punta_mm'] + official['L_mm']
    data['definicion']['envolvente'] = 'Montaje directo vigente: ver montaje_directo_hdc y acceso_montaje_directo_hdc. Cuello Ø5 hasta50, transicion/mango Ø6 hasta70; caja Ø63 entre70 y160 hasta gauge. Husillo posterior no incluido. Envolventes HAIMER anteriores son antecedentes.'
    data['definicion']['sujecion'] = 'Insercion30, salida70 y gauge-punta160 mm. Cumple E25<H68 de BIG HSK-A63-HDC6J-90; montaje_directo_hdc conserva fuentes, restricciones y comprobacion axial. Sustituye la hipotesis HAIMER60/40.'
    data['calculo']['pendientes'] = 'Condiciones ALB225 sin DLC para AlSi7Mg, kc y contacto por diente; cargas/flexion, retencion bajo carga, frente real de husillo, amarre y transferencia. Insercion y sujecion dimensional resueltas en montaje_directo_hdc. Sin duracion numerica CUL-01.3 ni cargas de amarre nuevas.'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(data['calculo'],ensure_ascii=False,indent=2))
