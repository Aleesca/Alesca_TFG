import pytest

from piloto_integrado_u45 import (
    PAUSA_S,
    TURNO_S,
    Auditoria,
    MotorPiloto,
    _entradas,
    instante_con_cortes,
)
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.personal_planta import fases_reserva


def paso(nombre):
    return det.Paso(nombre, 1, (det.Suboperacion(nombre, 10, 0, 1, nombre),))


def test_traslado_incompleto_se_libera_durante_el_vaciado():
    rutas = {"CUL": (paso("a"),)}
    motor = MotorPiloto(
        rutas,
        {"a": 1},
        Politica(),
        dotacion={"a": 1},
        fases=fases_reserva(rutas),
        cadenas={}, flota={}, plazas={},
        ventana=(0, 100),
        desplazamientos={},
        auditorias={("CUL", 1): (Auditoria("CMM", 1, 5, 1),)},
        agrupacion_traslado_lab=4,
        tiempo_traslado_grupo_lab_s=10,
    )
    res = motor.correr([det.Llegadas("CUL", 3, 20)], comprobar=True)
    assert res.base.terminadas["CUL"] == 3
    assert motor.viajes_lab == 1
    assert not motor.bolsa_traslado_lab
    assert not motor.retenidas
    assert max(fin for _, _, fin in res.salidas_piezas["CUL"]) < 130


def test_auditoria_final_bloquea_descarga_y_separa_desechos_del_balance():
    rutas = {"TAP": (paso("a"),)}
    motor = MotorPiloto(
        rutas, {"a": 1}, Politica(), dotacion={"a": 1},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, 100), desplazamientos={},
        auditorias={("TAP", 1): (Auditoria("CMM", 1, 30, 1),)},
        agrupacion_traslado_lab=4, retencion_max={"TAP": 1},
        desecho_cada={"TAP": 2},
    )
    res = motor.correr([det.Llegadas("TAP", 4, 10)], comprobar=True)
    assert motor.pico_retencion["TAP"] == 1
    assert motor.bloqueo_retencion_s["TAP"] > 0
    assert res.base.terminadas["TAP"] == 4
    assert motor.desechadas_al_corte["TAP"] == 1
    assert motor.desechadas_por_familia["TAP"] == 2


def test_lavado_dedicado_reparte_dos_personas_sin_cambiar_parque_ni_plazas():
    _, parque_base, takt_base, base = _entradas()
    _, parque_ajustado, takt_ajustado, ajustado = _entradas(lavado_dedicado=True)

    assert parque_ajustado == parque_base
    assert takt_ajustado == takt_base
    assert ajustado["dotacion"]["CUL"] == base["dotacion"]["CUL"] - 2
    assert ajustado["dotacion"]["lavado_culata"] == 2
    assert not base["relevo_lavado"]


def test_plaza_finita_bloquea_salida_de_cierres():
    from motor_manutencion import Tramo

    rutas = {"CUL": (paso("CUL-01-CIERRES"), paso("b"))}
    motor = MotorPiloto(
        rutas, {"CUL-01-CIERRES": 1, "b": 1}, Politica(),
        dotacion={"CUL-01-CIERRES": 1, "b": 1}, fases=fases_reserva(rutas),
        cadenas={("CUL", 1): (Tramo("CUL-01-CIERRES:salida", "entrada", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1}, plazas={"CUL-01-CIERRES:salida": 1},
        ventana=(0, 1000), desplazamientos={}, auditorias={},
    )
    resultado = motor.correr([det.Llegadas("CUL", 5, 0)], comprobar=True)
    assert resultado.base.terminadas["CUL"] == 5
    assert motor.pico_nodos_culata["CUL-01-CIERRES:salida"] == 1
    assert motor.recursos["CUL-01-CIERRES"].bloqueo_s > 0


def test_relevo_mantiene_lavado_y_ausenta_tercera_persona_cul():
    rutas = {"CUL": (paso("lavadora_culata"), paso("a"))}
    motor = MotorPiloto(
        rutas, {"lavadora_culata": 1, "a": 1}, Politica(),
        dotacion={"lavado_culata": 2, "CUL": 3},
        grupo_por_recurso={"lavadora_culata": "lavado_culata", "a": "CUL"},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, TURNO_S), desplazamientos={}, auditorias={}, relevo_lavado=True,
        cobertura_continua=False,
    )
    motor.ahora = 2 * 3600 + 1
    assert motor._seleccionar_persona("lavado_culata", "lavadora_culata", 0, 10)[0] == 0
    motor.relevo_lavado = False
    assert motor._seleccionar_persona("lavado_culata", "lavadora_culata", 0, 10)[0] == 1
    motor.relevo_lavado = True
    motor.libres["CUL"] = {2}
    assert motor._seleccionar_persona("CUL", "a", 0, 10) is None
    motor.ahora = 2 * 3600 + 3 * PAUSA_S
    assert motor._seleccionar_persona("CUL", "a", 0, 10)[0] == 2


def test_cobertura_permite_intervencion_cruzar_pausa_y_averia_la_interrumpe():
    rutas = {"CUL": (paso("a"),)}
    def correr(cobertura, fallo=()):
        motor = MotorPiloto(
            rutas, {"a": 1}, Politica(fallos=fallo),
            dotacion={"a": 1}, fases=fases_reserva(rutas), cadenas={},
            flota={}, plazas={}, ventana=(0, 7300),
            desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
            auditorias={}, cobertura_continua=cobertura,
        )
        resultado = motor.correr([det.Llegadas("CUL", 1, 0, inicio_s=7195)], comprobar=True)
        return resultado.salidas_piezas["CUL"][0][2]

    assert correr(True) == 7205
    assert correr(False) == 7200 + PAUSA_S + 10
    assert correr(True, (FalloExplicito("a", 0, 7200, 20),)) > 7205


def test_cobertura_no_suple_baja_ni_resta_relevo_de_lavado_a_cul():
    rutas = {"CUL": (paso("lavadora_culata"), paso("a"))}
    motor = MotorPiloto(
        rutas, {"lavadora_culata": 1, "a": 1}, Politica(),
        dotacion={"lavado_culata": 2, "CUL": 3},
        grupo_por_recurso={"lavadora_culata": "lavado_culata", "a": "CUL"},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, TURNO_S), desplazamientos={}, auditorias={},
        relevo_lavado=True, cobertura_continua=True,
    )
    motor.ahora = 7201
    motor.libres["CUL"] = {2}
    assert motor._seleccionar_persona("CUL", "a", 0, 10)[0] == 2
    motor.presentes = {"lavado_culata": 2, "CUL": 2}
    assert motor._seleccionar_persona("CUL", "a", 0, 10) is None


def test_averia_en_desplazamiento_reanuda_la_fase_manual_entera():
    rutas = {"CUL": (paso("a"), paso("b"))}
    motor = MotorPiloto(
        rutas,
        {"a": 1, "b": 1},
        Politica(fallos=(FalloExplicito("b", 0, 12, 4),)),
        dotacion={"CUL": 1},
        grupo_por_recurso={"a": "CUL", "b": "CUL"},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 60),
        desplazamientos={
            "distancias_entre_recursos_m": {"a": {"b": 12}},
            "tiempo_desplazamiento_mantenedor_ida_vuelta_s": 5,
        },
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    assert res.base.proceso_s == {"a": 10, "b": 10}
    assert motor.fin_reparaciones == [21]
    assert res.salidas_piezas["CUL"][0][2] == 31


def test_relevo_conserva_la_fase_activa_y_la_dotacion():
    rutas = {"CUL": (paso("m"),)}
    motor = MotorPiloto(
        rutas,
        {"m": 2},
        Politica(),
        dotacion={"m": 1},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, TURNO_S + 30),
        cortes_s=(TURNO_S + 1,),
        desplazamientos={"tiempos_intra_celda_s": {"m": 1}},
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0, TURNO_S - 5)], comprobar=True)
    assert motor.cola_en_corte[TURNO_S + 1]["relevos"] == 1
    assert motor.cola_en_corte[TURNO_S + 1]["personal"]["m"] == 1
    assert [fin for _, _, fin in res.salidas_piezas["CUL"]] == [
        TURNO_S + 5,
        TURNO_S + 16,
    ]


def test_reloj_operativo_se_congela_al_bloquear_descarga():
    from motor_manutencion import Tramo
    from simulacion_estocastica.escenarios import RELOJ_OPERATIVO, LeyFallo

    class MuestrasFijas:
        valores = iter((35.0, 5.0, 100.0, 5.0))

        def exponential(self, media):
            return next(self.valores)

    class MotorConTraza(MotorPiloto):
        def _fallar(self, *args):
            self.instante_fallo = self.ahora
            super()._fallar(*args)

    rutas = {"CUL": (paso("a"), paso("b"))}
    motor = MotorConTraza(
        rutas,
        {"a": 1, "b": 1},
        Politica(leyes_por_recurso={"a": LeyFallo(1, 1, reloj=RELOJ_OPERATIVO)}),
        rng_fallos=MuestrasFijas(),
        cadenas={("CUL", 1): (Tramo("salida", "entrada", "g", 1, 0, 100, 0, 0),)},
        flota={"g": 1},
        plazas={"salida": 1},
        ventana=(0, 800),
        dotacion={"a": 1, "b": 1},
        fases=fases_reserva(rutas),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 4, 0)], comprobar=True)
    assert res.fallos == 1
    assert motor.instante_fallo == 115
    assert res.base.terminadas["CUL"] == 4


def test_cola_finita_propaga_bloqueo_sin_rebasar_limite():
    from motor_manutencion import Tramo

    rutas = {
        "CUL": (
            det.Paso("a", 1, (det.Suboperacion("a", 5, 0, 1, "a"),)),
            det.Paso("b", 1, (det.Suboperacion("b", 50, 0, 1, "b"),)),
        )
    }
    motor = MotorPiloto(
        rutas,
        {"a": 1, "b": 1},
        Politica(),
        dotacion={"a": 1, "b": 1},
        fases=fases_reserva(rutas),
        cadenas={("CUL", 1): (Tramo("a:sal", "b:ent", "g", 1, 1, 1, 0, 0),)},
        flota={"g": 1},
        plazas={},
        cola_max={"b": 1},
        ventana=(0, 500),
        desplazamientos={},
        auditorias={},
    )
    res = motor.correr([det.Llegadas("CUL", 5, 0)], comprobar=True)
    assert res.base.terminadas["CUL"] == 5
    assert motor.pico_cola_recurso["b"] <= 1
    assert motor.recursos["a"].bloqueo_s > 0


def test_despachar_personal_evita_bloqueo_cabeza_de_cola_antes_de_pausa():
    rutas_prueba = {
        "CUL": (det.Paso("larga", 1, (det.Suboperacion("larga", 100, 0, 1, "larga"),)),),
        "TAP": (det.Paso("corta", 1, (det.Suboperacion("corta", 5, 0, 1, "corta"),)),),
    }
    inicio_pausa = 2 * 3600
    # Dos recursos comparten 1 operario; llega primero la fase larga (no cabe en 10 s antes de pausa)
    # y 1 s después la corta (5 s, sí cabe antes de la pausa).
    motor = MotorPiloto(
        rutas_prueba,
        {"larga": 1, "corta": 1},
        Politica(),
        dotacion={"G": 1},
        grupo_por_recurso={"larga": "G", "corta": "G"},
        fases=fases_reserva(rutas_prueba),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, inicio_pausa + PAUSA_S + 200),
        cobertura_continua=False,
        desplazamientos={
            "distancias_entre_recursos_m": {"larga": {"corta": 0}, "corta": {"larga": 0}}
        },
        auditorias={},
    )
    res = motor.correr(
        [
            det.Llegadas("CUL", 1, 0, inicio_pausa - 10),
            det.Llegadas("TAP", 1, 0, inicio_pausa - 9),
        ],
        comprobar=True,
    )
    assert res.salidas_piezas["TAP"][0][2] == inicio_pausa - 4
    assert res.salidas_piezas["CUL"][0][2] == inicio_pausa + PAUSA_S + 100


def test_pausa_calendario_vacia_y_rearranca_sin_perder_piezas():
    from motor_manutencion import Tramo

    rutas = {"CUL": (paso("a"), paso("b"))}
    motor = MotorPiloto(
        rutas,
        {"a": 1, "b": 1},
        Politica(),
        dotacion={"a": 1, "b": 1},
        fases=fases_reserva(rutas),
        cadenas={("CUL", 1): (Tramo("a:sal", "b:ent", "g", 1, 1, 1, 12, 1),)},
        flota={"g": 1},
        plazas={"a:sal": 20, "b:ent": 20},
        ventana=(0, 300),
        pausa_calendario=(80, 140),
        desplazamientos={},
        auditorias={},
    )
    res = motor.correr(
        [det.Llegadas("CUL", 7, 10, 0), det.Llegadas("CUL", 10, 10, 140)],
        comprobar=True,
    )
    assert res.base.terminadas["CUL"] == 17
    assert res.base.en_curso == 0
    assert motor.entradas_etapa[("CUL", 0)] == 17
    assert motor.salidas_etapa[("CUL", 1)] == 17


def test_ultima_carga_parcial_vacia_lote_5_y_1_sin_descartar_piezas():
    from motor_manutencion import Tramo

    rutas = {"CUL": (paso("a"), paso("b")), "TAP": (paso("c"), paso("d"))}
    cadenas = {
        ("CUL", 1): (Tramo("a:sal", "b:ent", "g1", 1, 1, 1, 12, 1),),
        ("TAP", 1): (Tramo("c:sal", "d:ent", "g2", 1, 1, 1, 4, 1),),
    }
    motor = MotorPiloto(
        rutas,
        {"a": 1, "b": 1, "c": 1, "d": 1},
        Politica(),
        dotacion={"a": 1, "b": 1, "c": 1, "d": 1},
        fases=fases_reserva(rutas),
        cadenas=cadenas,
        flota={"g1": 1, "g2": 1},
        plazas={"a:sal": 20, "b:ent": 20, "c:sal": 20, "d:ent": 20},
        ventana=(0, 500),
        desplazamientos={},
        auditorias={},
        permitir_ultima_carga_parcial=True,
    )
    res = motor.correr(
        [det.Llegadas("CUL", 17, 5, 0), det.Llegadas("TAP", 13, 5, 0)],
        comprobar=True,
    )
    assert res.base.terminadas == {"CUL": 17, "TAP": 13, "CIG": 0}
    assert res.base.en_curso == 0


def test_cobertura_mantenimiento_especialidades_y_preventivo_se_contabilizan():
    rutas = {"CUL": (paso("m"),)}
    motor = MotorPiloto(
        rutas,
        {"m": 2},
        Politica(
            fallos=(
                FalloExplicito("m", 0, 2.0, 10.0),
                FalloExplicito("m", 1, 2.0, 10.0),
            )
        ),
        dotacion={"m": 2},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, TURNO_S),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
        cobertura_mantenimiento={
            "especialidades": {"mec": 1, "elec": 0, "poli": 0},
            "reparto_mec": 1.0,
            "preventivo_lv_h": 1.0,
            "horas_anuales": 8.0,
            "bloques_turno": 1,
        },
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)
    assert res.fallos == 2
    assert motor.fallos_por_especialidad["mec"] == 2
    assert motor.espera_mant_por_especialidad_s["mec"] == 10.0
    assert motor.preventivo_ejecutado_s == 3600.0
    assert res.base.terminadas["CUL"] == 2


def test_preventivo_sigue_tras_las_admisiones_hasta_las_horas_fijadas():
    """Salta la pausa y termina al completar las horas productivas pedidas."""
    rutas = {"CUL": (paso("m"),)}
    motor = MotorPiloto(
        rutas,
        {"m": 1},
        Politica(),
        dotacion={"m": 1},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, TURNO_S),
        pausa_calendario=(TURNO_S, 2 * TURNO_S),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
        cobertura_mantenimiento={
            "especialidades": {"mec": 1, "elec": 0, "poli": 0},
            "reparto_mec": 1.0,
            "preventivo_lv_h": 1.0,
            "horas_anuales": 8.0,
            "bloques_turno": 1,
            "preventivo_hasta_h": 2 * TURNO_S / 3600,
        },
    )
    motor.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    # Un bloque en el primer turno y otro tras la pausa; ninguno durante ella.
    assert motor.preventivo_ejecutado_s == 2 * 3600.0


def test_las_bajas_de_produccion_y_mantenimiento_aplazan_el_trabajo_hasta_el_relevo():
    rutas = {"CUL": (paso("a"), paso("b"))}
    motor = MotorPiloto(
        rutas, {"a": 1, "b": 1},
        Politica(fallos=(FalloExplicito("a", 0, 5, 4),)),
        dotacion={"a": 1, "b": 1}, fases=fases_reserva(rutas),
        cadenas={}, flota={}, plazas={}, desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0}, auditorias={},
        ventana=(0, 3 * TURNO_S),
        cobertura_mantenimiento={"especialidades": {"mec": 1, "elec": 1, "poli": 0},
                                 "reparto_mec": 1.0},
        bajas_turnos=[
            {"bajas_con_polivalencia": bajas, "relevo_lavado_con_polivalencia": False}
            for bajas in ({"mant_mecanico": 1}, {"b": 1}, {})
        ],
    )
    resultado = motor.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    assert motor.fin_reparaciones == [TURNO_S + 4]
    assert resultado.salidas_piezas["CUL"][0][2] == 2 * TURNO_S + 10


@pytest.mark.parametrize(
    ("cortes", "previas"),
    [
        ([(20, 20, True)], 4),
        ([(20, 10, True)], 5),
        ([(20, 10, True), (35, 10, True)], 4),
    ],
)
def test_corte_previo_a_pausa_ajusta_meta_y_completa_vaciado(cortes, previas):
    """Los cortes con desplazamiento antes de la pausa reducen las llegadas previas y permiten vaciar."""
    rutas = {"CUL": (paso("a"),)}
    motor = MotorPiloto(
        rutas,
        {"a": 1},
        Politica(),
        dotacion={"a": 1},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 400),
        pausa_calendario=(60, 200),
        interrupcion_suministro={"CUL": cortes},
        desplazamientos={},
        auditorias={("CUL", 1): (Auditoria("CMM", 1, 5, 1),)},
        agrupacion_traslado_lab=5,
        tiempo_traslado_grupo_lab_s=5,
    )
    res = motor.correr([det.Llegadas("CUL", 10, 10, 0)], comprobar=True)
    assert motor._total_pre_pausa["CUL"] == previas
    assert motor.fin_vaciado_pausa_s is not None
    assert 60 <= motor.fin_vaciado_pausa_s < 200
    assert res.base.terminadas["CUL"] == 10


def test_cortes_de_suministro_se_encadenan_sobre_el_instante_ya_desplazado():
    cortes = [(30.0, 18.0, True), (33.0, 18.0, True)]
    assert instante_con_cortes(29.0, cortes) == 29.0
    assert instante_con_cortes(30.0, cortes) == 66.0  # 48 cae tras el inicio del segundo corte
    assert instante_con_cortes(50.0, [(30.0, 18.0, True), (90.0, 12.0, True)]) == 68.0
    assert instante_con_cortes(40.0, [(30.0, 10.0, False)]) == 40.0
    assert instante_con_cortes(35.0, [(30.0, 10.0, False)]) == 40.0
