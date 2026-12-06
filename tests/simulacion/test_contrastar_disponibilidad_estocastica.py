"""Pruebas del contraste estocástico de disponibilidad en reloj nominal."""

from __future__ import annotations

import pytest

import almacen_datos as datos
import contrastar_disponibilidad_estocastica as cde
from simulacion_estocastica.campana import caso_referencia


def test_takt_nominal_entradas_sin_doble_descuento():
    assert cde.TAKT_NOMINAL_ENTRADAS_S == pytest.approx(5640 * 3600 / 303461)
    assert cde.TAKT_NOMINAL_ENTRADAS_S > 66.9


def test_recursos_manuales_incluye_siete_puestos_sin_averia_cnc():
    assert "metrologia_culata" in cde.RECURSOS_MANUALES
    assert len(cde.RECURSOS_MANUALES) == 7


def test_parque_estatico_996_conserva_manuales_y_reduce_equipos():
    caso = caso_referencia()
    p_base = caso["parque"]
    p_996 = cde.parque_estatico_maquinas(caso, 0.996)
    for rec in cde.RECURSOS_MANUALES:
        assert p_996[rec] == p_base[rec]
    assert sum(p_996.values()) < sum(p_base.values())
    assert p_996["centro_culata"] == 41
    assert p_996["lavadora_culata"] == 4
    assert p_996["metrologia_culata"] == 12


def test_rutas_y_parques_comerciales_dedicados():
    caso = caso_referencia()
    rutas_com = cde.rutas_comerciales_dedicadas(caso)
    recursos_cul = [paso.recurso for paso in rutas_com["CUL"]]
    assert recursos_cul[1:4] == ["CUL-01-BRUTO", "CUL-01-A", "CUL-01-CIERRES"]
    assert rutas_com["TAP"][1].suboperaciones[0].proceso_s == pytest.approx(310.072)

    parques = cde.parques_comerciales_dedicados(caso)
    totales_esperados = {
        "U50_historico": 125,
        "U45_COM": 116,
        "U45_COM_OP20_2": 117,
        "U45_COM_TAP01_6": 117,
        "U44_COM_CULA_18": 115,
        "U42_compacto": 113,
    }
    assert {k: sum(v.values()) for k, v in parques.items()} == totales_esperados
    assert parques["U45_COM"]["metrologia_culata"] == 12
    assert parques["U45_COM"]["centro_tapa"] == 5
    assert parques["U45_COM"]["torno_pistas_OP20"] == 1


def test_escenarios_definen_base_996_zf_980_y_estres_950():
    por_id = {e["id"]: e for e in cde.ESCENARIOS_DISPONIBILIDAD}
    assert por_id["A996_base"]["disponibilidad_objetivo"] == pytest.approx(0.996)
    assert por_id["A980_ZF"]["disponibilidad_objetivo"] == pytest.approx(0.980)
    assert por_id["A950_estres"]["disponibilidad_objetivo"] == pytest.approx(0.950)
    for esc_id in ("A996_base", "A980_ZF", "A950_estres"):
        esc = por_id[esc_id]
        a_teorica = esc["mttf_op_s"] / (esc["mttf_op_s"] + esc["mttr_s"])
        assert a_teorica == pytest.approx(esc["disponibilidad_objetivo"])


def test_campana_larga_disponibilidad_publicada_en_sqlite():
    doc = datos.load(cde.DESTINO_LARGO)
    assert doc["estado"] == "contraste_estocastico_disponibilidad_campana_larga_18000"
    assert doc["parque_nombre"] == "U45_COM"
    assert doc["total_puestos"] == 116
    assert doc["antecedente_campana_corta"] == cde.DESTINO
    assert doc["parametros_comunes"]["piezas_por_familia"] == 18_000
    assert doc["parametros_comunes"]["piezas_totales"] == 54_000
    assert doc["parametros_comunes"]["max_fallos_por_unidad"] == 100
    assert doc["parametros_comunes"]["limite_eventos_por_replica"] == 2_000_000

    verif_r0 = doc["verificacion_r0_vs_determinista"]
    assert verif_r0["terminadas_conciliadas"] is True
    assert verif_r0["diferencia_abs_s"] == pytest.approx(0.0, abs=1e-6)

    assert {
        datos.physical_path(datos.ROOT / r).relative_to(datos.ROOT).as_posix()
        for r in doc["huellas_sha256"]
    } == set(cde.FUENTES_SHA256_LARGO)
    for digest_hex in doc["huellas_sha256"].values():
        assert len(digest_hex) == 64

    escs = doc["escenarios"]
    assert escs["R0_nominal"]["replicas"] == 1
    assert escs["A996_base"]["replicas"] == 24
    assert escs["A996_base"]["precision"]["final"]["precision_5pct_alcanzada"] is True
    assert (
        escs["A980_ZF"]["segundo_ciclo_9000_18000"]["diagnostico_estabilidad"][
            "clasificacion_regimen"
        ]
        == "regimen_estable"
    )
    assert escs["A980_ZF"]["replicas"] == 24
    assert (
        escs["A950_estres"]["segundo_ciclo_9000_18000"]["diagnostico_estabilidad"][
            "clasificacion_regimen"
        ]
        == "estres_horizonte_finito_con_deriva"
    )
    assert escs["A950_estres"]["replicas"] == 12

    for esc in escs.values():
        assert esc["telemetria"]["tope_fallos_alcanzado_en_alguna_replica"] is False
        assert esc["telemetria"]["eventos_procesados_max"] < 2_000_000
        assert len(esc["ventana_completa_0_18000"]["serie_bloques_media"]) == 100
