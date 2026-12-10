"""Pruebas unitarias e integradas del reparto local determinista en CUL-01."""

from __future__ import annotations

from collections import deque
from heapq import heappop
from pathlib import Path

import pytest

import almacen_datos as ad
import simular_reparto_local_culata as srl
from simulacion_determinista import simulacion_determinista as det


@pytest.fixture(scope="module")
def contexto_base():
    """Carga una sola vez el encaje espacial, la referencia de ruta y fases de CUL-01."""
    encaje = ad.load(srl.ROOT / srl.ENCAJE_PATH)
    referencia = det.construir_referencia()
    fases = srl._cargar_fases_cul01(referencia)
    return encaje, referencia, fases


def _crear_simulador_base(
    contexto_base,
    *,
    layout_id: str = "I-45",
    piezas: int = 20,
    ventana: tuple[int, int] = (0, 20),
    cap_soporte_local: int = 2,
    comprobar: bool = True,
) -> srl._SimuladorRepartoLocal:
    """Construye un motor DES minimalista reutilizable para pruebas unitarias."""
    encaje, ref, fases = contexto_base
    geom = srl.extraer_geometria_local(layout_id, parque_49=False, encaje=encaje)
    return srl._SimuladorRepartoLocal(
        geom,
        ref,
        fases,
        piezas=piezas,
        ventana=ventana,
        cap_soporte_local=cap_soporte_local,
        n_medios_local=(1, 1, 1, 1),
        n_operarios=26,
        velocidad_m_s=1.5,
        t_pieza_local_s=15.0,
        comprobar=comprobar,
    )


def test_parada_cul_a_reanuda_el_trabajo_sin_duplicar_la_fase(contexto_base):
    sim = _crear_simulador_base(contexto_base)
    maquina = sim.cncs[1][0]
    maquina.fases_pend.extend(((120.0, False, False), (90.0, False, False)))
    sim._avanzar_fase(1, maquina.idx)
    sim.ahora = 20.0
    sim._parar_cul_a(maquina, 60.0)
    assert maquina.estado == "PARADA"

    for instante in (80.0, 120.0):
        sim.ahora, _, evento, argumentos = heappop(sim.eventos)
        assert sim.ahora == instante
        evento(*argumentos)
        assert maquina.estado == "OCUPADA"
        assert maquina.fin_fase_s == 180.0
        assert len(maquina.fases_pend) == 1

    for instante in (180.0, 270.0):
        sim.ahora, _, evento, argumentos = heappop(sim.eventos)
        assert sim.ahora == instante
        evento(*argumentos)

    assert maquina.procesadas == 1
    assert maquina.out_buf == 1
    assert maquina.estado == "LIBRE"
    assert not sim.eventos


def test_geometria_local_reproduce_encaje_y_subconjunto_49(contexto_base):
    """Comprueba puertos únicos, desigualdad triangular, simetría y podas de 44."""
    encaje, _, _ = contexto_base
    for layout_id, retirado in (("I-45", "CUL-A-D2_0_0"), ("U-45", "CUL-A-S_4_0")):
        g45 = srl.extraer_geometria_local(layout_id, parque_49=False, encaje=encaje)
        g44 = srl.extraer_geometria_local(layout_id, parque_49=True, encaje=encaje)

        assert g45["centros"] == (8, 19, 18)
        assert g44["centros"] == (8, 18, 18)
        assert g45["slots_retirados_49"] == []
        assert g44["slots_retirados_49"] == [retirado]
        assert g44["slots"]["CUL-01-A"] == g44["slots_comunes_cul_a"]
        assert retirado not in g44["slots"]["CUL-01-A"]
        assert len(g44["slots"]["CUL-01-A"]) == 18
        assert g45["slots"]["CUL-01-BRUTO"] == g44["slots"]["CUL-01-BRUTO"]
        assert g45["slots"]["CUL-01-CIERRES"] == g44["slots"]["CUL-01-CIERRES"]

        # Cada módulo 8x8 m opera por un único puerto frontal fijo sobre un pasillo adyacente.
        for cid in srl.GRUPOS_CANONICOS:
            for meta in g45["slots_meta"][cid]:
                assert meta["puerto_frente_pasillo"] in meta["pasillos_adyacentes"]
                assert len(meta["puerto_frente_xy"]) == 2

        # Desigualdad triangular exacta en borde para ESP-CUL-C-IN y CUL-01-CIERRES.
        nodos_c = ["ESP-CUL-C-IN"] + g45["slots"]["CUL-01-CIERRES"]
        db = g45["dist_borde"]
        for u in nodos_c:
            for v in nodos_c:
                for z in nodos_c:
                    assert db[(u, v)] <= db[(u, z)] + db[(z, v)] + 1e-9

        # Paridad exacta con encaje-espacial-iu.json y simetría en distancia borde.
        tr_pub = encaje["solucion_cul01_dedicado_45"]["analisis"][layout_id][
            "distancias_traspaso"
        ]
        for clave in ("L1_BRUTO_A", "L2_A_CIERRES"):
            orig = tr_pub[clave]["origen"]
            dst = tr_pub[clave]["destino"]
            assert db[(orig, dst)] == tr_pub[clave]["borde_a_borde_m"]["ida"]
            assert db[(dst, orig)] == tr_pub[clave]["borde_a_borde_m"]["retorno_vacia"]
            assert g45["dist_eje"][(orig, dst)] == tr_pub[clave]["eje_m"]["ida"]
        for (u, v), d in db.items():
            assert db[(v, u)] == d

        if layout_id == "U-45":
            meta_c = {m["slot_id"]: m for m in g45["slots_meta"]["CUL-01-CIERRES"]}
            s3 = meta_c["CUL-CIERRES-S_3_0"]
            assert s3["pasillos_adyacentes"] == ["BR-U-H1", "BR-U-H2"]
            assert s3["puerto_frente_pasillo"] == "BR-U-H1"
            assert db[("CUL-CIERRES-S_3_0", "CUL-CIERRES-N_3_0")] == 76.6
            dist_tour, _, _ = srl.tour_optimo(
                db,
                g45["dist_eje"],
                "ESP-CUL-C-IN",
                "ESP-CUL-C-IN",
                ["CUL-CIERRES-S_3_0", "CUL-CIERRES-N_3_0"],
            )
            assert dist_tour == 158.5

    g44_oeste = srl.extraer_geometria_local(
        "U-45", parque_49=True, encaje=encaje, drop_override=("CUL-A-S_0_0",)
    )
    assert g44_oeste["slots_retirados_49"] == ["CUL-A-S_0_0"]
    assert len(g44_oeste["slots"]["CUL-01-A"]) == 18
    assert "CUL-A-S_0_0" not in g44_oeste["slots"]["CUL-01-A"]
    assert "CUL-A-S_4_0" in g44_oeste["slots"]["CUL-01-A"]


def test_tour_optimo_minimiza_distancia_borde():
    """El recorrido multiparada minimiza borde y conserva orden de entrada en empates."""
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

    # Simetría exacta: en empate de distancia, respeta el orden recibido.
    dist_empate = {
        ("E", "A"): 10.0,
        ("A", "E"): 10.0,
        ("E", "B"): 10.0,
        ("B", "E"): 10.0,
        ("A", "B"): 5.0,
        ("B", "A"): 5.0,
    }
    dist_empate_eje = {k: v - 2.0 for k, v in dist_empate.items()}
    db_ba, _, perm_ba = srl.tour_optimo(dist_empate, dist_empate_eje, "E", "E", ["B", "A"])
    db_ab, _, perm_ab = srl.tour_optimo(dist_empate, dist_empate_eje, "E", "E", ["A", "B"])
    assert db_ba == 25.0
    assert db_ab == 25.0
    assert perm_ba == ("B", "A")
    assert perm_ab == ("A", "B")


def test_vaciado_con_cuna_parcial_e_invariantes(contexto_base):
    """Un resto no múltiplo de 4 (9 piezas) vacía todas las CNC, soportes y enlaces."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-45", parque_49=False, encaje=encaje)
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


def test_vaciado_parcial_con_cnc_bloqueada_no_encalla(contexto_base):
    """Con todas las piezas admitidas procesadas y una CNC BLOQUEADA, despacha el remanente."""
    sim = _crear_simulador_base(
        contexto_base, piezas=2, ventana=(0, 2), cap_soporte_local=1, comprobar=True
    )
    sim.admitidas = 2
    sim.procesadas[0] = 2
    m0 = sim.cncs[0][0]
    m0.out_buf = 1
    m0.out_unres_ts.append(100.0)
    sim._fijar_estado(m0, "BLOQUEADA")
    sim.enlaces[0].sop_out_total = 1
    sim.ahora = 200.0

    sim._despachar_acopio()
    assert sim.enlaces[0].acopio_misiones_serie == 1
    assert len(sim.eventos) > 0


def test_acopio_prioriza_fifo_global_entre_maquinas(contexto_base):
    """El acopio selecciona por instante FIFO global pieza a pieza entre máquinas."""
    sim = _crear_simulador_base(
        contexto_base, piezas=100, ventana=(0, 100), cap_soporte_local=2, comprobar=True
    )
    m0, m1, m2 = sim.cncs[0][0], sim.cncs[0][1], sim.cncs[0][2]
    m0.out_buf = 2
    m0.out_unres_ts.extend([1.0, 10.0])
    m1.out_buf = 2
    m1.out_unres_ts.extend([2.0, 11.0])
    m2.out_buf = 2
    m2.out_unres_ts.extend([3.0, 12.0])
    sim.enlaces[0].sop_out_total = 6

    sim._despachar_acopio()
    assert m0.out_res == 2
    assert list(m0.out_unres_ts) == []
    assert m1.out_res == 1
    assert list(m1.out_unres_ts) == [11.0]
    assert m2.out_res == 1
    assert list(m2.out_unres_ts) == [12.0]


def test_bloqueo_con_soporte_1_y_recogida_lenta(contexto_base):
    """Con soporte=1 y acopio muy lento aparece bloqueo en CNC y libera al recoger."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-45", parque_49=False, encaje=encaje)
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
    g50 = srl.extraer_geometria_local("I-45", parque_49=False, encaje=encaje)
    r = srl.simular_reparto_local(
        g50, ref, fases, piezas=16, ventana=(0, 16), n_operarios=1, comprobar=True
    )
    assert r["atencion_directa"]["peticiones_demoradas_ventana"] > 0
    assert r["grupos_cnc"]["CUL-BRUTO"]["espera_personal_s_por_entrada"] > 0.0
    esperado_b = 8 * ref["intervalo_s"]
    assert abs(r["grupos_cnc"]["CUL-BRUTO"]["suma_estados_s_por_entrada"] - esperado_b) < 0.01
    assert r["balance_vaciado"]["piezas_terminadas"] == 16


def test_desvio_cuna_vacia_a_base_cuando_esp_in_lleno(contexto_base):
    """Si ESP-IN alcanza 3 llenas + 1 vacía, el repartidor desvía su cuna a BASE-MAN-CUL."""
    sim = _crear_simulador_base(contexto_base, piezas=20, ventana=(0, 20), comprobar=True)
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


def test_deposito_vacia_en_base_espera_retorno_real(contexto_base):
    """Si ESP-OUT está lleno, la cuna vacía llega a BASE-MAN-CUL solo tras t_ret_o."""
    sim = _crear_simulador_base(contexto_base, piezas=20, ventana=(0, 20), comprobar=True)
    lk = sim.enlaces[0]
    lk.orig_vacias = 4
    lk.base_vacias = 3
    lk.viaje_vacia = 1
    sim.ahora = 100.0

    sim._depositar_vacia_inter(lk, t_ret_o=30.0)
    assert lk.base_vacias == 3
    assert lk.viaje_vacia == 1
    assert len(sim.eventos) == 1

    t_ev, _, fn, args = heappop(sim.eventos)
    assert t_ev == pytest.approx(130.0)
    sim.ahora = t_ev
    fn(*args)
    assert lk.base_vacias == 4
    assert lk.viaje_vacia == 0
    assert lk.total_cunas() == srl.CUNAS_POR_ENLACE


def test_retorno_independiente_estricto_y_rescate_bloqueo(contexto_base):
    """No hay retorno independiente si orig_vacias > 0, salvo rescate con ESP-IN lleno."""
    sim = _crear_simulador_base(contexto_base, piezas=20, ventana=(0, 20), comprobar=True)
    lk = sim.enlaces[0]
    lk.orig_vacias = 2
    lk.dest_vacias = 1
    lk.dest_cunas = deque([[0, 10.0]])
    lk.base_vacias = 4

    sim._despachar_inter()
    assert lk.inter_ocupado is False
    assert lk.viajes_vacia_indep_serie == 0

    lk.dest_cunas.extend(([4, 11.0], [4, 12.0]))
    lk.base_vacias = 2
    sim._despachar_inter()
    assert lk.inter_ocupado is True
    assert lk.viajes_vacia_indep_serie == 1


def test_ventana_no_multiplo_1000_y_cohorte_personal(contexto_base):
    """Valida bloques no múltiplos de 1000 y alineación de cohorte en esperas de personal."""
    encaje, ref, fases = contexto_base
    g50 = srl.extraer_geometria_local("I-45", parque_49=False, encaje=encaje)
    sim = srl._SimuladorRepartoLocal(
        g50,
        ref,
        fases,
        piezas=1500,
        ventana=(0, 1500),
        cap_soporte_local=2,
        n_medios_local=(1, 1, 1, 1),
        n_operarios=26,
        velocidad_m_s=1.5,
        t_pieza_local_s=15.0,
        comprobar=False,
    )
    assert len(sim.salidas_bloques) == 2
    assert sim.cortes_k == [0, 1000, 1500]

    # Petición iniciada antes de inicio_med y atendida dentro debe contar cohorte y duración en ventana.
    sim_b = _crear_simulador_base(contexto_base, piezas=20, ventana=(5, 15), comprobar=False)
    m0 = sim_b.cncs[0][0]
    m0.fase_actual = (45.0, True, False)
    sim_b._fijar_estado(m0, "ESPERANDO_PERSONAL")
    t_req = sim_b.inicio_med - 5.0
    sim_b.ahora = sim_b.inicio_med + 10.0
    sim_b.pers_total = 1
    sim_b.pers_libres = 1
    sim_b.pers_cola.append((t_req, 0, 0))
    sim_b._despachar_personal()
    assert sim_b.pers_demoras_ventana == 1
    assert sim_b.pers_espera_total_ventana_s == pytest.approx(10.0)

    r = srl.simular_reparto_local(
        g50, ref, fases, piezas=60, ventana=(10, 50), n_operarios=1, comprobar=True
    )
    assert sum(r["caudal_y_wip"]["salidas_por_bloque_1000"]) == r["caudal_y_wip"]["salidas"]
    at = r["atencion_directa"]
    assert at["espera_total_ventana_s"] > 0.0
    assert at["peticiones_demoradas_ventana"] > 0
    assert at["espera_media_peticion_demorada_s"] == round(
        at["espera_total_ventana_s"] / at["peticiones_demoradas_ventana"], 3
    )


@pytest.mark.slow
def test_recuperacion_exacta_referencia_entre_esperas(contexto_base):
    """Verifica la reproducibilidad exacta de los 4 casos sin reparto local."""
    encaje, _, _ = contexto_base
    ref_esp = srl.recuperar_referencia_entre_esperas(encaje)
    assert set(ref_esp) == {"I-45_45", "I-45_44", "U-45_45", "U-45_44"}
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
    assert list(casos) == ["I-45_45", "I-45_44", "U-45_45", "U-45_44"]
    intervalo = doc["programa_ensayo"]["intervalo_nominal_s"]

    for clave, c in casos.items():
        cw = c["caudal_y_wip"]
        assert cw["entradas"] == 7000, clave
        if clave == "I-45_44":
            assert cw["salidas"] == 6998 and cw["deficit"] == 2 and cw["variacion_wip"] == 2
        else:
            assert cw["salidas"] == 7000, clave
            assert cw["variacion_wip"] == 0, clave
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

        for k_esp, esp in c["ocupacion_esperas_y_soportes"]["esperas"].items():
            if not k_esp.startswith("ESP-"):
                continue
            assert 0 <= esp["pico_llenas_fisicas_ventana"] <= esp["pico_llenas_o_reservadas"] <= 3
            assert esp["pico_total_ventana"] <= esp["pico_total"] <= 4
            assert esp["media_llenas_fisicas_ventana"] <= esp["media_llenas_ventana"]

        for sop in c["ocupacion_esperas_y_soportes"]["soportes_locales"].values():
            assert sop["capacidad_por_cnc"] == 2
            assert sop["pico_por_cnc"] <= 2
            assert sop["pico_piezas_total_ventana"] <= sop["pico_piezas_total_serie"]

        for ltag in ("L1_BRUTO_A", "L2_A_CIERRES"):
            ret = c["retornos_vacias"][ltag]
            assert (
                ret["retenciones_0_piezas_dest_efectivas_ventana"]
                <= ret["retenciones_0_piezas_dest_reservas_ventana"]
            )

        for medio in c["medios_manutencion"]["reparto_local"].values():
            assert 0.0 < medio["utilizacion_ventana_pct"] < 100.0
        for ltag, medio in c["medios_manutencion"]["inter_esperas"].items():
            assert 0.0 < medio["utilizacion_ventana_pct"] < 100.0
            dif = c["demoras_manutencion"][ltag]["despachos_diferidos_ventana"][
                "inter_vehiculo_ocupado"
            ]
            assert dif < medio["misiones_ventana"]

    sens = doc["sensibilidades_diagnosticas"]
    assert set(sens) == {
        "personal_ilimitado",
        "soporte_local_1_pieza",
        "dotacion_local_cul_a_2_pares",
        "dotacion_local_cul_cierres_2_pares",
        "poda_u45_44_extremo_oeste",
        "estabilidad_36000_entradas",
        "estabilidad_36000_u45_cul_cierres_2_pares",
    }

    est = sens["estabilidad_36000_entradas"]
    for clave in ("I-45_45", "I-45_44", "U-45_45"):
        r = est[clave]
        cw = r["caudal_y_wip"]
        assert cw["entradas"] == 32000, clave
        assert cw["deficit"] == 0, clave
        assert cw["cola_entrada"]["pico_serie"] == 0, clave
        assert cw["wip_max"] - cw["wip_min"] <= 15, clave
        for gd in r["grupos_cnc"].values():
            assert gd["bloqueo_s_por_entrada"] == 0.0, clave
        assert r["balance_vaciado"]["limites_plazas_respetados"] is True

    u44_est = est["U-45_44"]
    assert u44_est["caudal_y_wip"]["entradas"] == 32000
    assert u44_est["caudal_y_wip"]["deficit"] == 2
    assert u44_est["caudal_y_wip"]["variacion_wip"] == 2
    assert u44_est["caudal_y_wip"]["wip_max"] - u44_est["caudal_y_wip"]["wip_min"] <= 10
    for gd in u44_est["grupos_cnc"].values():
        assert gd["bloqueo_s_por_entrada"] == 0.0
    assert u44_est["balance_vaciado"]["piezas_terminadas"] == 36000
    assert u44_est["balance_vaciado"]["limites_plazas_respetados"] is True

    for clave in ("U-45_45", "U-45_44"):
        c2 = sens["dotacion_local_cul_cierres_2_pares"][clave]
        assert (
            c2["medios_manutencion"]["reparto_local"]["ESP-CUL-C-IN_a_CUL-CIERRES"][
                "utilizacion_ventana_pct"
            ]
            < 55.0
        )
        for ltag in ("L1_BRUTO_A", "L2_A_CIERRES"):
            assert c2["retornos_vacias"][ltag]["independientes_ventana"] == 0
            assert c2["retornos_vacias"][ltag]["desvio_reparto_a_base_ventana"] == 0

        e2 = sens["estabilidad_36000_u45_cul_cierres_2_pares"][clave]
        cw2 = e2["caudal_y_wip"]
        assert cw2["entradas"] == 32000
        assert cw2["cola_entrada"]["pico_serie"] == 0
        assert cw2["wip_max"] - cw2["wip_min"] <= 10
        for gd in e2["grupos_cnc"].values():
            assert gd["bloqueo_s_por_entrada"] == 0.0
        for ltag in ("L1_BRUTO_A", "L2_A_CIERRES"):
            assert e2["retornos_vacias"][ltag]["independientes_ventana"] == 0
            assert e2["retornos_vacias"][ltag]["desvio_reparto_a_base_ventana"] == 0
        assert e2["balance_vaciado"]["limites_plazas_respetados"] is True

    oeste = sens["poda_u45_44_extremo_oeste"]["U-45_44_oeste"]
    for gd in oeste["grupos_cnc"].values():
        assert gd["bloqueo_s_por_entrada"] == 0.0
    assert (
        oeste["medios_manutencion"]["reparto_local"]["ESP-CUL-C-IN_a_CUL-CIERRES"][
            "utilizacion_ventana_pct"
        ]
        < 85.0
    )
    assert oeste["balance_vaciado"]["limites_plazas_respetados"] is True
