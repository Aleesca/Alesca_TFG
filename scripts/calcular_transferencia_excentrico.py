"""Requisitos de estudio, no repetibilidad ni capacidad medidas."""

import math
from pathlib import Path

import almacen_datos as _datos_sqlite

ROOT = Path(__file__).resolve().parents[1]


def main():
    radial = dict(ajuste=.003, sincronismo=.002, transferencia=.003,
                  descarga=.004, procesos_posteriores=.004, incertidumbre=.004)
    fase = dict(ajuste=.008, sincronismo=.006, transferencia=.008,
                descarga=.008, procesos_posteriores=.010, incertidumbre=.010)
    result = {
        'estado': 'Presupuesto propuesto de límites absolutos; ninguna contribución acreditada por ensayo.',
        'dueno_tolerancias': 'docs/diseno-fabricacion-estudio.md, tabla de aceptación: excentricidad 44±0.02 mm y fase ±0.05 grados después de inducción y rectificado',
        'regla': 'Suma aritmética peor caso, sin RSS. Cada aporte es incremento de error referido al mismo eje/fase. Incertidumbre expandida reservada una vez, como banda de guarda de la aceptación final; no error físico añadido en cada transferencia.',
        'excentricidad_mm': {'limites': radial, 'suma': sum(radial.values()), 'tolerancia': .02},
        'fase_grados': {'limites': fase, 'suma': sum(fase.values()), 'tolerancia': .05,
                         'equivalentes_tangenciales_mm': {k: 44*math.radians(v) for k,v in fase.items()}},
        'aceptacion_final': '|e_medido-44|+Ue <=0.020 mm; |fase_medida-fase_nominal|+Ufase <=0.050 grados. Usar incertidumbre real, no asumir la presupuestada.',
        'metrologia_requerida': {'Ue_max_mm': .004, 'Ufase_max_grados': .010,
            'nota': 'CMM o sistema de medida de ejes y centros validado en longitud y volumen reales; trazabilidad, temperatura, palpado, forma, accesibilidad y ajuste de ejes incluidos. Resolución del indicador no acredita U. Un comparador radial aislado no identifica centro ni fase.'},
        'alcance': 'No asigna tolerancias nuevas a extremos ni cotas axiales sin dueño. Redondez, cilindricidad y diámetro final se aceptan separadamente por la tabla dueña. Reservas de rectificado no prueban corrección de posición ni de fase.'}
    assert math.isclose(sum(radial.values()), .02)
    assert math.isclose(sum(fase.values()), .05)
    p = ROOT/'data/fabricacion/geometria-montaje-excentrico-fusion.json'
    data = _datos_sqlite.load(p)
    data['transferencia_referencias_AC'] = result
    _datos_sqlite.save(p, data, ensure_ascii=False, indent=2, encoding='utf-8', suffix='\n')
    print('Presupuestos verificados: 0.020 mm y 0.050 grados; requisitos sin capacidad acreditada.')


if __name__ == '__main__':
    main()
