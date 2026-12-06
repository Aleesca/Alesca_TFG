from piloto_integrado_u45 import (
    PAUSA_S,
    Auditoria,
    MotorPiloto,
    _absorcion_banda,
    _entradas,
    _flujos_crn,
    _tramos,
)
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


def test_tramos_alinea_segundo_ciclo_y_calcula_pendiente_ols():
    cortes = [
        {
            "hora": float(h),
            "salidas": {"CUL": int(54 * h), "TAP": int(54 * h), "CIG": int(54 * h)},
            "wip": {"CUL": 100 + h // 8, "TAP": 30, "CIG": 215},
        }
        for h in range(0, 336, 8)
    ]
    res = _tramos({"horas_llegadas": 334.54, "cortes": cortes})
    tramos_cul = res["CUL"]["tramos"]
    assert [(t["inicio_h"], t["fin_h"]) for t in tramos_cul] == [
        (184.0, 256.0),
        (256.0, 328.0),
    ]
    assert abs(res["CUL"]["pendiente_wip_pz_h"] - 0.125) < 1e-12
    assert res["TAP"]["pendiente_wip_pz_h"] == 0.0


def test_absorcion_banda_lote_evita_artefacto_y_exige_saldo_final():
    # Nominal libera en lotes de 20 cada 1000 s (takt = 50 s); el paro retrasa el lote 3 y converge en el 4.
    fines_nom = [t for k in range(1, 11) for t in [k * 1000.0] * 20]
    fines_paro = (
        [t for k in range(1, 3) for t in [k * 1000.0] * 20]
        + [3500.0] * 20  # 500 s de desfase = 10 piezas (> 4)
        + [t + 2.0 for k in range(4, 11) for t in [k * 1000.0] * 20]  # 2 s = 0,04 pz (<= 4)
    )
    abs_lib, saldo = _absorcion_banda(
        fines_nom,
        fines_paro,
        inicio_paro=2000.0,
        reparacion=2500.0,
        cierre=10500.0,
        takt=50.0,
        lote=20,
        ventana_permanencia_s=2000.0,
    )
    assert abs_lib == 1500.0  # t=4000 - 2500
    assert saldo == 0
    # Si al cierre queda un saldo > 4, devuelve None aunque haya cortes previos en banda.
    abs_pend, saldo_pend = _absorcion_banda(
        fines_nom,
        fines_paro[:-5],
        inicio_paro=2000.0,
        reparacion=2500.0,
        cierre=10500.0,
        takt=50.0,
        lote=20,
        ventana_permanencia_s=2000.0,
    )
    assert abs_pend is None
    assert saldo_pend == 5


def test_crn_flujos_identicos_entre_lavado_base_y_dedicado():
    from simulacion_estocastica.muestreo import flujos

    rutas_b, parque_b, _, _ = _entradas(lavado_dedicado=False)
    rutas_d, parque_d, _, _ = _entradas(lavado_dedicado=True)
    c_b, f_b = _flujos_crn(rutas_b, parque_b, next(flujos(20261130, 1)))
    c_d, f_d = _flujos_crn(rutas_d, parque_d, next(flujos(20261130, 1)))
    assert set(c_b) == set(c_d)
    assert set(f_b) == set(f_d)
    assert c_b[("CIG", "torno_pistas_OP20")].random() == c_d[("CIG", "torno_pistas_OP20")].random()
    assert f_b[("lavadora_culata", 0)].random() == f_d[("lavadora_culata", 0)].random()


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
