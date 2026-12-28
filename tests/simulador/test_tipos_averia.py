"""Averías por tipo: técnico libre durante la espera, oficio de cada tipo y averías de vehículos."""

from dataclasses import replace

import numpy as np
import pytest
from ayudas_motor import fines, paso, simular_turnos

from simulador import motor


class Sorteos:
    """Generador que da por orden los valores indicados y después no provoca más averías."""

    def __init__(self, *exponenciales, azar=0.0):
        self.exponenciales, self.azar = exponenciales, azar

    def standard_exponential(self, out):
        out[:] = 1e12
        out[: len(self.exponenciales)] = self.exponenciales

    def random(self, out):
        out[:] = self.azar


def _ley(*tipos, ttf_s=1.0):
    media = sum(t.peso * t.media_reparacion_s for t in tipos)
    return motor.LeyFallo(ttf_s, media, reloj=motor.RELOJ_OPERATIVO, tipos=tipos)


CORTA = motor.TipoAveria("corta", 1.0, 1.0)
# El técnico desmonta en 20 s, vuelve a los 65 s para montar en 10 s y la máquina tarda 5 s más.
MAYOR = motor.TipoAveria(
    "mayor", 1.0, 100.0, trabajo_inicial_s=20, trabajo_final_s=10, rearranque_s=5
)


@pytest.mark.parametrize(
    ("fallo_b", "reparacion_b", "fin_a", "fin_b", "espera_a"),
    [
        # 'b' falla con el técnico en 'a' y la atiende en cuanto la deja a la espera del repuesto.
        (15, 10, 110, 40, 0),
        # El técnico está con 'b' cuando llega el repuesto de 'a' y monta al acabar.
        (90, 30, 135, 120, 25),
    ],
)
def test_el_tecnico_atiende_otra_averia_mientras_llega_el_repuesto(
    fallo_b, reparacion_b, fin_a, fin_b, espera_a
):
    res = motor.simular(
        {"CUL": (paso("a", 1000),), "TAP": (paso("b", 1000),)},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 1, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(MAYOR), "b": _ley(CORTA)}),
        rng_fallos_por_unidad={
            ("a", 0): Sorteos(10, 1),
            ("b", 0): Sorteos(fallo_b, reparacion_b),
        },
        comprobar=True,
    )
    assert fines(res) == [1000 + fin_a - 10]
    assert fines(res, "TAP") == [1000 + fin_b - fallo_b]
    assert res.espera_mantenimiento_por_recurso_s["a"] == espera_a
    assert res.reparacion_por_recurso_s["a"] == 100
    assert res.fallos_por_tipo == {"a": {"mayor": 1}, "b": {"corta": 1}}


def test_el_montaje_con_respaldo_en_marcha_deja_paso_a_una_maquina_parada():
    res = motor.simular(
        {
            "CUL": (paso("a", 1000),),
            "TAP": (paso("b", 1000),),
            "CIG": (paso("c", 1000),),
        },
        {"a": 1, "b": 1, "c": 1},
        [motor.Llegadas(f, 1, 0) for f in ("CUL", "TAP", "CIG")],
        politica=motor.Politica(
            leyes_por_recurso={"a": _ley(MAYOR), "b": _ley(CORTA), "c": _ley(CORTA)}
        ),
        rng_fallos_por_unidad={
            ("a", 0): Sorteos(10, 1),
            ("b", 0): Sorteos(90, 30),
            ("c", 0): Sorteos(100, 50),
        },
        respaldos={"a": (15, 1.0)},
        comprobar=True,
    )
    # El respaldo cubre 'a' desde t=25. Su montaje se pide en t=95, pero al acabar 'b' en t=120
    # el técnico va antes a 'c', parada desde t=100.
    assert fines(res) == [1015]
    assert fines(res, "CIG") == [1000 + 170 - 100]
    assert res.pendiente["cola de mantenimiento"] == 0
    assert res.makespan_s == 1070


def test_la_pieza_de_una_averia_mayor_repite_el_paso_en_otra_maquina():
    mayor = replace(MAYOR, media_reparacion_s=5000.0, apartado_s=7)
    res = motor.simular(
        {"CUL": (paso("a", 1000),)},
        {"a": 2},
        [motor.Llegadas("CUL", 3, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(mayor)}),
        rng_fallos_por_unidad={("a", 0): Sorteos(10, 1), ("a", 1): Sorteos()},
        comprobar=True,
    )
    # La primera pieza sale a los 30 s y va detrás de la que ya esperaba, sin aguardar a que la
    # máquina vuelva en t=5010.
    assert fines(res) == [3000, 1000, 2000]
    assert res.averia_pieza_s["CUL", 0] == 20
    assert res.reparacion_por_recurso_s["a"] == 5000


def test_una_parada_fijada_larga_suelta_la_pieza_y_al_tecnico():
    mayor = replace(MAYOR, apartado_s=7)
    res = simular_turnos(
        {"CUL": (paso("a", 1000),), "TAP": (paso("b", 1000),)},
        {"a": 2, "b": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 1, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(mayor), "b": _ley(CORTA)}),
        rng_fallos_por_unidad={
            ("a", 0): Sorteos(),
            ("a", 1): Sorteos(),
            ("b", 0): Sorteos(15, 10),
        },
        paradas_fijadas=(("a", 0, 10, 5000, False),),
        ventana=(0, 10000),
    )
    # La pieza sale con el técnico a los 30 s y repite el paso en la otra máquina.
    assert fines(res) == [1037]
    assert fines(res, "TAP") == [1025]
    assert res.reparacion_por_recurso_s["a"] == 5000


def test_una_reparacion_mas_corta_que_las_visitas_deja_la_pieza_y_al_tecnico_en_la_maquina():
    corta = replace(MAYOR, media_reparacion_s=30.0, apartado_s=7)
    res = motor.simular(
        {"CUL": (paso("a", 1000),)},
        {"a": 2},
        [motor.Llegadas("CUL", 1, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(corta)}),
        rng_fallos_por_unidad={("a", 0): Sorteos(10, 1), ("a", 1): Sorteos()},
        comprobar=True,
    )
    assert fines(res) == [1030]
    assert res.reparacion_por_recurso_s["a"] == 30


def test_el_respaldo_no_vuelve_hasta_que_acaba_la_reparacion_que_cubre():
    # El respaldo cubre 'a' desde t=25. Su montaje se pide en t=95, pero el técnico sigue con 'b'
    # hasta t=290. Cuando 'a' vuelve a fallar en t=125, el respaldo aún es la máquina que produce.
    res = motor.simular(
        {"CUL": (paso("a", 1000),), "TAP": (paso("b", 1000),)},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 1, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(MAYOR), "b": _ley(CORTA)}),
        rng_fallos_por_unidad={
            ("a", 0): Sorteos(10, 1, 100, 1),
            ("b", 0): Sorteos(90, 200),
        },
        respaldos={"a": (15, 1.0)},
        comprobar=True,
    )
    assert res.fallos_por_tipo["a"] == {"mayor": 2}
    # Primera parada de 15 s. La segunda espera al técnico hasta t=290 y dura los 100 s enteros.
    assert fines(res) == [1000 + 15 + (290 - 125) + 100]


@pytest.mark.parametrize(("media_s", "segunda_s"), [(80.0, 0.0), (100.0, 2 * 20)])
def test_la_parte_fija_no_se_sortea(media_s, segunda_s):
    fija = motor.TipoAveria("mayor", 1.0, media_s, fija_s=80)
    res = motor.simular(
        {"CUL": (paso("a", 1000),)},
        {"a": 1},
        [motor.Llegadas("CUL", 1, 0)],
        politica=motor.Politica(leyes_por_recurso={"a": _ley(fija)}),
        rng_fallos_por_unidad={("a", 0): Sorteos(10, 0, 20, 2)},
        comprobar=True,
    )
    assert res.reparacion_s == 80 + (80 + segunda_s)
    assert res.ocupado_por_recurso_s == {"a": 1000}


def test_cada_tipo_conserva_su_frecuencia_su_duracion_y_su_oficio():
    unidades, ttf_s = 10, 1e5
    corta = motor.TipoAveria("corta", 0.9, 100.0, 0.5, mecanica=0.0)
    mayor = motor.TipoAveria("mayor", 0.1, 5000.0, 0.5, mecanica=1.0)
    proceso_s = 1000 * ttf_s
    res = simular_turnos(
        {"CUL": (paso("m", proceso_s),)},
        {"m": unidades},
        [motor.Llegadas("CUL", unidades, 0)],
        dotacion={"m": unidades},
        fases={"m": (motor.FaseAtencion(proceso_s, False, "ciclo"),)},
        politica=motor.Politica(
            ley=motor.LeyFallo(ttf_s, 590, 2000, motor.RELOJ_OPERATIVO, tipos=(corta, mayor))
        ),
        rng_fallos=np.random.default_rng(3),
        turno_s=1e9,
        solape_relevo_s=0.0,
        ventana=(0, 1e9),
        tecnicos={"mec": unidades, "elec": unidades, "poli": 0},
        reparto_mecanico=0.5,
        rng_mantenimiento=np.random.default_rng(1),
        registrar_traza=False,
        comprobar=False,
    )
    por_tipo = res.fallos_por_tipo["m"]
    assert sum(por_tipo.values()) == res.fallos > 9000
    assert por_tipo["mayor"] / res.fallos == pytest.approx(0.1, abs=0.01)
    assert res.fallos_por_especialidad == {
        "elec": por_tipo["corta"],
        "mec": por_tipo["mayor"],
    }
    assert res.reparacion_s / res.fallos == pytest.approx(590, rel=0.05)


REARME = motor.TipoAveria("rearme", 1.0, 100.0, trabajo_inicial_s=0)
CON_TECNICO = motor.TipoAveria("avería", 1.0, 100.0)


@pytest.mark.parametrize("con_posicion", [False, True])
@pytest.mark.parametrize(
    ("tipo", "reserva", "tecnico_ocupado_hasta", "parada_s"),
    [
        (CON_TECNICO, None, 0, lambda averia: 100),
        (CON_TECNICO, (1, 30), 0, lambda averia: 30),
        (CON_TECNICO, (1, 150), 0, lambda averia: 100),
        # No da para las dos visitas: dura los 10 s sorteados y acaba antes de que llegue la reserva.
        (replace(MAYOR, media_reparacion_s=10), (1, 30), 0, lambda averia: 10),
        (CON_TECNICO, None, 500, lambda averia: 500 - averia + 100),
        (REARME, None, 500, lambda averia: 100),
    ],
)
def test_la_averia_de_un_vehiculo_para_su_flota_hasta_repararlo_o_sustituirlo(
    con_posicion, tipo, reserva, tecnico_ocupado_hasta, parada_s
):
    otro_fallo = motor.FalloExplicito("libre", 0, 0, tecnico_ocupado_hasta or 1)
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1, "libre": 1},
        [motor.Llegadas("CUL", 3, 0)],
        politica=motor.Politica(fallos=(otro_fallo,)),
        cadenas={("CUL", 1): (motor.Tramo("A", "B", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 1},
        matriz_vacio_flota_s=(
            {"g": {("A", "B"): 10.0, ("B", "A"): 10.0}} if con_posicion else None
        ),
        ventana=(0, 1000),
        leyes_flota={"g": _ley(tipo)},
        rng_flota={"g": Sorteos(25, 1)},
        reservas_flota={"g": reserva} if reserva else {},
        comprobar=True,
    )
    # Agota sus 25 s en la segunda misión, que acaba antes si la flota empieza junto a la carga.
    averia = 31 if con_posicion else 41
    ultimo_viaje = 20 if con_posicion else 10
    parada = parada_s(averia)
    assert fines(res)[-1] == averia + parada + ultimo_viaje + 1
    assert res.manutencion["flota_desglose"]["g"]["averia_s"] == parada
    assert res.averias_por_flota == {"g": {tipo.nombre: 1}}


def test_el_vehiculo_reparado_sustituye_al_siguiente_averiado():
    res = motor.simular(
        {"CUL": (paso("a", 1), paso("b", 1))},
        {"a": 1, "b": 1},
        [motor.Llegadas("CUL", 20, 20)],
        politica=motor.Politica(mantenedores=2),
        cadenas={("CUL", 1): (motor.Tramo("A", "B", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 2},
        ventana=(0, 1000),
        leyes_flota={"g": _ley(CON_TECNICO)},
        # Fallan en t=41 y t=61, con reparaciones de 100 s y 300 s.
        rng_flota={"g": Sorteos(30, 1, 15, 3)},
        reservas_flota={"g": (1, 10)},
        comprobar=True,
    )
    assert res.averias_por_flota == {"g": {"avería": 2}}
    # El primero falta 10 s; el segundo, desde t=61 hasta 10 s después de t=141.
    assert res.manutencion["flota_desglose"]["g"]["averia_s"] == 10 + (141 + 10 - 61)


def test_el_respaldo_de_maquina_y_las_averias_de_flota_arbitran_la_misma_reserva():
    # Si la máquina 'a' ocupa la reserva de 'g' entre t=10 y t=110, el vehículo que falla en t=41
    # no la recibe hasta que acaba la reparación de 'a' (t=110 + 10 s de cambio).
    res_maq_primero = motor.simular(
        {"CUL": (paso("a", 1000),), "TAP": (paso("b", 1), paso("c", 1))},
        {"a": 1, "b": 1, "c": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 10, 20)],
        politica=motor.Politica(mantenedores=2, leyes_por_recurso={"a": _ley(CON_TECNICO)}),
        rng_fallos_por_unidad={("a", 0): Sorteos(10, 1)},
        cadenas={("TAP", 1): (motor.Tramo("A", "B", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 1},
        ventana=(0, 2000),
        leyes_flota={"g": _ley(CON_TECNICO)},
        rng_flota={"g": Sorteos(25, 3)},
        reservas_flota={"g": (1, 10)},
        respaldos={"a": (15, 1.0, "g")},
        comprobar=True,
    )
    assert fines(res_maq_primero) == [1015]
    assert res_maq_primero.manutencion["flota_desglose"]["g"]["averia_s"] == (110 + 10) - 41

    # Al revés: si la flota 'g' ya ocupa su única reserva (desde t=41 hasta t=341), cuando 'a'
    # falla en t=50 el respaldo no entra y 'a' sufre los 100 s completos.
    res_flota_primero = motor.simular(
        {"CUL": (paso("a", 1000),), "TAP": (paso("b", 1), paso("c", 1))},
        {"a": 1, "b": 1, "c": 1},
        [motor.Llegadas("CUL", 1, 0), motor.Llegadas("TAP", 10, 20)],
        politica=motor.Politica(mantenedores=2, leyes_por_recurso={"a": _ley(CON_TECNICO)}),
        rng_fallos_por_unidad={("a", 0): Sorteos(50, 1)},
        cadenas={("TAP", 1): (motor.Tramo("A", "B", "g", 1, 10, 10, 0, 0),)},
        flota={"g": 1},
        ventana=(0, 2000),
        leyes_flota={"g": _ley(CON_TECNICO)},
        rng_flota={"g": Sorteos(25, 3)},
        reservas_flota={"g": (1, 10)},
        respaldos={"a": (15, 1.0, "g")},
        comprobar=True,
    )
    assert fines(res_flota_primero) == [1100]
    assert res_flota_primero.manutencion["flota_desglose"]["g"]["averia_s"] == 10
