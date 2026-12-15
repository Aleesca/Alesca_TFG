import almacen_datos as datos
from cuadrante_anual_u45 import DESTINO, PAUSA_INDIRECTOS, cuadrante
import programacion_turnos_u45 as prog


def test_el_relevo_presencial_puede_exigir_otra_persona_solo_en_su_rol():
    # Caso inventado: tres personas de 1.880 h cubren justo un puesto de 5.640 h.
    base = cuadrante({"a": 1, "b": 1}, {}, 5640, 1 / 6, 1880)
    con_relevo = cuadrante({"a": 1, "b": 1}, {"a": 1}, 5640, 1 / 6, 1880)

    assert base["total"]["personas_nomina"] == 6
    assert con_relevo["roles"]["a"]["personas_nomina"] == 4
    assert con_relevo["roles"]["b"]["personas_nomina"] == 3
    assert con_relevo["total"]["horas_relevo_presencial"] == 117.5


def test_cuadrante_nominativo_cumple_relevos_pausas_y_convenio_en_235_dias():
    cuad_doc = datos.load(DESTINO)
    cal = prog.construir_calendario_anual_2025()
    assert cal["dias_abiertos"] == 235
    assert cal["turnos_anuales"] == 705

    for nombre in (
        "base_sin_ausencias",
        "3_ausencias_ampliadas_neta_7_71pct",
        "tres_conductores",
        "tres_conductores_con_ausencias_ampliadas",
    ):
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


def test_polivalencia_minima_elimina_riesgo_directo_y_reduce_bloqueo_singular():
    cuad_doc = datos.load(DESTINO)
    comp = cuad_doc["absentismo_y_polivalencia"]["dos_conductores_289_vs_309"]
    sin_res = comp["cuadrante_base_289_sin_reserva_ante_absentismo"]
    con_res = comp["cuadrante_absentismo_con_reserva"]

    assert sin_res["sin_polivalencia"]["turnos_riesgo_directos_pct"] > 50.0
    assert con_res["con_matriz_minima_polivalencia"]["turnos_riesgo_directos_pct"] == 0.0
    assert (
        con_res["con_matriz_minima_polivalencia"]["turnos_bloqueo_indirectos_singulares_pct"]
        < con_res["sin_polivalencia"]["turnos_bloqueo_indirectos_singulares_pct"] / 10.0
    )
