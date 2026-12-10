"""Comprueba contabilidad humana, cobertura y contención entre máquinas."""

import math
from itertools import pairwise

import pytest

import almacen_datos as datos
from dimensionar_plantilla import (
    DESTINO,
    calcular,
    cota_carga,
    ensayo_atencion,
    equivalencia_nomina,
)


def test_carga_no_repite_rechazo_disponibilidad_ni_cesta():
    carga = cota_carga(360, 10, 1, 0.5)
    assert carga["carga_h_anuales"] == 1
    assert carga["techo_inferior_por_carga"] == 2
    assert carga["dotacion_validada"] is None


@pytest.mark.parametrize("fraccion", [0, -1, 1.01, math.nan, math.inf, True])
def test_rechaza_fraccion_invalida(fraccion):
    with pytest.raises(ValueError):
        cota_carga(360, 10, 1, fraccion)


def test_cobertura_anual_no_triplica_turnos_ni_aplica_suplemento():
    # Caso inventado de 6.000 h de apertura y 2.000 h individuales.
    assert equivalencia_nomina(2, 6000, 2000)["personas_techo"] == 6
    assert equivalencia_nomina(2, 6000, 2000, 0.25)["personas_techo"] == 8


def test_concurrencia_sintetica_cambia_cuello_y_conserva_trabajo():
    casos = [ensayo_atencion(n) for n in (1, 2, 3)]
    assert [c["fin_s"] for c in casos] == [490, 360, 360]
    assert casos[0]["espera_manual_maquina_s"] == 240
    assert casos[1]["espera_manual_maquina_s"] == 0
    ampliado = ensayo_atencion(1, 3, 8)
    assert ampliado["fin_s"] == 490
    assert ampliado["espera_manual_maquina_s"] == 690
    for caso in [*casos, ampliado]:
        assert caso["piezas_terminadas"] == 24
        assert caso["trabajo_manual_s"] == 480
        for persona in range(caso["operarios"]):
            tramos = [t for t in caso["traza"] if t["operario"] == persona]
            assert all(a["fin_manual_s"] <= b["inicio_s"] for a, b in pairwise(tramos))
        for maquina in range(caso["maquinas"]):
            tramos = [t for t in caso["traza"] if t["maquina"] == maquina]
            assert all(a["fin_s"] <= b["inicio_s"] for a, b in pairwise(tramos))


def test_datos_vigentes_cuadran_sin_liberar_plantilla():
    resultado = calcular()
    assert datos.mismo_resultado(datos.load(DESTINO), resultado)
    manut = next(r for r in resultado["plantilla_entrada"]["recursos"] if r["id"] == "manutencion")
    assert "23 AGV/AMR" in manut["medios_fisicos"]
    assert "18 activos + 5 standby" in manut["medios_fisicos"]
    tapa, alternativa, cig, cul = resultado["cargas"]
    assert tapa["bloque"] == "tapa_E1"
    assert tapa["estado"] == "activo_validado_atc"
    assert tapa["con_fraccion_manual"]["manual_s_entrada"] == pytest.approx(
        580.9946015524
    )
    assert alternativa["bloque"] == "tapa_E0"
    assert alternativa["con_fraccion_manual"]["manual_s_entrada"] == pytest.approx(
        760.9946015524
    )
    assert cig["con_fraccion_manual"]["manual_s_entrada"] == 434
    assert cul["sin_suplemento"]["manual_s_entrada"] == 2170
    assert cul["preparacion_reserva_s_persona_entrada"] == 300
    assert cul["ciclo_y_preparacion_sin_suplemento"]["techo_inferior_por_carga"] == 37
    assert [
        b["sin_suplemento"]["techo_inferior_por_carga"] for b in resultado["cargas"]
    ] == [9, 12, 7, 33]
    assert [
        b["con_fraccion_manual"]["techo_inferior_por_carga"]
        for b in resultado["cargas"]
    ] == [11, 14, 8, 39]
    assert resultado["plantilla_entrada"]["lista_para_simular"] is True
    for r in resultado["plantilla_entrada"]["recursos"]:
        assert r["estado"] == "operativo_cerrado"
        for campo in (
            "personas_simultaneas_por_turno",
            "medios_fisicos",
            "calendario",
            "habilitaciones",
            "asignacion_operaciones",
            "fases_ordenadas",
        ):
            assert r[campo] is not None
        assert r["requisito_pendiente"] is None
    nomina = resultado["plantilla_entrada"]["nomina"]
    assert nomina["personas"] is None
    assert nomina["jornada_anual_individual_h"] is None
    assert nomina["ausencia_no_incluida_en_jornada"] is None
    assert resultado["plantilla_entrada"]["perfil_operativo_turno"]["total_taller_por_turno"] == 87
    assert resultado["plantilla_entrada"]["perfil_operativo_turno"]["antecedente_tripulado_total_turno"] == 101
    assert cig["alcance_fraccion"] == "sensibilidad_no_adoptada_para_ciguenal"
    jornadas = resultado["equivalencias_cobertura_condicionadas"]
    assert len(jornadas) == 1
    assert jornadas[0]["equivalentes_por_puesto_5640_h"] == pytest.approx(5640 / 1752)
