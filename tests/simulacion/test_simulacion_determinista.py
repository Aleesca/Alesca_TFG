"""Comprueba estaciones calculables y el contraste con el balance estático."""

from simulacion_determinista import simulacion_determinista as sim


def _paso(recurso, proceso, piezas=1, preparacion=0, lote=1, grupo="g"):
    return sim.Paso(
        recurso,
        piezas,
        (sim.Suboperacion("op", proceso, preparacion, lote, f"{recurso}:{grupo}"),),
    )


def _fines(resultado, familia="CUL"):
    fines = []
    pid = 0
    while (familia, pid) in resultado.intervalos:
        fines.append(resultado.intervalos[(familia, pid)][-1][2])
        pid += 1
    return fines


def test_lote_de_cuatro_no_ocupa_hasta_cerrarlo():
    resultado = sim.simular(
        {"CUL": (_paso("m", 20, piezas=4),)},
        {"m": 1},
        [sim.Llegadas("CUL", 8, 5)],
        comprobar=True,
    )
    assert resultado.terminadas["CUL"] == 8
    assert resultado.proceso_s["m"] == 40
    assert resultado.makespan_s == 55
    assert resultado.formacion_media_s["CUL"] == 7.5
    assert _fines(resultado) == [35, 35, 35, 35, 55, 55, 55, 55]


def test_parada_no_parte_el_ciclo_empezado():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 1},
        [sim.Llegadas("CUL", 2, 5)],
        [sim.Parada("m", 10, 20)],
        comprobar=True,
    )
    assert _fines(resultado) == [10, 30]
    assert resultado.proceso_s["m"] == 20


def test_una_unidad_de_dos_queda_cerrada():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 2},
        [sim.Llegadas("CUL", 4, 0)],
        [sim.Parada("m", 0, 10, unidad=0)],
        comprobar=True,
    )
    assert _fines(resultado) == [10, 20, 20, 30]
    ocupada_en_cierre = [
        inicio
        for pid in range(4)
        for _op, inicio, _fin, unidad in resultado.intervalos[("CUL", pid)]
        if unidad == 0 and inicio < 10
    ]
    assert ocupada_en_cierre == []


def test_buffer_cero_retiene_la_maquina_anterior():
    resultado = sim.simular(
        {"CUL": (_paso("a", 5), _paso("b", 10))},
        {"a": 1, "b": 1},
        [sim.Llegadas("CUL", 2, 0)],
        cola_max={"b": 0},
        comprobar=True,
    )
    assert _fines(resultado) == [15, 25]
    assert resultado.proceso_s == {"a": 10, "b": 20}
    assert resultado.bloqueo_s["a"] == 5
    assert resultado.makespan_s == 25


def test_preparacion_global_conserva_los_segundos_con_dos_unidades():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10, preparacion=100, lote=20),)},
        {"m": 2},
        [sim.Llegadas("CUL", 40, 0)],
        comprobar=True,
    )
    assert resultado.preparacion_s["m"] == 200
    assert resultado.proceso_s["m"] == 400
    assert resultado.segundos_por_pieza("m", 40) == 15


def test_una_cesta_puede_abrir_varios_lotes_de_preparacion():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10, piezas=5, preparacion=3, lote=2),)},
        {"m": 1},
        [sim.Llegadas("CUL", 10, 0)],
        comprobar=True,
    )
    # La primera cesta abre tres lotes y la segunda continúa el tercero.
    assert _fines(resultado) == [19] * 5 + [35] * 5
