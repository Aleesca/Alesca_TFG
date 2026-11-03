"""Propuesta académica parcial en dos dominios rectos; estados y tiempo."""
import json
import math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/'data/fabricacion'/name).read_text(encoding='utf-8-sig'))


def duration(length,feed):
    v=feed/60
    return length/v+v/100 if length>=v*v/100 else 2*math.sqrt(length/100)


d=read('recorrido-alb225-estandar-fusion.json')
candidate=read('alternativa-alb225-estandar.json')
access=read('ampliacion-acceso-laterales-fusion.json')
rough=read('recorrido-alb225-paso-18-fusion.json')
fixture=read('amarre-laterales-fusion.json')
c=next(s['compliance_modelo_mm_N'] for s in candidate['criba_resistente']['escenarios'] if s['salida_punta_mm']==40)
directional=read('acabado-alb225-fusion.json')['criba_acabado']['modelo_direccional']
E=600000.;I5=.5*math.pi*5**4/64;I6=.5*math.pi*6**4/64
cax=(15/(.5*math.pi*5**2/4)+25/(.5*math.pi*6**2/4))/E
s=np.linspace(0,40,16001)
slope=np.where(s<15,(15**2-s*s)/(2*E*I5)+(40**2-15**2)/(2*E*I6),(40**2-s*s)/(2*E*I6))
cshort=.5*float(np.trapezoid(slope**2,s))
util=fixture['util_funcional']
fixture_boxes=[util['placa_caja_mm'],util['puente_caja_mm'],*util['columnas_cajas_mm']]
for contact in fixture['resultados'][0]['aprietes_elegidos']:
    x,y,z=contact['centro_mm'];fixture_boxes.append([[x-6,y-6,-20],[x+6,y+6,120]])
domains={r['lado']:r for r in access['dominios'] if r['angulo_hacia_masX_grados']==0}
layers=[];times=[]
n_rpm=12000
for result in d['resultados']:
    side=result['lado'];domain=domains[side]
    checks=[r for r in access['resultados'] if r['dominio']==domain['id']]
    assert len(checks)==2 and all(p['libre'] for r in checks for p in r['partes'])
    assert checks[-1]['activa_retirada_normal_invasion_final_mm3']==0
    x0,x1=domain['x_mm'];z0,z1=domain['z_mm'];length=x1-x0;height=z1-z0
    for r,near,far in [(2.5,90.001,205),(3,100.001,240),(31.5,130.001,330)]:
        lo=[x0-r,near if side==1 else -far,z0-r]
        hi=[x1+r,far if side==1 else -near,z1+r]
        assert all(any(hi[i]<=a[i] or lo[i]>=b[i] for i in range(3)) for a,b in fixture_boxes)
    previous_tip=90.7;previous_step=1.8
    previous_force=rough['escenario_corte']['capas'][-1]['envolvente_resultante_hipotesis_N']
    carry=previous_force*directional['compliance_axial_mm_N']+previous_force**2*directional['coeficiente_acortamiento_flexion_mm_N2']
    states=result['estados'][3:];cut=0
    assert len(states)==4
    for layer_index,state in enumerate(states):
        final=state['fase']=='acabado_estandar';feed=144 if layer_index==0 else 192
        assert state['centros_x_mm']==[x0,x1]
        assert state['filas_z_mm'][0]==z0 and state['filas_z_mm'][-1]==z1
        crest=2.5-math.sqrt(2.5**2-(state['paso_mm']/2)**2)
        prev_crest=2.5-math.sqrt(2.5**2-(previous_step/2)**2)
        ap=previous_tip+prev_crest+carry-state['punta_abs_y_mm']
        theta=np.linspace(0,math.acos(1-ap/2.5),20001)
        force=4*700*(feed/(n_rpm*2))**.75*2.5/math.cos(math.radians(25))*float(np.trapezoid(np.sin(theta)**.75,theta))
        delta=force*c
        normal_error=force*cax+force**2*cshort
        pitch=state['paso_mm']+2*delta
        effective_crest=2.5-math.sqrt(2.5**2-(pitch/2)**2)
        budget=.025 if final else .8*(state['punta_abs_y_mm']-90-.02)
        error=normal_error+effective_crest+(.001 if final else 0)
        assert 0<ap<=.8 and error<=budget and force<240
        assert delta<.08 and normal_error<.0005
        # El equilibrio del útil refiere cargas a(-330,0,0), no al ejeB(-325,0).
        lever=math.sqrt(max(abs(x0+330),abs(x1+330))**2+
            (state['punta_abs_y_mm']+2.5)**2+max(abs(z0),abs(z1))**2)/1000
        assert force*lever<=.8*20
        rows=state['filas_z_mm'];segments=[length]*len(rows)+[b-a for a,b in zip(rows,rows[1:])]
        t=sum(duration(s,feed) for s in segments);cut+=t
        layers.append({'lado':side,'fase':state['fase'],'punta_abs_y_mm':state['punta_abs_y_mm'],
            'filas':len(rows),'paso_mm':state['paso_mm'],'longitud_barrido_mm':sum(segments),
            'vf_mm_min':feed,'fz_mm_diente':feed/(n_rpm*2),'ap_incluye_reserva_por_flexion_previa_mm':ap,
            'fuerza_modelo_N':force,'brazo_max_referido_origen_equilibrio_m':lever,'momento_modelo_Nm':force*lever,
            'flexion_modelo_mm':delta,'cresta_nominal_mm':crest,'suma_error_modelo_mm':error,
            'error_normal_herramienta_mm':normal_error,'paso_efectivo_sensibilidad_mm':pitch,
            'cresta_con_desplazamiento_Z_alternante_mm':effective_crest,
            'presupuesto_diseno_mm':budget,'barrido_s':t,
            'barrido_referencia5000_s':sum(duration(s,feed/2.4) for s in segments)})
        previous_tip=state['punta_abs_y_mm'];previous_step=state['paso_mm'];carry=normal_error
    normal=sum(2*duration(200-s['punta_abs_y_mm'],300) for s in states)
    returns=sum(duration(math.hypot(0 if len(s['filas_z_mm'])%2==0 else length,height),3000) for s in states[:-1])
    end_x=x0 if len(states[-1]['filas_z_mm'])%2==0 else x1
    parking=duration(math.hypot(x0+325,z0-35),3000)+duration(math.hypot(end_x+325,z1-35),3000)+2*duration(200,300)
    times.append({'lado':side,'barrido_s':cut,'normales_s':normal,'retornos_s':returns,'estacionamiento_s':parking})
    ref=next(r for r in rough['resultados'] if r['lado']==side)
    assert all(abs(a['retirada_incremental_mm3']-b['retirada_incremental_mm3'])<.01 for a,b in zip(result['estados'][:3],ref['estados']))
    assert all(s['invasion_final_mm3']<.001 for s in result['estados'])
    assert abs(sum(r['reserva_mm3'] for r in result['reserva_por_dominio'])-result['reserva_banda_restante_mm3'])<.001
assert abs(d['estado_global']['volumen_inicial_mm3']-d['estado_global']['volumen_final_mm3']-sum(s['retirada_incremental_mm3'] for r in d['resultados'] for s in r['estados']))<.001
aux={'cambios_herramienta_s':36,'control_adicional_s':360,'preajuste_herramienta_s':300}
increment=sum(sum(t[k] for k in ('barrido_s','normales_s','retornos_s','estacionamiento_s')) for t in times)+sum(aux.values())
d['propuesta_parcial']={'script':'scripts/calcular_recorrido_alb225_estandar.py',
    'herramienta':'data/fabricacion/alternativa-alb225-estandar.json#/candidato_comercial',
    'acceso':'data/fabricacion/ampliacion-acceso-laterales-fusion.json',
    'dominios':[domains[-1],domains[1]],
    'eleccion':{'n_rpm':n_rpm,'vf_primera_semi_mm_min':144,'vf_resto_semi_y_acabado_mm_min':192,'fz_mm_diente':[.006,.008],'salida_mm':40,'insercion_mm':40},
    'husillo_propuesto':{'opcion':'HELLER PC63i HSK-A63, nmax12000rpm',
        'fuente_catalogo_id':'fe9a13139172bf9c965baf13fc3c978dbc250b9fd0950237caa8e74e23467e6c',
        'pagina_impresa':10,'url':'https://www.heller.biz/index.php?dl=1&eID=dumpFile&f=1395&t=f&token=9aa080998324ea0df28b60e380d90ab08cee04d5',
        'alcance':'Opcion publicada para familiaHF y propuesta para comparadoraHF5500FLEX; no pedido comercial confirmado ni cabezal representado. Nmax no acredita equilibrio del conjunto ni estabilidad a esas rpm.'},
    'transferencia':'Estandar tiene tabla propia n12000,vf3000,ap0.8,ae1.8. Propuesta conserva n12000 y reduce vf para T5 sin afirmar recomendacion exacta NS ni estabilidad. Fz0.006/0.008 conserva las cargas del escenario5000rpm con60/80mm/min bajo modelo escalar sin dependencia dinamica de rpm. Se reserva20% de los20Nm del caso de amarre como criterio de diseno adicional. Momento usa brazo3D respecto de(-330,0,0), origen del equilibrio, con maximo280mm en X masY/Z. No usa solo235mm respecto del ejeB ni radio de herramienta.',
    'criterio_acabado':'Planitud0.05mm/posicion±0.10mm de estudio. Modelo direccional: errorY por compresion axial y acortamiento cuadratico; cobertura XZ por flexion transversal. Presupuesto0.025mm para errorY+cresta con paso_efectivo+reserva1um. No se suma flexion transversal directamente a cotaY. Ap hereda solo error normal previo; BRep sigue nominal. No demuestra descarga, vibracion ni Ra1.6; el acabado final completo se asigna a EDM condicionado a su tecnologia.',
    'modelo_direccional':{'compliance_axial_mm_N':cax,'coeficiente_acortamiento_mm_N2':cshort,
        'pad_acceso_xz_mm':.08,'pad_acceso_y_mm':.0005,'hipotesis':'E600GPa, area/Ief50%, cuello modeloØ5x15 y restoØ6 hasta40. Fescalar introducida por separado en terminos axial y transversal: sensibilidad mayorada dentro de viga ideal, no cota acreditada de fuerza real.'},
    'capas':layers,'amarre':'CUL-LAT-DESB: contactos conservados. Cajas continuas activa/mango/HDC separadas de cajas de placa, puente, columnas y apoyos/pistones. F<240N y M<20Nm con brazo calculado. Cabezal excluido.',
    'tiempo_adicional':{'por_lado':times,'auxiliares_hipotesis':aux,
        'residencia_incremental_s':increment-300,'preparacion_incremental_s':300,'ocupacion_incremental_s':increment,
        'secuencia':'Desbaste-Y con ALB larga; cambiar a estandar y terminar dominio-Y; estacionar400, girar180 sin soltar (indexado ya incluido en desbaste); cambiar a larga, desbastar+Y; cambiar a estandar y terminar dominio+Y. Tres cambios adicionales y dos controles. Preajuste300 se supone con recurso reservado. No segundo indexado ni manipulacion extra.',
        'alcance':'Velocidades en vacio300/3000mm/min, aceleracion100mm/s2, auxiliares y preajuste son hipotesis. Tiempo incremental del desarrollo parcial; no sustituye ni se suma al rectangular. Estacionamiento y retorno exactos segun paridad de filas y extremos de cada dominio.'},
    'referencia_5000rpm':{'fz_igual':True,'vf_primera_y_resto_mm_min':[60,80],
        'ocupacion_incremental_s':increment-sum(r['barrido_s'] for r in layers)+sum(r['barrido_referencia5000_s'] for r in layers),
        'alcance':'Sensibilidad de regimen manteniendo fz, mismo modelo estatico y geometria; no comparacion de estabilidad real entre velocidades.'},
    'estado':'propuesta_academica_parcial_ampliada_a_ambos_lados; no incluye extremo+Y izquierdo ni bordes/inclinado; no garantiza Ra'}
path=ROOT/'data/fabricacion/recorrido-alb225-estandar-fusion.json'
path.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'incremental_h':increment/3600,'Fmax_N':max(r['fuerza_modelo_N'] for r in layers),
    'Mmax_Nm':max(r['momento_modelo_Nm'] for r in layers),
    'error_final_mm':[r['suma_error_modelo_mm'] for r in layers if r['fase']=='acabado_estandar'],
    'residuos':[r['reservas_dominios_fases'] for r in d['resultados']]},ensure_ascii=False,indent=2))
