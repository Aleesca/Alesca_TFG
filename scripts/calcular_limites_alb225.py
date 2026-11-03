"""Criba paramétrica del recorrido demostrado; no prescribe corte AlSi7Mg."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = ROOT/'data/fabricacion/recorrido-alb225-fusion.json'
data = json.loads(path.read_text(encoding='utf-8-sig'))
assert data['montaje_directo_hdc']['eleccion_axial']['salida_punta_mm'] == 70
assert data['definicion']['filas_z_mm'][-1] == 62.5
layers = data['definicion']['punta_abs_y_mm']
segments = [510]*23+[2.5]*22
assert 2*len(layers)*sum(segments) == data['calculo']['longitud_barrido_mm']


def duration(length, speed, acceleration):
    """Parada en ambos extremos, perfil triangular o trapezoidal, s/mm/s."""
    v = speed/60
    return length/v+v/acceleration if length >= v*v/acceleration else 2*math.sqrt(length/acceleration)


scenarios = []
# Valores elegidos para sensibilidad, no tomados de la tabla DLC.
for feed in (100, 300, 600):
    accel = 100  # mm/s² hipotéticos, parada exacta en cada segmento.
    normal = 300
    rapid = 3000
    cut = 2*len(layers)*sum(duration(s,feed,accel) for s in segments)
    axial = 2*sum(2*duration(200-y,normal,accel) for y in layers)
    returns = 6*duration(math.hypot(510,55),rapid,accel)
    ideal = 60*(data['calculo']['longitud_barrido_mm']/feed+data['calculo']['longitud_normal_mm']/normal+data['calculo']['longitud_retorno_exterior_mm']/rapid)
    assert cut+axial+returns >= ideal
    scenarios.append({'vf_barrido_mm_min':feed,'vf_normal_mm_min':normal,'retorno_mm_min':rapid,
                      'aceleracion_mm_s2':accel,'barrido_s':cut,'normal_s':axial,'retorno_s':returns,
                      'movimiento_s':cut+axial+returns,'incremento_sobre_L_v_s':cut+axial+returns-ideal})

# Viga circular IDEAL completa (sin canales): referencia optimista, no cota
# conservadora de la herramienta real. Módulo asumido, no certificado NS.
E = 600000  # N/mm²
I_neck = math.pi*4.8**4/64
I_shank = math.pi*6**4/64
compliance = (50**3/I_neck+(70**3-50**3)/I_shank)/(3*E)
data['criba_parametrica'] = {
    'script':'scripts/calcular_limites_alb225.py',
    'tiempos':{'escenarios':scenarios,'alcance':'Sensibilidad con velocidades hipoteticas; parada exacta en los 360 segmentos de barrido, 16 normales y 6 retornos. Excluye primera aproximacion desde cambio herramienta, ultimo escape a posicion segura, cambios de montaje, transferencia, control y preparacion. No es tiempo de CUL-01.3 ni avance autorizado para AlSi7Mg.'},
    'flexion':{'E_hipotesis_N_mm2':E,'diametro_cuello_mm':4.8,'longitud_cuello_modelo_mm':50,
        'diametro_mango_mm':6,'longitud_mango_libre_modelo_mm':20,'compliance_mm_N':compliance,
        'fuerza_para_10um_N':0.01/compliance,
        'modelo':'Carga transversal puntual en punta; delta/F=integral(s²/EI ds) desde0 hasta70. Empotramiento ideal en nariz. Se sustituye bola y transicion por cilindros llenos; ignora canales, flexibilidad de chuck y contacto. Solo referencia ideal optimista: no garantiza deformacion menor ni estabilidad dinamica. No deriva fuerza de corte ni error tras descarga.'},
    'condiciones_primarias_localizadas':{
        'url':'https://www.ns-tool.com/en/download/ebook/CATALOG_Vol21_2404/583/',
        'pagina':'E-121','variante':'ALB225-DLC 01-00668-25013',
        'materiales':['A2017','A5052','A7075'],'rpm_normal':5000,'vf_normal_mm_min':1500,
        'rpm_alta':10000,'vf_alta_mm_min':2000,'ap_mm':0.5,'ae_mm':1.8,
        'decision':'Consulta anterior de paginaDLC. Folleto oficial AluminiumVol2 pp34-35, catalogo da9454dbb6521a10e7091e0180b55b8904826032b900a445f3bbe253b5ff646c, contiene tabla conjunta ALB225/ALB225-DLC y corrige la atribucion exclusiva aDLC. Paso2.5 original excede1.8 de tabla. Nuevo escenario con paso1.8 y transferencia explicita a T5 en recorrido-alb225-paso-18-fusion.json.'},
    'amarre':'Sin fuerzas pico y contacto real no se cierran equilibrio, deslizamiento, separacion ni presion. No sustituir las hipotesis CUL-A por fuerzas deducidas de esta viga.'}
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'tiempos':scenarios,'compliance_mm_N':compliance,'F_10um_N':0.01/compliance},indent=2))
