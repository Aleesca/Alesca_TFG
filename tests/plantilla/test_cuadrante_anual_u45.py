from collections import Counter
from datetime import date, timedelta

import pytest

import almacen_datos as datos
import programacion_turnos_u45 as prog
from cuadrante_anual_u45 import (
    DESTINO,
    ESCENARIOS_AUSENCIA,
    PAUSA_INDIRECTOS,
    cuadrante,
    escenario_cov4,
    pausa_indirectos,
)

ESCENARIOS_NOMINATIVOS = (
    "base_sin_ausencias",
    "3_ausencias_ampliadas_neta_7_71pct",
    "tres_conductores",
    "tres_conductores_con_ausencias_ampliadas",
    *(escenario_cov4(n) for n in ("base_sin_ausencias", *ESCENARIOS_AUSENCIA)),
)


def test_el_relevo_presencial_puede_exigir_otra_persona_solo_en_su_rol():
    # Caso inventado: tres personas de 1.880 h cubren justo un puesto de 5.640 h.
    base = cuadrante({"a": 1, "b": 1}, {}, 5640, 1 / 6, 1880)
    con_relevo = cuadrante({"a": 1, "b": 1}, {"a": 1}, 5640, 1 / 6, 1880)

    assert base["total"]["personas_nomina"] == 6
    assert con_relevo["roles"]["a"]["personas_nomina"] == 4
    assert con_relevo["roles"]["b"]["personas_nomina"] == 3
    assert con_relevo["total"]["horas_relevo_presencial"] == 117.5


@pytest.mark.parametrize("nombre", ESCENARIOS_NOMINATIVOS)
def test_cuadrante_nominativo_cumple_relevos_pausas_y_convenio_en_235_dias(nombre):
    cuad_doc = datos.load(DESTINO)
    cal = prog.construir_calendario_anual_2025()
    assert cal["dias_abiertos"] == 235
    assert cal["turnos_anuales"] == 705

    ver = cuad_doc["verificacion_nominativa_por_escenario"][nombre]["verificacion"]
    assert ver["turnos_totales"] == 705
    assert ver["turnos_incompletos"] == 0
    assert ver["dobles_turnos_mismo_dia"] == 0
    assert ver["relevos_presenciales_cubiertos_por_competencia"] == 4935
    assert ver["horas_relevo_verificadas_h"] == 822.5
    assert ver["pausas_lavado_cul03_cubiertas_turnos"] == 705
    assert ver["pausas_indirectos_cubiertas_turnos"] == 705
    assert ver["max_horas_efectivas_persona_h"] <= 1774.0
    assert ver["min_descanso_entre_jornadas_h"] >= 12.0
    assert ver["min_descanso_semanal_h"] >= 36.0
    assert ver["min_dias_vacaciones_persona"] >= 22
    assert ver["incumplimientos_legales_totales"] == 0
    assert cuad_doc["escenarios"][nombre]["taquillas_libres"] >= 60


def test_cov4_lleva_cuatro_mantenedores_por_turno_en_292_y_312_personas():
    cuad_doc = datos.load(DESTINO)["escenarios"]

    for nombre, personas in (("base_sin_ausencias", 292), ("3_ausencias_ampliadas_neta_7_71pct", 312)):
        cov4 = cuad_doc[escenario_cov4(nombre)]
        mant = ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")
        assert cov4["total"]["personas_nomina"] == personas
        assert sum(cov4["roles"][r]["puestos_turno"] for r in mant) == 4
        assert cov4["total"]["puestos_turno"] == 89


def test_dos_polivalentes_toleran_dos_ausencias_de_mantenimiento_y_tres_no():
    puestos = {
        r: 1
        for r in (
            "mant_mecanico",
            "mant_electrico_cnc",
            "calidad_lab_sup03",
            "calidad_verificador",
            "utillaje_sup04",
            "coordinador_turno",
        )
    } | {"mant_polivalente": 2}

    def indirectos_ok(**ausentes):
        res = prog._capacidad_max_polivalencia_turnos(ausentes, puestos, con_polivalencia=True)
        return res["indirectos_ok"]

    assert indirectos_ok(mant_mecanico=1, mant_electrico_cnc=1)
    assert indirectos_ok(mant_mecanico=1, mant_polivalente=1)
    assert indirectos_ok(mant_polivalente=2)
    assert not indirectos_ok(mant_mecanico=1, mant_polivalente=2)
    # Sin polivalencia entre roles, un solo polivalente ausente no deja el turno sin su competencia
    solo = prog._capacidad_max_polivalencia_turnos(
        {"mant_polivalente": 1}, puestos, con_polivalencia=False
    )
    assert solo["indirectos_ok"]


def test_polivalencia_minima_reduce_riesgo_directo_y_bloqueo_singular():
    cuad_doc = datos.load(DESTINO)
    absentismo = cuad_doc["absentismo_y_polivalencia"]

    for clave, sin_reserva in (
        ("dos_conductores_289_vs_309", "cuadrante_base_289_sin_reserva_ante_absentismo"),
        ("cov4_292_vs_312", "cuadrante_base_292_sin_reserva_ante_absentismo"),
    ):
        sin_res = absentismo[clave][sin_reserva]
        con_res = absentismo[clave]["cuadrante_absentismo_con_reserva"]

        assert sin_res["sin_polivalencia"]["turnos_riesgo_directos_pct"] > 50.0
        for riesgo in ("turnos_riesgo_directos_pct", "turnos_bloqueo_indirectos_singulares_pct"):
            assert (
                con_res["con_matriz_minima_polivalencia"][riesgo]
                < con_res["sin_polivalencia"][riesgo] / 10.0
            )


def test_las_reservas_del_cuadrante_respetan_jornada_descanso_y_asignaciones():
    calendario = prog.construir_calendario_anual_2025()
    roles = datos.load(DESTINO)["escenarios"]["cov4_3_ausencias_ampliadas_neta_7_71pct"]["roles"]
    puestos = {rol: v["puestos_turno"] for rol, v in roles.items()}
    cuad = prog.construir_y_verificar_cuadrante(
        puestos,
        {rol: v["personas_nomina"] for rol, v in roles.items()},
        pausa_indirectos(puestos),
        calendario,
    )
    turno = {
        (a["persona"], date.fromisoformat(a["fecha"])): prog.TURNOS.index(a["turno"])
        for a in cuad["asignaciones"]
    }
    jornadas = Counter()
    for (rol, fecha), reservas in prog._reservas_por_rol_dia(cuad, calendario).items():
        dia = date.fromisoformat(fecha)
        for persona, primero, ultimo in reservas:
            assert cuad["personas"][persona]["rol"] == rol
            assert (persona, dia) not in turno
            assert turno.get((persona, dia - timedelta(days=1)), 0) <= primero
            assert ultimo <= turno.get((persona, dia + timedelta(days=1)), 2)
            jornadas[persona] += 1
    assert jornadas
    for persona, n in jornadas.items():
        horas = cuad["personas"][persona]["horas_efectivas_h"]
        assert horas + n * (prog.TURNO_H + prog.SOLAPE_H) <= prog.JORNADA_MAX_H


def test_cada_mantenedor_de_cov4_necesita_su_oleada_de_pausa():
    with pytest.raises(ValueError, match="oleada de pausa"):
        prog.construir_y_verificar_cuadrante(
            {"mant_mecanico": 1, "mant_electrico_cnc": 1, "mant_polivalente": 2}, {}, PAUSA_INDIRECTOS
        )
