"""Balance geométrico, capacidad de amarre EDM y términos de tiempo sin receta."""
import itertools
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/'data/fabricacion'/name).read_text(encoding='utf-8-sig'))


geometry=read('reserva-objetivo-laterales-fusion.json')
mount=read('montaje-edm-laterales-fusion.json')
electrodes=read('electrodos-laterales-fusion.json')
fixture=read('amarre-laterales-fusion.json')
states=geometry['estados_edm_ideales']
removed=sum(s['retirada_objetivo_mm3']+s['retirada_adicional_acceso_mm3'] for s in states)
assert abs(geometry['volumen_antes_EDM_mm3']-geometry['volumen_despues_EDM_ideal_mm3']-removed)<.001
assert all(s['reserva_objetivo_nominal_restante_mm3']<.01 for s in states)
assert len(geometry['contactos_conservados_tras_edm'])==6
assert all(abs(c['area_mm2']-math.pi*36)<.001 for c in geometry['contactos_conservados_tras_edm'])
cg=np.array(geometry['centro_masa_estado_CNC_mm'])
low=np.array([-612.,-125.,0.]);high=np.array([-44.,145.,84.])
# Cota del cambio de centroide debida a toda la retirada. Cubre estados previos.
cg_shift=removed/geometry['volumen_despues_EDM_ideal_mm3']*np.maximum(abs(low-cg),abs(high-cg))
cg_vertices=[cg+np.array(s)*cg_shift for s in itertools.product((-1,1),repeat=3)]
points=np.array([[-550.,-80.,0.],[-80.,-80.,0.],[-350.,80.,0.]])
origin=np.array([-330.,0.,0.]);p=points-origin
vertical=np.array([np.ones(3),p[:,1],-p[:,0]])
horizontal=np.zeros((3,6))
for i,(x,y,z) in enumerate(p):
    horizontal[0,2*i]=1;horizontal[1,2*i+1]=1
    horizontal[2,2*i]=-y;horizontal[2,2*i+1]=x
v_inverse=np.linalg.inv(vertical);h_inverse=np.linalg.pinv(horizontal)
disturbances=[]
for xyz in itertools.product(*zip(low,high)):
    r=np.array(xyz)-origin
    for fs in itertools.product((-1,1),repeat=3):
        force=np.array(fs)*100.
        for ms in itertools.product((-1,1),repeat=3):
            moment=np.cross(r,force)+1000*np.array(ms)
            disturbances.append((force,moment))
df=np.array([r[0] for r in disturbances]);dm=np.array([r[1] for r in disturbances])
results=[]
for pose in mount['poses']:
    rotation=np.array(pose['matriz_rotacion_filas'])
    assert np.max(abs(rotation.T@rotation-np.eye(3)))<1e-12
    assert abs(np.linalg.det(rotation)-1)<1e-12
    forces=[];moments=[]
    for weight in (0.,200.):
        fg=rotation.T@np.array([0.,0.,-weight])
        for cgv in cg_vertices:
            mg=np.cross(cgv-origin,fg)
            forces.extend(df+fg);moments.extend(dm+mg)
    forces=np.array(forces);moments=np.array(moments)
    rhs=np.column_stack([forces[:,2],moments[:,0],moments[:,1]])
    perturb=-(rhs@v_inverse.T)
    shear_rhs=np.column_stack([forces[:,0],forces[:,1],moments[:,2]])
    shear=-(shear_rhs@h_inverse.T)
    assert np.max(abs(perturb@vertical.T+rhs))<1e-7
    assert np.max(abs(shear@horizontal.T+shear_rhs))<1e-7
    normals=4000+perturb  #5000N nominal con -20%.
    minimum=float(normals.min());maximum=float((6000+perturb).max())
    utilization=float(np.max(np.linalg.norm(shear.reshape(-1,3,2),axis=2)/(.12*normals)))
    pressure=max(maximum,6000)/(math.pi*36)
    assert minimum>0 and utilization<1 and pressure<80
    assert pose['invasion_final_barrido_electrodo_mm3']<.001
    assert pose['max_interseccion_util_barrido_mm3']<.001
    assert all(p['max_interseccion_mm3']<.001 for p in pose['partes_no_cortantes'])
    mass=pose['masa_cobre_hipotesis_kg']+pose['portaelectrodo_hipotesis_kg']
    assert mass<mount['maquina_propuesta']['electrodo_max_kg']
    results.append({'lado':pose['lado'],'dominio':pose['dominio'],'casos':len(forces),
        'reaccion_min_N':minimum,'reaccion_max_N':maximum,'utilizacion_friccion_max':utilization,
        'presion_media_max_MPa':pressure,'masa_electrodo_portador_kg':mass,
        'dentro_limite_masa_mandril_automatico_25kg':mass<=mount['maquina_propuesta']['mandril_automatico_eje_C']['Standard_max_electrodo_kg'],
        'cumple_modelo':True})
volumes=[]
for state in states:
    volumes.append({'lado':state['lado'],'dominio':state['dominio'],
        'volumen_retirada_nominal_mm3':state['retirada_objetivo_mm3']+state['retirada_adicional_acceso_mm3'],
        'volumen_rebajes_R6_mm3':state['retirada_rebajes_R6_mm3'],
        'volumen_adicional_cuerpo_conductor_mm3':state['retirada_adicional_acceso_mm3'],
        'Q_desbaste_mm3_min':None,'Q_acabado_mm3_min':None,'tiempo_erosion_s':None})
out={'script':'scripts/calcular_edm_laterales.py',
    'geometria':'data/fabricacion/reserva-objetivo-laterales-fusion.json',
    'electrodos':'data/fabricacion/electrodos-laterales-fusion.json',
    'montaje':'data/fabricacion/montaje-edm-laterales-fusion.json',
    'admision_electrodos':{
        'decision':'Conservar cuatro poses e interfaz propia no rotativa con cambio manual; excluir mandriles automaticos de ejes C Standard/Accura25kg. Comparacion general50kg condicionada a conexion y cadena axial propias, no montaje comercial acreditado.',
        'masa_limite_publicada_kg':mount['maquina_propuesta']['electrodo_max_kg'],
        'masa_max_con_portador_hipotesis_kg':max(r['masa_electrodo_portador_kg'] for r in results),
        'margen_masa_nominal_kg':mount['maquina_propuesta']['electrodo_max_kg']-max(r['masa_electrodo_portador_kg'] for r in results),
        'area_proyeccion_exterior_por_lado_mm2':[r['area_proyeccion_exterior_nominal_mm2'] for r in electrodes['resultados']],
        'alcance_area':'Proyeccion exterior total antes de separar principal y rincon; no es area instantanea de descarga del principal ni area de contacto electrico real.',
        'admision_tecnologica':None,
        'interfaz':'data/fabricacion/montaje-edm-laterales-fusion.json#/maquina_propuesta/mandril_automatico_eje_C',
        'cadena_axial':'La cota150/600mm incluye C-AxisEco+System3RMacro. Los limites de gauge_height del modelo son requisitos de admision de la interfaz propia, sin declararlos compatibles con esa configuracion comercial.',
        'criterio':'No encontrar un limite de area o corriente no equivale a admitir el frente. Se requiere tecnologia que relacione material, cobre, area activa, corriente, lavado, gap, desgaste y acabado. Segmentar solo si ese contraste exige reducir frente o masa; no extrapolar Q de una cavidad pequena ni prometer mantener tiempo al segmentar.',
        'fuente_capacidad':'data/fabricacion/montaje-edm-laterales-fusion.json#/maquina_propuesta',
    },
    'volumen_total_retirada_nominal_mm3':removed,'volumenes_por_dominio':volumes,
    'inventario_por_profundidad':{
        'referencia':'data/fabricacion/reserva-objetivo-laterales-fusion.json#/resultados',
        'dominios':sum(d['profundidad_prisma_mm']==2 for r in geometry['resultados'] for d in r['dominios']),
        'estratos':sum(len(d.get('estratos_reserva_normal',[])) for r in geometry['resultados'] for d in r['dominios']),
        'max_no_aditividad_BRep_mm3':max(abs(d['diferencia_particion_estratos_mm3']) for r in geometry['resultados'] for d in r['dominios'] if d['profundidad_prisma_mm']==2),
        'alcance':'Secciones medias de reserva normalY por profundidad; no area electrica activa ni maxima instantanea. Conservar volumen objetivo original para balance; los estratos no corrigen ni reemplazan ese volumen y no seleccionan fases del generador.'},
    'comparadores_tecnologia':{
        'Shikur_2019':'data/fabricacion/reserva-laterales-fusion.json#/alternativas_comerciales_exa/comparador_experimental_edm',
        'Kuo_2017':'data/fabricacion/reserva-laterales-fusion.json#/alternativas_comerciales_exa/comparador_edm_kuo_2017',
        'decision':'No adoptar como receta ni promediar los resultados: aleacion6061, geometria y regimenes diferentes. Shikur publica MRR volumetrica; Kuo MRR de masa en mg/min y Ra8.6..14.4um, superior al requisito1.6um. No interpretar mg/min como mm3/min ni el mejor Ra0.08um de catalogo de maquina como acabado de la pieza.'},
    'equilibrio':{'resultados':results,'centro_masa_CNC_mm':list(cg),'variacion_centroidal_acotada_mm':list(cg_shift),
        'cargas':'Peso0..200N con centroide acotado desde estadoCNC y retirada total. Perturbacion simultanea±100N en cada eje y momentos libres±1Nm, aplicada en ocho esquinas de caja de pieza: envolvente de admision de estudio para lavado/manipulacion, NO fuerza EDM medida ni deducida de ausencia de contacto.',
        'precarga':'Tres pares coaxiales5000N nominales; ±20% precarga,mu nominal0.15,minimo0.12. Solo friccion inferior; presion media limite80MPa. Misma geometria de contacto del cassette en las cuatro orientaciones.',
        'metodo':'Transformar gravedad maquina a ejes de pieza con R transpuesta; resolver Fz,Mx,My y distribucion de Fx,Fy,Mz por pseudoinversa. Casos extremos contienen cargas interiores por convexidad de conos de friccion y linealidad del equilibrio.',
        'alcance':'Equilibrio rigido de la pieza dentro del cassette y contactos nominales. No dimensiona cuna, puente, placa en voladizo, anclajes a mesa, electrodo, retencion del ram o deformacion descargada. Perturbaciones reales han de quedar dentro de envolvente.'},
    'secuencia':['Conservar cassette y sus contactos desde CNC; limpiar e inspeccionar antes de transferir.',
        'Fuera del tanque fijar cassette al bastidor en pose de dominio principal+Y y palpar referencias conservadas.',
        'Aproximar desde estacion20mm fuera de preforma, erosionar principal+Y y retirar completamente.',
        'Cambiar electrodo y pose fuera del tanque para superior+Y a45grados; palpar y repetir.',
        'Repetir principal-Y y superior-Y sin apoyar contra los laterales recien mecanizados. No girar con electrodo introducido.',
        'Limpiar y controlar planos, bordes, textura e integridad superficial antes de retirar aprietes.'],
    'tiempo':{'simbolo':'T_EDM_laterales','valor_s':None,
        'modelo':'Ver planificacion_temporal: residencia parametrica con Q netas, reserva EDM y trabajo de electrodos separados',
        'entradas_resueltas':'Cuatro dominios, volumen nominal de cada retirada, cuatro poses sin interferencia nominal, masas y contactos; la retirada adicional del cuerpo conductor se incluye una vez.',
        'dependencia_externa':'Seleccion de tecnologia para AlSi7MgCu0.5T5/cobre, area de descarga real, gap nominal0.01mm y reserva1um, desgaste y lavado: dividir V por fases y obtener Q por fase del generador o ensayo. Volumen nominal no acredita gap, Ra, tiempo ni capa afectada.',
        'comparador':'No se transfieren las tasas de6061 de reserva-laterales-fusion.json alT5 ni a un frente de389cm2; no se asigna cero al termino ni se suman volados de preparacion al CNC sin describir transferencia.'},
    'criterio_geometrico':'Los estados EDM son sustracciones ideales de planos y rebajesR6 asignados, mas interferencia de reserva del conductor contada una vez. No equivalen a simulacion de descarga ni garantizan perfil real. Destino de51caras unicas por lado (102relaciones cara-lateral, extremo compartido) en cobertura-adyacentes-laterales-fusion.json: conservadas, EDM existente/conformado o CUL-01.2, sin excepciones nominales sin asignar.'}
# Reparto contable de estudio; no selecciona fases del generador.
fine=sum(e['reserva_mm3'] for r in geometry['resultados'] for d in r['dominios']
    if d['dominio']=='principal_normal' and d['profundidad_prisma_mm']==2
    for e in d['estratos_reserva_normal'] if e['distancia_plano_mm'][1]<=.1)
fine+=sum(v['volumen_retirada_nominal_mm3'] for v in volumes if v['dominio']!='principal_normal')
fine+=sum(v['volumen_rebajes_R6_mm3'] for v in volumes)
coarse=removed-fine
assert 0<fine<removed and abs(coarse+fine-removed)<1e-8
events=[('transferencia inicial',1,15,'manipulacion'),
    ('instalar/retirar electrodo y aproximaciones externas',4,12,'operario y elevacion'),
    ('reorientar cassette fuera del tanque',3,10,'operario y elevacion'),
    ('palpar referencias',4,15,'EDM y operario'),
    ('llenar/vaciar cuba',8,10,'EDM'),('limpieza externa',4,5,'operario'),
    ('control final',1,30,'metrologia')]
aux=sum(n*t for _,n,t,_ in events)
assert aux==283
setup=90/20*60
out['planificacion_temporal']={
    'estado':'hipotesis_parametrica_no_tiempo_cualificado',
    'procedencia':'Volumen y estratos del JSON geometrico; reparto, auxiliares, preparacion y malla Q son hipotesis Sol, no mediciones.',
    'particion':{'V_fino_mm3':fine,'V_grueso_mm3':coarse,'umbral_normalY_mm':.1,
        'criterio':'Planos principales0..0.1mm finos, rincones y cuatro rebajesR6 completos finos incluidos accesos. R6 ya esta en volumen nominal de estados: no volver a sumar como acceso. Grueso por complemento del nominal, incluida no aditividad BRep. No son fases probadas ni avance del ram oblicuo; fino no garantiza Ra1.6um.'},
    'tasas':{'Qg_mm3_min':None,'Qf_mm3_min':None,
        'definicion':'Volumen por minuto efectivo neto de ciclo de erosion, incluidos saltos/lavado internos; no multiplicar otra vez por factor interno. Representativas de cada grupo; desglosar si cambian los regimenes.'},
    'eventos_auxiliares':[{'evento':e,'cantidad':n,'min_por_evento':t,'recurso':r} for e,n,t,r in events],
    'auxiliares_min':aux,
    'secuencia':'Transferir; por pose instalar, palpar, llenar, erosionar, vaciar, retirar y limpiar; reorientar entre poses; control final. Sin solapes.',
    'residencia':{'coef_Qg_h':coarse/60,'coef_Qf_h':fine/60,'constante_h':aux/60,
        'expresion_h':'coef_Qg_h/Qg + coef_Qf_h/Qf + constante_h',
        'limites':'Desde transferencia hasta control final, sin colas; electrodos terminados y preparacion previa disponibles; Q positivas en mm3/min.'},
    'ocupacion_EDM':'Reserva exclusiva durante toda residencia, incluso trabajo externo; mas preparacion amortizada. No son horas de generador activo.',
    'preparacion':{'min_lote':90,'piezas_lote':20,'amortizada_s_pieza':setup,
        'estado':'Hipotesis previa a transferencia; sin duplicar cambios/palpados por pieza.'},
    'electrodos':{'fabricacion_control_s_lote':None,'vida_piezas_por_juego':None,
        'recurso':'fabricacion y metrologia independientes de EDM',
        'criterio':'No cero. Excluir de residencia solo si preexistentes; amortizar por vida comprobada, no asumir20. Si no disponibles anadir espera. Reposiciones por desgaste no cuantificadas ni incluidas en cuatro cambios.'},
    'adiciones_condicionales':{'T_reposiciones_por_desgaste_s':None,'T_espera_electrodos_s':None,
        'expresion_residencia_completa_h':'T_base_h + T_reposiciones_por_desgaste_s/3600 + T_espera_electrodos_s/3600',
        'criterio':'T_base es la expresion parametrica y la malla de cuatro poses. Solo coincide con residencia completa sin colas si los cuatro electrodos estan disponibles y duran hasta concluir las pasadas. Las adiciones desconocidas no son cero; no se suman de nuevo cambios o esperas ya contenidos en otro termino.'},
    'sensibilidad':[{'Qg_mm3_min':qg,'Qf_mm3_min':qf,
        'erosion_s':60*(coarse/qg+fine/qf),
        'residencia_s':60*(coarse/qg+fine/qf+aux),
        'ocupacion_con_preparacion_s':60*(coarse/qg+fine/qf+aux)+setup}
        for qg,qf in itertools.product((10.,20.,30.),(2.,5.,10.))],
    'alcance_sensibilidad':'Malla arbitraria sin probabilidad ni garantia conservadora; no receta ni capacidad admitida.',
    'comparadores_V_sobre_Q':[{'estudio':name,'tasas_mm3_min':list(qs),
        'horas':[removed/q/60 for q in qs]} for name,qs in
        [('Shikur_2019',(78.971,94.643)),('Kuo_2017',(44/2.7,77/2.7))]],
    'conversion_Kuo':'44..77mg/min dividido por2.7mg/mm3 (6061=2.7g/cm3, Shikur tabla1); Ra8.6..14.4um. Shikur Ra0.251..0.322um. Comparadores separados, no intervalo real ni receta para AlSi7MgCu0.5T5.',
    'fuentes_comparadores':out['comparadores_tecnologia']}
(ROOT/'data/fabricacion/comprobacion-edm-laterales.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'retirada_total_mm3':removed,'poses':results},ensure_ascii=False,indent=2))
