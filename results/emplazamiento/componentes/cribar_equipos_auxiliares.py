"""Cribado preliminar con cuerpos finales; no selecciona equipos de proceso."""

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
    head = next(r for r in envelopes['productos'] if r['producto_seleccionado'] == 'Culata')
    crank = next(r for r in envelopes['productos'] if r['producto_seleccionado'] == 'Ciguenal v1')
    envelope = [1200, 550, 550]
    bodies = [head, crank]
    base = [r for r in cadence['cadencias'] if r['escenario_calendario'] == 'BASE'
            and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    # Reutiliza únicamente BASE y sus atribuciones municipales existentes.
    required_rates = [300000 / r['horas_nominales'] for r in base]
    result = {
        'fecha': '2026-10-15',
        'lavado': {
            'referencia': 'RC-26',
            'equipo': 'Ecoclean 179W KVI',
            'envolvente_publicada_pieza_mm': envelope,
            'huella_cuerpo_m2': 4240 * 2100 / 1e6,
            'conexion_publicada_kva': 140,
            'rendimiento_orientativo_publicado_piezas_h': 6,
            'cribado_cajas_finales': [{
                'producto': body['producto_seleccionado'],
                'caja_mm': body['envolvente_ejes_del_producto_mm'],
                'dentro_de_caja_publicada_sin_girar': all(
                    d <= limit for d, limit in zip(
                        body['envolvente_ejes_del_producto_mm'], envelope, strict=True)),
            } for body in bodies],
            'salida_buena_requerida_por_familia_h_min_max': [
                min(required_rates), max(required_rates)],
            'una_unidad_a_6_piezas_h_cubriria_objetivo': all(
                6 >= rate for rate in required_rates),
        },
        'induccion': {
            'referencia': 'RC-25', 'equipo': 'ALFING FLEX',
            'longitud_publicada_max_mm': 1500,
            'longitud_final_bajo_limite_publicado':
                crank['envolvente_ejes_del_producto_mm'][0] <= 1500,
            'ciclo_catalogo_s': 60,
            'tiempo_adoptado_por_pieza_s': None,
        },
        'producto_final_ciguenal': {
            'objetivo_anual_piezas_buenas': 300000,
            'masa_nominal_unitaria_kg': mass['masa_nominal_kg'],
            'masa_nominal_anual_t': mass['masa_nominal_kg'] * 300000 / 1000,
        },
        'limite': 'Cajas finales sin útiles, apoyos ni acceso validado; no prueba '
                  'procesabilidad. Sin ciclo por pieza de inducción ni capacidad real '
                  'de lavado. Toneladas de cuerpos buenos, no compras, expediciones '
                  'o carga de vehículos. No modifica calendarios ni libro.',
        'sha256_entradas': {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in paths},
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / 'cribado-equipos-auxiliares.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
