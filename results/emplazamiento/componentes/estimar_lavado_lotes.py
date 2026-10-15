"""Hipótesis aceptada: cálculo condicionado de lavado del cigüeñal por lotes."""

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
    count = 6
    interval_s = 240
    pattern = [1, 3, 2]
    batch_box = [800, 600, 560]
    occupied = [d * n for d, n in zip(
        geometry['envolvente_ejes_del_producto_mm'], pattern, strict=True)]
    base = [r for r in cadence['cadencias'] if r['escenario_calendario'] == 'BASE'
            and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    theoretical_rate = count * 3600 / interval_s
    result = {
        'estado': 'hipotesis_preliminar_aceptada_por_usuario',
        'decision': 'Respuesta del usuario: Sí, como hipótesis preliminar; 2026-10-15',
        'fecha': '2026-10-15', 'familia': 'ciguenal',
        'referencia': {'id': 'RC-27',
                       'url': 'https://www.lpw-reinigungssysteme.de/data/uploads/downloads/'
                              'LPW-More-than-Cleaning.en.pdf',
                       'localizador': 'pp. impresas 18–19; PDF página 10',
                       'camaras_tratamiento': 3,
                       'masa_aproximada_lote_del_caso_kg': 250,
                       'carga_admisible_publicada_kg': None,
                       'intervalo_salida_documentado_s': None},
        'hipotesis_base_preliminar': {'piezas_por_lote': count,
                                'intervalo_salida_lotes_s': interval_s,
                                'carga_y_descarga': 'automatizadas',
                                'salida': 'lote lavado y seco, con manipulación incluida',
                                'visitas_lavado_final_por_pieza': 1,
                                'lineas_dedicadas': 1},
        'cribado_geometrico': {'patron_xyz': pattern, 'caja_lote_mm': batch_box,
                              'ocupacion_sin_holguras_mm': occupied,
                              'espacio_total_restante_por_eje_mm':
                                  [b - o for b, o in zip(batch_box, occupied, strict=True)],
                              'utiles_separaciones_y_drenaje_validados': False},
        'masa_neta_lote_kg': count * mass['masa_nominal_kg'],
        'masa_bruta_lote_kg': None,
        'salida_ideal_condicionada_piezas_h': theoretical_rate,
        'equivalente_s_por_pieza': interval_s / count,
        'lotes_completos_equivalentes_objetivo_anual': 300000 / count,
        'horas_equivalentes_de_salida_al_intervalo_base':
            300000 / count * interval_s / 3600,
        'carga_objetivo_base': [{
            'espacio': r['espacio_id'], 'municipio_posible': r['municipio_posible'],
            'municipio_atribuido': r['municipio_atribuido'],
            'estado_fuente_local': r['estado_fuente_local'],
            'horas_nominales_existentes': r['horas_nominales'],
            'salida_buena_objetivo_piezas_h': 300000 / r['horas_nominales'],
            'fraccion_minima_salida_ideal_convertida_en_buenas':
                300000 / r['horas_nominales'] / theoretical_rate,
        } for r in base],
        'oee_adoptado': None, 'cantidad_definitiva_maquinas': None,
        'limite': 'Hipótesis preliminar aceptada, pendiente de validación técnica. '
                  'El caso LPW es de ejes/engranajes de transmisión, '
                  'sin validación del cigüeñal, útil, limpieza, takt o carga admisible. '
                  'La fracción calculada es una condición de salida neta sobre toda '
                  'la apertura nominal, no un OEE elegido ni evidencia de capacidad. '
                  'No cubre prelavados previos a inducción ni lavados adicionales.',
        'sha256_entradas': {p.relative_to(ROOT).as_posix():
                           hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / 'propuesta-lavado-lotes.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
