"""Hipótesis logística aceptada para cuerpos finales; útil por validar."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    paths = [ROOT / 'data/cad/envolventes-productos.json',
             HERE / 'masa-ciguenal-nominal-revisada.json',
             HERE.parent / 'cadencia-objetivo.json']
    envelopes, mass, cadence = [json.loads(p.read_text(encoding='utf-8')) for p in paths]
    geometry = next(r for r in envelopes['productos']
                    if r['producto_seleccionado'] == 'Ciguenal v1')
    count = 12
    pattern = [1, 4, 3]
    reference_inside = [1126, 926, 842]
    occupied = [n * d for n, d in zip(
        pattern, geometry['envolvente_ejes_del_producto_mm'], strict=True)]
    base = [r for r in cadence['cadencias'] if r['escenario_calendario'] == 'BASE'
            and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    result = {
        'fecha': '2026-10-15', 'estado': 'hipotesis_preliminar_aceptada_por_usuario',
        'decision': 'Usuario: Sí, adoptar como hipótesis preliminar; 2026-10-15',
        'familia_y_estado': 'ciguenal_final_bueno',
        'hipotesis_propuesta': {'base_exterior_mm': [1200, 1000],
                                'piezas_por_bastidor': count, 'patron_xyz': pattern},
        'referencia_comercial_no_seleccionada': {
            'id': 'RL-20', 'modelo': 'CHEP EuroBin FLC 121098',
            'url': 'https://www.chep.com/files/download/combinepdf%20%281%29_0.pdf',
            'dimensiones_interiores_publicadas_mm': reference_inside,
            'tara_publicada_kg': 47.7, 'carga_maxima_publicada_kg': 900,
        },
        'cribado_cajas_sin_utiles': {
            'ocupacion_xyz_mm': occupied,
            'reservas_totales_referencia_por_eje_mm':
                [d - o for d, o in zip(reference_inside, occupied, strict=True)],
            'interior_bastidor_propio_validado': False,
        },
        'masa_neta_piezas_por_bastidor_kg': count * mass['masa_nominal_kg'],
        'tara_bastidor_propio_kg': None, 'masa_bruta_bastidor_kg': None,
        'altura_bastidor_propio_mm': None, 'carga_admisible_conjunto_kg': None,
        'huella_base_hipotetica_m2': 1200 * 1000 / 1e6,
        'cargas_completas_equivalentes_anuales': 300000 / count,
        'equivalentes_medios_sin_programa_diario': [{
            'espacio': r['espacio_id'], 'municipio_posible': r['municipio_posible'],
            'municipio_atribuido': r['municipio_atribuido'],
            'estado_fuente_local': r['estado_fuente_local'],
            'horas_nominales_existentes': r['horas_nominales'],
            'dias_apertura_nominal': r['dias_apertura_nominal'],
            'piezas_buenas_por_jornada_media':
                300000 / r['dias_apertura_nominal'],
            'cargas_equivalentes_por_jornada_media':
                300000 / count / r['dias_apertura_nominal'],
            'masa_neta_por_jornada_media_kg':
                300000 * mass['masa_nominal_kg'] / r['dias_apertura_nominal'],
            'cargas_equivalentes_por_hora_nominal':
                300000 / count / r['horas_nominales'],
        } for r in base],
        'limite': 'Patrón de cuerpos finales y referencia interior comercial sin útiles, '
                  'retención, apoyos, extracción o estabilidad validados. No certifica '
                  'capacidad del conjunto ni adopta la tara del catálogo para un bastidor '
                  'propio. Las cargas equivalentes no son parque de bastidores, '
                  'programa diario de expediciones, camiones o almacenamiento. '
                  'Los cocientes por jornada son medias anuales sin redondear a '
                  'bastidores completos; no fijan existencias ni actividad logística '
                  'durante el cierre productivo. Preformas excluidas.',
        'sha256_entradas': {p.relative_to(ROOT).as_posix():
                           hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / 'propuesta-embalaje-ciguenal.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
