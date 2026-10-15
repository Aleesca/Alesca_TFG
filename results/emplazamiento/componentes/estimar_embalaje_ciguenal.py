"""Propuesta logística de cuerpos finales; sin selección o validación del útil."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / 'results/emplazamiento/2026-10-13-recogida-continuacion'


def main():
    paths = [OLD / 'ciguenal-geometria.json', HERE / 'masa-ciguenal-nominal-revisada.json',
             OLD / 'cadencia_objetivo.json']
    geometry, mass, cadence = [json.loads(p.read_text(encoding='utf-8')) for p in paths]
    count = 12
    pattern = [1, 4, 3]
    reference_inside = [1126, 926, 842]
    occupied = [n * d for n, d in zip(
        pattern, geometry['envolvente_ejes_del_producto_mm'], strict=True)]
    base = [r for r in cadence['cadencias'] if r['escenario_calendario'] == 'BASE'
            and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    result = {
        'fecha': '2026-10-15', 'estado': 'propuesta_pendiente_de_decision_autoral',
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
            'cargas_equivalentes_por_hora_nominal':
                300000 / count / r['horas_nominales'],
        } for r in base],
        'limite': 'Patrón de cuerpos finales y referencia interior comercial sin útiles, '
                  'retención, apoyos, extracción o estabilidad validados. No certifica '
                  'capacidad del conjunto ni adopta la tara del catálogo para un bastidor '
                  'propio. Las cargas equivalentes no son parque de bastidores, '
                  'expediciones diarias, camiones o almacenamiento. Preformas excluidas.',
        'sha256_entradas': {p.relative_to(ROOT).as_posix():
                           hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / 'propuesta-embalaje-ciguenal.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
