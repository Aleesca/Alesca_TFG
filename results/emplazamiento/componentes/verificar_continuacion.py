"""Verifica las entradas y derivaciones vigentes del predimensionado."""
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def main():
    expected = {
        'data/emplazamiento/entradas-ahp.xlsx': '79dd2745f8969fbceee33c2fd88c405694787004ed358144acc20bc5e767f843',
    }
    for name, digest in expected.items():
        assert sha(ROOT / name) == digest, name
    envelopes_path = ROOT / 'data/cad/envolventes-productos.json'
    envelopes = json.loads(envelopes_path.read_text(encoding='utf-8'))
    assert len(envelopes['productos']) == 2
    for body in envelopes['productos']:
        trace = body['trazabilidad']
        assert sha(ROOT / trace['entrada']) == trace['sha256_entrada']
        original = subprocess.check_output(['git', 'cat-file', 'blob', trace['medicion_git']], cwd=ROOT)
        assert hashlib.sha256(original).hexdigest() == trace['sha256_medicion_git']
        assert body['envolvente_ejes_del_producto_mm'] == json.loads(original)['envolvente_ejes_del_producto_mm']
    cadence_path = HERE.parent / 'cadencia-objetivo.json'
    cadence = json.loads(cadence_path.read_text(encoding='utf-8'))
    trace = cadence['trazabilidad']
    assert sha(ROOT / trace['entrada']) == trace['sha256_entrada']
    assert sha(ROOT / 'scripts/calcular_cadencia_objetivo.py') == trace['sha256_codigo']
    assert sha(ROOT / 'scripts/calcular_calendario_emplazamiento.py') == trace['sha256_calendario']
    # Objeto de la referencia anterior, accesible también tras confirmar su retirada.
    previous = json.loads(subprocess.check_output([
        'git', 'cat-file', 'blob', 'd6c66dd4123887ddfcce3794a93b25b20990ec84'
    ], cwd=ROOT))
    # La salida vigente debe reproducir exactamente las seis atribuciones y
    # calendarios configurados; la referencia anterior sirve solo para contrastar
    # los municipios que siguen presentes y conservan las mismas horas nominales.
    sys.path.insert(0, str(ROOT / 'scripts'))
    from calcular_cadencia_objetivo import derivar
    calendar_config = json.loads((ROOT / trace['entrada']).read_text(encoding='utf-8'))
    current_base = [r for r in cadence['cadencias']
                   if r['escenario_calendario'] == 'BASE'
                   and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000]
    assert len(current_base) == 6
    assert len({r['espacio_id'] for r in current_base}) == 6
    assert cadence['cadencias'] == derivar(calendar_config)['cadencias']
    assert all(r['dias_apertura_nominal'] * 24 == r['horas_nominales']
               for r in current_base)
    previous_base = {(r['municipio_posible'], r['horas_nominales']): r
                     for r in previous['cadencias']
                     if r['escenario_calendario'] == 'BASE'
                     and r['piezas_buenas_objetivo_anuales_por_familia'] == 300000}
    historical_matches = 0
    for current in current_base:
        original = previous_base.get((current['municipio_posible'], current['horas_nominales']))
        if original:
            assert current['segundos_entre_piezas_buenas_objetivo'] == original[
                'segundos_entre_piezas_buenas_objetivo']
            historical_matches += 1
    assert historical_matches >= 3
    diagnostics = read('volumen-cad-diagnostico-revisado.json')
    assert sha(HERE / 'diagnosticar_volumen_cad.py') == diagnostics['sha256_codigo']
    for body in diagnostics['resultados']:
        source = ROOT / body['fuente']['ruta']
        assert sha(source) == body['fuente']['sha256_fisico']
        assert body['fuente']['equivalencia_historica_solo_crlf_a_lf']
        assert body['masa_kg'] is None and body['volumen_para_contrato_original'] is None
    crank = next(r for r in diagnostics['resultados'] if r['producto'] == 'Ciguenal v1')
    head = next(r for r in diagnostics['resultados'] if r['producto'] == 'Culata')
    assert crank['validez_estandar'] and not crank['validez_exacta']
    assert all(m['malla_cerrada_y_orientada_segun_auditoria'] for m in crank['triangulaciones'])
    assert all(m['volumen_malla_completa_mm3'] is None for m in head['triangulaciones'])
    mass = read('masa-ciguenal-nominal-revisada.json')
    assert mass['trazabilidad']['sha256_diagnostico'] == sha(HERE / 'volumen-cad-diagnostico-revisado.json')
    assert mass['trazabilidad']['sha256_codigo'] == sha(HERE / 'derivar_masa_ciguenal.py')
    independent_mass = crank['integracion_analitica_adaptativa'][-1]['volumen_mm3'] * 7800 / 1e9
    assert abs(mass['masa_nominal_kg'] - independent_mass) < 1e-10
    assert mass['masa_para_presentacion_kg'] == 27.7
    native = read('culata-volumen-fusion.json')
    assert native['lectura']['componente'] == 'Culata'
    assert native['lectura']['numero_cuerpos'] == 1 and native['lectura']['es_solido']
    assert native['importacion']['fuente_conservada'] and not native['importacion']['guardado']
    assert native['importacion']['sha256_fuente'] == head['fuente']['sha256_fisico']
    assert native['masa_kg'] is None and native['densidad_adoptada_kg_m3'] is None
    for name, digest in native['trazabilidad'].items():
        assert sha(HERE / name) == digest, name
    assert read('volumen-cad-diagnostico.json')['sha256_codigo'] == sha(HERE / 'diagnosticar_volumen_cad_ejecucion_inicial.py')
    assert read('masa-ciguenal-nominal.json')['trazabilidad']['sha256_codigo'] == sha(HERE / 'derivar_masa_ciguenal_ejecucion_inicial.py')
    fine = next(r for r in native['lectura']['mediciones'] if r['precision_solicitada'] == 'VeryHigh')
    assert abs(fine['volumen_cm3'] * 1000 - fine['volumen_mm3']) < 1e-8
    assert native['volumen_adoptado_mm3'] == fine['volumen_mm3']
    assert native['fuente_volumen_adoptado'] == 'Fusion'
    head_mass = read('masa-culata-nominal.json')
    assert head_mass['estado'] == 'aproximacion_preliminar_aceptada_por_usuario'
    assert head_mass['trazabilidad']['sha256_volumen'] == sha(HERE / 'culata-volumen-fusion.json')
    assert head_mass['trazabilidad']['sha256_codigo'] == sha(HERE / 'derivar_masa_culata.py')
    assert head_mass['volumen_fusion_mm3'] == fine['volumen_mm3']
    assert head_mass['densidad_referencia_kg_m3'] == head_mass['fuente_densidad']['valor_publicado'] * 1000
    expected_head_mass = fine['volumen_cm3'] * 2.66 / 1000
    assert abs(head_mass['masa_adoptada_predimensionado_kg'] - expected_head_mass) < 1e-10
    assert head_mass['masa_para_presentacion_kg'] == 14.2
    assert abs(head_mass['masa_nominal_anual_producto_bueno_t'] - expected_head_mass * 300) < 1e-9
    screening = read('cribado-equipos-auxiliares.json')
    assert screening['sha256_codigo'] == sha(HERE / 'cribar_equipos_auxiliares.py')
    for name, digest in screening['sha256_entradas'].items():
        assert sha(ROOT / name) == digest, name
    assert all(r['dentro_de_caja_publicada_sin_girar']
               for r in screening['lavado']['cribado_cajas_finales'])
    assert abs(screening['lavado']['huella_cuerpo_m2'] - 8.904) < 1e-10
    assert not screening['lavado']['una_unidad_a_6_piezas_h_cubriria_objetivo']
    assert screening['induccion']['tiempo_adoptado_por_pieza_s'] is None
    assert abs(screening['producto_final_ciguenal']['masa_nominal_anual_t']
               - independent_mass * 300) < 1e-8
    washing = read('propuesta-lavado-lotes.json')
    assert washing['sha256_codigo'] == sha(HERE / 'estimar_lavado_lotes.py')
    for name, digest in washing['sha256_entradas'].items():
        assert sha(ROOT / name) == digest, name
    assert washing['estado'] == 'hipotesis_preliminar_aceptada_por_usuario'
    hypothesis = washing['hipotesis_base_preliminar']
    assert hypothesis['piezas_por_lote'] == 6
    assert hypothesis['intervalo_salida_lotes_s'] == 240
    assert hypothesis['lineas_dedicadas'] == 1
    assert hypothesis['visitas_lavado_final_por_pieza'] == 1
    assert washing['salida_ideal_condicionada_piezas_h'] == 90
    assert abs(washing['masa_neta_lote_kg'] - 6 * independent_mass) < 1e-10
    assert washing['lotes_completos_equivalentes_objetivo_anual'] == 50000
    assert abs(washing['horas_equivalentes_de_salida_al_intervalo_base']
               - 10000 / 3) < 1e-9
    assert washing['referencia']['carga_admisible_publicada_kg'] is None
    assert washing['referencia']['intervalo_salida_documentado_s'] is None
    assert washing['oee_adoptado'] is None
    assert washing['cantidad_definitiva_maquinas'] is None
    assert all(0.58 < r['fraccion_minima_salida_ideal_convertida_en_buenas'] < 0.60
               for r in washing['carga_objetivo_base'])
    packing = read('propuesta-embalaje-ciguenal.json')
    assert packing['sha256_codigo'] == sha(HERE / 'estimar_embalaje_ciguenal.py')
    for name, digest in packing['sha256_entradas'].items():
        assert sha(ROOT / name) == digest, name
    assert packing['estado'] == 'hipotesis_preliminar_aceptada_por_usuario'
    assert packing['hipotesis_propuesta']['piezas_por_bastidor'] == 12
    assert packing['cargas_completas_equivalentes_anuales'] == 25000
    assert abs(packing['masa_neta_piezas_por_bastidor_kg'] - 12 * independent_mass) < 1e-10
    assert packing['huella_base_hipotetica_m2'] == 1.2
    assert packing['carga_admisible_conjunto_kg'] is None
    assert packing['masa_bruta_bastidor_kg'] is None
    for row in packing['equivalentes_medios_sin_programa_diario']:
        days = row['dias_apertura_nominal']
        assert abs(row['cargas_equivalentes_por_jornada_media'] * days - 25000) < 1e-8
        assert abs(row['piezas_buenas_por_jornada_media'] * days - 300000) < 1e-8
        assert abs(row['masa_neta_por_jornada_media_kg'] * days
                   - independent_mass * 300000) < 1e-6
    head_packing = read('propuesta-embalaje-culata.json')
    assert head_packing['estado'] == 'hipotesis_preliminar_aceptada_por_usuario'
    assert head_packing['sha256_codigo'] == sha(HERE / 'estimar_embalaje_culata.py')
    for name, digest in head_packing['sha256_entradas'].items():
        assert sha(ROOT / name) == digest, name
    head_pattern = head_packing['hipotesis_propuesta']
    assert head_pattern['piezas_por_bastidor'] == head_pattern['piezas_por_nivel'] * head_pattern['niveles'] == 12
    assert head_pattern['permutacion_ejes_pieza'] == [1, 0, 2]
    assert head_pattern['patron_xyz'] == [3, 1, 4]
    for computed, expected_box in zip(head_packing['cribado_cajas_sin_utiles']['ocupacion_xyz_mm'],
                                     [810, 566.9, 4 * 80.55914637242721], strict=True):
        assert abs(computed - expected_box) < 1e-5
    assert abs(head_packing['masa_neta_piezas_por_bastidor_kg'] - 12 * expected_head_mass) < 1e-10
    assert abs(head_packing['masa_neta_por_nivel_kg'] - 3 * expected_head_mass) < 1e-10
    assert head_packing['cargas_completas_equivalentes_anuales'] == 25000
    assert head_packing['masa_bruta_bastidor_kg'] is None
    assert head_packing['carga_admisible_conjunto_kg'] is None
    assert not head_packing['apilado_bastidores_validado']
    assert not head_packing['cribado_cajas_sin_utiles']['interior_bastidor_propio_validado']
    for row in head_packing['equivalentes_medios_sin_programa_diario']:
        days = row['dias_apertura_nominal']
        assert abs(row['cargas_equivalentes_por_jornada_media'] * days - 25000) < 1e-8
        assert abs(row['masa_neta_por_jornada_media_kg'] * days - expected_head_mass * 300000) < 1e-6
    with (ROOT / 'data/emplazamiento/recogida-datos-emplazamiento-lagunas.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 1702
    quality = [r for r in rows if r['clave'] == 'control en línea y laboratorio por familia']
    assert len(quality) == 1
    assert quality[0]['estado'] == 'organizacion_control_confirmada_programa_pendiente'
    packaging = next(r for r in rows if r['clave'] == 'soportes/embalaje, tara, carga, piezas y apilabilidad')
    assert packaging['estado'] == 'patrones_finales_aceptados_validacion_pendiente'
    assert len({tuple(r[k] for k in ['hoja', 'fila', 'clave', 'escenario', 'espacio']) for r in rows}) == len(rows)
    book = load_workbook(ROOT / 'data/emplazamiento/entradas-ahp.xlsx', read_only=True)
    assert len(book.sheetnames) == 13
    assert sum(1 for _ in book['Hechos'].iter_rows()) - 1 == 93
    assert all(book['Parametros'][c].value is None for c in ['B8', 'B11', 'B14', 'B21'])
    assert all(r[3].value is None for r in book['Juicios'].iter_rows(min_row=2))
    book.close()
    # Se conserva la diferencia de bytes de checkout sin confundirla con cambios de lógica.
    source_integrity = {}
    for name in ['src/emplazamiento_ahp.py', 'scripts/medir_cad_emplazamiento.py', 'uv.lock']:
        current = (ROOT / name).read_bytes()
        historical = subprocess.check_output(['git', 'cat-file', 'blob', 'HEAD:' + name], cwd=ROOT)
        assert current.replace(b'\r\n', b'\n') == historical.replace(b'\r\n', b'\n'), name
        source_integrity[name] = {'sha256_fisico': sha(ROOT / name),
                                  'sha256_blob_git': hashlib.sha256(historical).hexdigest(),
                                  'equivalencia_solo_finales_linea': True}
    report = {
        'fecha': '2026-10-15', 'libro': expected,
        'sha256_envolventes': sha(envelopes_path),
        'sha256_cadencia_base': sha(cadence_path),
        'ramas_calendario_base': len(cadence['cadencias']),
        'embalaje_ciguenal': packing['estado'],
        'embalaje_culata': head_packing['estado'],
        'cargas_equivalentes_anuales': packing['cargas_completas_equivalentes_anuales'],
        'cargas_equivalentes_anuales_ambas_familias':
            packing['cargas_completas_equivalentes_anuales'] + head_packing['cargas_completas_equivalentes_anuales'],
        'masa_neta_anual_ambas_familias_t': (independent_mass + expected_head_mass) * 300,
        'entradas_seguimiento': len(rows), 'hechos_libro': 93,
        'juicios_sin_inferencia': 19, 'masa_nominal_ciguenal_kg': mass['masa_para_presentacion_kg'],
        'volumen_culata_fusion_cm3': fine['volumen_cm3'],
        'fuente_volumen_culata': 'Fusion', 'masa_culata_preliminar_kg': head_mass['masa_para_presentacion_kg'],
        'fuentes_checkout': source_integrity,
        'archivos_auxiliares_sha256': {p.name: sha(p) for p in sorted(HERE.iterdir())
                                     if p.is_file() and p.name != 'comprobaciones.json'},
        'limite': 'Comprueba coherencia y trazabilidad de adquisición parcial; no valida '
                  'preformas, cargas máximas, capacidad de planta o admisibilidad territorial.',
    }
    (HERE / 'comprobaciones.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
