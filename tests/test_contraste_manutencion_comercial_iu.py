"""Verifica el contraste simétrico de manutención comercial en I-50 y U-50."""

import sys
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import almacen_datos as datos
import contrastar_manutencion_comercial_iu as MODULE
from simulacion_determinista import simulacion_determinista as det


def test_configuracion_estatica_y_dotacion_comercial():
    """Verifica dotación directa de 94 puestos, espera nula sin manutención y limitante OP-30-50."""
    caso = det.construir_referencia()
    cfg = MODULE._configuracion_comercial(caso)

    assert sum(cfg["dotacion"].values()) == 94
    assert cfg["dotacion"]["centro_tapa"] == 5
    assert cfg["dotacion"]["torno_pistas_OP20"] == 2
    assert cfg["parque_agrupado"]["centro_culata"] == 50

    lim = cfg["ocupacion_estatica"]["limitantes_por_familia"]
    assert lim["CUL"]["recurso"] == "metrologia_culata"
    assert lim["TAP"]["recurso"] == "lavadora_tapa"
    assert lim["CIG"]["recurso"] == "turn_mill_OP30_40_50"
    assert isclose(lim["CIG"]["utilizacion_pct"], 94.86, abs_tol=0.02)
    op20_pct = cfg["ocupacion_estatica"]["por_grupo_recurso"]["torno_pistas_OP20"][
        "utilizacion_pct"
    ]
    assert op20_pct < 50.0
    assert MODULE._cortes_medida(180) == [0, 180]
    assert MODULE._cortes_medida(360) == [180, 360]


def test_ejecucion_corta_motor_con_invariantes():
    """Comprueba en vivo las invariantes de MotorManutencion para I-50 y U-50 comerciales."""
    res = MODULE.calcular(
        comprobar=True,
        ensayos=("lotes_sin_limites", "enfriamiento_dos_plazas"),
        procesos=2,
        piezas=360,
    )
    for lkey in ("I-50", "U-50"):
        ensayos = res["layouts"][lkey]["ensayos"]
        assert set(ensayos) == {"lotes_sin_limites", "enfriamiento_dos_plazas"}
        for nom, datos_e in ensayos.items():
            assert datos_e["nominal"]["salidas_totales_verificadas"] == dict.fromkeys(
                det.FAMILIAS, 360
            )
            man = datos_e["nominal"]["manutencion"]
            assert man["piezas_transporte_final"] == 0
            assert all(v == 0 for v in man["ocupacion_final"].values())
            if nom == "enfriamiento_dos_plazas":
                assert (
                    datos_e["averias"]["CIG_OP90"]["fallo"]["recurso"]
                    == "rectificadora_cbn_OP90"
                )


def test_resultado_publicado_contraste_comercial():
    """Comprueba el registro publicado en SQLite del contraste simétrico completo I vs U."""
    res = datos.load(MODULE.DESTINO)
    assert res["estado"] == "contraste_manutencion_comercial_iu_5n_5n"

    cond = res["condiciones_comunes"]
    assert cond["total_puestos_directos"] == 94
    assert cond["enfriamiento_base_s"] == 3600.0
    assert cond["wip_plazas_y_piezas_por_plaza"]["WIP-CIG-2B"] == [3, 36]
    assert (
        cond["ocupacion_estatica"]["limitantes_por_familia"]["CIG"]["recurso"]
        == "turn_mill_OP30_40_50"
    )

    esperados = {
        "lotes_sin_limites",
        "solo_flota",
        "base",
        "flota_minima",
        "refuerzo_flota",
        "enfriamiento_dos_plazas",
    }
    for lkey in ("I-50", "U-50"):
        lay = res["layouts"][lkey]
        assert lay["flota_base_85"] == {"Al": 3, "Fe": 4, "termico": 1}
        assert lay["flota_total_con_cul01_local"]["flota_base_total"] == 14
        assert set(lay["ensayos"]) == esperados

        base = lay["ensayos"]["base"]
        assert base["nominal"]["manutencion"]["tramos"]["CIG/6/G-07"]["sin_destino_s"] == 0.0
        assert base["nominal"]["espera_personal_total_s"] > 0.0
        for f in det.FAMILIAS:
            assert base["nominal"]["familias"][f]["salidas"] >= 7920
        assert set(base["averias"]) == set(MODULE.FALLOS_COMERCIALES)

        # Con 2 plazas en WIP-CIG-2B bajo enfriamiento de 60 min aflora falta de destino en G-07
        dos_plazas = lay["ensayos"]["enfriamiento_dos_plazas"]
        g07_2p = dos_plazas["nominal"]["manutencion"]["tramos"]["CIG/6/G-07"]
        assert g07_2p["sin_destino_s"] > 0.0
        assert g07_2p["sin_medio_ni_destino_s"] > 0.0

    i_res = res["comparativa_resumen_iu"]["I-50"]
    u_res = res["comparativa_resumen_iu"]["U-50"]
    assert isclose(sum(res["layouts"]["I-50"]["carga_media_en_pares"].values()), 5.132, abs_tol=0.001)
    assert isclose(sum(res["layouts"]["U-50"]["carga_media_en_pares"].values()), 5.188, abs_tol=0.001)
    assert i_res["base_nominal_utilizacion_pct"] == {"Al": 64.31, "Fe": 76.91, "termico": 12.74}
    assert u_res["base_nominal_utilizacion_pct"] == {"Al": 71.27, "Fe": 74.43, "termico": 7.42}
    assert i_res["averias_base"]["CIG_OP20"]["deficit_maximo_piezas"] == 8
    assert u_res["averias_base"]["CIG_OP20"]["deficit_maximo_piezas"] == 4
    assert i_res["averias_base"]["CIG_OP30_50"]["deficit_maximo_piezas"] == 16
    assert u_res["averias_base"]["CIG_OP30_50"]["deficit_maximo_piezas"] == 15

    assert res["layouts"]["I-50"]["carga_media_en_pares"]["Al"] < res["layouts"]["U-50"]["carga_media_en_pares"]["Al"]
    u_min = res["layouts"]["U-50"]["ensayos"]["flota_minima"]["nominal"]
    assert u_min["familias"]["CIG"]["salidas"] == 7896
    assert isclose(sum(u_min["manutencion"]["bloqueo_s"].values()) / 3600.0, 27.45, abs_tol=0.02)
    assert isclose(u_min["manutencion"]["flota_utilizacion"]["Fe"] * 100.0, 99.07, abs_tol=0.02)
    assert res["layouts"]["I-50"]["ensayos"]["flota_minima"]["nominal"]["familias"]["CIG"]["salidas"] >= 7920
    assert "scripts/simulacion_estocastica/motor.py" in res["fuentes_sha256"]
