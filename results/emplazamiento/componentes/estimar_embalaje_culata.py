"""Patrón preliminar aceptado de culatas acabadas, pendiente de validación."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    paths = [ROOT / 'data/cad/envolventes-productos.json',
             HERE / 'masa-culata-nominal.json', HERE.parent / 'cadencia-objetivo.json']
    envelopes, mass, cadence = [json.loads(p.read_text(encoding='utf-8')) for p in paths]
    geometry = next(r for r in envelopes['productos'] if r['producto_seleccionado'] == 'Culata')
    assert mass['estado'] == 'aproximacion_preliminar_aceptada_por_usuario'
    piece_box = geometry['envolvente_ejes_del_producto_mm']
    orientation = [1, 0, 2]
    oriented = [piece_box[i] for i in orientation]
    pattern = [3, 1, 4]
    count = 12
    inside = [1126, 926, 842]
    occupied = [n * d for n, d in zip(pattern, oriented, strict=True)]
    base = [r for r in cadence['cadencias'] if r['escenario_calendario'] == 'BASE'
            and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    unit_mass = mass['masa_adoptada_predimensionado_kg']
    result = {
        'fecha': '2026-10-15', 'estado': 'hipotesis_preliminar_aceptada_por_usuario',
        'decision': 'Usuario: Sí, adoptar doce culatas por bastidor; 2026-10-15',
        'familia_y_estado': 'culata_final_buena',
        'hipotesis_propuesta': {
            'base_exterior_mm': [1200, 1000], 'piezas_por_bastidor': count,
            'piezas_por_nivel': 3, 'niveles': 4, 'patron_xyz': pattern,
            'permutacion_ejes_pieza': orientation,
            'envolvente_pieza_orientada_mm': oriented,
        },
        'referencia_comercial_no_seleccionada': {
            'id': 'RL-20', 'modelo': 'CHEP EuroBin FLC 121098',
            'dimensiones_interiores_publicadas_mm': inside,
        },
        'cribado_cajas_sin_utiles': {
            'ocupacion_xyz_mm': occupied,
            'reservas_totales_referencia_por_eje_mm':
                [d - o for d, o in zip(inside, occupied, strict=True)],
            'interior_bastidor_propio_validado': False,
        },
        'masa_neta_por_nivel_kg': 3 * unit_mass,
        'masa_neta_piezas_por_bastidor_kg': count * unit_mass,
        'tara_bastidor_propio_kg': None, 'masa_bruta_bastidor_kg': None,
        'altura_bastidor_propio_mm': None, 'carga_admisible_conjunto_kg': None,
        'apilado_bastidores_validado': False, 'huella_base_hipotetica_m2': 1.2,
        'cargas_completas_equivalentes_anuales': 300000 / count,
        'equivalentes_medios_sin_programa_diario': [{
            'espacio': r['espacio_id'], 'municipio_posible': r['municipio_posible'],
            'municipio_atribuido': r['municipio_atribuido'],
            'estado_fuente_local': r['estado_fuente_local'],
            'dias_apertura_nominal': r['dias_apertura_nominal'],
            'cargas_equivalentes_por_jornada_media':
                300000 / count / r['dias_apertura_nominal'],
            'masa_neta_por_jornada_media_kg':
                300000 * unit_mass / r['dias_apertura_nominal'],
        } for r in base],
        'limite': 'Hipótesis preliminar aceptada para cuerpos finales, sin útiles, retención, protección, '
                  'acceso ni extracción validados. Reservas geométricas totales de '
                  'la referencia comercial, no holguras por pieza. Sin tara, altura, '
                  'carga admisible o apilabilidad del conjunto. Las medias anuales '
                  'no fijan expediciones, parque, existencias o camiones; preformas excluidas.',
        'sha256_entradas': {p.relative_to(ROOT).as_posix():
                           hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / 'propuesta-embalaje-culata.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
