import pytest

import modelo_rechazo_produccion as rechazo
import piloto_integrado as piloto
from cerrar_capacidad import (
    BUENAS,
    _calendario_anual,
    capacidad_estatica,
    entradas_requeridas,
)
from simulacion_determinista import simulacion_determinista as det
from simulador.motor import Auditoria, FaseAtencion, Tramo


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
    assert rechazo.binomial_cdf(entradas - 1 - BUENAS - muestras, entradas - 1, p_u) < exigida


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
                    ("CIG", 1): (Auditoria("cmm", 10, 100.0, 50.0),),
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
    cotas = {(r["tipo"], r["nombre"]): r["capacidad_pz_h"] for r in res["restricciones"]}
    # Recepción manual: 90 s por entrada de culata y tapa, con la fracción 0,5.
    assert cotas["puesto", "recepcion"] == {"alta": 20, "baja": 20}
    # Torno: 40 + 32 s por entrada, preparación de 4 s incluida.
    assert cotas["puesto", "torno"]["alta"] == pytest.approx(45)
    assert cotas["puesto", "torno"]["baja"] == pytest.approx(22.5)
    # La persona del torno atiende carga y preparación (10 s), no el corte.
    assert cotas["personal", "t"]["alta"] == pytest.approx(360)
    # Laboratorio: 100 s cada 10 entradas en CMM (360 pz/h) y 50 s en técnico (720 pz/h).
    assert cotas["laboratorio", "cmm"]["alta"] == pytest.approx(360)
    assert cotas["laboratorio", "tecnico"]["alta"] == pytest.approx(720)
    # Manutención: 60 s por lote de 4 piezas (15 s/entrada → 240 pz/h).
    assert cotas["manutencion", "flota"]["alta"] == pytest.approx(240)
    assert res["cuello_por_familia"]["CUL"] == {
        "alta": "recepcion",
        "baja": "recepcion",
    }
    assert res["cuello_por_familia"]["CIG"] == {"alta": "torno", "baja": "torno"}


def test_cierre_de_agosto_separa_los_dias_productivos():
    cal = _calendario_anual()
    assert cal["dias_productivos_anuales"] == 235
    assert cal["dias_pre_agosto"] == 145
    assert cal["dias_cierre_agosto"] == 21
    assert cal["dias_post_agosto"] == 90
    assert cal["pausa_calendario_s"] == (3480.0 * 3600, 3984.0 * 3600)
