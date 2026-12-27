import pytest

import colas_almacen as colas
import servicio_manutencion as servicio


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
    assert (
        sin_reserva["zonas"]["ent"]["cola_max_misiones"]
        > completo["zonas"]["ent"]["cola_max_misiones"]
    )


def test_configuracion_saturada_registra_pendientes_y_ocupacion_ofrecida(datos):
    e, tablas = datos
    sat = colas.ejecutar(e, tablas, 1.5, 1, 1)
    assert not sat["cumple_umbral"]
    for z in colas.ZONAS:
        info = sat["zonas"][z]
        assert info["llegadas_medias"] == pytest.approx(
            info["terminadas_medias"] + info["pendientes_medias"], abs=0.2
        )
        assert info["pendientes_medias"] > 0
        assert info["trabajo_pendiente_h"] > 0
        assert sat["ocupacion_ofrecida_pct"][z] > 100.0


def test_semillas_entre_zonas_son_independientes(datos):
    _, tablas = datos
    t0 = tablas[0]
    ent = [m[0] for m in t0 if m[1] == "ent"]
    pt = [m[0] for m in t0 if m[1] == "pt"]
    ratios = [b / a for a, b in zip(ent[:50], pt[:50], strict=True)]
    assert max(ratios) - min(ratios) > 0.05


def test_el_respaldo_cruzado_acorta_la_espera_de_ent_solo_si_falta_la_reserva(datos):
    e, tablas = datos
    solo, con = (colas.ejecutar(e, tablas, 0.5, 1, 3, respaldo=r) for r in (False, True))
    assert con["respaldos_media_720h"] > 0
    assert con["zonas"]["ent"]["espera_max_s"] < solo["zonas"]["ent"]["espera_max_s"]
    # Sin averías no hay cesión y el resultado es el mismo.
    sin, igual = (
        colas.ejecutar(e, tablas, 0.5, 1, 3, averias=False, respaldo=r) for r in (False, True)
    )
    assert sin == igual


def _entradas_minimas(horas):
    """Una misión de ENT y otra de PT cada 100 s durante ``horas``, sin buffer que limite."""
    mezcla = {"ciclo_s": 60.0, "p_alta": 0.5, "ciclo_alta_s": 60.0, "ciclo_baja_s": 60.0}
    e = {
        "disponibilidad": 0.98,
        "umbral": 0.85,
        "mezcla": dict.fromkeys(colas.ZONAS, mezcla),
        "pd_huecos": dict.fromkeys(colas.ZONAS, 10**6),
        "traslado_entre_zonas_s": 120.0,
        "activacion_reserva_s": 120.0,
    }
    return e, [
        [t, z, 0, 60.0, 1.0, 1.0, 0.0]
        for t in range(10, int(horas * 3600), 100)
        for z in colas.ZONAS
    ]


def test_si_se_averia_la_retractil_cedida_otra_de_pt_toma_el_relevo():
    """Regresión: ENT quedaba sin nadie hasta la reparación aunque hubiera otra retráctil libre en PT."""
    e, tabla = _entradas_minimas(3)
    # La primera misión de ENT avería su retráctil 2 h; la segunda, la que cede PT.
    ent = [m for m in tabla if m[1] == "ent"]
    ent[0][5:] = ent[1][5:] = [0.0, 7200.0]
    r = colas.simular(
        e, [tuple(m) for m in tabla], 1.0, 1, 2, pausas=False, reserva=False, respaldo=True
    )
    assert r["respaldos"] == 2
    assert max(r["registro"]["ent"][0]) < 1800
    # La primera cesión solo cuenta hasta su avería: las dos juntas no pasan de la reparación de ENT.
    assert r["capacidad_cedida_s"] <= 7200


def test_el_apoyo_programado_pasa_capacidad_de_pt_a_ent():
    e, tabla = _entradas_minimas(8)
    tabla = [tuple(m) for m in tabla if m[1] == "ent"] * 2
    tabla.sort()
    solo, con = (
        colas.simular(e, tabla, 1.0, 1, 3, pausas=False, averias=False, apoyo=a)
        for a in ((), ((3600, 7200),))
    )
    assert max(con["registro"]["ent"][0]) < max(solo["registro"]["ent"][0])
    assert con["capacidad_cedida_s"] == 3600 * colas.HORIZONTE_H * 3600 / colas.TURNO_S


def test_la_cesion_y_el_apoyo_no_cuentan_dos_veces_la_misma_hora():
    """Regresión: si ENT se averiaba antes del apoyo, su cesión sumaba otra vez las horas de apoyo."""
    e, tabla = _entradas_minimas(8)
    next(m for m in tabla if m[1] == "ent" and m[0] >= 1800)[5:] = [0.0, 7200.0]
    r = colas.simular(
        e,
        [tuple(m) for m in tabla],
        1.0,
        1,
        3,
        pausas=False,
        reserva=False,
        respaldo=True,
        apoyo=((3600, 10800),),
    )
    apoyo = 7200 * colas.HORIZONTE_H * 3600 / colas.TURNO_S
    # La avería dura hasta las 2,5 h: solo se cede además la media hora anterior al apoyo.
    assert 0 < r["capacidad_cedida_s"] - apoyo <= 1800


def test_la_averia_del_puesto_de_apoyo_no_cede_capacidad_que_no_existe():
    e, tabla = _entradas_minimas(8)
    i = next(i for i, m in enumerate(tabla) if m[1] == "ent" and m[0] >= 4000)
    # Dos misiones de ENT a la vez durante el apoyo: la segunda la toma, y la avería, el puesto de apoyo.
    tabla.insert(i + 1, [*tabla[i][:5], 0.0, 1800.0])
    r = colas.simular(
        e, [tuple(m) for m in tabla], 1.0, 1, 3, pausas=False, reserva=False, apoyo=((3600, 7200),)
    )
    apoyo = 3600 * colas.HORIZONTE_H * 3600 / colas.TURNO_S
    assert r["averias"] == 1 and r["capacidad_perdida_por_puesto_s"][3] == 1800
    assert r["capacidad_cedida_s"] == pytest.approx(apoyo - 1800)
