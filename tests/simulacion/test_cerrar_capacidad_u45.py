import math

import pytest

import modelo_rechazo_produccion as rechazo
import piloto_integrado_u45 as piloto
from cerrar_capacidad_u45 import (
    BUENAS,
    _calendario_anual_u45,
    _coberturas_mantenimiento,
    _cupos_sin_descarte,
    _cupos_ventana,
    _margen_ventana,
    _resumir_corte_anual_exacto,
    _verificar_cul02_fisico,
    balance_anual,
    capacidad_estatica,
    entradas_requeridas,
)
from motor_manutencion import Tramo
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.personal_planta import FaseAtencion


def test_redondear_el_ciguenal_a_cargas_completas_amplia_el_vaciado():
    margen = _margen_ventana(17964, 3600 / 53.906, 303773, 303768)
    assert margen["piezas_omitidas_por_redondeo"] == 31
    assert margen["margen_simulado_h"] == 0.668


def test_cupos_reducidos_permiten_vaciar_los_transportes_sin_alterar_la_compra():
    _, _, takt, opciones = piloto._entradas(enlaces_cul01_completos=True)
    cupos = {"CUL": 303461, "TAP": 303461, "CIG": 303768}
    cadenas = opciones["cadenas"]
    entradas, corte = _cupos_ventana(
        cadenas, cupos, 5650.6, takt, {"CUL": 82.5, "TAP": 30.3, "CIG": 258.99}
    )
    assert 0 < entradas["TAP"] < entradas["CUL"] < entradas["CIG"]
    assert entradas["CIG"] * takt <= corte
    for (familia, _), tramos in cadenas.items():
        assert all(entradas[familia] % tramo.carga == 0 for tramo in tramos)
    assert cupos["CIG"] == 303768


def test_reserva_del_ciguenal_cubre_tambien_sus_muestras_destructivas():
    calidad = rechazo.calcular()
    sin_muestras, _ = entradas_requeridas("CUL", "entradas_planificadas_por_familia")
    entradas, muestras = entradas_requeridas("CIG", "entradas_planificadas_por_familia")

    assert sin_muestras == calidad["entradas_planificadas_por_familia"]
    assert muestras == piloto.muestras_destructivas("CIG", entradas)
    assert entradas > sin_muestras + muestras
    exigida = 1 - calidad["alpha_produccion_por_familia"]
    p_u = calidad["rechazo_limite_superior"]
    assert rechazo.binomial_cdf(entradas - BUENAS - muestras, entradas, p_u) >= exigida
    assert (
        rechazo.binomial_cdf(entradas - 1 - BUENAS - muestras, entradas - 1, p_u)
        < exigida
    )

    # Regresión de redondeo por exceso sobre el mínimo operativo con floor.
    perdida_cig = 258.99
    takt = piloto.HORAS_ANUALES * 3600 / sin_muestras
    bal = balance_anual({"CUL": 82.5, "TAP": 30.3, "CIG": perdida_cig}, takt)
    req_cig = bal["por_familia"]["CIG"]["requerido"]["p_U"]
    assert math.floor(53.905 * piloto.HORAS_ANUALES - perdida_cig) < req_cig["entradas"]
    assert math.floor(53.906 * piloto.HORAS_ANUALES - perdida_cig) >= req_cig["entradas"]
    assert (
        math.floor((piloto.HORAS_ANUALES + 10.5) * 3600 / takt - perdida_cig)
        < req_cig["entradas"]
    )
    assert (
        math.floor((piloto.HORAS_ANUALES + 10.6) * 3600 / takt - perdida_cig)
        >= req_cig["entradas"]
    )


def test_capacidad_estatica_suma_familias_y_separa_factores():
    def paso(sub_id, recurso, proceso, preparacion=0):
        sub = det.Suboperacion(sub_id, proceso, preparacion, 10, recurso)
        return det.Paso(recurso, 1, (sub,))

    rutas = {
        "CUL": (
            paso("recepcion-30", "recepcion", 30),
            paso("torno-36", "torno", 36, 40),
        ),
        "TAP": (paso("recepcion-60", "recepcion", 60),),
        "CIG": (paso("torno-32", "torno", 32),),
    }
    fases = {
        "recepcion-30": (FaseAtencion(30, True, "carga"),),
        "recepcion-60": (FaseAtencion(60, True, "carga"),),
        "torno-36": (FaseAtencion(6, True, "carga"), FaseAtencion(30, False, "corte")),
        "torno-32": (FaseAtencion(32, False, "corte"),),
    }
    res = capacidad_estatica(
        (
            rutas,
            {"recepcion": 1, "torno": 1},
            100,
            {
                "grupo_por_recurso": {"recepcion": "r", "torno": "t"},
                "dotacion": {"r": 1, "t": 1},
                "fases": fases,
                "auditorias": {
                    ("CIG", 1): (piloto.Auditoria("cmm", 10, 100.0, 50.0),),
                },
                "cadenas": {
                    ("CIG", 1): (
                        Tramo(
                            origen="a",
                            destino="b",
                            grupo="flota",
                            carga=4,
                            ida_s=20.0,
                            retorno_s=20.0,
                            recogida_s=10.0,
                            deposito_s=10.0,
                        ),
                    ),
                },
                "flota": {"flota": 1},
            },
        ),
        {"alta": 0.9, "baja": 0.45},
        0.5,
    )
    cotas = {
        (r["tipo"], r["nombre"]): r["capacidad_pz_h"] for r in res["restricciones"]
    }
    # Recepción manual: 90 s por entrada de culata y tapa, con la fracción 0,5.
    assert cotas["puesto", "recepcion"] == {"alta": 20, "baja": 20}
    # Torno: 40 + 32 s por entrada, preparación de 4 s incluida.
    assert cotas["puesto", "torno"]["alta"] == pytest.approx(45)
    assert cotas["puesto", "torno"]["baja"] == pytest.approx(22.5)
    # La persona del torno atiende carga y preparación (10 s), no el corte.
    assert cotas["personal", "t"]["alta"] == pytest.approx(345)
    # Laboratorio: 100 s cada 10 entradas en CMM (360 pz/h) y 50 s en técnico (720 pz/h).
    assert cotas["laboratorio", "cmm"]["alta"] == pytest.approx(360)
    assert cotas["laboratorio", "tecnico"]["alta"] == pytest.approx(720)
    # Manutención: 60 s por lote de 4 piezas (15 s/entrada → 240 pz/h).
    assert cotas["manutencion", "flota"]["alta"] == pytest.approx(240)
    assert res["cuello_por_familia"]["CUL"] == {"alta": "recepcion", "baja": "recepcion"}
    assert res["cuello_por_familia"]["CIG"] == {"alta": "torno", "baja": "torno"}


def test_calendario_y_cupos_sin_descarte_preservan_corte_anual():
    cal = _calendario_anual_u45()
    assert cal["dias_productivos_anuales"] == 235
    assert cal["dias_pre_agosto"] == 145
    assert cal["dias_cierre_agosto"] == 21
    assert cal["dias_post_agosto"] == 90
    assert cal["horas_pre_agosto"] == pytest.approx(3480.0)
    assert cal["horas_cierre_agosto"] == pytest.approx(504.0)
    assert cal["corte_civil_alt_a_h"] == pytest.approx(6144.0)
    assert cal["corte_civil_alt_b_h"] == pytest.approx(6154.6)

    cupos = {"CUL": 303461, "TAP": 303461, "CIG": 303768}
    cupos_v, corte_s = _cupos_sin_descarte(cupos, 5640.0, 3600.0 / 53.906, {"CUL": 0.0, "TAP": 0.0, "CIG": 0.0})
    assert cupos_v["CIG"] == 18000
    assert cupos_v["CUL"] % 12 != 0
    assert corte_s > 0


def test_coberturas_mantenimiento_y_cul02_fisico_separan_reserva_estatica():
    cov = _coberturas_mantenimiento()
    assert cov["cov3_prev_interno"]["especialidades"] == {"mec": 1, "elec": 1, "poli": 1}
    assert cov["cov5_prev_fuera_turno"]["preventivo_lv_h"] == 0.0
    assert cov["cov6_prev_interno"]["especialidades"] == {"mec": 1, "elec": 1, "poli": 4}

    entradas = piloto._entradas(
        lavado_dedicado=True,
        enlaces_cul01_completos=True,
        flota_cul01_pool=True,
        con_retencion_max=True,
        agrupacion_traslado_lab=4,
        permitir_ultima_carga_parcial=True,
    )
    cap_est = capacidad_estatica(entradas, {"A996_base": 0.996, "A980_ZF": 0.980}, 0.85)
    fis = _verificar_cul02_fisico(None, cap_est)
    assert fis["wip_cul1_capacidad_pz"] == 24
    assert fis["wip_cul1_area_m2"] == 48.0
    assert fis["cul02_capacidad_local_bancos_pz"] == 24
    assert fis["cul02_area_m2"] == 72.0
    assert (
        fis["reserva_manual_diseno_vs_des"]["cul04_capacidad_des_f100_pz_h"]
        > fis["reserva_manual_diseno_vs_des"]["cul04_capacidad_estatica_f085_pz_h"]
    )


def test_resumir_corte_anual_exacto_concilia_parciales_y_ciclo():
    cal = _calendario_anual_u45()
    cupos = {"CUL": 303461, "TAP": 303461, "CIG": 303768}

    def corrida_falsa(sal_cig, wip_cig):
        return {
            "hora_corte_evaluacion": 6144.0,
            "horas_llegadas": 5640.0,
            "horas_hasta_vaciado_operativo": 5642.0,
            "transicion_agosto": {"CUL": 0},
            "fallos_antes_corte": 100,
            "espera_mantenimiento_total_h": 12.5,
            "espera_personal_h": 3.0,
            "mantenimiento_detalle": {"bloqueo_por_recurso_h": {}},
            "entradas_por_familia": cupos,
            "salidas_al_corte": {"CUL": 303461, "TAP": 303461, "CIG": sal_cig},
            "wip_al_corte": {"CUL": 0, "TAP": 0, "CIG": wip_cig},
            "salidas_tras_vaciado": cupos,
            "arranque_y_vaciado": {f: {"vaciado_desde_corte_h": 1.2} for f in ("CUL", "TAP", "CIG")},
            "picos": {
                "wip_familia_piezas": {"CUL": 40, "TAP": 50, "CIG": 250},
                "retencion_auditoria_piezas": {"CUL": 60, "TAP": 65, "CIG": 40},
                "retencion_auditoria_bastidores": {"CUL": 5, "TAP": 6, "CIG": 4},
                "bloqueo_retencion_eventos": {},
                "bloqueo_retencion_h": {},
                "cola_recurso_piezas": {"banco_culata": 12},
            },
            "wip_etapas_al_corte": {
                f: {"liberadas_directas": cupos[f] - 10, "liberadas_retencion": 10, "etapas": {}}
                for f in ("CUL", "TAP", "CIG")
            },
        }

    res = _resumir_corte_anual_exacto(
        {("A", "R0_nominal"): corrida_falsa(303600, 168), ("B", "R0_nominal"): corrida_falsa(303768, 0)},
        cal,
        cupos,
        rechazo.calcular(),
    )
    esc = res["escenarios"]["R0_nominal"]
    assert esc["contraste_crn_B_menos_A"]["por_familia"]["CIG"]["salidas_corte_b_menos_a"] == 168
    assert esc["alternativa_A"]["por_familia"]["CUL"]["ultima_carga_parcial_transporte_pz"] == 5
    assert esc["alternativa_A"]["por_familia"]["TAP"]["ultimo_lote_tap03_pz"] == 1
    assert esc["alternativa_A"]["por_familia"]["CIG"]["cargas_36_exactas_cig"] == 8438
    assert not esc["alternativa_A"]["por_familia"]["CIG"]["cumple_p_U_sin_wip_ini"]
    assert esc["alternativa_A"]["por_familia"]["CIG"]["cumple_p_U_ciclico"]
