"""Lotes, bloqueos, preparaciones, opciones admitidas y fallos sin personal."""

import numpy as np
import pytest
from ayudas_motor import TURNO_S, colas_en, fases_manuales, fines, paso, simular_turnos

from simulador import motor


def _fines_paso(resultado):
    """Fin de la última operación de cada pieza."""
    return [
        resultado.intervalos["CUL", i][-1][2]
        for i in range(resultado.terminadas["CUL"])
    ]


def test_lote_de_cuatro_no_ocupa_hasta_cerrarlo():
    resultado = motor.simular(
        {"CUL": (paso("m", 20, piezas=4),)},
        {"m": 1},
        [motor.Llegadas("CUL", 8, 5)],
        comprobar=True,
    )
    assert resultado.terminadas["CUL"] == 8
    assert resultado.proceso_s["m"] == 40
    assert resultado.makespan_s == 55
    assert resultado.formacion_media_s["CUL"] == 7.5
    assert _fines_paso(resultado) == [35, 35, 35, 35, 55, 55, 55, 55]


def test_buffer_cero_retiene_la_maquina_anterior():
    resultado = motor.simular(
        {"CUL": (paso("a", 5), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 2, 0)],
        cola_max={"b": 0},
        comprobar=True,
    )
    assert _fines_paso(resultado) == [15, 25]
    assert resultado.proceso_s == {"a": 10, "b": 20}
    assert resultado.bloqueo_s["a"] == 5
    assert resultado.makespan_s == 25


def test_preparacion_global_conserva_los_segundos_con_dos_unidades():
    resultado = motor.simular(
        {"CUL": (paso("m", 10, preparacion_s=100, lote=20),)},
        {"m": 2},
        [motor.Llegadas("CUL", 40, 0)],
        comprobar=True,
    )
    assert resultado.preparacion_s["m"] == 200
    assert resultado.proceso_s["m"] == 400
    assert resultado.segundos_por_pieza("m", 40) == 15


def test_un_centro_compartido_cambia_de_amarre_por_campanas():
    # 'c' hace el primer paso y el tercero. Una unidad queda fija en cada uno y la compartida
    # pasa al tercero cuando hay cuatro piezas esperando y ya ha hecho cuatro.
    ruta = (
        motor.Paso("c", 1, (motor.Suboperacion("bruto", 10, 100, 0, "bruto"),)),
        paso("b", 1),
        motor.Paso("c", 1, (motor.Suboperacion("fino", 60, 100, 0, "fino"),)),
    )

    def tramos(campanas):
        res = motor.simular(
            {"CUL": ruta}, {"c": 3, "b": 1}, [motor.Llegadas("CUL", 12, 0)], campanas=campanas, comprobar=True
        )
        assert res.terminadas["CUL"] == 12
        por_unidad = {}
        for operaciones in res.intervalos.values():
            for nombre, inicio, _, unidad in operaciones:
                if nombre != "b":
                    por_unidad.setdefault(unidad, []).append((inicio, nombre))
        return [[nombre for _, nombre in sorted(por_unidad[u])] for u in range(3)], res.preparacion_s["c"]

    unidades, preparacion_s = tramos({"c": 4})
    assert set(unidades[0]) == {"bruto"} and set(unidades[1]) == {"fino"}
    # Un solo cambio de amarre, con su preparación: ya no llega bruto para volver atrás.
    assert unidades[2] == ["bruto"] * 4 + ["fino"] * (len(unidades[2]) - 4)
    assert len(unidades[2]) >= 8
    assert preparacion_s == 100
    # Sin campañas las tres alternan sin coste.
    assert tramos({})[1] == 0


def test_la_variacion_de_la_preparacion_no_altera_el_proceso():
    def correr(cv):
        return motor.simular(
            {"CUL": (paso("m", 10, preparacion_s=30, lote=5),)},
            {"m": 1},
            [motor.Llegadas("CUL", 500, 0)],
            politica=motor.Politica(cv_preparacion=cv),
            rng_ciclos=np.random.default_rng(7),
            comprobar=True,
        )

    fija, variable = correr(0.0), correr(0.3)
    assert variable.proceso_s == fija.proceso_s == {"m": 5000}
    assert fija.preparacion_s == {"m": 3000}
    # Con 100 cambios de media 30 s y cv 0,3, el error típico del total es 90 s.
    assert variable.preparacion_s["m"] != 3000
    assert variable.preparacion_s["m"] == pytest.approx(3000, abs=400)


def test_una_cesta_puede_abrir_varios_lotes_de_preparacion():
    resultado = motor.simular(
        {"CUL": (paso("m", 10, piezas=5, preparacion_s=3, lote=2),)},
        {"m": 1},
        [motor.Llegadas("CUL", 10, 0)],
        comprobar=True,
    )
    # La primera cesta abre tres lotes y la segunda continúa el tercero.
    assert _fines_paso(resultado) == [19] * 5 + [35] * 5


def test_el_fallo_en_el_instante_de_fin_no_toma_otra_pieza():
    resultado = motor.simular(
        {"CUL": (paso("m", 5),)},
        {"m": 1},
        [motor.Llegadas("CUL", 2, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("m", 0, 5.0, 10.0),)),
        comprobar=True,
    )
    assert _fines_paso(resultado) == [5, 20]
    assert resultado.reparacion_s == 10


def test_el_fallo_interrumpe_y_conserva_el_proceso():
    resultado = motor.simular(
        {"CUL": (paso("m", 8),)},
        {"m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        politica=motor.Politica(fallos=(motor.FalloExplicito("m", 0, 3.0, 10.0),)),
        comprobar=True,
    )
    assert resultado.proceso_s == {"m": 8}
    assert resultado.reparacion_s == 10
    assert resultado.espera_mantenimiento_s == 0
    tramos = resultado.intervalos[("CUL", 0)]
    assert tramos[0][1] == 0
    assert tramos[0][2] == 3
    assert tramos[-1][2] == 18


def test_el_destino_parado_en_vuelo_no_pierde_la_pieza():
    resultado = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 10))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0)],
        cola_max={"b": 0},
        traslados={("CUL", 1): 5.0},
        politica=motor.Politica(
            fallos=(motor.FalloExplicito("b", 0, 2.0, 10.0),),
        ),
        comprobar=True,
    )
    assert resultado.intervalos["CUL", 0][-1][2] == 22
    assert resultado.reparacion_s == 10


def test_reloj_operativo_congela_en_libre_y_separa_recursos():
    # La máquina 'a' trabaja 1 s cada 100 s; 'b' no tiene ley de fallo.
    rutas = {"CUL": (paso("a", 1.0), paso("b", 1.0))}
    res_op, res_pared = (
        motor.simular(
            rutas,
            {"a": 1, "b": 1},
            [motor.Llegadas("CUL", 50, 100.0)],
            politica=motor.Politica(
                leyes_por_recurso={"a": motor.LeyFallo(10.0, 2.0, 50, reloj)}
            ),
            rng_fallos=np.random.default_rng(20261116),
            comprobar=True,
        )
        for reloj in ("operativo", "pared")
    )
    assert res_op.fallos_por_recurso["b"] == 0
    assert res_op.reparacion_por_recurso_s["b"] == 0.0
    assert sum(res_op.fallos_por_recurso.values()) == res_op.fallos
    assert sum(res_op.reparacion_por_recurso_s.values()) == pytest.approx(
        res_op.reparacion_s
    )
    assert sum(res_op.espera_mantenimiento_por_recurso_s.values()) == pytest.approx(
        res_op.espera_mantenimiento_s
    )
    # Con 50 s operativos y MTTF de 10 s el reloj operativo falla unas 5 veces; el de
    # pared, sobre 5.000 s, alcanza el tope de 50 fallos.
    assert 1 <= res_op.fallos <= 15
    assert res_pared.fallos == 50
    # Los sucesos anulados del reloj operativo no alargan la corrida.
    ultimo_fin = max(t[2] for ops in res_op.intervalos.values() for t in ops)
    assert res_op.makespan_s == pytest.approx(ultimo_fin)


def test_wip_recurso_compartido_cuenta_cada_familia_una_vez():
    rutas = {f: (paso("recepcion", 10),) for f in ("CUL", "TAP")}
    res = simular_turnos(
        rutas,
        {"recepcion": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 1, 0)],
        ventana=(0, 1),
        cortes_s=(1,),
    )
    wip = colas_en(res, 1)["wip_etapas"]
    assert wip["CUL"]["etapas"][0]["wip_total"] == 1
    assert wip["TAP"]["etapas"][0]["wip_total"] == 1
    assert sum(wip[f]["etapas"][0]["en_maquina_ocupada"] for f in rutas) == 1
    assert sum(wip[f]["etapas"][0]["cola_recurso"] for f in rutas) == 1


def test_la_semilla_fija_la_variacion_del_ciclo():
    def makespan(semilla):
        return motor.simular(
            {"CUL": (paso("m", 100),)},
            {"m": 1},
            [motor.Llegadas("CUL", 5, 0)],
            politica=motor.Politica(cv_proceso=0.3),
            rng_ciclos=np.random.default_rng(semilla),
        ).makespan_s

    assert makespan(1) == makespan(1)
    assert makespan(1) != makespan(2)


def _caso_minimo(**opciones):
    return motor.simular(
        {"CUL": (paso("m", 8),)}, {"m": 1}, [motor.Llegadas("CUL", 1, 0)], **opciones
    )


def test_opcion_desconocida():
    with pytest.raises(TypeError):
        _caso_minimo(opcion_inexistente=1)


def test_las_llegadas_de_un_iterador_se_simulan_tras_validarlas():
    res = motor.simular(
        {"CUL": (paso("m", 1),)}, {"m": 1}, iter([motor.Llegadas("CUL", 2, 2)])
    )
    assert fines(res) == [1, 3]


@pytest.mark.parametrize(
    "serie",
    [
        motor.Llegadas("CUL", -1, 1),
        motor.Llegadas("CUL", 2**31, 1),
        motor.Llegadas("CUL", 1, -1),
        motor.Llegadas("CUL", 1, np.nan),
        motor.Llegadas("CUL", 1, 0, np.inf),
    ],
)
def test_rechaza_series_invalidas_antes_de_generar_llegadas(serie):
    with pytest.raises(ValueError):
        motor.simular({"CUL": (paso("m", 1),)}, {"m": 1}, [serie])


@pytest.mark.parametrize(
    "opciones",
    [
        {"politica": motor.Politica(cv_proceso=0.3)},
        {
            "politica": motor.Politica(
                ley=motor.LeyFallo(100.0, 10.0),
                fallos=(motor.FalloExplicito("m", 0, 1.0, 1.0),),
            ),
            "rng_fallos": np.random.default_rng(1),
        },
        {
            "dotacion": {"m": 1},
            "fases": {"m": (motor.FaseAtencion(7, True, "fase corta"),)},
        },
        {"turno_s": TURNO_S, "cadenas": {}, "ventana": (0, 100)},
        {"paradas_fijadas": [("m", 0, 1, 1)]},
        {"plazas": {"m:salida": 1}},
    ],
    ids=[
        "cv_sin_generador",
        "ley_y_fallos",
        "fases_no_suman",
        "turnos_sin_personal",
        "paradas_sin_turnos",
        "plazas_sin_cadenas",
    ],
)
def test_rechaza_opciones_incoherentes(opciones):
    with pytest.raises(ValueError):
        _caso_minimo(**opciones)


@pytest.mark.parametrize(
    "opciones",
    [
        {"turno_s": 0.0},
        {"solape_relevo_s": TURNO_S + 1},
        {"auditorias": {("CUL", 3): (motor.Auditoria("cmm", 1, 5, 1),)}},
        {"auditorias": {("CUL", 1): (motor.Auditoria("cmm", 0, 5, 1),)}},
        {"agrupacion_traslado_lab": 0},
        {"calibracion_cmm_cada_s": -10.0, "calibracion_cmm_duracion_s": 5.0},
        {"retornos_calidad": (motor.RetornoCalidad("CUL", 2, 0, 1, 1.0),)},
        {"retornos_calidad": (motor.RetornoCalidad("CUL", 1, 0, 0, 1.0),)},
        {"colas_horarias": {("CUL", 1, 0): "no_existe"}},
        {
            "cadenas": {("CUL", 0): (motor.Tramo("almacen", "a:entrada", "g", 1, 1, 1),)},
            "plazas": {"almacen": 5},
        },
    ],
)
def test_rechaza_datos_que_el_nucleo_no_puede_leer(opciones):
    base = {
        "dotacion": {"z": 2},
        "grupo_por_recurso": {"a": "z", "b": "z"},
        "cadenas": {("CUL", 1): (motor.Tramo("a:salida", "b:entrada", "g", 1, 1, 1),)},
        "flota": {"g": 1},
        "ventana": (0, 100),
    }
    with pytest.raises(ValueError):
        simular_turnos(
            {"CUL": (paso("a", 1), paso("b", 1))},
            {"a": 1, "b": 1},
            [motor.Llegadas("CUL", 1, 0)],
            **(base | opciones),
        )


def test_un_fallo_del_generador_interrumpe_la_corrida():
    class Roto:
        """Generador que falla al sortear."""

        def standard_normal(self, out):
            raise RuntimeError("generador roto")

    # Si el núcleo usara el bloque fallido, el segundo evento ocultaría la excepción.
    with pytest.raises(RuntimeError, match="generador roto"):
        _caso_minimo(
            politica=motor.Politica(cv_proceso=0.2), rng_ciclos=Roto(), limite_eventos=1
        )


def test_el_limite_de_eventos_sigue_siendo_un_fallo_de_ejecucion():
    with pytest.raises(RuntimeError, match="límite de eventos"):
        _caso_minimo(limite_eventos=1)


def test_rechaza_familia_desconocida():
    rutas = {"XXX": (paso("m", 8),)}
    with pytest.raises(ValueError):
        motor.simular(
            rutas,
            {"m": 1},
            [motor.Llegadas("XXX", 1, 0)],
            dotacion={"m": 1},
            fases=fases_manuales(rutas),
        )


def test_colas_horarias_dan_el_maximo_de_cada_hora():
    # 'a' entrega una pieza por segundo y el único carro sale cada 3.600 s (1, 3.601,
    # ...): esperan 4 piezas en la hora 0 y cada salida posterior resta una.
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 5, 0)],
        cadenas={("CUL", 1): (motor.Tramo("sal", "ent", "g", 1, 1800, 1800, 0, 0),)},
        flota={"g": 1},
        ventana=(0, 20_000),
        colas_horarias={("CUL", 1, 0): None},
        comprobar=True,
    )
    assert res.cola_horaria[("CUL", 1, 0)] == {0: 4, 1: 4, 2: 3, 3: 2, 4: 1}
    assert fines(res) == [1802, 5402, 9002, 12602, 16202]
