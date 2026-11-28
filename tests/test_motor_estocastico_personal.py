"""Pruebas unitarias y de borde para el motor estocástico unificado con personal."""

from __future__ import annotations

import math

import pytest

from catalogar_fases_atencion import leer_catalogo
from contrastar_fases_atencion import adaptar_fases
from dimensionar_cobertura import comprobar_traza
from simulacion_determinista import simulacion_determinista as det
from simulacion_estocastica.campana import fallo_centro_culata
from simulacion_estocastica.escenarios import FalloExplicito, LeyFallo, Politica
from simulacion_estocastica.experimentos import ejecutar
from simulacion_estocastica.motor import (
    MotorEstocastico,
    ResultadoEstocastico,
    validar_personal,
)
from simulacion_estocastica.muestreo import flujos, flujos_rango
from simulacion_estocastica.personal_planta import (
    FaseAtencion,
    MotorPersonal,
    fases_reserva,
    pico_reserva,
)


def _paso(
    recurso: str = "m",
    proceso: float = 30.0,
    piezas: int = 1,
    preparacion: float = 0.0,
    lote: int = 1,
    op_id: str = "op",
):
    return det.Paso(
        recurso,
        piezas,
        (det.Suboperacion(op_id, proceso, preparacion, lote, f"{recurso}:g"),),
    )


def _verificar_identidad_estancia(
    motor: MotorEstocastico, resultado: ResultadoEstocastico
) -> None:
    por_familia: dict[str, list[float]] = {}
    espera_personal_fam: dict[str, list[float]] = {}
    averia_fam: dict[str, list[float]] = {}
    for (familia, identificador), ficha in motor.piezas.items():
        if ficha["fin"] is None:
            continue
        clave = (familia, identificador)
        por_familia.setdefault(familia, []).append(ficha["fin"] - ficha["llegada"])
        espera_personal_fam.setdefault(familia, []).append(
            resultado.espera_personal_pieza_s.get(clave, 0.0)
        )
        averia_fam.setdefault(familia, []).append(
            resultado.averia_pieza_s.get(clave, 0.0)
        )
    for familia, estancias in por_familia.items():
        estancia_media = sum(estancias) / len(estancias)
        espera_pers_media = sum(espera_personal_fam[familia]) / len(estancias)
        averia_media = sum(averia_fam[familia]) / len(estancias)
        reconstruida = (
            resultado.sobre_recurso_s[familia]
            + espera_pers_media
            + averia_media
            + resultado.base.espera_media_s[familia]
        )
        assert estancia_media == pytest.approx(reconstruida, rel=1e-12, abs=1e-12)


# ---------------------------------------------------------------------------
# 1. Validaciones y flujos_rango
# ---------------------------------------------------------------------------


def test_rechaza_combinaciones_invalidas_de_personal_y_paradas():
    rutas = {"CUL": (_paso("m", 10.0),)}
    parque = {"m": 1}
    fases = fases_reserva(rutas)

    with pytest.raises(ValueError, match="requieren dotacion"):
        MotorEstocastico(rutas, parque, None, Politica(), fases=fases)

    with pytest.raises(ValueError, match="requieren dotacion"):
        MotorEstocastico(rutas, parque, None, Politica(), grupo_por_recurso={"m": "m"})

    with pytest.raises(ValueError, match="faltan fases"):
        MotorEstocastico(rutas, parque, None, Politica(), dotacion={"m": 1})

    motor = MotorEstocastico(
        rutas, parque, None, Politica(), dotacion={"m": 1}, fases=fases
    )
    with pytest.raises(ValueError, match="calendarios pendientes de relevo"):
        motor.correr([det.Llegadas("CUL", 1, 0.0)], paradas=[det.Parada("m", 0.0, 5.0)])


def test_validar_personal_valida_reglas_y_devuelve_copias_defensivas():
    rutas = {"CUL": (_paso("m", 10.0),)}
    parque = {"m": 2}
    dotacion = {"m": 1}
    fases_lista = [FaseAtencion(4.0, True, "manual"), FaseAtencion(6.0, False, "auto")]
    fases = {"op": fases_lista}
    grupos = {"m": "m"}

    g_out, d_out, f_out = validar_personal(rutas, parque, dotacion, fases, grupos)
    assert g_out == {"m": "m"}
    assert d_out == {"m": 1}
    assert f_out == {"op": tuple(fases_lista)}
    assert isinstance(f_out["op"], tuple)

    # Mutar las entradas originales no altera las copias devueltas.
    grupos["m"] = "otro"
    dotacion["m"] = 99
    fases_lista.append(FaseAtencion(1.0, True, "extra"))
    assert g_out["m"] == "m"
    assert d_out["m"] == 1
    assert len(f_out["op"]) == 2

    with pytest.raises(ValueError, match="dotacion incompleta"):
        validar_personal(rutas, parque, {}, fases)

    with pytest.raises(ValueError, match="dotacion incompleta"):
        validar_personal(rutas, parque, {"g": 1}, fases, {"m": "m"})

    for invalida in (0, -1, True, 1.5):
        with pytest.raises(ValueError, match="dotacion entera positiva"):
            validar_personal(rutas, parque, {"m": invalida}, fases)

    with pytest.raises(ValueError, match="faltan fases: op"):
        validar_personal(rutas, parque, {"m": 1}, {})

    for mala in (
        FaseAtencion(-1.0, True, "neg"),
        FaseAtencion(math.nan, True, "nan"),
        FaseAtencion(True, True, "bool"),
        FaseAtencion(10.0, "si", "manual no bool"),  # type: ignore[arg-type]
        FaseAtencion(10.0, True, "   "),
    ):
        with pytest.raises(ValueError, match="fase incompleta"):
            validar_personal(rutas, parque, {"m": 1}, {"op": (mala,)})

    with pytest.raises(ValueError, match="fases no concilian ciclo: op"):
        validar_personal(
            rutas, parque, {"m": 1}, {"op": (FaseAtencion(9.5, True, "descuadre"),)}
        )


def test_flujos_rango_equivale_a_flujos_y_valida():
    todos = list(flujos(20261116, 10))
    sub = list(flujos_rango(20261116, 3, 8))
    assert len(sub) == 5
    for (c1, f1, t1), (c2, f2, t2) in zip(todos[3:8], sub, strict=True):
        assert c1.random() == c2.random()
        assert f1.random() == f2.random()
        assert t1.random() == t2.random()

    assert list(flujos_rango(0, 0, 0)) == []
    assert list(flujos_rango(5, 4, 4)) == []

    for args in (
        (-1, 0, 2),
        (True, 0, 2),
        (1, -1, 2),
        (1, True, 2),
        (1, 0, False),
        (1, 3, 2),
    ):
        with pytest.raises(ValueError):
            flujos_rango(*args)


# ---------------------------------------------------------------------------
# 2. Equivalencia exacta con MotorPersonal (cv=0, sin fallos)
# ---------------------------------------------------------------------------


def test_equivalencia_motor_personal_sintetico_cestas_prep_y_fase_cero():
    rutas = {
        "CUL": (
            det.Paso(
                "a",
                2,
                (
                    det.Suboperacion("s1", 10.0, 4.0, 4, "a:g"),
                    det.Suboperacion("s2", 0.0, 0.0, 1, "a:g"),
                ),
            ),
            det.Paso(
                "b",
                1,
                (det.Suboperacion("s3", 12.0, 0.0, 1, "b:g"),),
            ),
        )
    }
    parque = {"a": 2, "b": 2}
    fases = {
        "s1": (
            FaseAtencion(6.0, True, "carga"),
            FaseAtencion(4.0, False, "maquinado"),
        ),
        "s2": (FaseAtencion(0.0, True, "control nulo"),),
        "s3": (
            FaseAtencion(5.0, True, "amarre"),
            FaseAtencion(7.0, False, "ciclo"),
        ),
    }
    dotacion = {"g": 1}
    grupos = {"a": "g", "b": "g"}
    llegadas = [det.Llegadas("CUL", 8, 2.0)]

    mp = MotorPersonal(rutas, parque, dotacion, fases, grupo_por_recurso=grupos)
    res_mp = mp.correr(llegadas, comprobar=True)

    res_me = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(),
        dotacion=dotacion,
        fases=fases,
        grupo_por_recurso=grupos,
        comprobar=True,
    )[0]

    assert res_me.base == res_mp
    assert res_me.espera_personal_s == dict(mp.espera_personal_s)
    assert res_me.espera_personal_pieza_s == dict(mp.espera_personal_pieza_s)
    assert res_me.reserva_personal_s == dict(mp.reserva_personal_s)
    assert res_me.traza_personal == tuple(mp.traza_personal)
    assert res_me.fallos == 0
    assert res_me.averia_pieza_s == {}
    comprobar_traza(res_me.traza_personal)

    # registrar_traza=False conserva exactamente resultados sin guardar filas.
    res_sin_traza = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=Politica(),
        dotacion=dotacion,
        fases=fases,
        grupo_por_recurso=grupos,
        registrar_traza=False,
        comprobar=True,
    )[0]
    assert res_sin_traza.base == res_mp
    assert res_sin_traza.reserva_personal_s == dict(mp.reserva_personal_s)
    assert res_sin_traza.traza_personal == ()


def _assert_base_equivalente(obtenido: det.Resultado, esperado: det.Resultado) -> None:
    assert obtenido.terminadas == esperado.terminadas
    assert obtenido.en_curso == esperado.en_curso
    assert obtenido.makespan_s == pytest.approx(esperado.makespan_s, rel=0, abs=1e-8)
    assert obtenido.intervalos.keys() == esperado.intervalos.keys()
    for clave, tramos in esperado.intervalos.items():
        assert len(obtenido.intervalos[clave]) == len(tramos)
        for t_obt, t_esp in zip(obtenido.intervalos[clave], tramos, strict=True):
            assert t_obt[0] == t_esp[0]
            assert t_obt[3] == t_esp[3]
            assert t_obt[1:3] == pytest.approx(t_esp[1:3], rel=0, abs=1e-8)
    assert obtenido.proceso_s == pytest.approx(esperado.proceso_s, rel=0, abs=1e-7)
    assert obtenido.preparacion_s == pytest.approx(
        esperado.preparacion_s, rel=0, abs=1e-7
    )
    assert obtenido.bloqueo_s == pytest.approx(esperado.bloqueo_s, rel=0, abs=1e-7)
    assert obtenido.espera_media_s == pytest.approx(
        esperado.espera_media_s, rel=0, abs=1e-7
    )
    assert obtenido.formacion_media_s == pytest.approx(
        esperado.formacion_media_s, rel=0, abs=1e-7
    )


def test_equivalencia_motor_personal_ventana_real_540():
    caso = det.construir_referencia()
    rutas, parque = caso["rutas"], caso["parque"]
    llegadas = [det.Llegadas(f, 540, caso["intervalo_s"]) for f in det.FAMILIAS]
    fases_cat = adaptar_fases(leer_catalogo(), rutas)
    fases_res = fases_reserva(rutas)

    # 116 puestos (H-RES-01)
    mp_124 = MotorPersonal(rutas, parque, parque, fases_res)
    res_mp_124 = mp_124.correr(llegadas, comprobar=True)
    res_me_124 = ejecutar(
        rutas, parque, llegadas, dotacion=parque, fases=fases_res, comprobar=True
    )[0]
    assert res_me_124.base == res_mp_124
    assert res_me_124.espera_personal_s == {r: 0.0 for r in parque}
    assert res_me_124.reserva_personal_s == pytest.approx(
        dict(mp_124.reserva_personal_s), rel=0, abs=1e-8
    )
    assert res_me_124.traza_personal == tuple(mp_124.traza_personal)
    assert sum(parque.values()) == 116

    # 86 puestos dedicados
    mp_cat = MotorPersonal(rutas, parque, parque, fases_cat)
    mp_cat.correr(llegadas, comprobar=True)
    picos_96 = pico_reserva(mp_cat.traza_personal, parque)
    assert sum(picos_96.values()) == 86

    mp_96 = MotorPersonal(rutas, parque, picos_96, fases_cat)
    res_mp_96 = mp_96.correr(llegadas, comprobar=True)
    res_me_96 = ejecutar(
        rutas, parque, llegadas, dotacion=picos_96, fases=fases_cat, comprobar=True
    )[0]
    _assert_base_equivalente(res_me_96.base, res_mp_96)
    assert res_me_96.espera_personal_s == {r: 0.0 for r in parque}
    assert res_me_96.reserva_personal_s == pytest.approx(
        dict(mp_96.reserva_personal_s), rel=0, abs=1e-8
    )
    assert res_me_96.traza_personal == tuple(mp_96.traza_personal)

    # 72 puestos polivalentes
    grupo_por_recurso = {"recepcion": "recepcion_comun"}
    for familia, ruta in rutas.items():
        for paso in ruta:
            if paso.recurso != "recepcion":
                grupo_por_recurso[paso.recurso] = familia
    picos_89 = pico_reserva(
        (
            dict(fila, recurso=grupo_por_recurso[fila["recurso"]])
            for fila in mp_cat.traza_personal
        ),
        tuple(dict.fromkeys(grupo_por_recurso.values())),
    )
    assert sum(picos_89.values()) == 72

    mp_89 = MotorPersonal(
        rutas, parque, picos_89, fases_cat, grupo_por_recurso=grupo_por_recurso
    )
    res_mp_89 = mp_89.correr(llegadas, comprobar=True)
    res_me_89 = ejecutar(
        rutas,
        parque,
        llegadas,
        dotacion=picos_89,
        fases=fases_cat,
        grupo_por_recurso=grupo_por_recurso,
        comprobar=True,
    )[0]
    _assert_base_equivalente(res_me_89.base, res_mp_89)
    assert res_me_89.espera_personal_s == {r: 0.0 for r in parque}
    assert res_me_89.reserva_personal_s == pytest.approx(
        dict(mp_89.reserva_personal_s), rel=0, abs=1e-8
    )
    assert res_me_89.traza_personal == tuple(mp_89.traza_personal)


# ---------------------------------------------------------------------------
# 3. Equivalencia CRN 124 (H-RES-01) == ilimitado con cv=0.10 y fallo S3
# ---------------------------------------------------------------------------


def test_equivalencia_crn_h_res_01_e_ilimitado_con_cv_y_fallo_s3():
    caso = det.construir_referencia()
    rutas, parque = caso["rutas"], caso["parque"]
    llegadas = [det.Llegadas(f, 540, caso["intervalo_s"]) for f in det.FAMILIAS]
    politica = Politica(
        cv_proceso=0.10,
        cv_preparacion=0.10,
        fallos=(fallo_centro_culata(caso),),
    )
    fases_res = fases_reserva(rutas)

    res_ilim = ejecutar(
        rutas, parque, llegadas, politica=politica, semilla=20261116, comprobar=True
    )[0]
    res_124 = ejecutar(
        rutas,
        parque,
        llegadas,
        politica=politica,
        semilla=20261116,
        dotacion=parque,
        fases=fases_res,
        comprobar=True,
    )[0]

    assert res_124.base.terminadas == res_ilim.base.terminadas
    assert res_124.base.en_curso == res_ilim.base.en_curso == 0
    assert res_124.base.makespan_s == pytest.approx(
        res_ilim.base.makespan_s, rel=0, abs=1e-9
    )
    assert res_124.base.espera_media_s == pytest.approx(
        res_ilim.base.espera_media_s, rel=0, abs=1e-9
    )
    assert res_124.sobre_recurso_s == pytest.approx(
        res_ilim.sobre_recurso_s, rel=0, abs=1e-9
    )
    assert res_124.reparacion_s == pytest.approx(res_ilim.reparacion_s, abs=1e-9)
    assert res_124.espera_mantenimiento_s == pytest.approx(
        res_ilim.espera_mantenimiento_s, abs=1e-9
    )
    assert res_124.fallos == res_ilim.fallos == 1
    assert res_124.averia_pieza_s.keys() == res_ilim.averia_pieza_s.keys()
    for clave, valor in res_ilim.averia_pieza_s.items():
        assert res_124.averia_pieza_s[clave] == pytest.approx(valor, abs=1e-9)
    assert not any(res_124.espera_personal_s.values())
    assert not any(res_124.peticiones_demoradas.values())


# ---------------------------------------------------------------------------
# 4. Casos límite de avería con comprobar=True y comprobar_traza
# ---------------------------------------------------------------------------


def test_fallo_mientras_maquina_espera_personal():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {"op": (FaseAtencion(10.0, True, "manual"),)}
    # 2 máquinas, 1 persona: pieza 0 toma la persona [0, 10), pieza 1 espera [0, ...).
    # La máquina 1 falla en t=3 durante 12 s -> repara [3, 15).
    politica = Politica(fallos=(FalloExplicito("m", 1, 3.0, 12.0),))
    motor = MotorEstocastico(
        rutas, {"m": 2}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.terminadas["CUL"] == 2
    assert res.base.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 20.0}
    assert res.espera_personal_s == {"m": 3.0}
    assert res.peticiones_demoradas == {"m": 1}
    assert res.averia_pieza_s == {("CUL", 1): 12.0}
    assert res.base.intervalos[("CUL", 1)] == (
        ("op", 0.0, 3.0, 1),
        ("op", 15.0, 25.0, 1),
    )
    _verificar_identidad_estancia(motor, res)


def test_fallo_durante_preparacion_manual_libera_persona_fcfs():
    rutas = {"CUL": (_paso("m", 10.0, preparacion=8.0, lote=1),)}
    fases = {"op": (FaseAtencion(10.0, True, "manual"),)}
    # 2 máquinas, 1 persona: máquina 0 hace prep [0, 8), falla en t=3 (repara [3, 15)).
    # Máquina 1 esperaba persona desde t=0; en t=3 toma la persona libre y hace prep+proc [3, 21).
    politica = Politica(fallos=(FalloExplicito("m", 0, 3.0, 12.0),))
    motor = MotorEstocastico(
        rutas, {"m": 2}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.preparacion_s == {"m": 16.0}
    assert res.base.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 36.0}
    assert res.averia_pieza_s == {("CUL", 0): 12.0}
    # Máquina 0 reanuda en t=15 y espera a que máquina 1 suelte la persona en t=21.
    assert res.espera_personal_s["m"] == pytest.approx(3.0 + (21.0 - 15.0))
    _verificar_identidad_estancia(motor, res)


def test_fallo_durante_fase_manual_de_proceso():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {
        "op": (
            FaseAtencion(6.0, True, "manual"),
            FaseAtencion(4.0, False, "auto"),
        )
    }
    politica = Politica(fallos=(FalloExplicito("m", 0, 4.0, 10.0),))
    motor = MotorEstocastico(
        rutas, {"m": 2}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.proceso_s == {"m": 20.0}
    assert res.reserva_personal_s == {"m": 12.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    # Pieza 1 entra en máquina 1 en t=0, espera [0, 4), toma persona [4, 10), auto [10, 14).
    # Pieza 0 reanuda manual restante (2 s) en t=14 -> [14, 16), auto [16, 20).
    assert res.base.makespan_s == pytest.approx(20.0)
    _verificar_identidad_estancia(motor, res)


def test_fallo_durante_fase_automatica():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {
        "op": (
            FaseAtencion(2.0, True, "carga"),
            FaseAtencion(8.0, False, "maquinado"),
        )
    }
    politica = Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),))
    motor = MotorEstocastico(
        rutas, {"m": 1}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.proceso_s == {"m": 10.0}
    assert res.reserva_personal_s == {"m": 2.0}
    assert res.averia_pieza_s == {("CUL", 0): 10.0}
    assert res.base.makespan_s == pytest.approx(20.0)
    assert res.base.intervalos[("CUL", 0)] == (
        ("op", 0.0, 5.0, 0),
        ("op", 15.0, 20.0, 0),
    )
    _verificar_identidad_estancia(motor, res)


def test_fallo_en_instante_exacto_de_fin_intermedio_y_ultimo():
    # Subcaso 4a: fallo en instante exacto del fin de fase intermedia (t=4.0).
    rutas_4a = {"CUL": (_paso("m", 10.0),)}
    fases_4a = {
        "op": (
            FaseAtencion(4.0, True, "carga"),
            FaseAtencion(6.0, False, "auto"),
        )
    }
    motor_4a = MotorEstocastico(
        rutas_4a,
        {"m": 1},
        None,
        Politica(fallos=(FalloExplicito("m", 0, 4.0, 10.0),)),
        dotacion={"m": 1},
        fases=fases_4a,
    )
    res_4a = motor_4a.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res_4a.traza_personal)
    assert res_4a.reserva_personal_s == {"m": 4.0}
    assert res_4a.averia_pieza_s == {("CUL", 0): 10.0}
    assert res_4a.base.proceso_s == {"m": 10.0}
    assert res_4a.base.makespan_s == pytest.approx(20.0)
    assert res_4a.base.intervalos[("CUL", 0)] == (
        ("op", 0.0, 4.0, 0),
        ("op", 14.0, 20.0, 0),
    )
    _verificar_identidad_estancia(motor_4a, res_4a)

    # Subcaso 4a entre suboperaciones: fallo al fin exacto de sub1 antes de sub2.
    rutas_4a_sub = {
        "CUL": (
            det.Paso(
                "m",
                1,
                (
                    det.Suboperacion("sub1", 4.0, 0.0, 1, "m:g"),
                    det.Suboperacion("sub2", 6.0, 0.0, 1, "m:g"),
                ),
            ),
        )
    }
    fases_4a_sub = {
        "sub1": (FaseAtencion(4.0, True, "manual 1"),),
        "sub2": (FaseAtencion(6.0, False, "auto 2"),),
    }
    motor_4a_sub = MotorEstocastico(
        rutas_4a_sub,
        {"m": 1},
        None,
        Politica(fallos=(FalloExplicito("m", 0, 4.0, 10.0),)),
        dotacion={"m": 1},
        fases=fases_4a_sub,
    )
    res_4a_sub = motor_4a_sub.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res_4a_sub.traza_personal)
    assert res_4a_sub.reserva_personal_s == {"m": 4.0}
    assert res_4a_sub.averia_pieza_s == {("CUL", 0): 10.0}
    assert res_4a_sub.base.proceso_s == {"m": 10.0}
    assert res_4a_sub.base.makespan_s == pytest.approx(20.0)
    assert res_4a_sub.base.intervalos[("CUL", 0)] == (
        ("sub1", 0.0, 4.0, 0),
        ("sub2", 14.0, 20.0, 0),
    )
    _verificar_identidad_estancia(motor_4a_sub, res_4a_sub)

    # Subcaso 4b: fallo en instante exacto del último segmento (t=5.0), no toma otra pieza.
    rutas_4b = {"CUL": (_paso("m", 5.0),)}
    fases_4b = {"op": (FaseAtencion(5.0, True, "manual"),)}
    motor_4b = MotorEstocastico(
        rutas_4b,
        {"m": 1},
        None,
        Politica(fallos=(FalloExplicito("m", 0, 5.0, 10.0),)),
        dotacion={"m": 1},
        fases=fases_4b,
    )
    res_4b = motor_4b.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res_4b.traza_personal)
    assert res_4b.base.intervalos[("CUL", 0)] == (("op", 0.0, 5.0, 0),)
    assert res_4b.base.intervalos[("CUL", 1)] == (("op", 15.0, 20.0, 0),)
    assert res_4b.reparacion_s == 10.0
    assert res_4b.averia_pieza_s == {}
    _verificar_identidad_estancia(motor_4b, res_4b)


def test_fallo_en_bloqueada_libre_y_segundo_fallo_ignorado():
    rutas = {"CUL": (_paso("a", 5.0, op_id="op_a"), _paso("b", 20.0, op_id="op_b"))}
    fases = {
        "op_a": (FaseAtencion(5.0, True, "a"),),
        "op_b": (FaseAtencion(20.0, False, "b"),),
    }
    politica = Politica(
        fallos=(
            FalloExplicito(
                "a", 0, 12.0, 4.0
            ),  # BLOQUEADA en [10, 25) -> repara [25, 29)
            FalloExplicito("a", 0, 27.0, 50.0),  # Ya AVERIADA -> ignorado
            FalloExplicito("b", 0, 50.0, 3.0),  # LIBRE en t=50 -> repara [50, 53)
        ),
        mantenedores=2,
    )
    motor = MotorEstocastico(
        rutas,
        {"a": 1, "b": 1},
        {"b": 0},
        politica,
        dotacion={"a": 1, "b": 1},
        fases=fases,
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.fallos == 2
    assert res.reparacion_s == pytest.approx(7.0)
    assert res.base.bloqueo_s["a"] == pytest.approx(15.0)
    assert res.averia_pieza_s == {}
    _verificar_identidad_estancia(motor, res)


def test_multiples_fallos_consecutivos_misma_pieza_y_segmento():
    rutas = {"CUL": (_paso("m", 30.0),)}
    fases = {"op": (FaseAtencion(30.0, True, "manual"),)}
    politica = Politica(
        fallos=(
            FalloExplicito("m", 0, 10.0, 5.0),  # [10, 15)
            FalloExplicito("m", 0, 22.0, 8.0),  # [22, 30)
        )
    )
    motor = MotorEstocastico(
        rutas, {"m": 1}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res = motor.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.fallos == 2
    assert res.base.proceso_s == {"m": 30.0}
    assert res.reserva_personal_s == {"m": 30.0}
    assert res.averia_pieza_s == {("CUL", 0): 13.0}
    assert res.base.makespan_s == pytest.approx(43.0)
    assert res.base.intervalos[("CUL", 0)] == (
        ("op", 0.0, 10.0, 0),
        ("op", 15.0, 22.0, 0),
        ("op", 30.0, 43.0, 0),
    )
    _verificar_identidad_estancia(motor, res)


def test_corte_horizonte_en_esperando_manual_automatico_y_averiada():
    # 1. Corte en ESPERANDO_PERSONAL y EJECUTANDO_MANUAL.
    rutas = {"CUL": (_paso("m", 20.0),)}
    fases = {"op": (FaseAtencion(20.0, True, "manual"),)}
    motor_man = MotorEstocastico(
        rutas,
        {"m": 2},
        None,
        Politica(),
        horizonte_s=12.0,
        dotacion={"m": 1},
        fases=fases,
    )
    res_man = motor_man.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res_man.traza_personal)
    assert res_man.base.terminadas["CUL"] == 0
    assert res_man.base.en_curso == 2
    assert res_man.base.proceso_s == {"m": 12.0}
    assert res_man.reserva_personal_s == {"m": 12.0}
    assert res_man.espera_personal_s == {"m": 12.0}
    assert res_man.peticiones_demoradas == {"m": 1}
    assert res_man.traza_personal[0]["fin_s"] == 12.0

    # 2. Corte en EJECUTANDO_AUTOMATICO.
    fases_auto = {"op": (FaseAtencion(20.0, False, "auto"),)}
    motor_auto = MotorEstocastico(
        rutas,
        {"m": 1},
        None,
        Politica(),
        horizonte_s=7.0,
        dotacion={"m": 1},
        fases=fases_auto,
    )
    res_auto = motor_auto.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    assert res_auto.base.proceso_s == {"m": 7.0}
    assert res_auto.reserva_personal_s == {"m": 0.0}

    # 3. Corte en AVERIADA (esperando mantenedor o en reparación).
    motor_av = MotorEstocastico(
        rutas,
        {"m": 1},
        None,
        Politica(fallos=(FalloExplicito("m", 0, 5.0, 20.0),)),
        horizonte_s=12.0,
        dotacion={"m": 1},
        fases=fases,
    )
    res_av = motor_av.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res_av.traza_personal)
    assert res_av.base.proceso_s == {"m": 5.0}
    assert res_av.reserva_personal_s == {"m": 5.0}
    assert res_av.reparacion_s == pytest.approx(7.0)
    assert res_av.averia_pieza_s == {("CUL", 0): 7.0}
    assert res_av.traza_personal[0]["fin_s"] == 5.0


# ---------------------------------------------------------------------------
# 5. Identidad exacta de estancia con espera personal, avería y cestas
# ---------------------------------------------------------------------------


def test_identidad_exacta_estancia_con_espera_personal_averia_y_cestas():
    rutas = {
        "CUL": (
            _paso("a", 6.0, piezas=2, preparacion=4.0, lote=4, op_id="op_a"),
            _paso("b", 10.0, piezas=1, op_id="op_b"),
        )
    }
    parque = {"a": 2, "b": 1}
    fases = {
        "op_a": (
            FaseAtencion(4.0, True, "carga cesta"),
            FaseAtencion(2.0, False, "horneado"),
        ),
        "op_b": (
            FaseAtencion(6.0, True, "manual b"),
            FaseAtencion(4.0, False, "auto b"),
        ),
    }
    # Grupo único de 1 persona compartido entre a y b para provocar espera de personal en cesta.
    dotacion = {"pool": 1}
    grupos = {"a": "pool", "b": "pool"}
    politica = Politica(
        fallos=(
            FalloExplicito("a", 0, 7.0, 5.0),
            FalloExplicito("b", 0, 24.0, 6.0),
        ),
        mantenedores=1,
    )
    motor = MotorEstocastico(
        rutas,
        parque,
        None,
        politica,
        dotacion=dotacion,
        fases=fases,
        grupo_por_recurso=grupos,
    )
    llegadas = [det.Llegadas("CUL", 6, 1.0)]
    res = motor.correr(llegadas, comprobar=True)
    comprobar_traza(res.traza_personal)

    assert res.base.terminadas["CUL"] == 6
    assert res.base.en_curso == 0
    assert res.base.formacion_media_s["CUL"] > 0
    assert res.base.espera_media_s["CUL"] > 0
    assert sum(res.espera_personal_s.values()) > 0
    assert sum(res.averia_pieza_s.values()) > 0
    # En la primera cesta afectada (piezas 0 y 1), ambas piezas acumulan la avería de "a".
    assert res.averia_pieza_s[("CUL", 0)] > 0
    assert res.averia_pieza_s[("CUL", 0)] == res.averia_pieza_s[("CUL", 1)]
    _verificar_identidad_estancia(motor, res)


# ---------------------------------------------------------------------------
# 6. Regresiones y casos límite detectados en revisión T2
# ---------------------------------------------------------------------------


def test_validar_personal_rechaza_infinito_y_grupos_desajustados():
    rutas = {"CUL": (_paso("m", 10.0),)}
    with pytest.raises(ValueError, match="fase incompleta"):
        validar_personal(
            rutas,
            {"m": 1},
            {"m": 1},
            {"op": (FaseAtencion(math.inf, True, "inf"),)},
        )
    with pytest.raises(ValueError, match="dotacion incompleta"):
        validar_personal(
            rutas,
            {"m": 1},
            {"g": 1},
            {"op": (FaseAtencion(10.0, True, "ok"),)},
            grupo_por_recurso={"m": "g", "extra": "g"},
        )
    with pytest.raises(ValueError, match="dotacion incompleta"):
        validar_personal(
            rutas,
            {"m": 1, "n": 1},
            {"g": 1},
            {"op": (FaseAtencion(10.0, True, "ok"),)},
            grupo_por_recurso={"m": "g"},
        )


def test_horizonte_liquida_cola_de_mantenimiento_y_deja_pool_integro():
    rutas = {"CUL": (_paso("m", 20.0),)}
    fases = {"op": (FaseAtencion(20.0, True, "manual"),)}
    motor = MotorEstocastico(
        rutas,
        {"m": 2},
        None,
        Politica(
            fallos=(
                FalloExplicito("m", 0, 5.0, 20.0),
                FalloExplicito("m", 1, 5.0, 20.0),
            ),
            mantenedores=1,
        ),
        horizonte_s=12.0,
        dotacion={"m": 2},
        fases=fases,
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.reparacion_s == pytest.approx(7.0)
    assert res.espera_mantenimiento_s == pytest.approx(7.0)
    assert res.averia_pieza_s == {
        ("CUL", 0): pytest.approx(7.0),
        ("CUL", 1): pytest.approx(7.0),
    }
    assert sorted(motor.libres["m"]) == [0, 1]
    assert not motor.peticiones["m"]


def test_fallo_en_fin_exacto_seguido_de_fases_y_subop_nulas():
    sub1 = det.Suboperacion("s1", 4.0, 0.0, 1, "g1")
    sub2 = det.Suboperacion("s2", 0.0, 0.0, 1, "g2")
    rutas = {"CUL": (det.Paso("m", 1, (sub1, sub2)),)}
    fases = {
        "s1": (FaseAtencion(4.0, True, "manual"), FaseAtencion(0.0, False, "nula")),
        "s2": (FaseAtencion(0.0, False, "subop nula"),),
    }
    politica = Politica(fallos=(FalloExplicito("m", 0, 4.0, 10.0),))
    llegadas = [det.Llegadas("CUL", 2, 0.0)]
    res_sin = ejecutar(rutas, {"m": 1}, llegadas, politica=politica, comprobar=True)[0]
    motor_con = MotorEstocastico(
        rutas, {"m": 1}, None, politica, dotacion={"m": 1}, fases=fases
    )
    res_con = motor_con.correr(llegadas, comprobar=True)
    comprobar_traza(res_con.traza_personal)
    assert res_con.base.intervalos == res_sin.base.intervalos
    assert motor_con.piezas[("CUL", 0)]["fin"] == pytest.approx(4.0)
    assert motor_con.piezas[("CUL", 1)]["fin"] == pytest.approx(18.0)
    assert res_con.averia_pieza_s == {}
    _verificar_identidad_estancia(motor_con, res_con)


def test_fallo_entre_preparacion_y_proceso_y_segunda_fase_manual():
    rutas = {"CUL": (_paso("m", 10.0, preparacion=5.0, lote=1),)}
    fases = {
        "op": (
            FaseAtencion(3.0, True, "carga"),
            FaseAtencion(4.0, False, "corte"),
            FaseAtencion(3.0, True, "descarga"),
        )
    }
    motor = MotorEstocastico(
        rutas,
        {"m": 1},
        None,
        Politica(fallos=(FalloExplicito("m", 0, 5.0, 6.0),)),
        dotacion={"m": 1},
        fases=fases,
    )
    res = motor.correr([det.Llegadas("CUL", 1, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.base.preparacion_s == {"m": pytest.approx(5.0)}
    assert res.base.proceso_s == {"m": pytest.approx(10.0)}
    assert res.reserva_personal_s == {"m": pytest.approx(11.0)}
    assert res.averia_pieza_s == {("CUL", 0): pytest.approx(6.0)}
    assert res.base.makespan_s == pytest.approx(21.0)
    assert len(res.traza_personal) == 3
    assert sum(f["fin_s"] - f["inicio_s"] for f in res.traza_personal) == pytest.approx(
        11.0
    )
    _verificar_identidad_estancia(motor, res)


def test_fallo_en_ultimo_segmento_con_destino_bloqueado():
    rutas = {"CUL": (_paso("a", 5.0, op_id="op_a"), _paso("b", 12.0, op_id="op_b"))}
    fases = {
        "op_a": (FaseAtencion(5.0, True, "a"),),
        "op_b": (FaseAtencion(12.0, False, "b"),),
    }
    politica = Politica(fallos=(FalloExplicito("a", 0, 10.0, 4.0),))
    llegadas = [det.Llegadas("CUL", 3, 0.0)]
    motor = MotorEstocastico(
        rutas,
        {"a": 1, "b": 1},
        {"b": 0},
        politica,
        dotacion={"a": 1, "b": 1},
        fases=fases,
    )
    res = motor.correr(llegadas, comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.base.terminadas["CUL"] == 3
    assert res.base.bloqueo_s["a"] > 0
    assert res.reparacion_s == pytest.approx(4.0)
    assert res.averia_pieza_s == {}
    _verificar_identidad_estancia(motor, res)


def test_fallos_simultaneos_en_manual_y_en_cola_con_un_operario():
    rutas = {"CUL": (_paso("m", 10.0),)}
    fases = {"op": (FaseAtencion(10.0, True, "manual"),)}
    politica = Politica(
        fallos=(
            FalloExplicito("m", 0, 4.0, 6.0),
            FalloExplicito("m", 1, 4.0, 6.0),
        ),
        mantenedores=2,
    )
    motor = MotorEstocastico(
        rutas,
        {"m": 2},
        None,
        politica,
        dotacion={"m": 1},
        fases=fases,
    )
    res = motor.correr([det.Llegadas("CUL", 2, 0.0)], comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.base.terminadas["CUL"] == 2
    assert res.base.proceso_s == {"m": pytest.approx(20.0)}
    assert res.reserva_personal_s == {"m": pytest.approx(20.0)}
    assert sum(f["fin_s"] - f["inicio_s"] for f in res.traza_personal) == pytest.approx(
        20.0
    )
    assert res.averia_pieza_s == {
        ("CUL", 0): pytest.approx(6.0),
        ("CUL", 1): pytest.approx(6.0),
    }
    _verificar_identidad_estancia(motor, res)


def test_cv_fases_mixtas_con_averia_conserva_proceso_y_traza():
    rutas = {"CUL": (_paso("m", 20.0, preparacion=6.0, lote=2),)}
    fases = {
        "op": (
            FaseAtencion(6.0, True, "carga"),
            FaseAtencion(10.0, False, "auto"),
            FaseAtencion(4.0, True, "descarga"),
        )
    }
    politica = Politica(
        cv_proceso=0.20,
        cv_preparacion=0.15,
        fallos=(FalloExplicito("m", 0, 12.0, 8.0),),
    )
    llegadas = [det.Llegadas("CUL", 6, 15.0)]
    res_sin = ejecutar(
        rutas, {"m": 2}, llegadas, politica=politica, semilla=42, comprobar=True
    )[0]
    res_con = ejecutar(
        rutas,
        {"m": 2},
        llegadas,
        politica=politica,
        semilla=42,
        dotacion={"m": 2},
        fases=fases,
        comprobar=True,
    )[0]
    comprobar_traza(res_con.traza_personal)
    assert res_con.base.proceso_s["m"] == pytest.approx(
        res_sin.base.proceso_s["m"], rel=1e-12
    )
    assert res_con.base.preparacion_s["m"] == pytest.approx(
        res_sin.base.preparacion_s["m"], rel=1e-12
    )
    assert res_con.reserva_personal_s["m"] == pytest.approx(
        res_con.base.preparacion_s["m"] + 0.5 * res_con.base.proceso_s["m"], rel=1e-12
    )
    assert sum(
        f["fin_s"] - f["inicio_s"] for f in res_con.traza_personal
    ) == pytest.approx(res_con.reserva_personal_s["m"], rel=1e-12)


def test_ley_fallo_transporte_y_cola_max_con_personal():
    rutas = {"CUL": (_paso("a", 8.0, op_id="op_a"), _paso("b", 10.0, op_id="op_b"))}
    fases = {
        "op_a": (FaseAtencion(3.0, True, "a_m"), FaseAtencion(5.0, False, "a_a")),
        "op_b": (FaseAtencion(4.0, True, "b_m"), FaseAtencion(6.0, False, "b_a")),
    }
    politica = Politica(
        cv_proceso=0.15,
        transporte_s=3.0,
        medios=1,
        mantenedores=1,
        ley=LeyFallo(media_ttf_s=40.0, media_reparacion_s=5.0, max_fallos_por_unidad=5),
    )
    rng_c, rng_f, _ = next(flujos(99, 1))
    motor = MotorEstocastico(
        rutas,
        {"a": 2, "b": 2},
        {"b": 2},
        politica,
        rng_ciclos=rng_c,
        rng_fallos=rng_f,
        dotacion={"pool": 1},
        fases=fases,
        grupo_por_recurso={"a": "pool", "b": "pool"},
    )
    res = motor.correr([det.Llegadas("CUL", 12, 6.0)], comprobar=True)
    comprobar_traza(res.traza_personal)
    assert res.base.terminadas["CUL"] == 12
    assert res.base.en_curso == 0
    assert res.fallos >= 1
    assert sum(f["fin_s"] - f["inicio_s"] for f in res.traza_personal) == pytest.approx(
        sum(res.reserva_personal_s.values()), rel=1e-12
    )
    _verificar_identidad_estancia(motor, res)
