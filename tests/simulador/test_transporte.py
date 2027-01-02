"""Traslados entre pasos, plazas, flota y límites de cola."""

import pytest
from ayudas_motor import colas_en, fines, paso, simular_turnos

from simulador import motor


@pytest.mark.parametrize("traslado", [0, 5])
def test_ultimo_lote_espera_a_la_transferencia_completa(traslado):
    res = simular_turnos(
        {"CUL": (paso("a", 1, 2), paso("b", 3, 4))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cortes_s=(2,),
        traslados={("CUL", 1): traslado},
        ventana=(0, 50),
        permitir_ultima_carga_parcial=True,
    )
    assert res.terminadas["CUL"] == 2
    assert fines(res) == [4 + traslado] * 2
    wip = colas_en(res, 2)["wip_etapas"]["CUL"]["etapas"][1]
    assert wip["wip_total"] == 2
    assert wip["en_vuelo"] == (2 if traslado else 0)


def test_reserva_en_vuelo_impide_segundo_viaje_hasta_consumo():
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={("CUL", 1): (motor.Tramo("origen", "entrada", "g", 1, 5, 1, 1, 1),)},
        flota={"g": 2},
        plazas={"entrada": 1},
        ventana=(0, 50),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 2
    assert res.manutencion["pico_reservado"]["entrada"] == 1
    assert res.manutencion["tramos"][("CUL", 1, 0)]["sin_destino_s"] == 6


def test_fases_y_fallo_conservan_piezas_en_transporte():
    res = motor.simular(
        {"CUL": (paso("a", 4), paso("b", 3))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("a", 0, 1, 2),)),
        cadenas={("CUL", 1): (motor.Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1),)},
        flota={"g": 1},
        plazas={"salida": 1, "entrada": 1},
        ventana=(0, 40),
        dotacion={"a": 1, "b": 1},
        fases={
            "a": (motor.FaseAtencion(4, True, "ensayo"),),
            "b": (motor.FaseAtencion(3, False, "ensayo"),),
        },
        comprobar=True,
    )
    assert res.fallos == 1
    assert res.terminadas["CUL"] == 2
    assert res.en_curso == 0


def test_enfriamiento_retiene_plaza_sin_retener_medio():
    tramo = motor.Tramo("salida", "entrada", "g", 1, 1, 1, 1, 1, espera_destino_s=10)
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={("CUL", 1): (tramo,)},
        flota={"g": 1},
        plazas={"entrada": 1},
        ventana=(0, 30),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 2
    assert res.manutencion["flota_ocupacion_s"]["g"] == 8
    assert res.manutencion["tramos"][("CUL", 1, 0)]["sin_destino_s"] > 0


def test_una_carga_incompleta_sale_al_agotar_su_espera():
    # Una avería corta el suministro tras dos piezas y el horno pide lotes de cuatro.
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("horno", 100, piezas=4))},
        {"a": 1, "horno": 1},
        [motor.Llegadas("CUL", 6, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("a", 0, 20, 5000),)),
        cadenas={("CUL", 1): (motor.Tramo("s", "e", "g", 4, 5, 5, 0, 0),)},
        flota={"g": 1},
        plazas={"s": 8, "e": 4},
        espera_carga_max_s={("CUL", 1): 50},
        ventana=(0, 10_000),
    )
    # La primera pieza espera desde t=10: sale a los 60 s, llega a los 65 y no espera a más.
    assert fines(res)[:2] == [165, 165]
    assert fines(res)[2:] == [5065 + 100] * 4


def test_el_tope_en_paso_no_cuenta_lo_que_espera_despues_en_la_linea():
    # La máquina 'a' no llega a trabajar y su espera intermedia tiene sitio para seis piezas.
    res = simular_turnos(
        {"CUL": (paso("rec", 10), paso("a", 10))},
        {"rec": 1, "a": 1},
        [motor.Llegadas("CUL", 12, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("a", 0, 0, 4000),)),
        cadenas={
            ("CUL", 0): (motor.Tramo("ALM", "rec:entrada", "g", 2, 5, 5, 0, 0),),
            ("CUL", 1): (
                motor.Tramo("rec:salida", "wip", "g", 2, 5, 5, 0, 0),
                motor.Tramo("wip", "a:entrada", "g", 2, 5, 5, 0, 0),
            ),
        },
        flota={"g": 2},
        plazas={"wip": 6, "a:entrada": 2},
        tope_en_paso={("CUL", 0): 2},
        ventana=(0, 6000),
        cortes_s=(3000,),
    )
    # Ocho piezas llenan la línea; el tope solo limita las dos siguientes, ya comprobadas.
    assert colas_en(res, 3000)["wip_etapas"]["CUL"]["etapas"][0]["salidas"] == 10


def test_lo_que_vence_mientras_falta_destino_sale_en_cuanto_lo_hay():
    # Hay sitio para una carga ante el horno, que pasa parado los primeros 300 s.
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("horno", 100, piezas=4))},
        {"a": 1, "horno": 1},
        [motor.Llegadas("CUL", 9, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("horno", 0, 1, 299),)),
        cadenas={("CUL", 1): (motor.Tramo("s", "e", "g", 4, 5, 5, 0, 0),)},
        flota={"g": 1},
        plazas={"s": 8, "e": 4},
        espera_carga_max_s={("CUL", 1): 50},
        permitir_ultima_carga_parcial=False,
        ventana=(0, 10_000),
    )
    # Cada carga sale al entrar la anterior en el horno, que tarda más que el viaje.
    assert fines(res) == [400] * 4 + [500] * 4 + [600]


def test_plaza_finita_bloquea_salida():
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "ent", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1},
        plazas={"a:sal": 1},
        nodos_medidos=iter(["a:sal"]),
        registrar_eventos=True,
        ventana=(0, 1000),
    )
    assert res.terminadas["CUL"] == 5
    assert res.pico_nodos_medidos["a:sal"] == 1
    causas = [c for c in res.eventos["causas"] if c["entidad_afectada"] == ("puesto", "a", 0)]
    assert {c["recurso_o_nodo_requerido"] for c in causas} == {"a:sal"}
    assert sum(c["fin_s"] - c["inicio_s"] for c in causas) == res.bloqueo_s["a"]
    assert any(c["motivo"] == "sin vehículo" for c in res.eventos["causas"])
    assert res.bloqueo_s["a"] > 0


def test_cola_finita_propaga_bloqueo_sin_rebasar_limite():
    res = simular_turnos(
        {"CUL": (paso("a", 5), paso("b", 50))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g", 1, 1, 1, 0, 0),)},
        flota={"g": 1},
        cola_max={"b": 1},
        registrar_eventos=True,
        ventana=(0, 500),
    )
    assert res.terminadas["CUL"] == 5
    assert res.pico_cola_recurso["b"] <= 1
    assert any(
        c["motivo"] == "cola llena" and c["recurso_o_nodo_requerido"] == "b"
        for c in res.eventos["causas"]
    )
    assert res.bloqueo_s["a"] > 0


def test_cada_amarre_reserva_su_cola_y_respeta_el_orden_de_llegada():
    familias = ("CUL", "TAP")
    res = motor.simular(
        {f: (paso("m", 10, piezas=2),) for f in familias},
        {"m": 2},
        [motor.Llegadas(f, 6, 0) for f in familias],
        cadenas={(f, 0): (motor.Tramo(f, "m", "g", 1, 1, 1, 0, 0),) for f in familias},
        flota={"g": None},
        campanas={"m": 2},
        cola_max={"m": 2},
        ventana=(0, 50),
        cortes_s=(0.5, 3),
        comprobar=True,
    )
    for f in familias:
        assert colas_en(res, 0.5)["wip_etapas"][f]["etapas"][0]["en_vuelo"] == 2
        assert colas_en(res, 3)["wip_etapas"][f]["etapas"][0]["cola_recurso"] == 2
        assert fines(res, f) == [11, 11, 21, 21, 31, 31]


@pytest.mark.parametrize("ida_s", [0, 30])  # Con 30 s, la campaña se completa ya bloqueados.
@pytest.mark.parametrize("con_cuna", [False, True])
def test_el_centro_compartido_cubre_al_fijo_averiado_si_puede_apartar_su_pieza(con_cuna, ida_s):
    # 'c' hace el primer paso y el tercero. La unidad fija del tercero empieza averiada, las colas
    # se llenan hasta él y la compartida acaba con una pieza del primero que no puede descargar.
    averia_s = 5000
    res = motor.simular(
        {
            "CUL": (
                motor.Paso("c", 1, (motor.Suboperacion("bruto", 10, 0, 0, "bruto"),)),
                paso("b", 1),
                motor.Paso("c", 1, (motor.Suboperacion("fino", 10, 0, 0, "fino"),)),
            )
        },
        {"c": 3, "b": 1},
        [motor.Llegadas("CUL", 30, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("c", 1, 0, averia_s),)),
        cadenas={
            ("CUL", 1): (motor.Tramo("c:salida", "b", "g", 1, 0, 0, 0, 0),),
            ("CUL", 2): (motor.Tramo("b:salida", "c", "g", 1, ida_s, 0, 0, 0),),
        },
        plazas={"c:salida": 2, "b:salida": 1},
        flota={"g": None},
        cola_max={"b": 1, "c": 4},
        campanas={"c": 4},
        cuna_cambio={"c": 1} if con_cuna else {},
        ventana=(0, 1e4),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 30
    assert (max(fines(res)) < averia_s) == con_cuna


def test_las_salidas_de_un_centro_compartido_se_reparten_una_sola_cuna():
    # Con 'b' y 'd' averiadas se llenan las dos salidas de 'c'. La compartida deja una pieza en la
    # cuna para cambiar de paso, pero ya no cabe otra al bloquearse en el nuevo: ``comprobar`` lo
    # vigila en cada evento.
    averias = [motor.FalloExplicito("b", 0, 60, 5000), motor.FalloExplicito("d", 0, 0, 5000)]
    res = motor.simular(
        {
            "CUL": (
                motor.Paso("c", 1, (motor.Suboperacion("bruto", 10, 0, 0, "bruto"),)),
                paso("b", 1),
                motor.Paso("c", 1, (motor.Suboperacion("fino", 10, 0, 0, "fino"),)),
                paso("d", 1),
            )
        },
        {"c": 3, "b": 1, "d": 1},
        [motor.Llegadas("CUL", 60, 0)],
        politica=motor.Politica(mantenedores=2, fallos=averias),
        cadenas={
            ("CUL", i): (motor.Tramo(f"{i}:salida", destino, "g", 1, 0, 0, 0, 0),)
            for i, destino in enumerate("bcd", 1)
        },
        plazas=dict.fromkeys(("1:salida", "2:salida", "3:salida"), 1),
        flota={"g": None},
        cola_max={"b": 1, "c": 6, "d": 1},
        campanas={"c": 4},
        cuna_cambio={"c": 1},
        ventana=(0, 1e4),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 60


def _al_almacen(carga):
    """Cadena tras la única máquina: 2 s de toma, 5 de ida, 3 de depósito y 7 de vuelta."""
    tramo = motor.Tramo("a:salida", "ALM-PT", "g", carga, 5, 7, 2, 3)
    return {"cadenas": {("CUL", 1): (tramo,)}, "flota": {"g": 1}, "ventana": (0, 500)}


def test_pieza_termina_al_llegar_al_almacen_y_la_ultima_carga_sale_parcial():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cortes_s=(45,),
        permitir_ultima_carga_parcial=True,
        **_al_almacen(4),
    )
    # La quinta se acaba a los 50 s y espera a que el medio vuelva, a los 57 s.
    assert fines(res) == [50] * 4 + [67]
    wip = colas_en(res, 45)["wip_etapas"]["CUL"]
    assert wip["transporte_final"] == 4
    assert wip["etapas"][0]["wip_total"] == 1
    assert res.manutencion["piezas_transporte_final"] == 0


def test_pieza_retenida_no_viaja_al_almacen_hasta_liberarse():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 100, 100, 1),)},
        retencion_max={"CUL": 1},
        cortes_s=(50, 115),
        **_al_almacen(1),
    )
    retenida = colas_en(res, 50)["wip_etapas"]["CUL"]
    assert retenida["retenidas_fin_linea"] == 1
    assert retenida["transporte_final"] == 0
    assert retenida["etapas"][0]["en_maquina_bloqueada"] == 1
    assert colas_en(res, 115)["wip_etapas"]["CUL"]["transporte_final"] == 2
    # El ensayo acaba a los 110 s; la segunda espera a que el medio vuelva.
    assert fines(res) == [120, 137]
    assert res.pico_retencion["CUL"] == 1


def test_ultima_carga_parcial_al_almacen_espera_a_las_retenidas():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        auditorias={("CUL", 1): (motor.Auditoria("CMM", 1, 100, 1),)},
        permitir_ultima_carga_parcial=True,
        **_al_almacen(4),
    )
    # Los ensayos acaban a los 110 y 210 s: una sola carga, tras el segundo.
    assert fines(res) == [220, 220]


def test_vaciado_de_agosto_lleva_la_carga_parcial_al_almacen():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 6, 20)],
        pausa_calendario=(50, 200),
        permitir_ultima_carga_parcial=True,
        **_al_almacen(4),
    )
    # Tres salen al empezar la pausa; las otras entran desde los 210 s.
    assert fines(res) == [60] * 3 + [270] * 3
    assert res.fin_vaciado_pausa_s == 67


def _entrada_con_almacen(**opciones):
    """Recepción de 10 s abastecida de dos en dos desde el almacén y máquina de 100 s."""
    return simular_turnos(
        {"CUL": (paso("rec", 10), paso("a", 100))},
        {"rec": 1, "a": 1},
        [motor.Llegadas("CUL", 8, 0)],
        cadenas={
            ("CUL", 0): (motor.Tramo("ALM", "rec:entrada", "g", 2, 5, 5, 0, 0),),
            ("CUL", 1): (motor.Tramo("rec:salida", "a:entrada", "g", 2, 5, 5, 0, 0),),
        },
        flota={"g": 2},
        plazas={"a:entrada": 2},
        colas_horarias={("CUL", 0, 0): None},
        ventana=(0, 5000),
        cortes_s=(90,),
        **opciones,
    )


def test_la_pieza_admitida_espera_en_el_almacen_hasta_que_se_lleva_a_recepcion():
    res = _entrada_con_almacen()
    # Los dos vehículos se llevan cuatro al empezar y las otras cuatro esperan.
    assert res.cola_horaria[("CUL", 0, 0)][0] == 4
    # Recepción empieza al llegar el vehículo a los 5 s y la máquina, 10 + 10 + 5 s después.
    assert fines(res)[0] == 130
    # Sin tope se comprueba todo aunque la máquina no lo absorba.
    assert colas_en(res, 90)["wip_etapas"]["CUL"]["etapas"][0]["salidas"] == 8


@pytest.mark.parametrize(
    ("fallos", "fin"),
    [
        # Sin cadena de salida, la segunda pieza sale del almacén al acabar la primera.
        ((), [120, 230]),
        # La primera se corta en t=50 y pasa 20 s en cuarentena. Reingresa cuando acaba la
        # segunda, que ocupó su sitio en el horno.
        ((motor.FalloExplicito("horno", 0, 50, 20),), [290, 190]),
    ],
)
def test_el_tope_en_paso_se_libera_sin_cadena_de_salida_y_limita_el_reingreso(fallos, fin):
    res = simular_turnos(
        {"CUL": (paso("horno", 100), paso("b", 10))},
        {"horno": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        fases={
            "horno": (motor.FaseAtencion(100, False, "ciclo"),),
            "b": (motor.FaseAtencion(10, True, "carga"),),
        },
        cadenas={("CUL", 0): (motor.Tramo("almacen", "ent", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 1},
        tope_en_paso={("CUL", 0): 1},
        politica=motor.Politica(fallos=fallos),
        cuarentena_interrumpidos_s={"horno": 20},
        cortes_s=(100,),
        ventana=(0, 5000),
    )
    etapa = colas_en(res, 100)["wip_etapas"]["CUL"]["etapas"][0]
    assert etapa["entradas"] - etapa["salidas"] == 1
    assert sorted(fines(res)) == sorted(fin)


def test_el_rechazo_a_la_salida_libera_el_tope_en_paso():
    tramo = motor.Tramo("almacen", "a:entrada", "g", 1, 10, 10, 0, 0)
    res = simular_turnos(
        {"CUL": (paso("a", 100), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cadenas={
            ("CUL", 0): (tramo,),
            ("CUL", 1): (motor.Tramo("a:salida", "b:entrada", "g", 1, 1, 1, 0, 0),),
        },
        flota={"g": 1},
        tope_en_paso={("CUL", 0): 1},
        retornos_calidad=(motor.RetornoCalidad("CUL", 1, 1, 1, 20.0),),
        ventana=(0, 5000),
    )
    # Rechazada en t=110, la primera deja sitio a la segunda y pasa por 'b' de 130 a 140.
    # La segunda llega en t=120, se rechaza en t=220 y acaba 20 + 10 s después.
    assert fines(res) == [140, 250]


def test_el_tope_en_paso_deja_en_el_almacen_lo_que_la_linea_no_retira():
    res = _entrada_con_almacen(tope_en_paso={("CUL", 0): 4})
    etapas = colas_en(res, 90)["wip_etapas"]["CUL"]["etapas"]
    # Dos piezas han llegado a la máquina, cuatro esperan salir de recepción y dos siguen en el almacén.
    assert etapas[0]["salidas"] == 6
    assert fines(res) == fines(_entrada_con_almacen())


@pytest.mark.parametrize("medios", [1, 7])
def test_recarga_agregada_converge_a_fraccion_objetivo_para_toda_flota(medios):
    pct = 0.10
    duracion_recarga = 600.0
    # 600 viajes de 100 s de trabajo cada uno -> 60.000 s de trabajo + ~6.600 s de recarga (~10 %).
    n_piezas = 600
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", n_piezas, 10.0)],
        cadenas={("CUL", 1): (motor.Tramo("a:sal", "b:ent", "g", 1, 50.0, 50.0, 0.0, 0.0),)},
        flota={"g": medios},
        recarga_flota_pct={"g": pct},
        duracion_recarga_s=duracion_recarga,
        ventana=(0.0, 200_000.0),
        comprobar=True,
    )
    trabajo_s = n_piezas * 100.0
    recarga_s = res.tiempo_recarga_flota_s["g"]
    fraccion = recarga_s / (trabajo_s + recarga_s)
    assert fraccion == pytest.approx(pct, abs=0.01)
    assert res.manutencion["flota_ocupacion_s"]["g"] == pytest.approx(trabajo_s + recarga_s)


def test_flota_con_posicion_aproximacion_vacia_y_devolucion_pila_sin_doble_computo():
    # Dos tramos distintos en la misma flota con pila_vacios=3 en el primero y 0 en el segundo.
    matriz = {
        ("A", "B"): 10.0,
        ("B", "A"): 10.0,
        ("A", "C"): 30.0,
        ("C", "A"): 30.0,
        ("B", "C"): 20.0,
        ("C", "B"): 20.0,
    }
    res = motor.simular(
        {"CUL": (paso("m1", 5), paso("m2", 5), paso("m3", 5))},
        {"m1": 1, "m2": 1, "m3": 1},
        [motor.Llegadas("CUL", 6, 40.0)],
        cadenas={
            ("CUL", 1): (
                motor.Tramo(
                    "A:salida",
                    "B:entrada",
                    "g",
                    1,
                    ida_s=20.0,
                    retorno_s=999.0,
                    recogida_s=5.0,
                    deposito_s=5.0,
                    devolucion_vacio_s=50.0,
                    pila_vacios=3,
                    nodo_fin_vacio="A",
                ),
            ),
            ("CUL", 2): (
                motor.Tramo(
                    "B:salida",
                    "C:entrada",
                    "g",
                    1,
                    ida_s=15.0,
                    retorno_s=999.0,
                    recogida_s=5.0,
                    deposito_s=5.0,
                ),
            ),
        },
        flota={"g": 1},
        matriz_vacio_flota_s={"g": matriz},
        plazas={"A:salida": 4, "B:entrada": 4, "B:salida": 4, "C:entrada": 4},
        ventana=(0.0, 5000.0),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 6
    assert res.en_curso == 0
    desg = res.manutencion["flota_desglose"]["g"]
    # 6 viajes en tramo 1 con pila_vacios=3 -> exactamente 2 devoluciones obligatorias de 50 s.
    assert desg["devolucion_vacio_s"] == pytest.approx(100.0)
    # 6*(5+20+5) + 6*(5+15+5) = 180 + 150 = 330 s cargado; retorno_s=999 nunca se suma.
    assert desg["cargado_s"] == pytest.approx(330.0)
    assert desg["aproximacion_vacia_s"] > 0.0
    assert desg["aproximacion_vacia_s"] < 500.0
    assert res.manutencion["flota_ocupacion_s"]["g"] == pytest.approx(
        desg["cargado_s"] + desg["devolucion_vacio_s"] + desg["aproximacion_vacia_s"]
    )
    assert res.manutencion["aproximacion_vacia_od"]["g"]


def test_conteo_vacio_conserva_sentido_origen_destino():
    """Regresión: invertir (origen, destino) en conteo_vacio trocaría B->C por C->B."""
    matriz = {
        (a, b): 12.0 if (a, b) == ("B", "C") else 30.0 for a in "ABCD" for b in "ABCD" if a != b
    }
    res = motor.simular(
        {"CUL": (paso("m1", 1),), "TAP": (paso("m2", 1),)},
        {"m1": 1, "m2": 1},
        [motor.Llegadas("CUL", 1, 0, inicio_s=0), motor.Llegadas("TAP", 1, 0, inicio_s=10)],
        cadenas={
            ("CUL", 0): (motor.Tramo("A", "B", "g", 1, 5, 0, 0, 0),),
            ("TAP", 0): (motor.Tramo("C", "D", "g", 1, 5, 0, 0, 0),),
        },
        flota={"g": 1},
        matriz_vacio_flota_s={"g": matriz},
        ventana=(0.0, 200.0),
        comprobar=True,
    )
    assert res.manutencion["aproximacion_vacia_od"]["g"] == {"B->C": 1}
    assert res.manutencion["flota_desglose"]["g"]["aproximacion_vacia_s"] == pytest.approx(12.0)


@pytest.mark.parametrize(("tope_s", "culatas_antes"), [(4, 1), (100, 3)])
def test_el_vehiculo_va_a_la_carga_cercana_salvo_que_otra_agote_su_espera(tope_s, culatas_antes):
    # En t=5 queda libre en A, con una culata allí desde t=3 y una tapa en C desde t=1.
    lejos = {(a, b): 10 if {a, b} == {"A", "B"} else 100 for a in "ABC" for b in "ABC" if a != b}
    res = motor.simular(
        {"CUL": (paso("a", 1),), "TAP": (paso("c", 1),)},
        {"a": 1, "c": 1},
        [motor.Llegadas("CUL", 3, 3), motor.Llegadas("TAP", 1, 0, inicio_s=1)],
        cadenas={
            ("CUL", 0): (motor.Tramo("A", "A:entrada", "g", 1, 5, 5, 0, 0),),
            ("TAP", 0): (motor.Tramo("C", "B:entrada", "g", 1, 5, 5, 0, 0),),
        },
        flota={"g": 1},
        matriz_vacio_flota_s={"g": lejos},
        espera_max_despacho_s=tope_s,
        ventana=(0, 1000),
        comprobar=True,
    )
    (fin_tapa,) = fines(res, "TAP")
    assert sum(t < fin_tapa for t in fines(res)) == culatas_antes


@pytest.mark.parametrize("medios", [1, 7])
def test_recarga_individual_escalonada_converge_y_no_bloquea_planta_vacia(medios):
    pct = 0.10
    duracion_recarga = 600.0
    n_piezas = 600
    matriz = {("A", "B"): 20.0, ("B", "A"): 20.0}
    res = simular_turnos(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", n_piezas, 10.0)],
        cadenas={
            ("CUL", 1): (motor.Tramo("A:salida", "B:entrada", "g", 1, 80.0, 20.0, 0.0, 0.0),),
        },
        flota={"g": medios},
        matriz_vacio_flota_s={"g": matriz},
        recarga_flota_pct={"g": pct},
        duracion_recarga_s=duracion_recarga,
        ventana=(0.0, 200_000.0),
        comprobar=True,
    )
    desg = res.manutencion["flota_desglose"]["g"]
    trabajo_s = desg["cargado_s"] + desg["devolucion_vacio_s"] + desg["aproximacion_vacia_s"]
    recarga_s = desg["recarga_s"]
    fraccion = recarga_s / (trabajo_s + recarga_s)
    assert fraccion == pytest.approx(pct, abs=0.015)
    assert desg["pico_recargas_simultaneas"] >= 1
    assert res.fin_vaciado_s is not None
    # Al terminar la última pieza no quedan misiones activas aunque un vehículo recargue.
    assert res.pendiente["medios"] == 0


def test_sin_cargador_libre_el_vehiculo_espera_su_turno():
    def desglose(cargadores):
        res = simular_turnos(
            {"CUL": (paso("a", 1), paso("b", 1))},
            {"a": 1, "b": 1},
            [motor.Llegadas("CUL", 600, 10.0)],
            cadenas={("CUL", 1): (motor.Tramo("A:salida", "B:entrada", "g", 1, 80, 20, 0, 0),)},
            flota={"g": 6},
            matriz_vacio_flota_s={"g": {("A", "B"): 20.0, ("B", "A"): 20.0}},
            recarga_flota_pct={"g": 0.3},
            cargadores_flota=cargadores,
            ventana=(0.0, 200_000.0),
        )
        assert res.terminadas["CUL"] == 600
        assert res.pendiente["medios"] == 0
        return res.manutencion["flota_desglose"]["g"]

    libre = desglose({})
    limitado = desglose({"g": 1})
    assert libre["pico_recargas_simultaneas"] > 1
    assert libre["espera_cargador_s"] == 0
    assert limitado["pico_recargas_simultaneas"] == 1
    assert limitado["espera_cargador_s"] > 0


def test_averia_explicita_de_vehiculo_reduce_capacidad_y_recupera():
    matriz = {("A", "B"): 10.0, ("B", "A"): 10.0}
    res = simular_turnos(
        {"CUL": (paso("a", 5), paso("b", 5))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 10, 10.0)],
        cadenas={("CUL", 1): (motor.Tramo("A:salida", "B:entrada", "g", 1, 10.0, 10.0, 0.0, 0.0),)},
        flota={"g": 2},
        matriz_vacio_flota_s={"g": matriz},
        averias_flota=(("g", 0, 15.0, 500.0),),
        ventana=(0.0, 200.0),
        comprobar=True,
    )
    assert res.terminadas["CUL"] == 10
    # Dentro de la ventana [0, 200], el vehículo 0 pasa averiado desde ~15 s (o fin de viaje) hasta 200 s.
    assert res.manutencion["flota_desglose"]["g"]["averia_s"] > 150.0
    assert res.fin_vaciado_s is not None
    assert res.fin_vaciado_s == pytest.approx(
        200.0
    )  # La avería del vehículo 0 (hasta >515 s) no bloquea el vaciado.
