from piloto_integrado_u45 import PAUSA_S, Auditoria, MotorPiloto, _entradas
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.escenarios import FalloExplicito, Politica
from simulacion_estocastica.personal_planta import fases_reserva


def paso(nombre):
    return det.Paso(nombre, 1, (det.Suboperacion(nombre, 10, 0, 1, nombre),))


def test_lavado_dedicado_reparte_dos_personas_sin_cambiar_parque_ni_plazas():
    _, parque_base, takt_base, base = _entradas()
    _, parque_ajustado, takt_ajustado, ajustado = _entradas(lavado_dedicado=True)

    assert parque_ajustado == parque_base
    assert takt_ajustado == takt_base
    assert ajustado["plazas"] == base["plazas"]
    assert sum(ajustado["dotacion"].values()) == sum(base["dotacion"].values()) == 78
    assert base["dotacion"]["CUL"] == 40
    assert ajustado["dotacion"]["CUL"] == 38
    assert ajustado["dotacion"]["lavado_culata"] == 2
    assert "lavado_culata" not in base["dotacion"]
    assert ajustado["grupo_por_recurso"]["lavadora_culata"] == "lavado_culata"
    assert base["grupo_por_recurso"]["lavadora_culata"] == "CUL"


def test_pausa_escalonada_retiene_pieza_y_el_laboratorio_demora_la_liberacion():
    rutas = {"CUL": (paso("m"),)}
    inicio_pausa = 2 * 3600
    reanudacion = inicio_pausa + PAUSA_S
    fin_auditoria = reanudacion + 40
    motor = MotorPiloto(
        rutas,
        {"m": 1},
        Politica(),
        dotacion={"m": 1},
        fases=fases_reserva(rutas),
        cadenas={},
        flota={},
        plazas={},
        ventana=(0, fin_auditoria + 2),
        cortes_s=(inicio_pausa + 1, reanudacion + 11, fin_auditoria + 1),
        desplazamientos={},
        auditorias={("CUL", 1): (Auditoria("CMM", 20, 30, 10),)},
    )
    res = motor.correr([det.Llegadas("CUL", 1, 1, inicio_pausa - 5)], comprobar=True)
    pausa, retenida, liberada = res.instantaneas_cortes
    assert pausa.wip_por_familia["CUL"] == 1
    assert motor.cola_en_corte[pausa.instante_s]["personal"]["m"] == 1
    assert retenida.wip_por_familia["CUL"] == 1
    assert motor.cola_en_corte[retenida.instante_s]["retenidas"] == {"CUL": 1}
    assert liberada.terminadas_por_familia["CUL"] == 1
    assert res.salidas_piezas["CUL"][0][2] == fin_auditoria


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
    assert res.fallos == 1
    assert motor.fin_reparaciones == [21]
    assert motor.caminata_s == 2
    assert res.base.proceso_s == {"a": 10, "b": 10}
    assert res.salidas_piezas["CUL"][0][2] == 31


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


def test_relevo_conserva_la_fase_activa_y_la_dotacion():
    from piloto_integrado_u45 import TURNO_S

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
