"""Comprueba estaciones calculables y el contraste con el balance estático."""

import pytest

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


def test_una_maquina_con_llegadas_separadas():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 1},
        [sim.Llegadas("CUL", 3, 10)],
        comprobar=True,
    )
    assert _fines(resultado) == [10, 20, 30]
    assert resultado.espera_media_s["CUL"] == 0
    assert resultado.proceso_s["m"] == 30


def test_una_maquina_con_tres_llegadas_simultaneas():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 1},
        [sim.Llegadas("CUL", 3, 0)],
        comprobar=True,
    )
    assert _fines(resultado) == [10, 20, 30]
    assert resultado.espera_media_s["CUL"] == 10


def test_servicio_ocho_con_llegadas_cada_cinco():
    resultado = sim.simular(
        {"CUL": (_paso("m", 8),)},
        {"m": 1},
        [sim.Llegadas("CUL", 4, 5)],
        comprobar=True,
    )
    assert _fines(resultado) == [8, 16, 24, 32]
    assert resultado.espera_media_s["CUL"] == 4.5
    assert resultado.makespan_s == 32


def test_dos_maquinas_y_cinco_llegadas():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 2},
        [sim.Llegadas("CUL", 5, 4)],
        comprobar=True,
    )
    assert _fines(resultado) == [10, 14, 20, 24, 30]
    assert resultado.proceso_s["m"] == 50
    assert resultado.espera_media_s["CUL"] == pytest.approx(1.6)


def test_dos_maquinas_con_cuatro_llegadas_juntas():
    resultado = sim.simular(
        {"CUL": (_paso("m", 10),)},
        {"m": 2},
        [sim.Llegadas("CUL", 4, 0)],
        comprobar=True,
    )
    assert sorted(_fines(resultado)) == [10, 10, 20, 20]
    assert resultado.espera_media_s["CUL"] == 5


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


def test_parada_espera_al_fin_del_servicio():
    resultado = sim.simular(
        {"CUL": (_paso("m", 8),)},
        {"m": 1},
        [sim.Llegadas("CUL", 4, 5)],
        [sim.Parada("m", 16, 26)],
        comprobar=True,
    )
    assert _fines(resultado) == [8, 16, 34, 42]
    assert resultado.proceso_s["m"] == 32
    assert resultado.makespan_s == 42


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


def test_la_misma_configuracion_repite_el_registro():
    def correr():
        return sim.simular(
            {"CUL": (_paso("a", 5), _paso("b", 10, piezas=2))},
            {"a": 1, "b": 1},
            [sim.Llegadas("CUL", 4, 3)],
            [sim.Parada("a", 4, 6)],
            comprobar=True,
        )

    una, otra = correr(), correr()
    assert una.intervalos == otra.intervalos
    assert una.proceso_s == otra.proceso_s
    assert una.preparacion_s == otra.preparacion_s


@pytest.mark.slow
def test_referencia_cuadra_con_el_balance_y_conserva_las_piezas():
    caso = sim.ejecutar_referencia(comprobar=True)
    resultado = caso["resultado"]
    piezas = caso["piezas"]
    assert resultado.terminadas == {"CUL": piezas, "TAP": piezas, "CIG": piezas}
    assert resultado.en_curso == 0
    assert resultado.makespan_s > piezas * caso["intervalo_s"]
    for recurso, publicada in caso["carga_publicada_s"].items():
        segundos = resultado.segundos_por_pieza(recurso, piezas)
        assert segundos == pytest.approx(caso["carga_modelo_s"][recurso], abs=1e-6)
        unidades = caso["parque"][recurso]
        estatica = publicada / (unidades * caso["intervalo_s"])
        observada = (
            resultado.proceso_s[recurso] + resultado.preparacion_s[recurso]
        ) / (unidades * resultado.makespan_s)
        assert observada < estatica
        if recurso != "centro_tapa":
            assert segundos == pytest.approx(publicada, abs=1e-6)
    assert caso["carga_modelo_s"]["centro_tapa"] == pytest.approx(311.272, abs=1e-9)
    assert caso["carga_publicada_s"]["centro_tapa"] == pytest.approx(311.272, abs=1e-9)
    _precedencias_y_amarres(caso)


def _precedencias_y_amarres(caso):
    resultado = caso["resultado"]
    for familia, ruta in caso["rutas"].items():
        for pid in range(caso["piezas"]):
            tramos = resultado.intervalos[(familia, pid)]
            ids = [sub.id for paso in ruta for sub in paso.suboperaciones]
            assert [tramo[0] for tramo in tramos] == ids
            for indice in range(len(tramos) - 1):
                anterior, siguiente = tramos[indice], tramos[indice + 1]
                assert anterior[2] <= siguiente[1]
    for pid in range(caso["piezas"]):
        cig = resultado.intervalos[("CIG", pid)]
        op30, op40, op50 = cig[2], cig[3], cig[4]
        assert op30[3] == op40[3] == op50[3]
        assert op30[2] == op40[1]
        assert op40[2] == op50[1]
        cul = resultado.intervalos[("CUL", pid)]
        assert [tramo[0] for tramo in cul].count("CUL-01.2+CUL-01.3+CUL-01.4") == 1
        assert [tramo[0] for tramo in cul].count("CUL-01.5G+CUL-01.5C") == 1
