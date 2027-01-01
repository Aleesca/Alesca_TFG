"""Lotes, bloqueos, preparaciones, opciones admitidas y fallos sin personal."""

import numpy as np
import pytest
from ayudas_motor import colas_en, fines, paso, simular_turnos

from simulador import motor


def _fines_paso(resultado):
    """Fin de la última operación de cada pieza."""
    return [resultado.intervalos["CUL", i][-1][2] for i in range(resultado.terminadas["CUL"])]


def test_herramienta_nueva_por_unidad_y_cambio_antes_de_exceder_su_vida():
    res = motor.simular(
        {"CUL": (paso("m", 10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 5, 0)],
        reposicion_herramienta={"m": (2, 7)},
        comprobar=True,
    )
    assert _fines_paso(res) == [10, 10, 20, 20, 37]
    assert res.preparacion_s["m"] == 7


@pytest.mark.parametrize(
    "opciones", [{"escalonar_herramientas": True}, {"recargas_preajustadas": ("m",)}]
)
def test_no_se_configura_un_cambio_sin_herramienta(opciones):
    with pytest.raises(ValueError, match="sin reposición"):
        motor.simular({"CUL": (paso("m", 1),)}, {"m": 1}, [motor.Llegadas("CUL", 1, 0)], **opciones)


def test_escalonamiento_redondea_hacia_abajo():
    res = motor.simular(
        {"CUL": (paso("m", 1),)},
        {"m": 3},
        [motor.Llegadas("CUL", 21, 10)],
        reparto_rotativo=True,
        escalonar_herramientas=True,
        reposicion_herramienta={"m": (4, 2)},
        comprobar=True,
    )
    assert [i for i, fin in enumerate(_fines_paso(res)) if fin == i * 10 + 3] == [8, 10, 12, 20]


@pytest.mark.parametrize(("preajustadas", "fin"), [((), 57), (("m",), 37)])
def test_recarga_solo_exime_su_propia_verificacion(preajustadas, fin):
    res = simular_turnos(
        {"CUL": (paso("m", 10),)},
        {"m": 1},
        [motor.Llegadas("CUL", 3, 0)],
        ventana=(0, 100),
        verificacion_s={"m": 20},
        reposicion_herramienta={"m": (2, 7)},
        recargas_preajustadas=preajustadas,
        registrar_eventos=True,
    )
    assert fines(res) == [10, 20, fin]
    cambios = [f["intervencion"] for f in res.eventos["fases"] if not f["fase"]]
    assert cambios == (["recarga"] if preajustadas else ["sustitucion", "verificacion"])


@pytest.mark.parametrize("preajustadas", [(), ("m",)])
def test_una_verificacion_por_pieza_aunque_coincidan_apertura_reglaje_y_desgaste(preajustadas):
    res = simular_turnos(
        {"CUL": (paso("m", 10, preparacion_s=5, lote=2),)},
        {"m": 1},
        [motor.Llegadas("CUL", 4, 0)],
        ventana=(0, 100),
        aperturas_s=(0,),
        recargas_preajustadas=preajustadas,
        verificacion_s={"m": 20},
        reposicion_herramienta={"m": (2, 7)},
    )
    assert fines(res) == [35, 45, 87, 97]
    assert res.preparacion_s["m"] == 57


@pytest.mark.parametrize(
    ("rotar", "local", "esperado"), [(False, True, 5), (True, False, 5), (True, True, 10)]
)
def test_reparto_y_contador_independientes(rotar, local, esperado):
    res = motor.simular(
        {"CUL": (paso("m", 1, preparacion_s=5, lote=10),)},
        {"m": 2},
        [motor.Llegadas("CUL", 4, 10)],
        reparto_rotativo=rotar,
        reglaje_por_unidad=local,
        comprobar=True,
    )
    assert [res.intervalos["CUL", i][0][-1] for i in range(4)] == (
        [0, 1, 0, 1] if rotar else [0] * 4
    )
    assert res.preparacion_s["m"] == esperado


def test_sin_verificar_reglaje_se_mantiene_la_comprobacion_de_apertura():
    res = simular_turnos(
        {"CUL": (paso("m", 10, preparacion_s=5),)},
        {"m": 1},
        [motor.Llegadas("CUL", 2, 0)],
        ventana=(0, 100),
        aperturas_s=(0,),
        verificacion_s={"m": 20},
        verificar_reglaje=False,
    )
    assert fines(res) == [35, 50]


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
    def tramos(campanas, lote_fino=0, verificar_s=0):
        ruta = (
            motor.Paso("c", 1, (motor.Suboperacion("bruto", 10, 50, 0, "bruto"),)),
            paso("b", 1),
            motor.Paso("c", 1, (motor.Suboperacion("fino", 60, 100, lote_fino, "fino"),)),
        )
        res = simular_turnos(
            {"CUL": ruta},
            {"c": 3, "b": 1},
            [motor.Llegadas("CUL", 12, 0)],
            campanas=campanas,
            ventana=(0, 2000),
            dotacion={"c": 3, "b": 1},
            verificacion_s={"c": verificar_s},
        )
        assert res.terminadas["CUL"] == 12
        por_unidad = {}
        for operaciones in res.intervalos.values():
            for nombre, inicio, _, unidad in operaciones:
                if nombre != "b":
                    por_unidad.setdefault(unidad, []).append((inicio, nombre))
        return [
            [nombre for _, nombre in sorted(por_unidad[u])] for u in range(3)
        ], res.preparacion_s["c"]

    unidades, preparacion_s = tramos({"c": 4})
    assert set(unidades[0]) == {"bruto"} and set(unidades[1]) == {"fino"}
    # Un solo cambio de amarre, con su preparación: ya no llega bruto para volver atrás.
    assert unidades[2] == ["bruto"] * 4 + ["fino"] * (len(unidades[2]) - 4)
    assert len(unidades[2]) >= 8
    assert preparacion_s == 100
    assert tramos({"c": 4}, verificar_s=20)[1] == 100 + 20
    # Si cada pieza fina abre lote, montar el útil no añade otra preparación.
    assert tramos({"c": 4}, lote_fino=1)[1] == 1200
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
            politica=motor.Politica(leyes_por_recurso={"a": motor.LeyFallo(10.0, 2.0, 50, reloj)}),
            rng_fallos=np.random.default_rng(20261116),
            comprobar=True,
        )
        for reloj in ("operativo", "pared")
    )
    assert res_op.fallos_por_recurso["b"] == 0
    assert res_op.reparacion_por_recurso_s["b"] == 0.0
    assert sum(res_op.fallos_por_recurso.values()) == res_op.fallos
    assert sum(res_op.reparacion_por_recurso_s.values()) == pytest.approx(res_op.reparacion_s)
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


def test_un_fallo_del_generador_interrumpe_la_corrida():
    class Roto:
        """Generador que falla al sortear."""

        def standard_normal(self, out):
            raise RuntimeError("generador roto")

    # Si el núcleo usara el bloque fallido, el segundo evento ocultaría la excepción.
    with pytest.raises(RuntimeError, match="generador roto"):
        _caso_minimo(politica=motor.Politica(cv_proceso=0.2), rng_ciclos=Roto(), limite_eventos=1)


def test_el_limite_de_eventos_sigue_siendo_un_fallo_de_ejecucion():
    with pytest.raises(RuntimeError, match="límite de eventos"):
        _caso_minimo(limite_eventos=1)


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
