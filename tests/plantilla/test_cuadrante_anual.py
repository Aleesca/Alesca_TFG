from collections import Counter
from datetime import date, datetime, timedelta
from itertools import pairwise

import pytest

import almacen_datos as datos
import programacion_turnos as prog
import reparto as diseno
from cuadrante_anual import (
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
    *(escenario_cov4(n) for n in ("base_sin_ausencias", *ESCENARIOS_AUSENCIA)),
)


def _inicio(dia: date, i_turno: int) -> datetime:
    return datetime.combine(dia, datetime.min.time()) + timedelta(
        hours=prog.INICIO_TURNO_H[prog.TURNOS[i_turno]]
    )


def test_el_ano_va_del_1_de_enero_a_las_22_al_30_de_diciembre_a_las_22_y_cada_apertura_es_de_noche():
    fechas = prog.construir_calendario_anual_2025()["fechas_abiertas"]
    inicios = [_inicio(date.fromisoformat(f), i) for f in fechas for i in range(len(prog.TURNOS))]
    turno = timedelta(hours=prog.TURNO_H)

    assert inicios[0] == datetime(2025, 1, 1, 22)
    assert inicios[-1] + turno == datetime(2025, 12, 30, 22)
    assert all(b - a >= turno for a, b in pairwise(inicios))
    aperturas = [b for a, b in pairwise(inicios) if b - a > turno]
    assert aperturas and all(a.hour == 22 for a in aperturas)
    # Semana completa: de domingo 22 h a viernes 22 h
    assert datetime(2025, 1, 12, 22) in aperturas
    assert datetime(2025, 1, 10, 22) in [i + turno for i in inicios]


def test_el_descanso_semanal_cuenta_desde_el_viernes_hasta_el_relevo_del_domingo():
    viernes_tarde = (9 * 24 + 14.0, 9 * 24 + 22.0)  # 2025-01-10, 14-22
    lunes_noche = (12 * 24 - 2.0 - prog.SOLAPE_H, 12 * 24 + 6.0)  # domingo 12 a las 21:50

    descanso = prog._descanso_semanal_minimo_h([viernes_tarde, lunes_noche])

    assert descanso == pytest.approx(48 - prog.SOLAPE_H)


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

    ver = cuad_doc["verificacion_nominativa_por_escenario"][nombre]["verificacion"]
    turnos = ver["turnos_totales"]
    assert turnos == prog.construir_calendario_anual_2025()["turnos_anuales"]
    assert ver["turnos_incompletos"] == 0
    assert ver["dobles_turnos_mismo_dia"] == 0
    assert ver["pausas_lavado_cul03_cubiertas_turnos"] == turnos
    assert ver["pausas_indirectos_cubiertas_turnos"] == turnos
    assert ver["max_horas_efectivas_persona_h"] <= 1774.0
    assert ver["min_descanso_entre_jornadas_h"] >= 12.0
    assert ver["min_descanso_semanal_h"] >= 36.0
    assert ver["min_dias_vacaciones_persona"] >= 22
    assert ver["incumplimientos_legales_totales"] == 0
    assert cuad_doc["escenarios"][nombre]["taquillas_libres"] >= 0


def test_cov4_lleva_cuatro_mantenedores_por_turno_y_concilia_la_nomina():
    cuad_doc = datos.load(DESTINO)["escenarios"]
    nominas_sup08 = datos.load(
        "data/distribucion-planta/resultados/validacion-sup08.json",
        pointer="/aforos_y_recintos_pb/taquillas/nomina_cov4_por_escenario",
    )

    for nombre in ("base_sin_ausencias", *ESCENARIOS_AUSENCIA):
        cov4 = cuad_doc[escenario_cov4(nombre)]
        mant = ("mant_mecanico", "mant_electrico_cnc", "mant_polivalente")
        assert cov4["total"]["personas_nomina"] == nominas_sup08[nombre]
        assert sum(cov4["roles"][r]["puestos_turno"] for r in mant) == 4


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
        return prog._indirectos_ok(ausentes, puestos, con_polivalencia=True)

    assert indirectos_ok(mant_mecanico=1, mant_electrico_cnc=1)
    assert indirectos_ok(mant_mecanico=1, mant_polivalente=1)
    assert indirectos_ok(mant_polivalente=2)
    assert not indirectos_ok(mant_mecanico=1, mant_polivalente=2)
    # Sin polivalencia entre roles, un solo polivalente ausente no deja el turno sin su competencia
    assert prog._indirectos_ok({"mant_polivalente": 1}, puestos, con_polivalencia=False)


def test_polivalencia_minima_reduce_riesgo_directo_y_bloqueo_singular():
    cuad_doc = datos.load(DESTINO)
    absentismo = cuad_doc["absentismo_y_polivalencia"]

    for clave in ("base", "cov4"):
        sin_res = absentismo[clave]["cuadrante_base_sin_reserva"]
        con_res = absentismo[clave]["cuadrante_absentismo_con_reserva"]

        riesgo_directo = "turnos_riesgo_directos_pct"
        assert (
            con_res["sin_polivalencia"][riesgo_directo]
            < sin_res["sin_polivalencia"][riesgo_directo]
        )
        for riesgo in ("turnos_riesgo_directos_pct", "turnos_bloqueo_indirectos_singulares_pct"):
            assert (
                con_res["con_matriz_minima_polivalencia"][riesgo]
                < con_res["sin_polivalencia"][riesgo]
            )


def _evaluar_turno_sintetico(puestos, casos, tol=None):
    fecha = "2025-01-02"
    personas = {
        str(i): {"rol": rol, "competencias": competencias, "horas_efectivas_h": 1774}
        for i, (rol, _, _, competencias, _) in enumerate(puestos)
    }
    asignaciones = [
        {
            "rol": rol,
            "puesto": puesto,
            "competencia": competencia,
            "persona": str(i),
            "fecha": fecha,
            "turno": prog.TURNOS[0],
        }
        for i, (rol, puesto, competencia, _, _) in enumerate(puestos)
    ]
    tolerancia = {g: 0 for g in prog.diseno.DOTACION} | {
        "CUL": 2,
        "recepcion_comun": 2,
        "CIG_OP20_60_110": 1,
    }
    if tol:
        tolerancia.update(tol)
    ensayo = {"tolerancia_individual_bajas": tolerancia, "casos": casos}

    class Ausencias:
        valores = iter(float(not baja) for _, _, _, _, baja in puestos)

        def random(self):
            return next(self.valores)

    generar = prog._preparar_generador(
        {"asignaciones": asignaciones, "personas": personas}, {"fechas_abiertas": [fecha]}, ensayo
    )
    return next(generar(0.5, Ausencias()))


def test_las_coberturas_conservan_la_dotacion_y_consultan_el_caso_conjunto():
    puestos = [
        ("culata", "CUL_OP_01", "CUL", ["CUL"], True),
        ("culata", "CUL_OP_02", "CUL", ["CUL", "LAV"], False),
        ("culata", "CUL_REC_01", "REC-AL", ["REC-AL", "CUL"], False),
        ("tapa", "TAP_OP_01", "TAP", ["TAP"], True),
        ("ciguenal", "CIG_OP20_60_110_01", "CIG", ["CIG"], False),
        ("ciguenal", "CIG_OP20_60_110_02", "CIG", ["CIG"], False),
        ("ciguenal", "CIG_OP30_50_01", "CIG", ["CIG"], True),
        ("mant_mecanico", "MANT_MEC", "MANT_MEC", ["MANT_MEC"], True),
    ]
    sostiene = {"sostiene_admision": True, "alcanza_reserva": False}
    falla = {"sostiene_admision": False, "alcanza_reserva": False}
    casos = {
        "referencia": sostiene,
        "CUL=1": sostiene,
        "TAP=1": sostiene,
        "CUL=1,TAP=1": falla,
        "TAP=1,recepcion_comun=1": sostiene,
        "CIG_OP20_60_110=1": sostiene,
        "CIG_OP30_50=1": falla,
    }
    turno = _evaluar_turno_sintetico(puestos, casos, {g: 1 for g in prog.diseno.DOTACION})
    assert turno["bajas_sin_polivalencia"] == {
        "CUL": 1,
        "TAP": 1,
        "CIG_OP30_50": 1,
        "mant_mecanico": 1,
    }
    assert turno["bajas_con_polivalencia"] == {
        "TAP": 1,
        "recepcion_comun": 1,
        "CIG_OP20_60_110": 1,
        "mant_mecanico": 1,
    }
    assert not turno["sostiene_admision_sin_polivalencia"]
    assert turno["sostiene_admision_con_polivalencia"]
    assert not turno["alcanza_reserva_con_polivalencia"]


def test_cul_cubre_tapa_a_traves_de_recepcion_si_hay_dos_habilitados_distintos():
    bajas = {"CUL": 0, "TAP": 1, "recepcion_comun": 0, "lavado_culata": 0}
    dos_traslados = 2, (1, 0, 0, 0), True
    assert dos_traslados in prog._opciones_cobertura_al(bajas, 1, 1, 0, 1, 0)
    assert dos_traslados not in prog._opciones_cobertura_al(bajas, 1, 0, 0, 1, 0)
    assert dos_traslados not in prog._opciones_cobertura_al(bajas, 1, 1, 0, 0, 0)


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
            ayer, manana = dia - timedelta(days=1), dia + timedelta(days=1)
            if (persona, ayer) in turno:
                fin_ayer = _inicio(ayer, turno[persona, ayer]) + timedelta(hours=prog.TURNO_H)
                assert _inicio(dia, primero) - fin_ayer >= timedelta(hours=12 + prog.SOLAPE_H)
            if (persona, manana) in turno:
                fin = _inicio(dia, ultimo) + timedelta(hours=prog.TURNO_H)
                assert _inicio(manana, turno[persona, manana]) - fin >= timedelta(
                    hours=12 + prog.SOLAPE_H
                )
            jornadas[persona] += 1
    assert jornadas
    for persona, n in jornadas.items():
        horas = cuad["personas"][persona]["horas_efectivas_h"]
        assert horas + n * (prog.TURNO_H + prog.SOLAPE_H) <= prog.JORNADA_MAX_H


def test_cada_mantenedor_de_cov4_necesita_su_oleada_de_pausa():
    with pytest.raises(ValueError, match="oleada de pausa"):
        prog.construir_y_verificar_cuadrante(
            {"mant_mecanico": 1, "mant_electrico_cnc": 1, "mant_polivalente": 2},
            {},
            PAUSA_INDIRECTOS,
        )


def test_con_dos_bajas_la_cesion_va_a_la_zona_que_se_queda_sin_nadie():
    sola = min(diseno.GRUPOS_CIG, key=diseno.DOTACION.get)
    otra = next(
        g for g in diseno.GRUPOS_CIG if g not in (sola, *prog.CEDENTES_CIG, prog.ZONA_TERMICA)
    )
    cesiones = prog.preparar_cesiones(prog.ensayo_ausencias())

    con = cesiones([], Counter({sola: diseno.DOTACION[sola], otra: 1}))["bajas_con_polivalencia"]

    assert con.get(sola, 0) == diseno.DOTACION[sola] - 1
    assert con[otra] == 1
    assert sum(con.get(g, 0) for g in prog.CEDENTES_CIG) == 1


def test_cul_cubre_ciguenal_en_deficit_solo_si_aluminio_sostiene_y_sin_lav_ni_rec_al():
    sostiene = {"sostiene_admision": True, "alcanza_reserva": False}
    falla = {"sostiene_admision": False, "alcanza_reserva": False}
    casos = {
        "referencia": sostiene,
        "CUL=1": sostiene,
        "CUL=2": sostiene,
        "CUL=3": falla,
        "CIG_OP20_60_110=1": sostiene,
        "CIG_OP30_50=1": falla,
        "CIG_OP10_120_130_140=1": falla,
        "CIG_OP70_80=1": falla,
    }
    # 1) Cubre una zona de cigüeñal en déficit cuando CUL+CIG está presente y aluminio sostiene.
    turno = _evaluar_turno_sintetico(
        [
            ("culata", "CUL_OP_01", "CUL", ["CUL", "LAV"], False),
            ("culata", "CUL_OP_02", "CUL", ["CUL", "CIG"], False),
            ("ciguenal", "CIG_OP20_60_110_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP30_50_01", "CIG", ["CIG"], True),
        ],
        casos,
    )
    assert turno["bajas_con_polivalencia"] == {"CUL": 1, "CIG_OP20_60_110": 1}
    assert turno["sostiene_admision_con_polivalencia"]

    # 2) No cede si aluminio dejaría de sostener la admisión (ni cuando falta caso en el ensayo).
    turno_sin_margen = _evaluar_turno_sintetico(
        [
            ("culata", "CUL_OP_01", "CUL", ["CUL", "LAV"], False),
            ("culata", "CUL_OP_02", "CUL", ["CUL", "CIG"], False),
            ("culata", "CUL_OP_03", "CUL", ["CUL"], True),
            ("culata", "CUL_OP_04", "CUL", ["CUL"], True),
            ("ciguenal", "CIG_OP20_60_110_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP30_50_01", "CIG", ["CIG"], True),
        ],
        casos,
    )
    assert turno_sin_margen["bajas_con_polivalencia"] == {
        "CUL": 2,
        "CIG_OP20_60_110": 1,
        "CIG_OP30_50": 1,
    }

    # 3) No cede a quien tiene LAV o REC-AL, aunque también tuviera CIG.
    turno_reservados = _evaluar_turno_sintetico(
        [
            ("culata", "CUL_OP_01", "CUL", ["CUL", "LAV", "CIG"], False),
            ("culata", "CUL_OP_02", "CUL", ["CUL", "REC-AL", "CIG"], False),
            ("ciguenal", "CIG_OP20_60_110_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP30_50_01", "CIG", ["CIG"], True),
        ],
        casos,
    )
    assert turno_reservados["bajas_con_polivalencia"] == {"CIG_OP20_60_110": 1, "CIG_OP30_50": 1}

    # 4) Nunca cede más de dos personas, incluso con 3 habilitados, 3 zonas en déficit y CUL=3 válido.
    casos_con_3 = {**casos, "CUL=3": sostiene}
    turno_tope = _evaluar_turno_sintetico(
        [
            ("culata", "CUL_OP_01", "CUL", ["CUL", "LAV"], False),
            ("culata", "CUL_OP_02", "CUL", ["CUL", "CIG"], False),
            ("culata", "CUL_OP_03", "CUL", ["CUL", "CIG"], False),
            ("culata", "CUL_OP_04", "CUL", ["CUL", "CIG"], False),
            ("ciguenal", "CIG_OP20_60_110_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP30_50_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP10_120_130_140_01", "CIG", ["CIG"], True),
            ("ciguenal", "CIG_OP70_80_01", "OP-70/80", ["OP-70/80"], True),
        ],
        casos_con_3,
    )
    assert turno_tope["bajas_con_polivalencia"]["CUL"] == 2
    assert (
        sum(
            turno_tope["bajas_con_polivalencia"].get(g, 0)
            for g in ("CIG_OP30_50", "CIG_OP10_120_130_140", "CIG_OP70_80")
        )
        == 1
    )
