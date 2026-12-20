import random
from itertools import pairwise

import programacion_turnos_u45 as prog

PERSONAS = {f"p{i}": {"jornadas_trabajadas": 195} for i in range(200)}
DIAS = 235
TASA = 0.0771


def _diarias(**escenario):
    ausentes = prog.Ausencias(TASA, random.Random(7), **escenario)
    cuentas = []
    for _ in range(20):
        ausentes.replica(PERSONAS, DIAS)
        cuentas.append([sum(ausentes(p, d) for p in PERSONAS) for d in range(DIAS)])
    return cuentas


def test_sin_escenario_el_sorteo_es_independiente_por_persona_y_dia():
    ausentes = prog.Ausencias(TASA, random.Random(7))
    ausentes.replica(PERSONAS, DIAS)
    rng = random.Random(7)
    assert [ausentes(p, 0) for p in PERSONAS] == [rng.random() < TASA for _ in PERSONAS]


def _seguidas(**escenario):
    """Probabilidad de faltar al día siguiente habiendo faltado hoy."""
    ausentes = prog.Ausencias(TASA, random.Random(7), **escenario)
    hoy = manana = 0
    for _ in range(5):
        ausentes.replica(PERSONAS, DIAS)
        for p in PERSONAS:
            fila = [ausentes(p, d) for d in range(DIAS)]
            hoy += sum(fila[:-1])
            manana += sum(a and b for a, b in pairwise(fila))
    return manana / hoy


def test_las_bajas_largas_conservan_la_tasa_sobre_los_dias_trabajados_y_hacen_que_las_ausencias_se_repitan():
    cuentas = _diarias(parte_larga=0.83, duracion_larga=90)
    # Horario parcial: cada persona trabaja 195 de los 235 días (bloques de 5 trabajados y 1 libre).
    trabajados = [d for d in range(DIAS) if d % 6 != 5][:195]
    ausencias = sum(sum(c[d] for d in trabajados) for c in cuentas)
    medida = ausencias / (len(cuentas) * len(trabajados) * len(PERSONAS))
    assert abs(medida - TASA) < 0.004
    assert _seguidas() < 0.15
    assert _seguidas(parte_larga=0.83, duracion_larga=90) > 0.8


def test_la_causa_comun_eleva_la_ausencia_solo_los_dias_del_evento():
    cuentas = _diarias(evento=(1, 5, 0.25))
    for c in cuentas:
        elevados = [d for d, n in enumerate(c) if n > 0.2 * len(PERSONAS)]
        assert 1 <= len(elevados) <= 5
        assert max(elevados) - min(elevados) < 5
