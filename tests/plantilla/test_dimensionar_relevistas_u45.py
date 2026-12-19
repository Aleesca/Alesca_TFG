from collections import defaultdict
from itertools import pairwise

import dimensionar_relevistas_u45 as rel


def test_secuencia_cubre_titulares_sin_duplicar_relevista_ni_recortar_pausa():
    filas = rel.secuencia(43)
    por_relevista = defaultdict(list)
    for fila in filas:
        fases = [fila[nombre] for nombre, _ in rel.FASES]
        assert all(a[1] == b[0] for a, b in pairwise(fases))
        assert fila["pausa_titular"][1] - fila["pausa_titular"][0] == 20
        por_relevista[fila["relevista"]].append((fases[0][0], fases[-1][1]))
    assert len(por_relevista) == 7
    assert all(
        a[1] <= b[0]
        for intervalos in por_relevista.values()
        for a, b in pairwise(intervalos)
    )
    fin = rel.VENTANA_INICIO + rel.CAPACIDAD * rel.SLOT
    assert max(f["viaje_retorno"][1] for f in filas) <= fin
    assert fin + 2 * rel.VIAJE_TITULAR + rel.PAUSA <= 8 * 60


def test_separacion_y_polivalencia_conservan_todos_los_puestos():
    a = rel.calcular()
    b = rel.calcular(compartir=True)
    assert sum(g["titulares_por_turno"] for g in a["grupos"].values()) == 89
    assert sum(g["titulares_por_turno"] for g in b["grupos"].values()) == 89
    for caso in (a, b):
        for g in caso["grupos"].values():
            assert (
                g["cuadrante_adicional"]["reserva_ausencias"]["turnos_incompletos"] == 0
            )
            assert (
                g["cuadrante_adicional"]["reserva_ausencias"]["personas_fuera_limites"]
                == 0
            )
