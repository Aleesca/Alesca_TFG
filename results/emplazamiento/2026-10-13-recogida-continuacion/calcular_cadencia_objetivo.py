"""Deriva el intervalo nominal entre piezas buenas objetivo, no ciclos de equipo."""
import argparse
import hashlib
import json
from pathlib import Path


def calcular(calendarios):
    salida = []
    for calendario in calendarios['calendarios']:
        for demanda in calendario['demanda_buena_por_hora_nominal']:
            volumen = demanda['piezas_anuales_por_familia']
            horas = calendario['horas_apertura_nominal']
            if horas <= 0 or volumen <= 0:
                raise ValueError('La ventana nominal y el volumen deben ser positivos')
            salida.append({
                'espacio_id': calendario['espacio_id'],
                'municipio_posible': calendario['municipio_posible'],
                'municipio_atribuido': calendario['municipio_atribuido'],
                'estado_fuente_local': calendario['estado_fuente_local'],
                'escenario_calendario': calendario['escenario_calendario'],
                'piezas_buenas_objetivo_anuales_por_familia': volumen,
                'horas_nominales': horas,
                'segundos_entre_piezas_buenas_objetivo': 3600 * horas / volumen,
            })
    return {'anio': calendarios['anio'], 'cadencias': salida,
            'limite': 'Objetivo medio de salida por familia en la ventana nominal. No es ciclo de una estación ni acredita capacidad, cobertura, disponibilidad, calidad, pérdidas o número de recursos.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entrada', type=Path)
    parser.add_argument('--salida', type=Path, required=True)
    args = parser.parse_args()
    if args.salida.exists():
        raise FileExistsError('Conservar la salida existente; elegir una ruta nueva')
    resultado = calcular(json.loads(args.entrada.read_text()))
    resultado['trazabilidad'] = {
        'entrada': args.entrada.as_posix(),
        'sha256_entrada': hashlib.sha256(args.entrada.read_bytes()).hexdigest(),
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2)+'\n')
    print(f"{len(resultado['cadencias'])} objetivos nominales por rama y volumen; capacidad sin certificar")


if __name__ == '__main__':
    main()
