"""Criba reproducible del acabado recto sobre estados BRep encadenados.

Los tiempos de sensibilidad a flexión no son una receta de corte liberada.
"""
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'data/fabricacion/acabado-alb225-fusion.json'
d=json.loads(path.read_text(encoding='utf-8-sig'))
rough=json.loads((ROOT/'data/fabricacion/recorrido-alb225-paso-18-fusion.json').read_text(encoding='utf-8-sig'))
c=rough['escenario_corte']['modelo_flexion']['compliance_mm_N']
R=2.5
E=600000.
fraction=.5
area_neck=fraction*math.pi*4.8**2/4
area_shank=fraction*math.pi*6**2/4
I_neck=fraction*math.pi*4.8**4/64
I_shank=fraction*math.pi*6**4/64
axial_compliance=(50/area_neck+20/area_shank)/E
assert abs((50**3/I_neck+(70**3-50**3)/I_shank)/(3*E)-c)<1e-12
s=np.linspace(0,70,28001)
unit_slope=np.where(s<50,(50**2-s*s)/(2*E*I_neck)+(70**2-50**2)/(2*E*I_shank),
    (70**2-s*s)/(2*E*I_shank))
shortening_coefficient=.5*float(np.trapezoid(unit_slope**2,s))


def crest(step):
    return R-math.sqrt(R*R-(step/2)**2)


def force(feed,ap):
    t=np.linspace(0,math.acos(1-ap/R),20001)
    b=R/math.cos(math.radians(25))*float(np.trapezoid(np.sin(t)**.75,t))
    return 4*700*(feed/10000)**.75*b


def duration(length,feed):
    v=feed/60
    return length/v+v/100 if length>=v*v/100 else 2*math.sqrt(length/100)


stages=[]
previous_tip=90.7
previous_step=1.8
for state in d['resultados'][0]['estados'][3:]:
    tip=state['punta_abs_y_mm'];step=state['paso_mm']
    ap=previous_tip+crest(previous_step)-tip
    assert 0<ap<=.5
    # Sensibilidades elegidas, no tolerancias de plano ni garantías de error.
    delta=.04 if state['fase']=='semiacabado' else .005
    feed=100*(delta/(force(100,ap)*c))**(1/.75)
    rows=state['filas_z_mm']
    segments=[510.]*len(rows)+list(np.diff(rows))
    F100=force(100,ap)
    normal100=F100*axial_compliance+F100**2*shortening_coefficient
    pitch100=step+2*c*F100
    assert F100*float(unit_slope.max())<.02
    stages.append({'fase':state['fase'],'punta_abs_y_mm':tip,'paso_mm':step,
        'numero_filas_por_lado':len(rows),'ap_max_geometrico_mm':ap,
        'cresta_nominal_mm':crest(step),'reserva_nominal_mm':tip-90,
        'limite_flexion_sensibilidad_mm':delta,'vf_modelo_mm_min':feed,
        'fz_modelo_mm_diente':feed/10000,'fuerza_modelo_N':force(feed,ap),
        'flexion_a_vf100_mm':force(100,ap)*c,
        'error_normal_herramienta_a_vf100_mm':normal100,
        'pendiente_max_viga_a_vf100_rad':F100*float(unit_slope.max()),
        'paso_efectivo_si_desplazamiento_Z_alterna_mm':pitch100,
        'cresta_con_paso_efectivo_mm':crest(pitch100) if pitch100<2*R else None,
        'longitud_barrido_ambos_lados_mm':2*sum(segments),
        'tiempo_solo_barrido_s':2*sum(duration(float(s),feed) for s in segments)})
    previous_tip=tip;previous_step=step
for r in d['resultados']:
    assert all(s['invasion_final_mm3']<.001 for s in r['estados'])
    assert all(s['interseccion_mm3']==0 for s in r['acceso_continuo'])
    assert abs(sum(x['reserva_mm3'] for x in r['reserva_por_dominio'])-r['reserva_banda_restante_mm3'])<.001
    assert abs(sum(x['reserva_mm3'] for x in r['particion_bordes'])+r['reserva_por_dominio'][0]['reserva_mm3']-r['reserva_banda_restante_mm3'])<1
    ref=next(x for x in rough['resultados'] if x['lado']==r['lado'])
    assert all(abs(a['retirada_incremental_mm3']-b['retirada_incremental_mm3'])<.01 for a,b in zip(r['estados'][:3],ref['estados']))
assert abs(d['estado_global']['volumen_inicial_mm3']-d['estado_global']['volumen_final_mm3']-sum(s['retirada_incremental_mm3'] for r in d['resultados'] for s in r['estados']))<.001
d['criba_acabado']={
    'script':'scripts/calcular_acabado_alb225.py',
    'fuentes_y_modelo':'data/fabricacion/recorrido-alb225-paso-18-fusion.json#/escenario_corte',
    'material':'AlSi7MgCu0.5 T5',
    'compliance_mm_N':c,'n_rpm':5000,'dientes':2,'capas':stages,
    'metodo_ap':'Punta previa + cresta de su paso - punta nueva: maxima penetracion nominal en plano, incluye crestas heredadas. No acota cargas en bordes ajenos al rectangulo.',
    'dictamen':'La sensibilidad de5um aplicada a flexion TRANSVERSAL no es error normal del plano y no basta para descartar la ALB225. Con ejeY normal al plano, separar compresion axial, acortamiento por flexion y desplazamientos X/Z de cobertura. El modelo escalar no da las componentes reales ni la variacion entre filas, por lo que tampoco acredita acabado. Conservar geometria nominal; comparar alternativas mediante modelo direccional, sin exigir automaticamente mayor rigidez por aquella criba.',
    'tiempo':'Sensibilidad solo de barrido recto, ambas caras. No es tiempo de operacion ni se agrega a ruta: carece de fundamento de corte a ese fz y omite auxiliares/enlaces entre capas. El desbaste previo conserva su escenario propio.',
    'acabado':'Paso0.18 produce cresta geometrica1.62um y reserva minima1um: no equivale a Ra1.6. Deflexion real, filo, desgaste y vibracion no representados.',
    'acceso':'Barridos continuos y enlaces entre filas; cuello,mango,HDC hasta gauge contenidos en envolvente previa. Montaje CUL-LAT-DESB conservado dentro del rectangulo. Frente de cabezal no representado. Enlaces entre capas requieren retirada a |Y|200 y estacionamiento400 para giro como desbaste.',
    'bordes':'Particion_bordes es inventario residual disjunto, no recorrido acreditado. Superior incluye inclinado_previo304mm3 por lado; no sumarlos otra vez. EDM solo puede asignarse a esquinas delimitadas tras definir su acceso/electrodo. No hay tasa ni tiempo EDM inferidos.',
    'modelo_direccional':{'eje_herramienta_y_normal_plano':'Y',
        'compliance_axial_mm_N':axial_compliance,
        'coeficiente_acortamiento_flexion_mm_N2':shortening_coefficient,
        'formula_normal':'|deltaY|<=|Fy|*Caxial + (Fx²+Fz²)*coeficiente_acortamiento, dentro del modelo ideal de viga y pequeñas pendientes. Se introduce Fescalar por separado en ambos terminos como sensibilidad.',
        'formula_cobertura':'deltaX=Ctrans*Fx, deltaZ=Ctrans*Fz. Sin vector de fuerza usar paso_efectivo<=paso+2*Ctrans*Fescalar entre filas. La deformacion lateral no se suma directamente a la cotaY.',
        'hipotesis':'E600GPa, area e inercia efectivas50%, empotramiento ideal, secciones4.8x50 y6x20; sin chuck, pieza, vibracion ni filo. No es cota certificada de error real.',
        'sensibilidad_anterior':'Los avances calculados para delta_transversal5um se conservan como sensibilidad matematica, no como exigencia de plano ni razon suficiente de descarte.'},
    'alternativa_requerida':'Resolver direccion y variacion de fuerza para cobertura y contactos, o comprobar una alternativa mas rigida si reduce esa sensibilidad. No reducir vf a regimen submicrometrico como sustituto de ese fundamento.'}
path.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'capas':stages,'bordes':[r['particion_bordes'] for r in d['resultados']]},ensure_ascii=False,indent=2))
