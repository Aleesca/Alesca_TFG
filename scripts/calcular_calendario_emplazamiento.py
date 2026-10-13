"""Deriva apertura nominal por municipio sin descontar una fecha dos veces."""
import argparse
import hashlib
import json
from datetime import date, timedelta
from pathlib import Path


def intervalo(inicio, fin):
    primero, ultimo = date.fromisoformat(inicio), date.fromisoformat(fin)
    if ultimo < primero:
        raise ValueError('Intervalo invertido')
    return {primero + timedelta(days=i) for i in range((ultimo - primero).days + 1)}


def calcular(configuracion):
    anio = configuracion['anio']
    fechas = intervalo(f'{anio}-01-01', f'{anio}-12-31')
    laborables = {d for d in fechas if d.weekday() < 5}
    salida = []
    for espacio, municipios in configuracion['espacios'].items():
        for municipio in municipios:
            ficha = configuracion['municipios'][municipio]
            autonomicos = {date.fromisoformat(d) for d in configuracion['regiones'][ficha['region']]}
            locales = {date.fromisoformat(d) for d in ficha['fechas']}
            if len(autonomicos) != 12 or len(locales) != 2 or not autonomicos | locales <= fechas:
                raise ValueError(f'Fechas inválidas para {municipio}')
            for escenario, limites in configuracion['cierres'].items():
                cierre = intervalo(*limites)
                if not cierre <= fechas:
                    raise ValueError('Cierre fuera del año')
                sin_apertura = laborables & (autonomicos | locales | cierre)
                abiertas = laborables - sin_apertura
                horas = len(abiertas) * configuracion['turnos_dia'] * configuracion['horas_nominales_turno']
                salida.append({
                    'espacio_id': espacio, 'municipio_posible': municipio,
                    'municipio_atribuido': len(municipios) == 1,
                    'escenario_calendario': escenario, 'estado_fuente_local': ficha['estado'],
                    'laborables_brutos': len(laborables), 'cierre_laborables': len(laborables & cierre),
                    'festivos_laborables_fuera_cierre': len(laborables & (autonomicos | locales) - cierre),
                    'sin_apertura_laborables': [d.isoformat() for d in sorted(sin_apertura)],
                    'dias_apertura_nominal': len(abiertas), 'horas_apertura_nominal': horas,
                    'demanda_buena_por_hora_nominal': [
                        {'piezas_anuales_por_familia': volumen, 'piezas_por_hora': volumen / horas}
                        for volumen in configuracion['volumenes_por_familia']
                    ],
                    'fuentes': [configuracion['fuentes']['nacional_autonomico']]
                        + [configuracion['fuentes'][clave] for clave in ficha['fuentes']],
                    'limite': ficha['limite'],
                })
    return {'anio': anio, 'limite': configuracion['limite_comun'], 'calendarios': salida}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entrada', type=Path)
    parser.add_argument('--salida', type=Path, required=True)
    argumentos = parser.parse_args()
    if argumentos.salida.exists():
        raise FileExistsError('La salida existente se conserva; elija otra ruta')
    resultado = calcular(json.loads(argumentos.entrada.read_text(encoding='utf-8')))
    resultado['trazabilidad'] = {
        'entrada': argumentos.entrada.as_posix(),
        'sha256_entrada': hashlib.sha256(argumentos.entrada.read_bytes()).hexdigest(),
        'sha256_codigo': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    argumentos.salida.parent.mkdir(parents=True, exist_ok=True)
    argumentos.salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for fila in resultado['calendarios']:
        print(f"{fila['espacio_id']} | {fila['municipio_posible']} | {fila['escenario_calendario']} | "
              f"{fila['dias_apertura_nominal']} días / {fila['horas_apertura_nominal']} h nominales | "
              f"{fila['estado_fuente_local']}")


if __name__ == '__main__':
    main()
