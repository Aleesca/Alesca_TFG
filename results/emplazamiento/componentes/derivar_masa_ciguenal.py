"""Deriva una hipótesis de masa final; no modifica el contrato ni certifica el CAD."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INPUT = HERE / 'volumen-cad-diagnostico-revisado.json'
OUTPUT = HERE / 'masa-ciguenal-nominal-revisada.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    if OUTPUT.exists():
        raise FileExistsError('Se conserva el resultado existente')
    diagnosis = json.loads(INPUT.read_text(encoding='utf-8'))
    body = next(row for row in diagnosis['resultados'] if row['producto'] == 'Ciguenal v1')
    assert body['numero_solidos'] == 1 and body['validez_estandar']
    assert body['fuente']['equivalencia_historica_solo_crlf_a_lf']
    assert sha(ROOT / body['fuente']['ruta']) == body['fuente']['sha256_fisico']
    assert all(mesh['malla_cubre_todas_caras'] and
               mesh['malla_cerrada_y_orientada_segun_auditoria']
               for mesh in body['triangulaciones'])
    volume = body['integracion_analitica_adaptativa'][-1]['volumen_mm3']
    assert volume > 0
    density = 7800  # Valor típico de RC-22; no densidad certificada de esta preforma.
    report = {
        'producto': 'Ciguenal v1', 'estado': 'hipotesis_nominal_para_predimensionado',
        'material_base': '42CrMo4 forjado, recibido +QT',
        'volumen_nominal_mm3': volume,
        'densidad_tipica_kg_m3': density,
        'fuente_densidad': {
            'referencia': 'RC-22',
            'url': 'https://steelnavigator.ovako.com/steel-grades/42crmo4/pdf?variantIDs=50',
            'revision': '2026-02-03', 'consulta': '2026-10-15',
            'localizador': 'p. 2, Other properties (typical values), Density',
        },
        'formula': 'masa_kg = volumen_mm3 * densidad_kg_m3 / 1e9',
        'masa_nominal_kg': volume * density / 1e9,
        'masa_para_presentacion_kg': round(volume * density / 1e9, 1),
        'validez_exacta': body['validez_exacta'],
        'trazabilidad': {
            'diagnostico': INPUT.relative_to(ROOT).as_posix(),
            'sha256_diagnostico': sha(INPUT),
            'sha256_codigo': sha(Path(__file__)),
            'STEP': body['fuente'],
        },
        'limite': 'Estimación nominal del cuerpo final, no masa del bruto, carga máxima '
                  'ni certificación. La estabilidad entre integración y mallas no es una '
                  'cota rigurosa del error. Densidad típica sin tolerancia de lote; no '
                  'modifica campos de masa/volumen del contrato o resultados históricos. '
                  'No valida por sí sola bastidores, amarre, robot o transporte.',
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'masa_nominal_presentacion_kg': report['masa_para_presentacion_kg'],
                      'estado': report['estado']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
