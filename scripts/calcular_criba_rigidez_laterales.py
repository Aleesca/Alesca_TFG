"""Rigidez ideal de ALB225 estándar en el HDC; criba, no receta de acabado."""
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
geometry_path=ROOT/'data/fabricacion/criba-rigidez-laterales-fusion.json'
geometry=json.loads(geometry_path.read_text(encoding='utf-8-sig')) if geometry_path.exists() else None
path=ROOT/'data/fabricacion/alternativa-alb225-estandar.json'
d={'evidencia_geometrica':'data/fabricacion/criba-rigidez-laterales-fusion.json',
   'estado_geometria':'disponible' if geometry else 'calculo_en_curso_sin_resultado_incorporado'}
finish=json.loads((ROOT/'data/fabricacion/acabado-alb225-fusion.json').read_text(encoding='utf-8-sig'))['criba_acabado']
old=finish['compliance_mm_N']
force100=finish['capas'][-1]['flexion_a_vf100_mm']/old
scenarios=[]
for reach in (20,30,40,50,60,70):
    insertion=80-reach
    # Sustituye perfil hasta15 por cilindroØ5; el resto porØ6.
    # Canales y transición: I efectiva0.5 como sensibilidad, no cota certificada.
    I5=math.pi*5**4/64;I6=math.pi*6**4/64
    compliance=(15**3/I5+(reach**3-15**3)/I6)/(3*600000*.5)
    scenarios.append({'salida_punta_mm':reach,'insercion_mm':insertion,
        'insercion_admisible_nominal':25<insertion<=68 and reach>15,
        'compliance_modelo_mm_N':compliance,
        'flexion_modelo_acabado_vf100_mm':force100*compliance,
        'vf_para_flexion5um_mm_min':100*(.005/(force100*compliance))**(1/.75),
        'dominios_libres_envolvente':[{'lado':r['lado'],'z_centros_mm':r['z_centros_mm'],
            'angulo_hacia_mas_z_grados':r['angulo_hacia_mas_z_grados']}
            for r in (geometry['resultados'] if geometry else []) if r['salida_punta_mm']==reach and r['envolvente_libre']]})
d['candidato_comercial']={
    'referencia':'NS TOOL ALB225 01-00638-25001, Tipo A',
    'fuente_catalogo_id':'da9454dbb6521a10e7091e0180b55b8904826032b900a445f3bbe253b5ff646c',
    'url':'https://go.ns-tool.com/l/135401/2023-12-25/6hpfkh',
    'pagina_pdf':18,'paginas_impresas':[34,35],
    'cotas_mm':{'R':2.5,'D':5,'longitud_corte':10,'mango':6,'longitud_total':80},
    'gamma_referencia_grados':12,
    'transicion_inferencia':'Incremento radial0.5; incluso tomando gamma como angulo total, transicion<=0.5/tan6=4.758mm tras longitud10. Envolvente funcionalØ5hasta15 es simplificacion para rigidez; para acceso mangoØ6 desde15 contiene transicion solo si tramo previo se modela ampliado. No seleccion por envolvente previa sin comprobar ese tramo.',
    'tabla_conjunta_estandar':{'n_normal_rpm':12000,'vf_normal_mm_min':3000,
        'n_alta_rpm':20000,'vf_alta_mm_min':5000,'ap_mm':.8,'ae_mm':1.8,
        'materiales':['A2017','A5052','A7075']},
    'transferencia':'Condiciones de catalogo no recomendacion para AlSi7MgCu0.5T5. Criba conserva n5000/vf100 del modelo anterior para aislar efecto de rigidez; no atribuir a NS.',
    'cuello25_alternativo':{'referencia':'01-00638-25011','longitud_corte_mm':3.5,
        'cuello_mm':25,'diametro_cuello_mm':4.8,'L_mm':80,'mango_mm':6,
        'condiciones':{'criterio':'Evaluar el inmediato superior como aproximacion solo si la tabla, familia y variable lo permiten; no es regla universal ni instruccion de adoptar condiciones automaticamente.',
            'cuello_real_mm':25,'cuello_fila_referencia_mm':50,
            'estado':'Referencia de estudio para alternativa no seleccionada; requiere justificar transferencia.',
            'procedencia':'Misma tabla conjunta NS, R2.5 cuello50. No trasladar la fila estandar sin cuello.',
            'n_rpm':5000,'vf_catalogo_mm_min':1500,'ap_mm':.5,'ae_mm':1.8,
            'alcance':'Misma familia y radio, con cuello mas largo como referencia de menor rigidez nominal. Esto no demuestra por si solo que todas sus condiciones sean conservadoras: transferencia a T5, cargas, flexion, contacto y regimen de corte se comprueban por separado. No convierte condiciones en garantia de acabado.'}}}
d['criba_resistente']={'script':'scripts/calcular_criba_rigidez_laterales.py','escenarios':scenarios,
    'hipotesis':'Empotramiento ideal nariz; E600GPa, Ief0.5, no rigidez HDC ni dinamica. F100 transferida modelo escalar de capa nominal final recta, no valida cargas para herramienta inclinada ni bordes.',
    'dictamen':'La mejora de rigidez exige simultaneamente acceso continuo del perfil comercial completo, amarre y cabezal. Un caso libre de envolvente funcional no selecciona la herramienta por si solo; una caja intersectada tampoco prueba colision exacta.'}
assert not geometry or len(geometry['resultados'])==240
assert all(math.isfinite(s['compliance_modelo_mm_N']) for s in scenarios)
path.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps(scenarios,ensure_ascii=False,indent=2))
