from dataclasses import replace

import pytest

from ensayar_capacidad_reparto_u45 import _preparar_politica, configurar_entradas
from piloto_integrado_u45 import (
    TURNO_S,
    Auditoria,
    MotorPiloto,
    _absorcion_banda,
    _correr,
    _entradas,
    instante_con_cortes,
)
from reparto_u45 import DOTACION, ZONA_POR_RECURSO
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.muestreo import flujos
from simulacion_estocastica.personal_planta import fases_reserva


def paso(nombre):
    return det.Paso(nombre, 1, (det.Suboperacion(nombre, 10, 0, 1, nombre),))


def test_absorcion_descarta_recaida_en_el_limite_y_exige_dos_salidas():
    nominal = [0, 10, 20, 30, 40, 50, 60]
    paro = [6, 14, 23, 35, 44, 54, 63]
    assert _absorcion_banda(nominal, paro, 0, 5, 70, 1, ventana_permanencia_s=20) == (35, 0)
    assert _absorcion_banda(nominal, paro, 0, 55, 70, 1, ventana_permanencia_s=20) == (None, 0)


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


def test_cobertura_permite_intervencion_cruzar_ventana_sin_pausa_y_averia_la_interrumpe():
    rutas = {"CUL": (paso("a"),)}

    def correr(fallo=()):
        motor = MotorPiloto(
            rutas, {"a": 1}, Politica(fallos=fallo),
            dotacion={"a": 1}, fases=fases_reserva(rutas), cadenas={},
            flota={}, plazas={}, ventana=(0, 7300),
            desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
            auditorias={},
        )
        resultado = motor.correr([det.Llegadas("CUL", 1, 0, inicio_s=7195)], comprobar=True)
        return resultado.salidas_piezas["CUL"][0][2]

    assert correr() == 7205
    assert correr((FalloExplicito("a", 0, 7200, 20),)) > 7205


def test_cobertura_no_suple_baja_en_turno():
    rutas = {"CUL": (paso("lavadora_culata"), paso("a"))}
    motor = MotorPiloto(
        rutas, {"lavadora_culata": 1, "a": 1}, Politica(),
        dotacion={"lavado_culata": 2, "CUL": 3},
        grupo_por_recurso={"lavadora_culata": "lavado_culata", "a": "CUL"},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, TURNO_S), desplazamientos={}, auditorias={},
    )
    motor.ahora = 7201
    motor.libres["CUL"] = {2}
    assert motor._seleccionar_persona("CUL", motor.recursos["a"].parque[0])[0] == 2
    motor.presentes = {"lavado_culata": 2, "CUL": 2}
    assert motor._seleccionar_persona("CUL", motor.recursos["a"].parque[0]) is None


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
        ([(30, 30, False)], 3),
    ],
)
def test_corte_previo_a_pausa_ajusta_meta_y_completa_vaciado(cortes, previas):
    """Las llegadas desplazadas o agrupadas justo al cierre esperan a la reapertura."""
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


def test_wip_recurso_compartido_cuenta_cada_familia_una_vez():
    rutas = {"CUL": (paso("recepcion"),), "TAP": (paso("recepcion"),)}
    motor = MotorPiloto(
        rutas, {"recepcion": 1}, Politica(), dotacion={"recepcion": 1},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, 1), cortes_s=(1,), desplazamientos={}, auditorias={},
    )
    motor.correr([det.Llegadas("CUL", 1, 0), det.Llegadas("TAP", 1, 0)], comprobar=True)
    wip = motor.cola_en_corte[1]["wip_etapas"]
    assert wip["CUL"]["etapas"][0]["wip_total"] == 1
    assert wip["TAP"]["etapas"][0]["wip_total"] == 1
    assert sum(wip[f]["etapas"][0]["en_maquina_ocupada"] for f in rutas) == 1
    assert sum(wip[f]["etapas"][0]["cola_recurso"] for f in rutas) == 1


@pytest.mark.parametrize("reapertura", [200, 2 * TURNO_S])
def test_pausa_reabre_fuera_de_la_ventana_y_completa_llegadas(reapertura):
    ruta = det.Paso("a", 2, (det.Suboperacion("a", 2, 0, 1, "a"),))
    rutas = {"CUL": (ruta,)}
    motor = MotorPiloto(
        rutas, {"a": 1}, Politica(), dotacion={"a": 1},
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, 100), horizonte_s=reapertura + 100,
        pausa_calendario=(60, reapertura), permitir_ultima_carga_parcial=True,
        desplazamientos={}, auditorias={},
    )
    resultado = motor.correr([det.Llegadas("CUL", 4, 30)], comprobar=True)
    assert resultado.base.terminadas["CUL"] == 4
    assert sorted(fin for _, _, fin in resultado.salidas_piezas["CUL"]) == [
        32, 32, reapertura + 32, reapertura + 32,
    ]


def test_parada_fijada_se_suma_a_las_averias_sin_cambiar_sus_sorteos():
    entradas = configurar_entradas(DOTACION, ZONA_POR_RECURSO, semilla=20263041)
    maquina = "torno_pistas_OP20"
    politica = _preparar_politica(entradas[1])
    # Una sola unidad que falla a menudo: un sorteo de más o de menos se notaría.
    leyes = {**politica.leyes_por_recurso}
    leyes[maquina] = replace(leyes[maquina], media_ttf_s=3600.0)
    politica = replace(politica, leyes_por_recurso=leyes)

    def correr(paradas):
        opciones = {**entradas[3], "paradas_fijadas": paradas}
        return _correr(
            (*entradas[:3], opciones),
            600,
            politica,
            next(flujos(20263041, 1)),
        )[0]

    base = correr(())
    # La segunda se pide con la máquina aún parada: espera a que acabe la primera.
    parada = correr(((maquina, 0, 3600.0, 8 * 3600.0), (maquina, 0, 7200.0, 8 * 3600.0)))
    antes, despues = base["mantenimiento_detalle"], parada["mantenimiento_detalle"]

    primera, segunda = parada["paradas_fijadas_hechas"]
    assert [primera[4], segunda[4]] == [8 * 3600.0] * 2
    # Cada una conserva el instante en que se pidió, aunque la segunda espere.
    assert [primera[2], segunda[2]] == [3600.0, 7200.0]
    assert segunda[3] >= primera[3] + 8 * 3600.0
    assert antes["fallos_por_recurso"][maquina] > 3
    assert despues["fallos_por_recurso"][maquina] == antes["fallos_por_recurso"][maquina]
    assert despues["reparacion_por_recurso_h"][maquina] == pytest.approx(
        antes["reparacion_por_recurso_h"][maquina] + 16.0, abs=0.002
    )


def test_retrabajos_respetan_la_cola_maxima_con_piezas_en_vuelo():
    from motor_manutencion import Tramo
    from piloto_integrado_u45 import RetornoCalidad

    rutas = {
        "CUL": (
            det.Paso("a", 1, (det.Suboperacion("a", 5, 0, 1, "a"),)),
            det.Paso("b", 1, (det.Suboperacion("b", 50, 0, 1, "b"),)),
            det.Paso("c", 1, (det.Suboperacion("c", 1, 0, 1, "c"),)),
        )
    }

    class MotorVigilado(MotorPiloto):
        exceso = 0

        def _activar(self):
            super()._activar()
            comprometidas = self.recursos["b"].esperando() + self.en_vuelo_hacia["b"]
            self.exceso = max(self.exceso, comprometidas - 1)

    motor = MotorVigilado(
        rutas,
        {"a": 1, "b": 1, "c": 1},
        Politica(),
        dotacion={"a": 1, "b": 1, "c": 1},
        fases=fases_reserva(rutas),
        cadenas={("CUL", 1): (Tramo("a:sal", "b:ent", "g", 1, 30, 1, 0, 0),)},
        flota={"g": 1},
        plazas={},
        cola_max={"b": 1},
        ventana=(0, 5000),
        desplazamientos={},
        auditorias={},
        retornos_calidad=(RetornoCalidad("CUL", 2, 1, 2, 1.0, 0.0),),
    )
    res = motor.correr([det.Llegadas("CUL", 8, 0)], comprobar=True)
    assert res.base.terminadas["CUL"] == 8
    assert sum(motor.retrabajos_por_puerta.values()) == 4
    assert motor.exceso == 0


def test_paradas_encadenadas_cuentan_la_espera_sin_cargar_la_pieza_de_la_cola():
    from ensayar_fase2_huecos_u45 import tiempo_parado_s

    rutas = {"CUL": (det.Paso("a", 1, (det.Suboperacion("a", 100, 0, 1, "a"),)),)}
    motor = MotorPiloto(
        rutas,
        {"a": 1},
        Politica(fallos=(FalloExplicito("a", 0, 10, 40),)),
        dotacion={"a": 1},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 1000),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
        # La primera se pide con la avería en curso; la segunda, mientras la primera espera.
        paradas_fijadas=(("a", 0, 20, 30), ("a", 0, 25, 30)),
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0)], comprobar=True)

    assert [p[2:] for p in motor.paradas_hechas] == [(20, 80, 30), (25, 110, 30)]
    assert tiempo_parado_s(motor.paradas_hechas) == 90
    assert res.fallos == 1
    # Solo la pieza interrumpida sufre la avería y las dos paradas; la que espera, no.
    assert [t for t in res.averia_pieza_s.values() if t] == [100]
    assert [fin for _, _, fin in res.salidas_piezas["CUL"]] == [200, 300]


def test_paradas_preventivas_caben_en_el_ano_y_no_solapan_induccion():
    import dimensionar_ajuste_minimo_u45 as ajuste
    import ensayar_fase2_huecos_u45 as fase2
    import piloto_integrado_u45 as piloto

    plan = fase2.datos.load(
        piloto.COBERTURA_TURNO, pointer="/mantenimiento/plan_preventivo_estimado"
    )
    paradas = fase2.paradas_preventivo(_entradas()[1], plan)
    pausa_h = ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0] / 3600

    for _, _, inicio, duracion in paradas:
        assert 0 <= inicio and inicio + duracion <= ajuste.HORAS
        assert inicio >= pausa_h or inicio + duracion <= pausa_h + 1e-9
    induccion = sorted(
        (inicio, inicio + duracion)
        for recurso, _, inicio, duracion in paradas
        if recurso == "celda_induccion_OP70"
    )
    assert all(fin <= siguiente for (_, fin), (siguiente, _) in zip(induccion, induccion[1:]))


def test_las_averias_preagosto_empiezan_antes_del_cierre_y_van_aparte():
    import ensayar_fase2_huecos_u45 as fase2

    cierre_s = fase2.ajuste.cierre._calendario_anual_u45()["pausa_calendario_s"][0]
    extra = fase2.casos_preagosto()
    assert not {c["clave"] for c in extra} & {c["clave"] for c in fase2.casos()}
    for caso in extra:
        ((_, _, inicio_s, duracion_s),) = fase2.opciones_caso(caso, {})["paradas_fijadas"]
        assert inicio_s < cierre_s < inicio_s + 2 * duracion_s


def test_huella_fase2_cambia_con_sus_parametros(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    original = fase2.huella_fase2()
    monkeypatch.setattr(fase2, "CUARENTENA_S", fase2.CUARENTENA_S + 1)
    assert fase2.huella_fase2() != original


def test_colapso_en_agosto_es_un_resultado_del_caso(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    def colapsar(tarea):
        raise fase2.ajuste.ColapsoCierreAgostoError("sin vaciar")

    monkeypatch.setattr(fase2.fiab, "_simular_tarea_worker", colapsar)
    fila = fase2.simular_caso(fase2.casos()[0])
    assert fila["colapso_agosto"] and fila["margen_h"] is None


def test_recorridos_planta_desagrega_cul01_y_grupo_espacial_lo_respeta():
    import ensayar_fase2_huecos_u45 as fase2
    import piloto_integrado_u45 as piloto

    base = fase2.datos.load(piloto.COBERTURA_TURNO, pointer="/desplazamientos_u45")
    planta = fase2.recorridos_enteros(base, "planta")
    par = fase2.recorridos_enteros(base, "op20_op60")
    dists_planta = planta["distancias_entre_recursos_m"]

    assert "centro_culata" not in dists_planta
    assert "centro_culata" in par["distancias_entre_recursos_m"]
    for sz in fase2.SUBZONAS_CUL01:
        assert dists_planta[sz][sz] == pytest.approx(8.0)
        assert planta["tiempos_intra_celda_s"][sz] == base["tiempos_intra_celda_s"]["centro_culata"]
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] == dists_planta["CUL-01-A"]["CUL-01-BRUTO"]
    assert dists_planta["CUL-01-BRUTO"]["CUL-01-A"] > 40.0
    assert dists_planta["CUL-01-A"]["CUL-01-CIERRES"] > 30.0
    assert dists_planta[fase2.OP20][fase2.OP60_110] == pytest.approx(
        2 * base["distancias_entre_recursos_m"][fase2.OP20][fase2.OP60_110]
    )

    rutas = {"CUL": (paso("CUL-01-BRUTO"), paso("CUL-01-A"), paso("CUL-01-CIERRES"))}
    parque_cul = {"CUL-01-BRUTO": 1, "CUL-01-A": 1, "CUL-01-CIERRES": 1}
    grupos = dict.fromkeys(parque_cul, "CUL")
    motor_base = MotorPiloto(
        rutas, parque_cul, Politica(), dotacion={"CUL": 1}, grupo_por_recurso=grupos,
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, 100), desplazamientos=base, auditorias={},
    )
    motor_planta = MotorPiloto(
        rutas, parque_cul, Politica(), dotacion={"CUL": 1}, grupo_por_recurso=grupos,
        fases=fases_reserva(rutas), cadenas={}, flota={}, plazas={},
        ventana=(0, 100), desplazamientos=planta, auditorias={},
    )
    assert motor_base._grupo_espacial("CUL-01-BRUTO") == "centro_culata"
    assert motor_planta._grupo_espacial("CUL-01-BRUTO") == "CUL-01-BRUTO"
    assert motor_planta._viaje_hacia["CUL-01-A"]["CUL-01-BRUTO"] == pytest.approx(
        dists_planta["CUL-01-BRUTO"]["CUL-01-A"] / piloto.VELOCIDAD_PEATON_M_S
    )
    assert motor_planta._viaje_hacia["CUL-01-A"]["CUL-01-A"] == pytest.approx(
        planta["tiempos_intra_celda_s"]["CUL-01-A"]
    )


def test_correctivo_tiene_prioridad_sobre_parada_fijada_preventiva():
    import ensayar_fase2_huecos_u45 as fase2

    rutas = {"CUL": (paso("a"), paso("b"), paso("c"))}
    parque_3 = {"a": 1, "b": 1, "c": 1}
    motor = MotorPiloto(
        rutas,
        parque_3,
        Politica(
            fallos=(
                FalloExplicito("a", 0, 5.0, 50.0),
                FalloExplicito("c", 0, 20.0, 10.0),
            )
        ),
        dotacion=parque_3,
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 500),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0.0},
        auditorias={},
        cobertura_mantenimiento={
            "especialidades": {"mec": 1, "elec": 0, "poli": 0},
            "reparto_mec": 1.0,
        },
        # Pedida en t=10 (antes que el correctivo de c en t=20), debe esperar a t=65.
        paradas_fijadas=(("b", 0, 10.0, 20.0, True),),
    )
    motor.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    # Orden de finalización: a (55), c correctivo (65), b preventivo (85).
    assert motor.fin_reparaciones == [55.0, 65.0, 85.0]
    assert motor.paradas_hechas == [("b", 0, 10.0, 85.0, 20.0)]

    # Si elec está libre y el correctivo en cola es mec, elec atiende el preventivo sin bloquear a mec.
    motor_elec = MotorPiloto(
        rutas,
        parque_3,
        Politica(
            fallos=(
                FalloExplicito("a", 0, 5.0, 50.0),
                FalloExplicito("c", 0, 10.0, 10.0),
            )
        ),
        dotacion=parque_3,
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 500),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0.0},
        auditorias={},
        cobertura_mantenimiento={
            "especialidades": {"mec": 1, "elec": 1, "poli": 0},
            "reparto_mec": 1.0,
        },
        paradas_fijadas=(("b", 0, 15.0, 20.0, True),),
    )
    motor_elec.correr([det.Llegadas("CUL", 1, 0)], comprobar=True)
    # b arranca enseguida con elec (15 -> 35); c espera a mec (55 -> 65).
    assert motor_elec.paradas_hechas == [("b", 0, 15.0, 35.0, 20.0)]
    assert motor_elec.fin_reparaciones == [35.0, 55.0, 65.0]

    # El ensayo preventivo de Fase 2 marca todas sus paradas con preventivo=True.
    caso_prev = next(c for c in fase2.casos() if c["ensayo"] == "preventivo")
    paradas_prev = fase2.opciones_caso(caso_prev, _entradas()[1])["paradas_fijadas"]
    assert paradas_prev and all(len(p) == 5 and p[4] is True for p in paradas_prev)


def test_elegir_tecnico_libre_prioriza_elec_para_cualquiera():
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
        ventana=(0, 100),
        desplazamientos={},
        auditorias={},
        cobertura_mantenimiento={
            "especialidades": {"mec": 1, "elec": 1, "poli": 1},
            "reparto_mec": 1.0,
        },
    )
    assert motor._elegir_tecnico_libre("cualquiera") == "elec"
    assert motor._elegir_tecnico_libre("mec") == "mec"
    motor._mant_libres["elec"] = 0
    assert motor._elegir_tecnico_libre("cualquiera") == "mec"
    motor._mant_libres["mec"] = 0
    assert motor._elegir_tecnico_libre("cualquiera") == "poli"
    assert motor._elegir_tecnico_libre("mec") == "poli"
    motor._mant_libres["poli"] = 0
    assert motor._elegir_tecnico_libre("cualquiera") is None


def test_instante_cierre_y_huella_fase2_reflejan_entradas_y_recorridos(monkeypatch):
    import ensayar_fase2_huecos_u45 as fase2

    assert len(fase2.casos()) == 27
    cupos = fase2.ajuste.criterio_riesgo()["cupos_liberadas"]
    fin_min_h = min(cupos.values()) / fase2.fiab.diseno.CADENCIA
    fin_max_h = max(cupos.values()) / fase2.fiab.diseno.CADENCIA
    cierre = fase2.INSTANTES_H["cierre"]
    assert 5550.0 < cierre < fin_min_h < fin_max_h
    assert cierre == pytest.approx(fin_min_h - fase2.DURACIONES_H[0], abs=0.01)

    huella_base = fase2.huella_fase2()
    centroides_mod = fase2._centroides_recorridos_planta()
    centroides_mod["CUL-01-A"] = (centroides_mod["CUL-01-A"][0] + 5.0, centroides_mod["CUL-01-A"][1])
    monkeypatch.setattr(fase2, "_centroides_recorridos_planta", lambda: centroides_mod)
    assert fase2.huella_fase2() != huella_base


@pytest.mark.parametrize(
    ("bajas", "fines"),
    [
        # La de OP-100 ayuda al principio, pero a los 10 s atiende su pieza y no la cuarta de OP-30/40/50,
        # que llegó antes.
        (0, {"CUL": [10, 10, 20, 30], "TAP": [20]}),
        # Si falta, la otra atiende los dos puestos por orden de petición.
        (1, {"CUL": [10, 20, 30, 40], "TAP": [50]}),
    ],
)
def test_asignacion_fija_solo_ayuda_sin_trabajo_propio_o_si_falta_la_titular(bajas, fines):
    import ensayar_fase2_huecos_u45 as fase2

    op30, op100 = fase2.TITULAR
    rutas = {
        f: (det.Paso(r, 1, (det.Suboperacion(r, 10, 0, 1, r),)),)
        for f, r in (("CUL", op30), ("TAP", op100))
    }
    motor = fase2.MotorAsignacionFija(
        rutas,
        {op30: 4, op100: 1},
        Politica(),
        dotacion={fase2.ZONA_FIJA: 2},
        grupo_por_recurso=dict.fromkeys((op30, op100), fase2.ZONA_FIJA),
        fases={
            clave: tuple(replace(fase, manual=True) for fase in fases)
            for clave, fases in fases_reserva(rutas).items()
        },
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, 1000),
        desplazamientos={"tiempo_desplazamiento_mantenedor_ida_vuelta_s": 0},
        auditorias={},
        cobertura_mantenimiento={"especialidades": {"mec": 1, "elec": 1, "poli": 1}},
        bajas_turnos=({"bajas_con_polivalencia": {fase2.ZONA_FIJA: bajas}},),
    )
    res = motor.correr([det.Llegadas("CUL", 4, 0), det.Llegadas("TAP", 1, 0)], comprobar=True)
    assert {f: [fin for _, _, fin in res.salidas_piezas[f]] for f in rutas} == fines
