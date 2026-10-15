"""Estima la masa de culata con el volumen Fusion y una densidad de referencia."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    source = HERE / 'culata-volumen-fusion.json'
    native = json.loads(source.read_text(encoding='utf-8'))
    assert native['fuente_volumen_adoptado'] == 'Fusion'
    assert native['lectura']['componente'] == 'Culata'
    assert native['lectura']['numero_cuerpos'] == 1 and native['lectura']['es_solido']
    assert sha(ROOT / 'data/cad/Culata.step') == native['importacion']['sha256_fuente']
    volume = native['volumen_adoptado_mm3']
    density = 2660
    mass = volume * density / 1e9
    result = {
        'producto': 'Culata',
        'estado': 'aproximacion_preliminar_aceptada_por_usuario',
        'decision': 'Usuario: Sí, adoptar 14,20 kg como aproximación preliminar; 2026-10-15',
        'material_base': 'AlSi7MgCu0.5 T5, fundida por gravedad',
        'volumen_fusion_mm3': volume,
        'densidad_referencia_kg_m3': density,
        'fuente_densidad': {
            'referencia': 'RC-31', 'fabricante': 'Raffmetal',
            'grado_ficha': 'EN AB/AC-45500, AlSi7Cu0,5Mg',
            'url': 'https://www.raffmetal.com/wp-content/uploads/sites/4/EN-45500-AlSi7Cu05Mg-1.pdf',
            'consulta': '2026-10-15',
            'localizador': 'p. 1, PHYSICAL PROPERTIES, SPECIFIC WEIGHT',
            'valor_publicado': 2.66, 'unidad_publicada': 'kg/dm3',
            'caracter': 'Propiedad aproximada; la ficha no identifica la condición T5 del caso.',
        },
        'formula': 'masa_kg = volumen_mm3 * densidad_kg_m3 / 1e9',
        'masa_nominal_calculada_kg': mass,
        'masa_para_presentacion_kg': round(mass, 2),
        'masa_adoptada_predimensionado_kg': mass,
        'masa_nominal_anual_producto_bueno_t': mass * 300000 / 1000,
        'trazabilidad': {
            'volumen': source.relative_to(ROOT).as_posix(),
            'sha256_volumen': sha(source), 'sha256_codigo': sha(Path(__file__)),
        },
        'limite': 'Aproximación preliminar aceptada para el cuerpo final. '
                  'La ficha de densidad no certifica la identidad exacta del '
                  'grado BMW ni su condición T5. No es masa medida, de preforma, '
                  'ensamblaje, carga máxima, compras o vehículos.',
    }
    (HERE / 'masa-culata-nominal.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
