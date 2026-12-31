"""Averías, atención de personal, desplazamientos y mantenimiento."""

import numpy as np
import pytest
from ayudas_motor import TURNO_S, fases_manuales, fines, paso, simular_turnos

from simulador import motor


def _fallos(*fallos, **politica):
    return motor.Politica(fallos=tuple(motor.FalloExplicito(*f) for f in fallos), **politica)


def _con_personal(rutas, parque, llegadas, **opciones):
    """Corrida sin calendario con las fases manuales salvo que se den otras."""
    base = {"fases": fases_manuales(rutas), "comprobar": True}
    return motor.simular(rutas, parque, llegadas, **(base | opciones))


def test_se_prefiere_el_primer_puesto_sin_desplazamiento():
    res = _con_personal(
        {"CUL": (paso("a", 1), paso("b", 1), paso("a", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0)],
        dotacion={"z": 3},
        grupo_por_recurso={"a": "z", "b": "z"},
        tiempos_a_pie_s={(("a", 0), ("b", 0)): 10, (("b", 0), ("a", 0)): 10},
    )
    assert [t["persona"] for t in res.traza_personal] == [0, 1, 0]
    assert res.caminata_s == 0


def test_entre_dos_personas_en_un_mismo_recurso_acude_la_mas_cercana():
    res = _con_personal(
        {"CUL": (paso("a", 10),), "TAP": (paso("b", 10),)},
        {"a": 2, "b": 1},
        [motor.Llegadas("CUL", 2, 0), motor.Llegadas("TAP", 1, 0, 100)],
        dotacion={"z": 2},
        grupo_por_recurso={"a": "z", "b": "z"},
        tiempos_a_pie_s={(("a", 0), ("b", 0)): 40, (("a", 1), ("b", 0)): 30},
    )
    assert [t["persona"] for t in res.traza_personal] == [0, 1, 1]
    assert res.caminata_s == 30
    assert fines(res, "TAP") == [140]


@pytest.mark.parametrize(("corte_s", "pide_b", "empieza_b"), [(10, 17, 25), (0, 8, 10)])
def test_quien_descarga_carga_antes_de_atender_otra_maquina(corte_s, pide_b, empieza_b):
    # ``b`` pide mientras se descarga ``a``. Sin ciclo automático, las peticiones van por orden.
    ciclo = (
        motor.FaseAtencion(5, True, "carga"),
        motor.FaseAtencion(corte_s, False, "corte"),
        motor.FaseAtencion(5, True, "descarga"),
    )
    rutas = {"CUL": (paso("a", 10 + corte_s),), "TAP": (paso("b", 1),)}
    res = _con_personal(
        rutas,
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0), motor.Llegadas("TAP", 1, 0, pide_b)],
        dotacion={"z": 1},
        grupo_por_recurso={"a": "z", "b": "z"},
        fases={**fases_manuales(rutas), rutas["CUL"][0].suboperaciones[0].id: ciclo},
    )
    (en_b,) = [t["inicio_s"] for t in res.traza_personal if t["recurso"] == "b"]
    assert en_b == empieza_b


@pytest.mark.parametrize(
    ("respaldo", "fallos", "esperado"),
    [
        (None, [(10, 60)], 110),
        ((20, 1.0), [(10, 60)], 70),
        ((20, 0.5), [(10, 60)], 90),
        ((60, 1.0), [(10, 60)], 110),
        # Vuelve en 30 y falla en 40, pero la primera máquina no está reparada hasta 70.
        ((20, 1.0), [(10, 60), (40, 60)], 100),
    ],
)
def test_el_respaldo_acorta_la_parada_si_ya_esta_reparado(respaldo, fallos, esperado):
    res = motor.simular(
        {"CUL": (paso("m", 50),)},
        {"m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        politica=_fallos(*(("m", 0, *f) for f in fallos), mantenedores=2),
        respaldos={"m": respaldo} if respaldo else {},
        comprobar=True,
    )
    assert fines(res) == [esperado]


def test_reanudar_una_fase_no_acorta_el_ciclo_de_la_siguiente_pieza():
    res = _con_personal(
        {"CUL": (paso("m", 10),)},
        {"m": 1},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 1},
        politica=_fallos(("m", 0, 3, 5)),
    )
    assert fines(res) == [15, 25]
    assert res.reserva_personal_s["m"] == 20


@pytest.mark.parametrize("fallo", [False, True])
@pytest.mark.parametrize("instante", [5, 10])
def test_interrupcion_antes_o_al_inicio_del_trabajo_manual(fallo, instante):
    # La persona acaba en 'a' en t=1 y tarda 10 s en llegar a 'm'.
    res = _con_personal(
        {"CUL": (paso("a", 1), paso("m", 8))},
        {"a": 1, "m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        dotacion={"z": 1},
        grupo_por_recurso={"a": "z", "m": "z"},
        turno_s=TURNO_S,
        cadenas={},
        ventana=(0, 100),
        tiempos_a_pie_s={(("a", 0), ("m", 0)): 10},
        politica=_fallos(*([("m", 0, 1 + instante, 10)] if fallo else [])),
        horizonte_s=1 + instante + int(fallo),
    )
    intervalos = [(t["inicio_s"], t["fin_s"]) for t in res.traza_personal if t["recurso"] == "m"]
    assert intervalos == ([(11, 11)] if instante == 10 else [])
    assert res.reserva_personal_s["m"] == 0
    assert res.proceso_s["m"] == 0


def test_fallo_mientras_maquina_espera_personal():
    # Dos máquinas y una persona: la pieza 0 la ocupa [0, 10) y la pieza 1 espera.
    # La máquina 1 falla en t=3 durante 12 s.
    res = _con_personal(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 1},
        politica=_fallos(("m", 1, 3.0, 12.0)),
    )
    assert res.terminadas["CUL"] == 2
    assert res.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 20.0}
    assert res.espera_personal_s == {"m": 3.0}
    assert res.peticiones_demoradas == {"m": 1}
    assert res.averia_pieza_s == {("CUL", 1): 12.0}
    assert res.intervalos[("CUL", 1)] == (("m", 0.0, 3.0, 1), ("m", 15.0, 25.0, 1))


def test_fallo_durante_fase_manual_de_proceso():
    res = _con_personal(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 1},
        fases={
            "m": (
                motor.FaseAtencion(6.0, True, "manual"),
                motor.FaseAtencion(4.0, False, "auto"),
            )
        },
        politica=_fallos(("m", 0, 4.0, 10.0)),
    )
    assert res.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 12.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    # La pieza 1 espera [0, 4), manual [4, 10) y auto [10, 14). La pieza 0 reanuda
    # sus 2 s manuales en t=14 y acaba el automático en t=20.
    assert res.makespan_s == pytest.approx(20.0)


def test_fallo_durante_fase_automatica():
    res = _con_personal(
        {"CUL": (paso("m", 10),)},
        {"m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        dotacion={"m": 1},
        fases={
            "m": (
                motor.FaseAtencion(2.0, True, "carga"),
                motor.FaseAtencion(8.0, False, "maquinado"),
            )
        },
        politica=_fallos(("m", 0, 5.0, 10.0)),
    )
    assert res.proceso_s == {"m": 10.0}
    assert res.reserva_personal_s == {"m": 2.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    assert res.makespan_s == pytest.approx(20.0)
    assert res.intervalos[("CUL", 0)] == (("m", 0.0, 5.0, 0), ("m", 15.0, 20.0, 0))


def test_horizonte_liquida_la_cola_de_mantenimiento():
    res = _con_personal(
        {"CUL": (paso("m", 20),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 2},
        politica=_fallos(("m", 0, 5.0, 20.0), ("m", 1, 5.0, 20.0), mantenedores=1),
        horizonte_s=12.0,
    )
    assert res.reparacion_s == pytest.approx(7.0)
    assert res.espera_mantenimiento_s == pytest.approx(7.0)
    assert res.averia_pieza_s == {
        ("CUL", 0): pytest.approx(7.0),
        ("CUL", 1): pytest.approx(7.0),
    }


def test_espera_de_persona_retiene_maquina_y_concilia_residencia():
    res = _con_personal(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 1},
    )
    assert res.makespan_s == 20
    assert res.proceso_s["m"] == 20
    assert res.espera_personal_s["m"] == 10
    assert res.espera_media_s["CUL"] == 0
    assert res.intervalos[("CUL", 1)][0][1:3] == (0, 20)


def test_la_misma_persona_termina_las_fases_manuales_seguidas():
    rutas = {"CUL": (paso("a", 40),), "TAP": (paso("b", 10),)}
    fases = {
        "a": tuple(
            motor.FaseAtencion(s, manual, "fase")
            for s, manual in ((10, True), (10, True), (10, False), (10, True))
        ),
        "b": (motor.FaseAtencion(10, True, "fase"),),
    }
    res = motor.simular(
        rutas,
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 1, 0, inicio_s=5)],
        dotacion={"z": 1},
        fases=fases,
        grupo_por_recurso={"a": "z", "b": "z"},
        comprobar=True,
    )
    # 'b' pide en t=5 y espera a que acaben las dos fases de 'a'; en la automática la atiende.
    assert fines(res, "TAP") == [30]
    assert fines(res) == [40]
    assert res.reserva_personal_s == {"a": 30, "b": 10}


def test_cobertura_permite_cruzar_ventana_y_la_averia_la_interrumpe():
    def correr(*fallos):
        res = simular_turnos(
            {"CUL": (paso("a", 10),)},
            {"a": 1},
            [motor.Llegadas("CUL", 1, 0, inicio_s=7195)],
            politica=_fallos(*fallos),
            ventana=(0, 7300),
        )
        return fines(res)[0]

    assert correr() == 7205
    assert correr(("a", 0, 7200, 20)) > 7205


@pytest.mark.parametrize(("baja", "esperado"), [(0, [10, 10]), (1, [10, 20])])
def test_la_baja_de_un_grupo_no_la_suple_otro(baja, esperado):
    res = simular_turnos(
        {"CUL": (paso("a", 10),), "TAP": (paso("lavadora", 10),)},
        {"a": 2, "lavadora": 1},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"CUL": 2, "lavado": 2},
        grupo_por_recurso={"a": "CUL", "lavadora": "lavado"},
        bajas_turnos=[{"CUL": baja}],
        ventana=(0, TURNO_S),
    )
    assert fines(res) == esperado


@pytest.mark.parametrize(
    ("puestos", "baja", "fines_cul", "fin_tap"),
    [
        ({}, 0, [10, 10], 20),
        ({"g": ("a", "b")}, 0, [10, 20], 10),
        # Quien queda atiende también el puesto del ausente.
        ({"g": ("a", "b")}, 1, [10, 20], 30),
    ],
)
def test_con_puestos_fijos_solo_se_ayudan_si_falta_alguien(puestos, baja, fines_cul, fin_tap):
    res = simular_turnos(
        {"CUL": (paso("a", 10),), "TAP": (paso("b", 10),)},
        {"a": 2, "b": 1},
        [motor.Llegadas("CUL", 2, 0), motor.Llegadas("TAP", 1, 0)],
        dotacion={"g": 2},
        grupo_por_recurso={"a": "g", "b": "g"},
        puestos_fijos=puestos,
        bajas_turnos=[{"g": baja}],
        ventana=(0, TURNO_S),
    )
    assert fines(res) == fines_cul
    assert fines(res, "TAP") == [fin_tap]


def test_la_pausa_sin_relevo_quita_a_la_persona_solo_mientras_dura():
    def correr(pausas):
        return fines(
            simular_turnos(
                {"CUL": (paso("a", 10),)},
                {"a": 1},
                [motor.Llegadas("CUL", 1, 0, inicio_s=600)],
                dotacion={"CUL": 1},
                grupo_por_recurso={"a": "CUL"},
                bajas_turnos=[{}],
                pausas_sin_relevo=[{"CUL": pausas}],
                pausa_sin_relevo_s=1000,
                ventana=(0, TURNO_S),
            )
        )

    assert correr(0) == [610]
    # Falta de los 500 a los 1500 s y, si hay dos pausas, hasta los 2500 s.
    assert correr(1) == [1510]
    assert correr(2) == [2510]


def test_quien_cubre_un_puesto_fijo_ajeno_no_carga_otra_pieza_al_volver_su_titular():
    # El titular de ``b`` falta de 500 a 1500 s. Quien lo cubre acaba de descargar en 1510 y vuelve
    # a ``a``, que pide desde 1505, aunque en ``b`` espere otra pieza.
    rutas = {"CUL": (paso("a", 10),), "TAP": (paso("b", 60),)}
    ciclo = tuple(
        motor.FaseAtencion(s, manual, "fase") for s, manual in ((10, True), (20, False), (30, True))
    )
    res = simular_turnos(
        rutas,
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0, inicio_s=1505), motor.Llegadas("TAP", 2, 0, inicio_s=1450)],
        dotacion={"z": 2},
        grupo_por_recurso={"a": "z", "b": "z"},
        puestos_fijos={"z": ("a", "b")},
        fases={**fases_manuales(rutas), rutas["TAP"][0].suboperaciones[0].id: ciclo},
        bajas_turnos=[{}],
        pausas_sin_relevo=[{"z": 1}],
        pausa_sin_relevo_s=1000,
        ventana=(0, TURNO_S),
    )
    assert fines(res) == [1520]
    assert fines(res, "TAP") == [1510, 1570]


def test_averia_en_desplazamiento_reanuda_la_fase_manual_entera():
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0)],
        dotacion={"CUL": 1},
        grupo_por_recurso={"a": "CUL", "b": "CUL"},
        politica=_fallos(("b", 0, 12, 4)),
        tiempos_a_pie_s={(("a", 0), ("b", 0)): 10},
        desplazamiento_mantenedor_s=5,
        ventana=(0, 60),
    )
    assert res.proceso_s == {"a": 10, "b": 10}
    assert res.fines_reparacion_s == [17]
    assert fines(res) == [27]


def test_reloj_operativo_se_congela_al_bloquear_descarga():
    class MuestrasFijas:
        """Tiempos hasta el fallo y de reparación: 35, 5, 100 y 5 s."""

        valores = iter((35.0, 5.0, 100.0, 5.0))

        def standard_exponential(self, out):
            out[:] = [next(self.valores, 1e9) for _ in out]

    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 4, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": motor.LeyFallo(1, 1, reloj="operativo")}),
        rng_fallos=MuestrasFijas(),
        cadenas={("CUL", 1): (motor.Tramo("salida", "entrada", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1},
        plazas={"salida": 1},
        ventana=(0, 800),
    )
    assert res.fallos == 1
    assert res.inicios_reparacion_s == [115]
    assert res.terminadas["CUL"] == 4


def _mantenimiento(mec=0, elec=0, poli=0, reparto=1.0):
    return {
        "tecnicos": {"mec": mec, "elec": elec, "poli": poli},
        "reparto_mecanico": reparto,
        "rng_mantenimiento": np.random.default_rng(1),
    }


def test_especialidades_y_preventivo_se_contabilizan():
    res = simular_turnos(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 2},
        politica=_fallos(("m", 0, 2.0, 10.0), ("m", 1, 2.0, 10.0)),
        preventivo=(1, 3600.0, TURNO_S),
        ventana=(0, TURNO_S),
        **_mantenimiento(mec=1),
    )
    assert res.fallos == 2
    assert res.fallos_por_especialidad["mec"] == 2
    assert res.espera_mant_por_especialidad_s["mec"] == 10.0
    assert res.preventivo_ejecutado_s == 3600.0
    assert res.terminadas["CUL"] == 2


def test_preventivo_sigue_tras_las_admisiones_y_salta_la_pausa():
    res = simular_turnos(
        {"CUL": (paso("m", 10),)},
        {"m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        pausa_calendario=(TURNO_S, 2 * TURNO_S),
        # Dos turnos productivos, que con la pausa acaban en el reloj 3 * TURNO_S.
        preventivo=(1, 3600.0, 3 * TURNO_S),
        ventana=(0, TURNO_S),
        **_mantenimiento(mec=1),
    )
    # Un bloque en el primer turno y otro tras la pausa; ninguno durante ella.
    assert res.preventivo_ejecutado_s == 2 * 3600.0


def test_las_bajas_de_produccion_y_mantenimiento_aplazan_hasta_el_relevo():
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0)],
        politica=_fallos(("a", 0, 5, 4)),
        bajas_turnos=[{"mec": 1}, {"b": 1}, {}],
        ventana=(0, 3 * TURNO_S),
        **_mantenimiento(mec=1, elec=1),
    )
    assert res.fines_reparacion_s == [TURNO_S + 4]
    assert fines(res) == [2 * TURNO_S + 10]


def test_paradas_encadenadas_cuentan_la_espera_sin_cargar_la_pieza_de_la_cola():
    res = simular_turnos(
        {"CUL": (paso("a", 100),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        politica=_fallos(("a", 0, 10, 40)),
        # La primera se pide con la avería en curso; la segunda, mientras la primera
        # espera.
        paradas_fijadas=(("a", 0, 20, 30), ("a", 0, 25, 30)),
        ventana=(0, 1000),
    )
    assert [p[2:] for p in res.paradas_hechas] == [(20, 80, 30, False), (25, 110, 30, False)]
    assert res.fallos == 1
    # Solo la pieza interrumpida sufre la avería y las dos paradas.
    assert [t for t in res.averia_pieza_s.values() if t] == [100]
    assert fines(res) == [200, 300]


@pytest.mark.parametrize(
    ("elec", "fallo_c", "parada_s", "fines_reparacion", "hecha"),
    [
        # El preventivo pedido en t=10 espera al correctivo de 'c' pedido en t=20. 'b' sigue
        # disponible hasta que hay técnico, acaba en t=70 la pieza de 'a' y para entonces.
        (0, 20.0, 10.0, [55, 65, 90], ("b", 0, 10.0, 90, 20, True)),
        # Con 'elec' libre atiende el preventivo y 'c' espera a 'mec'.
        (1, 10.0, 15.0, [35, 55, 65], ("b", 0, 15.0, 35, 20, True)),
    ],
)
def test_correctivo_tiene_prioridad_sobre_parada_preventiva(
    elec, fallo_c, parada_s, fines_reparacion, hecha
):
    res = simular_turnos(
        {"CUL": (paso("a", 10), paso("b", 10), paso("c", 10))},
        {"a": 1, "b": 1, "c": 1},
        [motor.Llegadas("CUL", 1, 0)],
        politica=_fallos(("a", 0, 5.0, 50.0), ("c", 0, fallo_c, 10.0)),
        paradas_fijadas=(("b", 0, parada_s, 20.0, True),),
        ventana=(0, 500),
        **_mantenimiento(mec=1, elec=elec),
    )
    assert res.fines_reparacion_s == fines_reparacion
    assert res.paradas_hechas == [hecha]


@pytest.mark.parametrize(
    ("piezas", "parada_desde"),
    [
        # Acaba el ciclo en curso y, sin más trabajo, para.
        (1, 2_000),
        # Con cola espera al primer hueco si llega dentro del turno.
        (3, 6_000),
        # Con cola permanente para al fin del primer ciclo pasado un turno desde el aviso.
        (30, 30_000),
    ],
)
def test_el_preventivo_no_corta_el_ciclo_y_busca_un_hueco(piezas, parada_desde):
    res = simular_turnos(
        {"CUL": (paso("a", 2_000),)},
        {"a": 1},
        [motor.Llegadas("CUL", piezas, 0)],
        paradas_fijadas=(("a", 0, 500.0, 100.0, True),),
        ventana=(0, 90_000),
        **_mantenimiento(poli=1),
    )
    assert res.paradas_hechas == [("a", 0, 500.0, parada_desde + 100, 100, True)]
    assert res.preventivo_fijado_por_recurso_s["a"] == pytest.approx(100.0)
    assert not any(res.averia_pieza_s.values())


@pytest.mark.parametrize(
    ("reparto", "reparacion_s", "desplazamiento_s", "duracion_efectiva"),
    [
        # Mecánica larga: ni el desplazamiento ni la verificación la inflan.
        (1.0, 80, 10, 80),
        # Mecánica corta: suelo = desplazamiento + verificación.
        (1.0, 20, 10, 40),
        # Eléctrica corta: suelo = solo desplazamiento, sin verificación.
        (0.0, 5, 10, 10),
        # Eléctrica larga: no se infla.
        (0.0, 20, 10, 20),
    ],
)
def test_reparacion_de_averia_incluye_desplazamiento_y_verificacion_como_suelo(
    reparto, reparacion_s, desplazamiento_s, duracion_efectiva
):
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        politica=_fallos(("a", 0, 5, reparacion_s)),
        desplazamiento_mantenedor_s=desplazamiento_s,
        verificacion_s={"a": 30},
        ventana=(0, 1000),
        **_mantenimiento(mec=1, elec=1, reparto=reparto),
    )
    assert res.fines_reparacion_s == [5 + duracion_efectiva]
    assert res.reparacion_s == duracion_efectiva
    assert res.preparacion_s["a"] == 0
    assert res.proceso_s["a"] == 20
    assert fines(res) == [10 + duracion_efectiva, 20 + duracion_efectiva]


def test_espera_de_tecnico_se_cuenta_aparte_del_suelo_de_reparacion():
    res = simular_turnos(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 2},
        politica=_fallos(("m", 0, 2, 50), ("m", 1, 2, 15)),
        desplazamiento_mantenedor_s=10,
        verificacion_s={"m": 20},
        ventana=(0, 1000),
        **_mantenimiento(mec=1, reparto=1.0),
    )
    assert res.espera_mantenimiento_s == 50
    assert res.fines_reparacion_s == [52, 82]
    assert res.reparacion_s == 80
    assert res.preparacion_s["m"] == 0
    assert fines(res) == [60, 90]


def test_parada_fijada_no_preventiva_verifica_primera_pieza():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        paradas_fijadas=(("a", 0, 5.0, 20.0, False),),
        verificacion_s={"a": 30},
        ventana=(0, 1000),
    )
    assert res.reparacion_s == 20
    assert res.preparacion_s["a"] == 30
    assert fines(res) == [60, 70]


def test_cada_apertura_calienta_las_maquinas_y_comprueba_su_primera_pieza():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 2},
        [motor.Llegadas("CUL", 3, 0)],
        dotacion={"a": 2},
        aperturas_s=(0,),
        calentamiento_s={"a": 100},
        verificacion_s={"a": 30},
        ventana=(0, 1000),
    )
    # Las dos máquinas se calientan a la vez y comprueban su primera pieza; la tercera, no.
    assert fines(res) == [140, 140, 150]


def test_la_apertura_calienta_despues_del_ciclo_que_estaba_en_curso():
    res = simular_turnos(
        {"CUL": (paso("a", 50),)},
        {"a": 1},
        [motor.Llegadas("CUL", 2, 0)],
        aperturas_s=(20,),
        calentamiento_s={"a": 100},
        verificacion_s={"a": 30},
        ventana=(0, 1000),
    )
    # La pieza en curso acaba como si hubiera salido antes del cierre; la otra paga todo.
    assert fines(res) == [50, 50 + 100 + 50 + 30]


def test_dos_preventivos_seguidos_en_una_maquina_se_registran_los_dos():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 1, 0)],
        paradas_fijadas=(("a", 0, 100.0, 50.0, True), ("a", 0, 120.0, 30.0, True)),
        ventana=(0, 6000),
        **_mantenimiento(poli=1),
    )
    assert res.paradas_hechas == [
        ("a", 0, 100, 150, 50, True),
        ("a", 0, 120, 180, 30, True),
    ]
    assert res.preventivo_fijado_por_recurso_s["a"] == pytest.approx(80.0)


def test_un_preventivo_sin_especialidades_no_quita_el_suelo_de_una_averia_posterior():
    res = simular_turnos(
        {"CUL": (paso("a", 10),)},
        {"a": 1},
        [motor.Llegadas("CUL", 1, 0)],
        paradas_fijadas=(("a", 0, 0.0, 50.0, True),),
        politica=_fallos(("a", 0, 55, 20)),
        verificacion_s={"a": 30},
        ventana=(0, 1000),
    )
    assert res.reparacion_s == 50 + 30
    assert res.preparacion_s["a"] == 0
    assert fines(res) == [50 + 10 + 30]


def test_un_ciclo_que_no_se_retoma_repite_el_paso_tras_la_cuarentena():
    rutas = {"CUL": (paso("horno", 100, piezas=2),)}
    fases = {
        "horno": (motor.FaseAtencion(10, True, "carga"), motor.FaseAtencion(90, False, "ciclo"))
    }

    def correr(instante_fallo):
        res = simular_turnos(
            rutas,
            {"horno": 1},
            [motor.Llegadas("CUL", 2, 0)],
            fases=fases,
            politica=_fallos(("horno", 0, instante_fallo, 20)),
            cuarentena_interrumpidos_s={"horno": 500},
            ventana=(0, 5000),
        )
        assert res.en_curso == 0
        return fines(res)

    # Cortado a mitad del ciclo: 50 + 20 de reparación + 500 de cuarentena + 100 del paso.
    assert correr(50) == [670, 670]
    # Durante la carga no hay ciclo que perder.
    assert correr(5) == [120, 120]


def test_el_lote_apartado_en_el_primer_paso_no_repite_la_cadena_de_entrada():
    res = simular_turnos(
        {"CUL": (paso("horno", 100), paso("b", 10))},
        {"horno": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0)],
        fases={
            "horno": (motor.FaseAtencion(100, False, "ciclo"),),
            "b": (motor.FaseAtencion(10, True, "carga"),),
        },
        cadenas={("CUL", 0): (motor.Tramo("almacen", "entrada", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 1},
        plazas={"entrada": 1},
        politica=_fallos(("horno", 0, 50, 20)),
        cuarentena_interrumpidos_s={"horno": 500},
        ventana=(0, 5000),
    )
    # Llega en t=10, se corta en t=50, sale de cuarentena en t=570 y repite el paso.
    assert fines(res) == [50 + 20 + 500 + 100 + 10]
    assert res.manutencion["tramos"]["CUL", 0, 0]["viajes"] == 1


class _Alternos:
    """Sorteo de especialidad: la primera avería es mecánica y la segunda eléctrica."""

    valores = (0.0, 0.9)

    def random(self, out):
        out[:] = [self.valores[i % 2] for i in range(len(out))]


@pytest.mark.parametrize(
    ("tecnicos", "reparto", "paradas", "fallos", "fines_reparacion"),
    [
        # Una parada (cualquiera) toma 'elec' y deja 'mec' y 'poli' a las averías.
        (
            {"mec": 1, "elec": 1, "poli": 1},
            1.0,
            [("a", 0)],
            [("b", 1), ("c", 2)],
            [100, 101, 102],
        ),
        # Un preventivo mezcla tareas mecánicas y eléctricas y toma 'poli', no 'elec'.
        (
            {"mec": 1, "elec": 1, "poli": 1},
            1.0,
            [("a", 0, True)],
            [("b", 1), ("c", 2)],
            [100, 101, 200],
        ),
        # Sin 'poli', el preventivo toma 'elec' y deja 'mec' a la avería mecánica.
        ({"mec": 1, "elec": 1}, 1.0, [("a", 0, True)], [("b", 1)], [100, 101]),
        # Sin 'elec' toma 'mec' antes que 'poli', que queda para la avería eléctrica.
        ({"mec": 1, "poli": 1}, 0.0, [("a", 0)], [("b", 1)], [100, 101]),
        # La avería mecánica prefiere 'mec', y 'poli' queda para la eléctrica.
        ({"mec": 1, "poli": 1}, 0.5, [], [("a", 0), ("b", 1)], [100, 101]),
        # Con los tres ocupados la cuarta petición espera al primero que acaba.
        (
            {"mec": 1, "elec": 1, "poli": 1},
            1.0,
            [("a", 0), ("b", 0), ("c", 0), ("d", 0)],
            [],
            [100, 100, 100, 200],
        ),
    ],
    ids=[
        "elec_primero",
        "preventivo_poli",
        "preventivo_elec_antes_que_mec",
        "mec_antes_que_poli",
        "averia_mec",
        "poli_y_espera",
    ],
)
def test_orden_de_tecnicos(tecnicos, reparto, paradas, fallos, fines_reparacion):
    recursos = "abcd"
    opciones = _mantenimiento(**tecnicos, reparto=reparto)
    if reparto == 0.5:
        opciones["rng_mantenimiento"] = _Alternos()
    res = simular_turnos(
        {"CUL": (paso("a", 1),), "TAP": tuple(paso(r, 1) for r in recursos[1:])},
        dict.fromkeys(recursos, 1),
        [],
        politica=_fallos(*((r, 0, t, 100) for r, t in fallos)),
        paradas_fijadas=[(r, 0, t, 100, *p) for r, t, *p in paradas],
        ventana=(0, 500),
        **opciones,
    )
    assert res.fines_reparacion_s == fines_reparacion


def test_un_corte_parcial_deja_libre_al_unico_mantenedor_sin_especialidades():
    res = simular_turnos(
        {"CUL": (paso("m", 100),)},
        {"m": 2},
        [motor.Llegadas("CUL", 2, 0)],
        dotacion={"m": 2},
        ventana=(0, 200),
        paradas_fijadas=[("m", 0, 10, 50), ("m", 1, 20, 5)],
        corte_electrico=(10, 50),
    )
    assert res.fines_reparacion_s == [25, 60]
    assert res.espera_mantenimiento_s == 0


def test_corte_electrico_acaba_a_la_vez_y_sin_tecnico():
    # Tres máquinas cortadas en t=10 durante 50 s y un solo técnico: todas vuelven en
    # t=60 y a cada pieza le quedan 90 s.
    res = simular_turnos(
        {"CUL": (paso("m", 100),)},
        {"m": 3},
        [motor.Llegadas("CUL", 3, 0)],
        dotacion={"m": 3},
        paradas_fijadas=[("m", i, 10, 50) for i in range(3)],
        corte_electrico=(10, 50),
        ventana=(0, 1000),
        **_mantenimiento(mec=1),
    )
    assert res.fines_reparacion_s == [60, 60, 60]
    assert res.espera_mantenimiento_s == 0
    assert fines(res) == [150, 150, 150]
    assert res.fallos == 0


def test_una_parada_fijada_no_altera_la_ley_de_reloj_de_pared():
    class Unos:
        """Generador cuyos sorteos valen siempre 1."""

        def standard_exponential(self, out):
            out[:] = 1.0

    def fallos(paradas):
        res = simular_turnos(
            {"CUL": (paso("m", 1),)},
            {"m": 1},
            [motor.Llegadas("CUL", 1, 0)],
            politica=motor.Politica(ley=motor.LeyFallo(100.0, 10.0, 20, "pared")),
            rng_fallos=Unos(),
            paradas_fijadas=paradas,
            horizonte_s=500,
            ventana=(0, 500),
        )
        return res.fallos

    assert fallos([("m", 0, t, 5) for t in (20, 40, 60)]) == fallos([]) == 4
    # Pedida durante la reparación de t=100: la siguiente avería cuenta desde el fin de ambas.
    assert fallos([("m", 0, 105, 5)]) == 4
    # La avería de t=100 cae con la máquina ya parada y no cuenta, pero la ley continúa.
    assert fallos([("m", 0, 95, 20)]) == 3


def test_la_traza_no_asigna_una_persona_a_dos_fases_a_la_vez():
    res = _con_personal(
        {"CUL": (paso("a", 7), paso("b", 11)), "TAP": (paso("c", 5),)},
        {"a": 2, "b": 2, "c": 1},
        [motor.Llegadas("CUL", 40, 6), motor.Llegadas("TAP", 40, 6)],
        dotacion={"z": 3},
        grupo_por_recurso=dict.fromkeys("abc", "z"),
        politica=motor.Politica(ley=motor.LeyFallo(30.0, 4.0), cv_proceso=0.2),
        rng_ciclos=np.random.default_rng(1),
        rng_fallos=np.random.default_rng(2),
    )
    assert res.fallos > 5 and res.pico_cola_personal["z"] > 0
    libre = [0.0] * 3
    for fase in sorted(res.traza_personal, key=lambda f: (f["inicio_s"], f["fin_s"])):
        assert fase["solicitud_s"] <= fase["inicio_s"] <= fase["fin_s"]
        assert libre[fase["persona"]] <= fase["inicio_s"]
        libre[fase["persona"]] = fase["fin_s"]


@pytest.mark.parametrize(
    ("mttr_s", "sigma", "a_t"),
    [
        (45 * 60.0, 0.95, 0.996),
        (4 * 3600.0, 1.0, 0.980),
    ],
)
def test_reparacion_lognormal_conserva_media_sigma_y_disponibilidad(mttr_s, sigma, a_t):
    unidades = 10
    mttf_s = mttr_s * a_t / (1.0 - a_t)
    res = motor.simular(
        {"CUL": (paso("m", 500.0 * mttf_s),)},
        {"m": unidades},
        [motor.Llegadas("CUL", unidades, 0)],
        politica=motor.Politica(
            mantenedores=unidades,
            ley=motor.LeyFallo(
                mttf_s,
                mttr_s,
                max_fallos_por_unidad=1000,
                reloj=motor.RELOJ_OPERATIVO,
                sigma_reparacion=sigma,
            ),
        ),
        rng_fallos=np.random.default_rng(42),
        conservar_intervalos=False,
    )
    assert not res.tope_fallos_alcanzado
    assert res.espera_mantenimiento_s == 0.0
    duraciones = np.subtract(res.fines_reparacion_s, res.inicios_reparacion_s)
    assert len(duraciones) == res.fallos > 4000
    assert duraciones.mean() == pytest.approx(mttr_s, rel=0.05)
    assert np.log(duraciones).std(ddof=1) == pytest.approx(sigma, abs=0.03)
    a_t_obs = res.proceso_s["m"] / (res.proceso_s["m"] + res.reparacion_por_recurso_s["m"])
    assert 1.0 - a_t_obs == pytest.approx(1.0 - a_t, rel=0.08)


@pytest.mark.parametrize(
    "bajas, de_x, de_y", [(0, {0, 1}, {2, 3}), (1, {0}, {2, 3}), (2, {0}, {2})]
)
def test_cada_cuadrilla_atiende_su_tramo_y_las_bajas_se_reparten_entre_ellas(bajas, de_x, de_y):
    res = simular_turnos(
        {"CUL": (paso("m", 100),)},
        {"m": 4},
        [motor.Llegadas("CUL", 40, 0)],
        dotacion={"g": 4},
        grupo_por_recurso={"m": "g"},
        cuadrillas={
            "g": motor.Cuadrillas({"x": 2, "y": 2}, ("x", "y"), {"m": ((0, "x"), (2, "y"))})
        },
        bajas_turnos=[{"g": bajas}],
        ventana=(0, 28_800),
    )
    assert res.terminadas["CUL"] == 40
    atienden = {(f["unidad"], f["persona"]) for f in res.traza_personal}
    assert {p for u, p in atienden if u < 2} == de_x
    assert {p for u, p in atienden if u >= 2} == de_y
