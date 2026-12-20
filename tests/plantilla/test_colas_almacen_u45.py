import colas_almacen_u45 as colas
import pytest
import servicio_manutencion_u45 as servicio


@pytest.fixture(scope="module")
def datos():
    e = colas.entradas()
    return e, [colas.misiones(e, s) for s in colas.SEMILLAS]


def test_sin_pausas_ni_averias_la_ocupacion_es_la_carga_por_puesto(datos):
    e, tablas = datos
    r = colas.ejecutar(e, tablas, 1.0, 2, 2, pausas=False, averias=False)
    esperado = servicio.calcular()["sensibilidad_tiempos"]["1.0"]["ocupacion_2_ent_2_pt_pct"]
    for zona, pct in r["ocupacion_sobre_capacidad_pct"].items():
        assert pct == pytest.approx(esperado[zona], abs=1.0)
    assert r["capacidad_perdida_pct"] == 0


def test_dos_mas_dos_cumple_con_pausas_y_averias_y_dos_mas_uno_no(datos):
    e, tablas = datos
    completo = colas.ejecutar(e, tablas, 1.0, 2, 2)
    corto = colas.ejecutar(e, tablas, 1.0, 2, 1)
    assert completo["cumple_umbral"]
    assert not corto["cumple_umbral"]
    assert corto["ocupacion_sobre_capacidad_pct"]["pt"] > 100 * e["umbral"]


def test_los_relevistas_y_la_reserva_fisica_reducen_la_perdida_y_la_cola(datos):
    e, tablas = datos
    completo = colas.ejecutar(e, tablas, 1.0, 2, 2)
    sin_relevo = colas.ejecutar(e, tablas, 1.0, 2, 2, relevo=False)
    sin_reserva = colas.ejecutar(e, tablas, 1.0, 2, 2, reserva=False)
    assert sin_relevo["capacidad_perdida_pct"] > completo["capacidad_perdida_pct"]
    assert sin_reserva["zonas"]["ent"]["cola_max_misiones"] > completo["zonas"]["ent"]["cola_max_misiones"]
