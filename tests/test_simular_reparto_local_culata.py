"""Pruebas unitarias e integradas del reparto local determinista en CUL-01."""

from __future__ import annotations

from pathlib import Path

import almacen_datos as ad
import pytest
import simular_reparto_local_culata as srl
from simulacion_determinista import simulacion_determinista as det


@pytest.fixture(scope="module")
def contexto_base():
    """Carga una sola vez el encaje espacial, la referencia de ruta y fases de CUL-01."""
    encaje = ad.load(srl.ROOT / srl.ENCAJE_PATH)
    referencia = det.construir_referencia()
    fases = srl._cargar_fases_cul01(referencia)
    return encaje, referencia, fases


def test_geometria_local_reproduce_encaje_y_subconjunto_49(contexto_base):
    """Comprueba paridad exacta de distancias borde/eje, simetría y retirada de 49."""
    encaje, _, _ = contexto_base
    for layout_id, retirado in (("I-50", "CUL-A-D2_0_0"), ("U-50", "CUL-A-S_6_0")):
        g50 = srl.extraer_geometria_local(layout_id, parque_49=False, encaje=encaje)
        g49 = srl.extraer_geometria_local(layout_id, parque_49=True, encaje=encaje)

        assert g50["centros"] == (9, 21, 20)
        assert g49["centros"] == (9, 20, 20)
        assert g50["slots_retirados_49"] == []
        assert g49["slots_retirados_49"] == [retirado]
        assert g49["slots"]["CUL-01-A"] == g49["slots_comunes_cul_a"]
        assert retirado not in g49["slots"]["CUL-01-A"]
        assert len(g49["slots"]["CUL-01-A"]) == 20
        assert g50["slots"]["CUL-01-BRUTO"] == g49["slots"]["CUL-01-BRUTO"]
        assert g50["slots"]["CUL-01-CIERRES"] == g49["slots"]["CUL-01-CIERRES"]

        # Paridad exacta con encaje-espacial-iu.json y simetría en distancia borde.
        tr_pub = encaje["solucion_cul01_dedicado_50"]["analisis"][layout_id][
            "distancias_traspaso"
        ]
        for clave in ("L1_BRUTO_A", "L2_A_CIERRES"):
            orig = tr_pub[clave]["origen"]
            dst = tr_pub[clave]["destino"]
            assert g50["dist_borde"][(orig, dst)] == tr_pub[clave]["borde_a_borde_m"]["ida"]
            assert g50["dist_borde"][(dst, orig)] == tr_pub[clave]["borde_a_borde_m"]["retorno_vacia"]
            assert g50["dist_eje"][(orig, dst)] == tr_pub[clave]["eje_m"]["ida"]
        for (u, v), d in g50["dist_borde"].items():
            assert g50["dist_borde"][(v, u)] == d


def test_tour_optimo_minimiza_distancia_borde():
    """El recorrido multiparada selecciona la permutación mínima en borde."""
    dist_borde = {
        ("E", "A"): 10.0,
        ("A", "E"): 10.0,
        ("E", "B"): 30.0,
        ("B", "E"): 30.0,
        ("A", "B"): 5.0,
        ("B", "A"): 12.0,
    }
    dist_eje = {k: v - 2.0 for k, v in dist_borde.items()}

    db_1, de_1, perm_1 = srl.tour_optimo(dist_borde, dist_eje, "E", "E", ["A"])
    assert db_1 == 20.0
    assert de_1 == 16.0
    assert perm_1 == ("A",)

    db_2, de_2, perm_2 = srl.tour_optimo(dist_borde, dist_eje, "E", "E", ["B", "A"])
    assert perm_2 == ("A", "B")
    assert db_2 == 45.0
    assert de_2 == 39.0


def test_vaciado_con_cuna_parcial_e_invariantes(contexto_base):
    """Un resto no múltiplo de 4 (9 piezas) vacía todas las CNC, soportes y enlaces."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-50", parque_49=False, encaje=encaje)
    r = srl.simular_reparto_local(
        g50, ref, fases, piezas=9, ventana=(0, 9), comprobar=True
    )
    assert r["balance_vaciado"]["piezas_admitidas"] == 9
    assert r["balance_vaciado"]["piezas_terminadas"] == 9
    assert r["balance_vaciado"]["piezas_remanentes"] == 0
    assert r["balance_vaciado"]["limites_plazas_respetados"] is True
    for ltag in ("L1_BRUTO_A", "L2_A_CIERRES"):
        assert r["balance_vaciado"]["cunas_por_enlace_final"][ltag]["total"] == 8
    for g in srl.GRUPOS_CUL01:
        assert r["grupos_cnc"][g]["bloqueo_s_por_entrada"] == 0.0


def test_bloqueo_con_soporte_1_y_recogida_lenta(contexto_base):
    """Con soporte=1 y acopio muy lento aparece bloqueo en CNC y libera al recoger."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-50", parque_49=False, encaje=encaje)
    r = srl.simular_reparto_local(
        g50,
        ref,
        fases,
        piezas=30,
        ventana=(0, 30),
        cap_soporte_local=1,
        velocidad_m_s=0.1,
        t_pieza_local_s=60.0,
        comprobar=True,
    )
    assert r["grupos_cnc"]["CUL-BRUTO"]["bloqueo_s_por_entrada"] > 0.0
    assert r["ocupacion_esperas_y_soportes"]["soportes_locales"][
        "CUL-BRUTO_a_ESP-CUL-B-OUT"
    ]["pico_por_cnc"] == 1
    assert r["balance_vaciado"]["limites_plazas_respetados"] is True
    assert r["balance_vaciado"]["piezas_terminadas"] == 30


def test_contencion_atencion_finita_y_identidad_temporal(contexto_base):
    """Un único operario fuerza espera de personal manteniendo exacta la suma de estados."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-50", parque_49=False, encaje=encaje)
    r = srl.simular_reparto_local(
        g50, ref, fases, piezas=16, ventana=(0, 16), n_operarios=1, comprobar=True
    )
    assert r["atencion_directa"]["peticiones_demoradas_ventana"] > 0
    assert r["grupos_cnc"]["CUL-BRUTO"]["espera_personal_s_por_entrada"] > 0.0
    esperado_b = 9 * ref["intervalo_s"]
    assert abs(r["grupos_cnc"]["CUL-BRUTO"]["suma_estados_s_por_entrada"] - esperado_b) < 0.01
    assert r["balance_vaciado"]["piezas_terminadas"] == 16


def test_desvio_cuna_vacia_a_base_cuando_esp_in_lleno(contexto_base):
    """Si ESP-IN alcanza 3 llenas + 1 vacía, el repartidor desvía su cuna a BASE-MAN-CUL."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-50", parque_49=False, encaje=encaje)
    sim = srl._SimuladorRepartoLocal(
        g50,
        ref,
        fases,
        piezas=20,
        ventana=(0, 20),
        cap_soporte_local=2,
        n_medios_local=(1, 1, 1, 1),
        n_operarios=26,
        velocidad_m_s=1.5,
        t_pieza_local_s=15.0,
        comprobar=True,
    )
    lk = sim.enlaces[0]
    lk.dest_cunas.extend(([4, 0.0], [4, 0.0], [4, 0.0]))
    lk.dest_vacias = 1
    lk.orig_vacias = 3
    lk.base_vacias = 0
    lk.en_reparto_cunas = 1
    lk.reparto_libres = 0
    sim.ahora = sim.inicio_med + 10.0

    sim._reparto_llegar_esp_in(0, sim.ahora - 50.0, 120.0, 100.0, True)
    assert lk.desvio_reparto_base_serie == 1
    assert lk.desvio_reparto_base_ventana == 1
    assert lk.res_dest_vacia == 0
    assert lk.res_dest_cero == 0
    assert len(lk.dest_cunas) + lk.dest_vacias <= srl.PLAZAS_EXTREMO + srl.PLAZAS_VACIAS_EXTREMO
    assert lk.total_cunas() == srl.CUNAS_POR_ENLACE


def test_recuperacion_exacta_referencia_entre_esperas(contexto_base):
    """Verifica la reproducibilidad exacta de los 4 casos sin reparto local."""
    encaje, _, _ = contexto_base
    ref_esp = srl.recuperar_referencia_entre_esperas(encaje)
    assert set(ref_esp) == {"I-50_50", "I-50_49", "U-50_50", "U-50_49"}
    for clave, r in ref_esp.items():
        assert r["entradas"] == 7000, clave
        assert r["salidas"] == 7000, clave
        assert r["deficit"] == 0, clave
        assert r["variacion_wip"] == 0, clave
        assert r["viajes_vacia_independiente"] == [0, 0], clave


def test_documento_sqlite_reparto_local_verificado():
    """Valida el registro persistido en SQLite y sus invariantes físicas y de estabilidad."""
    ruta_logica = Path(srl.DESTINO)
    assert not (srl.ROOT / ruta_logica).exists()
    assert list((srl.ROOT / "data").rglob("*.json")) == []

    doc = ad.load(srl.ROOT / ruta_logica)
    assert doc["estado"] == "contraste_reparto_local_culata_sin_averias_verificado"
    assert len(doc["fuentes_sha256"]) == len(srl.FUENTES_SHA256)
    for ruta, h in doc["fuentes_sha256"].items():
        assert ad.digest(srl.ROOT / ruta) == h

    casos = doc["casos_reparto_local"]
    assert list(casos) == ["I-50_50", "I-50_49", "U-50_50", "U-50_49"]
    intervalo = doc["programa_ensayo"]["intervalo_efectivo_s"]

    for clave, c in casos.items():
        cw = c["caudal_y_wip"]
        assert cw["entradas"] == 7000, clave
        assert cw["salidas"] >= 7000, clave
        assert cw["deficit"] == 0, clave
        assert cw["cola_entrada"]["pico_ventana"] == 0, clave
        assert cw["cola_entrada"]["pico_serie"] == 0, clave
        assert cw["wip_cortes_1000"]["8000"] - cw["wip_cortes_1000"]["1000"] == cw["variacion_wip"]

        bal = c["balance_vaciado"]
        assert bal["piezas_admitidas"] == 9000
        assert bal["piezas_terminadas"] == 9000
        assert bal["piezas_remanentes"] == 0
        assert bal["limites_plazas_respetados"] is True
        for ltag in ("L1_BRUTO_A", "L2_A_CIERRES"):
            assert bal["cunas_por_enlace_final"][ltag]["total"] == 8

        for g, gd in c["grupos_cnc"].items():
            assert gd["bloqueo_s_por_entrada"] == 0.0, (clave, g)
            esperado_grupo = gd["centros"] * intervalo
            assert abs(gd["suma_estados_s_por_entrada"] - esperado_grupo) < 0.01, (clave, g)

        for sop in c["ocupacion_esperas_y_soportes"]["soportes_locales"].values():
            assert sop["capacidad_por_cnc"] == 2
            assert sop["pico_por_cnc"] <= 2

        for medio in c["medios_manutencion"]["reparto_local"].values():
            assert 0.0 < medio["utilizacion_ventana_pct"] < 100.0
        for ltag, medio in c["medios_manutencion"]["inter_esperas"].items():
            assert 0.0 < medio["utilizacion_ventana_pct"] < 100.0
            dif = c["demoras_manutencion"][ltag]["despachos_diferidos_ventana"][
                "inter_vehiculo_ocupado"
            ]
            assert dif < medio["misiones_ventana"]

    # La sensibilidad a 36.000 entradas mantiene el WIP acotado y sin cola de entrada.
    for clave, est in doc["sensibilidades_diagnosticas"]["estabilidad_36000_entradas"].items():
        cw = est["caudal_y_wip"]
        assert cw["entradas"] == 32000, clave
        assert cw["cola_entrada"]["pico_serie"] == 0, clave
        assert cw["wip_max"] - cw["wip_min"] <= 10, clave
        assert est["balance_vaciado"]["limites_plazas_respetados"] is True
