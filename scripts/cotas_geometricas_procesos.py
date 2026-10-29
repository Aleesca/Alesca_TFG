"""Cotas analíticas y mediciones parciales obtenidas en Fusion el 2026-10-29.

Los resultados Fusion se registran como observaciones, no se recalculan aquí.
La ejecución de este script no reproduce los booleanos ni libera operaciones.
"""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/fabricacion/comprobacion-conductos-2026-10-29.json'
OUT = ROOT / 'data/fabricacion/soluciones-geometricas-procesos.json'
INPUTS = [SOURCE, ROOT / 'data/fabricacion/acceso-cajas-envolvente-2026-10-29.json',
          ROOT / 'results/definicion-piezas/radios-culata-fusion.json',
          ROOT / 'data/cad/estudio/ciguenal-estudio.step',
          ROOT / 'data/cad/estudio/culata-radios-estudio.step']
MEASURED_HASHES = [
    'af5d8f0ed9955660617fec4b24fb6551442551c2f283e19cec59e02ebc6737bc',
    'b42fac139dea12f860b08d365d38749d2a80ca68e260ba42635188443df832d4',
    '798842f7dc91f31e315efd9ec831ff7c318b712db4a488ee7311b2e59d152699',
    'ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44',
    'f27e9c1a7f9ff71c9576786eb16a03e1ad579efc6e4923dbced8007e79d77069',
]

# Índices de caras de los STEP temporales de la sesión, no tokens persistentes.
HITS = [
    [(18,1124.745),(19,53.379),(20,20.895),(21,8.604),(23,8.605),(103,7.962)],
    [(18,6.952),(19,6.952),(21,473.157),(22,20.895),(23,53.379),(95,6.381)],
    [(12,1122.261),(13,52.699),(14,20.895),(15,8.837),(17,8.833),(125,7.957)],
    [(12,6.833),(13,6.821),(15,359.351),(16,20.895),(17,52.699),(111,4.663)],
    [(6,978.845),(7,53.515),(8,20.895),(9,8.193),(11,8.193),(147,6.976)],
    [(6,6.774),(7,6.774),(9,419.612),(10,20.895),(11,53.515),(139,6.448)],
    [(0,1124.040),(1,52.699),(2,20.895),(3,8.833),(5,8.830),(163,7.909)],
    [(0,6.832),(1,6.828),(3,359.392),(4,20.895),(5,52.699),(155,4.666)],
]


def main():
    for path, expected in zip(INPUTS, MEASURED_HASHES, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Entrada modificada desde las mediciones Fusion: {path}')
    data = json.loads(SOURCE.read_text(encoding='utf-8-sig'))
    alpha = math.radians(0.1)
    tip = 2.525 / math.tan(math.radians(70))
    mouths = []
    for net in data['redes']:
        for m in net['bocas']['ensayos_previos']:
            d = math.dist(m['punto_mm'], m['nudo_mm'])
            length = d + 5 + 0.2 + tip
            radius = 2.525 + 0.05 + 0.10 + 2 * (length + 5) * math.sin(alpha / 2)
            # Sobre todo punto de la esfera, incluso su proyección inclinada.
            displacement = 0.05 + 0.10 + (d + 2.475) * math.sin(alpha)
            inner = 2.475 - displacement
            assert inner > 0 and d > inner and 5 - 0.2 - displacement > inner
            hits = HITS[len(mouths)]
            mouths.append({'red': net['red'], 'boca': m['boca'], 'punto_mm': m['punto_mm'],
                'nudo_mm': m['nudo_mm'], 'distancia_boca_nudo_mm': d,
                'fin_cilindrico_nominal_desde_boca_mm': d + 5,
                'punta_max_mm': tip, 'extremo_max_desde_boca_mm': length,
                'radio_cilindro_exterior_mm': radius,
                'radio_esfera_interior_garantizada_mm': inner,
                'caras_intersectadas': [{'indice': i, 'area_mm2': a,
                    'clasificacion': 'entrada exterior' if j == len(hits)-1 else
                    'cara cilíndrica o cónica de conducto aparente; clasificación provisional'}
                    for j, (i, a) in enumerate(hits)]})
    bynet = []
    for n in range(1,5):
        rr = min(m['radio_esfera_interior_garantizada_mm'] for m in mouths if m['red'] == n)
        bynet.append({'red':n, 'radio_esfera_comun_mm':rr, 'seccion_maxima_esfera_mm2':math.pi*rr**2})
    refs = [{'archivo': p.relative_to(ROOT).as_posix(), 'sha256_lectura': hashlib.sha256(p.read_bytes()).hexdigest()} for p in INPUTS]
    result = {
      'estado': 'parcial: comunicación geométrica acotada; conjunto de cajas y amarre sin verificación completa',
      'control_entradas': {'archivos':refs, 'limite':'Huellas de lectura actual; no certifican historial ni equivalencia STEP-F3D.'},
      'conductos': {
        'parametros': {'diametro_mm':[4.95,5.05], 'entrada_mm':0.05, 'recentrado_adicional_mm':0.10, 'direccion_grados':0.1, 'profundidad_mm':0.2, 'punta_grados':140},
        'longitud':'El diseño define el final cilíndrico 5 mm más allá del nudo y coordenadas absolutas desde superficie acabada; la punta máxima agrega Rmax/tan(70°). No es carrera desde superficie con sobremetal.',
        'metodo_fusion':'Cilindro temporal plano entre 5 mm antes de boca y extremo máximo; radio Rmax + entrada + recentrado + 2(L+5)sen(0,1°/2). Contiene conservadoramente toda la broca, inclusive punta y extremos inclinados. Intersección booleana con copia de cada cara finita del STEP abierto, 176 caras; índices válidos solo para esta importación. No se cuantificó error numérico. La última cara en cada lista corresponde a la zona exterior de entrada prevista; las demás son cilíndricas o cónicas y su clasificación como conducto es provisional, sin contraste topológico completo. No prueba pared mínima.',
        'volumen_step_cm3':3552.02949865006,
        'volumen_f3d_referencia_cm3':3552.0308532235135,
        'advertencia':'Diferencia de volúmenes STEP/F3D: 0,001355 cm³; no se ha contrastado equivalencia BRep. La clasificación corresponde al STEP, no transfiere índices.',
        'prueba_comunicacion':'Ambos ejes nominales pasan por el nudo. La esfera centrada allí de radio mínimo indicado cabe en cada cilindro real mínimo: se resta al radio 2,475 la traslación de entrada, recentrado y desplazamiento angular máximo hasta d+2,475. Su extensión axial cabe antes del final cilíndrico incluso con error de profundidad. Es una esfera común, no la envolvente exterior; sección indicada en un plano por su centro. No acredita caudal, desbarbado ni estanqueidad.',
        'bocas':mouths, 'comunicacion_por_red':bynet,
        'pendiente':'Confirmar equivalencia STEP-F3D, clasificación topológica de caras, estado previo real y amarres; comprobar desbarbado e inspección antes de liberar.'},
      'cajas': {
        'perfil_candidato': {'tipo':'Barra de mandrinar con cuchillas de forma rectificadas separadas, ajuste radial; diseño geométrico preliminar no construido ni cualificado',
          'cuerpo_diametro_mm':12, 'cuerpo_longitud_mm':100, 'cuello_diametro_mm':12,
          'filo_exterior_radio_mm':[0.074,0.078], 'filo_interior_radio_mm':[0.016,0.020],
          'alivio_radial_grados':7, 'alivio_axial_grados':7,
          'filo':'Dos cuchillas de forma con segmento de fondo perpendicular al eje y transiciones tangentes; R nominal exterior 0,076, interior 0,018. Extensión radial y fijación de cada cuchilla por definir. No se ha modelado la cuchilla ni su resistencia.',
          'adaptador_y_mango':'Sin dimensionar ni comprobar: el cilindro Ø12 no es el conjunto montado.',
          'calibracion':'Plano de referencia perpendicular al eje; ajustar diámetro exterior en anillo patrón y medir radios, fondo y llano con incertidumbre declarada.'},
        'cadena_radial': {'expresion':'(D exterior − D interior)/2 − R exterior − R interior − U',
          'diametro_exterior_objetivo_mm':'nominal +0,006 ±0,002', 'diametro_interior_objetivo_mm':'nominal ±0,004',
          'radios_max_mm':[0.078,0.020], 'banda_guarda_U_mm':0.010,
          'llano_menos_U_min_mm':(1.006-0.002-0.004)/2-0.078-0.020-0.010,
          'limite':'Objetivos propuestos de proceso; el diámetro interior, su tolerancia y U requieren aprobación de diseño y capacidad. No son medidas reales.'},
        'secuencia_candidata':'Abrir y desbastar pared y anillo dejando reserva radial y axial; acabar el diámetro interior y dejar material en ambos radios; acabar pared, fondo y R exterior con cuchilla de forma, y después R interior con cuchilla independiente sin recortar el llano; calibrar y medir. Las reservas y el camino de cada filo aún no están definidos.',
        'fusion': {'modelo':'STEP culata temporal, 817 caras', 'volumen_step_cm3':5335.835565519379, 'volumen_f3d_referencia_cm3':5335.771687254946,
          'ensayo':'Cilindro Ø12 desde 1 hasta 100 mm hacia fuera del fondo, sobre cada eje nominal; intersección booleana con pieza final.',
          'ejes': [{'eje':i,'volumen_interseccion_mm3':0.0} for i in range(1,9)],
          'limite':'Es envolvente de cuerpo coaxial y su traslación axial comprendida en ese cilindro. No incluye filo, portacuchilla, adaptador, husillo, útiles o material intermedio y no constituye modelo de conjunto montado ni barrido de corte.'},
        'pendiente':'Dimensionar extensión y sujeción del filo, adaptador, mango, estado intermedio y apoyos; modelar conjunto, barrer corte y comprobar las ocho cajas y amarre. Ensayar perfil, Ra, estabilidad, medición y rebaba en pieza.'}
    }
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    print('8 bocas, 4 cotas de comunicación, 8 cilindros de acceso registrados; diseño incompleto')


if __name__ == '__main__':
    main()
