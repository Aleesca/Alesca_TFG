"""Equilibrio rígido y capacidad del útil lateral frente a cargas de estudio."""
import itertools
import json
import math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'data/fabricacion/amarre-laterales-fusion.json'
data=json.loads(path.read_text(encoding='utf-8-sig'))
points=np.array([[-550,-80],[-80,-80],[-350,80]],dtype=float)
origin=np.array([-330.,0.,0.])
p=points-origin[:2]
vertical=np.array([np.ones(3),p[:,1],-p[:,0]])
horizontal=np.zeros((3,6))
for i,(x,y) in enumerate(p):
    horizontal[0,2*i]=1
    horizontal[1,2*i+1]=1
    horizontal[2,2*i]=-y
    horizontal[2,2*i+1]=x
inverse=np.linalg.pinv(horizontal)
cases=[]
# Envolvente conservadora de las hipótesis vigentes, ya mayoradas por2.
# Componentes X/Z de1000 simultáneas contienen cualquier dirección en plano.
for xyz in itertools.product((-562.5,-47.5),(-92.,92.),(5.,65.)):
    position=np.array(xyz)-origin
    for signs in itertools.product((-1,1),repeat=6):
        f=np.array(signs[:3])*np.array([1000.,600.,1000.])
        m=np.cross(position,f)+np.array(signs[3:])*50000
        # Mesa horizontal, giro B sobre Z local: gravedad conserva -Z.
        # Caja global contiene CG: momentos de peso acotados en X/Y.
        for axis in (2,):
            for weight in (0.,200.):
                g=np.zeros(3);g[axis]=-weight
                total=f+g
                for sx,sy in itertools.product((-1,1),repeat=2):
                    moment_g=np.array([sx*145*weight,sy*286*weight,0.])
                    nc=np.linalg.solve(vertical,-np.array([f[2],m[0],m[1]]))
                    ng=np.linalg.solve(vertical,-np.array([g[2],moment_g[0],moment_g[1]]))
                    tc=(inverse@(-np.array([f[0],f[1],m[2]]))).reshape(3,2)
                    tg=(inverse@(-np.array([g[0],g[1],moment_g[2]]))).reshape(3,2)
                    assert np.max(abs(vertical@(nc+ng)+np.array([total[2],m[0]+moment_g[0],m[1]+moment_g[1]])))<1e-6
                    assert np.max(abs(horizontal@(tc+tg).ravel()+np.array([total[0],total[1],m[2]+moment_g[2]])))<1e-6
                    cases.append((nc,ng,tc,tg))
area=math.pi*6**2
nc,ng,tc,tg=[np.array(v) for v in zip(*cases)]


def check(preload, factor):
    low=.8*preload;high=1.2*preload
    perturb=nc*factor+ng
    reactions=low+perturb
    minimum=float(reactions.min())
    maximum=float((high+perturb).max())
    use=float(np.max(np.linalg.norm(tc*factor+tg,axis=2)/(.12*reactions))) if minimum>0 else None
    pressure=max(maximum,high)/area
    return {'precarga_nominal_por_apriete_N':preload,'factor_carga_corte':factor,
        'reaccion_min_N':minimum,'reaccion_max_N':maximum,'presion_max_MPa':pressure,
        'utilizacion_friccion_max':use,'cumple':minimum>0 and pressure<=80 and use is not None and use<=1}


results=[]
for preload in (2500,4000,5000,6000,7500):
    # ±20% de precarga y fricción; se usa solo fricción inferior.
    result=check(preload,1)
    lo,hi=0.,1.
    if check(preload,0)['cumple']:
        for _ in range(45):
            mid=(lo+hi)/2
            if check(preload,mid)['cumple']:lo=mid
            else:hi=mid
    result['factor_max_acreditado_por_distribucion']=lo
    results.append(result)
selected_factor=math.floor(results[2]['factor_max_acreditado_por_distribucion']*10)/10
selected=check(5000,selected_factor)
assert selected['cumple']
radius=math.hypot(345,110)
assert 2*radius<810 and 185<870
assert 400-2.5>radius
data['transferencia']={
    'eje_local_mm':[-325,0,0],'rotacion_grados':180,
    'radio_envolvente_mm':radius,'altura_util_mm':185,
    'estacionamiento_punta_y_mm':400,'holgura_min_esfera_en_giro_mm':400-2.5-radius,
    'procedimiento':[
        'Tras planeado basal, limpiar base y apoyar en tres A. Mantener los cierres superiores brutos para este submontaje de desbaste.',
        'Apretar progresivamente tres pistones coaxiales a5000N nominales y controlar asiento. Palpar origen/orientacion sobre referencias del estado previo y registrar transformacion pieza-util; no deducir posicion XY solo de los apoyos.',
        'Desbastar primer lateral con el recorrido parcial. Retirar normal hasta punta y400; conservar todos los aprietes.',
        'Girar180 grados B alrededor de Z local, manteniendo mesa horizontal y A fijo. El eje pasa por(-325,0). No liberar pieza ni apoyar sobre el lateral desbastado.',
        'Aplicar transformacion rigida x_nuevo=-650-x,y_nuevo=-y,z_nuevo=z; verificar por palpado de referencias conservadas sin reajustar contra las crestas. Ejecutar lado opuesto.',
        'Retirar normal, estacionar y descargar despues de ambos laterales. Los cierres superiores se terminan en su montaje propio posterior; este orden es alternativa de estudio, no sustitucion automatica de la ruta completa.'],
    'demostracion':'Caja de util690x220 y pieza contenida en cilindro vertical de radio indicado. La esfera estacionada y el conjunto hacia gauge quedan fuera del cilindro para todo angulo: holgura analitica positiva, sin muestreo angular. Mantiene contactos durante ambos barridos porque apoyos z0 y aprietes z83.559 no son cortados por capsulas entre z5 y65.',
    'maquina_comparadora':{'modelo':'HELLER HF5500 FLEX table loading HSK-A63',
        'url':'https://www.heller.biz/en/machines-and-solutions/5-axis-machining-centres-hf',
        'fecha_consulta':'2026-11-02','recorridos_mm':[900,950,930],
        'plato_diametro_mm':810,'envolvente_pieza_diametro_altura_mm':[900,870],
        'carga_kg':750,'giro_B_grados':360,
        'criba':'HSK-A63, husillo horizontal y B continuo constan en ficha oficial; caja de util cabe en plato y envolvente publicados. Configuracion FLEX, no APC de diametro720. No acredita frente de cabezal ni anclajes; se elige para la alternativa de submontaje, sin cambiar otras operaciones.'},
    'limite':'Giro geometrico del util/pieza y herramienta hasta gauge. No es simulacion de toda la maquina ni prueba de rigidez/anclaje del bastidor; estacionamiento real requiere limite de recorrido y cabezal compatibles.'}
data['equilibrio']={'script':'scripts/calcular_amarre_laterales.py','casos':len(cases),
    'cargas':'Fx=±1000,Fy=±600,Fz=±1000N simultaneas y Mx/My/Mz=±50Nm en esquinas del dominio; hipotesis mayoradas de estudio, no fuerza de corte calculada. Peso0..200N en -Z y momentos independientes ±145*W/±286*W en X/Y cubren CG dentro de caja global respecto origen(-330,0,0). Base horizontal y giro B sobre Z local sin bascular A; no cubre mesa inclinada.',
    'metodo':'Tres reacciones A por equilibrio Fz,Mx,My. Distribucion de rozamiento inferior por pseudoinversa Fx,Fy,Mz; basta encontrar esta solucion dentro de cada cono para acreditar equilibrio rigido. Se omite rozamiento superior favorable. Precarga y mu con variacion20%; mu nominal0.15, minimo0.12. Presion media sobre discos, limite80MPa de estudio.',
    'resultados':results,'eleccion':selected,
    'limite_carga_elegido':{'Fx_N':1000*selected_factor,'Fy_N':600*selected_factor,'Fz_N':1000*selected_factor,'momento_libre_por_eje_Nm':50*selected_factor,
        'interpretacion':'Envolvente simultanea, con peso sin reducir. Limite de aceptacion para posterior calculo de fuerza de corte, no estimacion de fuerza real. No procede multiplicar de nuevo por2: la envolvente base ya estaba mayorada.'},
    'limites':'Capacidad estatica frente a envolvente de estudio; no acredita fuerzas reales, resistencia de puente/pistones/anclajes, presion local maxima ni deformacion de pieza y herramienta. Las caras superiores de la preforma son contactos de fundicion ideales: comprobar asiento real antes de uso.'}
path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps({'resultados':results,'eleccion':selected,'limite':data['equilibrio']['limite_carga_elegido']},indent=2))
