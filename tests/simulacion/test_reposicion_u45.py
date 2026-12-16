import numpy as np
import pytest

import comprobar_reposicion_u45 as reposicion

DIAS = 20
TAKT = 100.0
PAUSA = (1e9, 1e9 + 10.0)


def _entregas():
    citas = [d * 1440 + v.cita for d in range(DIAS) for v in reposicion.muelles.citas_dia()
             if v.flujo == "IN" and v.familia == "culata"]
    return np.array([(c, 55.0) for c in citas])


def _fines(desplazamiento=0.0):
    return {"culata": [k * TAKT + 5000.0 + 7 * (k % 3) + desplazamiento for k in range(50)]}


def test_margen_criterio_sin_corte_coincide_con_resumir_familia():
    fines = _fines()
    resumen = reposicion.ajuste.resumir_familia(fines["culata"], TAKT, PAUSA, 2.0, 50)
    esperado = reposicion.ajuste.HORAS - reposicion.ajuste.horas_con_reserva({"familias": {"culata": resumen}})
    assert reposicion.margen_criterio(fines, TAKT, PAUSA, 2.0, ())["culata"] == pytest.approx(esperado)


def test_un_corte_con_liberaciones_desplazadas_resta_sus_horas():
    horas = 24
    sin_corte = reposicion.margen_criterio(_fines(), TAKT, PAUSA, 2.0, ())["culata"]
    con_corte = reposicion.margen_criterio(_fines(horas * 3600.0), TAKT, PAUSA, 2.0, [(0.0, horas * 3600.0)])["culata"]
    assert con_corte == pytest.approx(sin_corte - horas)


def test_dos_cortes_encadenados_restan_la_suma_de_sus_horas():
    sin_corte = reposicion.margen_criterio(_fines(), TAKT, PAUSA, 2.0, ())["culata"]
    cortes = [(0.0, 12 * 3600.0), (12 * 3600.0, 12 * 3600.0)]  # el segundo cae tras el desplazamiento del primero
    con_cortes = reposicion.margen_criterio(_fines(24 * 3600.0), TAKT, PAUSA, 2.0, cortes)["culata"]
    assert con_cortes == pytest.approx(sin_corte - 24)


def test_margen_por_pieza_ve_la_pieza_rezagada_que_el_emparejado_por_orden_subestima():
    llegadas = [k * TAKT for k in range(50)]
    # La primera pieza tarda 3 h; ordenadas las salidas, el emparejado le asigna la última entrada.
    fines = [a + 10.0 for a in llegadas]
    fines[0] = 3 * 3600.0
    fichas = {"culata": [(k, a, z) for k, (a, z) in enumerate(zip(llegadas, fines, strict=True))]}
    emparejado = reposicion.margen_criterio({"culata": sorted(fines)}, TAKT, PAUSA, 2.0, ())["culata"]
    por_pieza = reposicion.margen_por_pieza(fichas, PAUSA, 2.0)["culata"]
    # El retraso de 3 h se suma a la última entrada en lugar de a la entrada que le correspondía (la primera).
    assert emparejado - por_pieza == pytest.approx(llegadas[-1] / 3600.0)


def test_la_cola_no_se_suma_al_inventario_si_hay_envios_pendientes():
    """Regresión: sumar cola e inventario completo contaba dos veces el mismo bastidor."""
    cola = np.zeros(DIAS * 24, dtype=int)
    cola[200:210] = 26 * reposicion.PIEZAS
    con_aviso = reposicion.balance(_entregas(), cola, 215, aviso_h=8)
    assert con_aviso["ocupados"].max() == 215
    sin_aviso = reposicion.balance(_entregas(), cola, 215, aviso_h=0)
    assert 215 < sin_aviso["ocupados"].max() <= 215 + 26


def test_un_corte_resta_como_mucho_lo_que_se_consume_mientras_dura():
    cola = np.zeros(DIAS * 24, dtype=int)
    base = reposicion.balance(_entregas(), cola, 215, aviso_h=8)
    minimos = [reposicion.liberados_con_corte(base, h) for h in (0, 12, 24)]
    assert minimos[0] == base["liberados"].min()
    assert minimos[0] > minimos[1] > minimos[2]
    consumo = 24 * reposicion.diseno.CADENCIA / reposicion.PIEZAS
    espera = (reposicion.PRIMERA_DESCARGA_MIN / 60 + 6) * reposicion.diseno.CADENCIA / reposicion.PIEZAS
    assert minimos[0] - minimos[2] <= consumo + espera


def test_un_segundo_corte_pegado_agota_mas_que_uno_lejano():
    cola = np.zeros(DIAS * 24, dtype=int)
    base = reposicion.balance(_entregas(), cola, 215, aviso_h=8)
    solo = reposicion.liberados_con_corte(base, 24)
    pegado = reposicion.liberados_con_corte(base, 24, tras=(6, 24))
    lejano = reposicion.liberados_con_corte(base, 24, tras=(200, 24))
    assert pegado < solo
    assert lejano == solo


def test_una_carga_mayor_alarga_la_descarga_en_proporcion():
    cola = np.zeros(DIAS * 24, dtype=int)
    entregas = _entregas()
    for carga in (22, 26):
        base = reposicion.balance(entregas, cola, 215, aviso_h=8, inicial=0, carga_max=carga)
        assert base["cantidades"][0] == carga
        extra = max(0, carga - reposicion.CARGA_DES) / reposicion.CARGA_DES * reposicion.muelles.MANIP_IN_MIN
        assert base["descargas"][0] - entregas[0].sum() == pytest.approx(extra)


def test_cancelar_entregas_quita_solo_las_citas_del_corte_y_la_reserva_se_recupera():
    cola = np.zeros(DIAS * 24, dtype=int)
    entregas = _entregas()
    cancelada = reposicion.cancelar_entregas(entregas, [(5, 12)])
    quitadas = len(entregas) - len(cancelada)
    assert 0 < quitadas < len(entregas) // DIAS
    assert all(not (5 * 1440 <= c < 5 * 1440 + 720) for c in cancelada[:, 0])
    base = reposicion.balance(entregas, cola, 215, aviso_h=8)
    con_corte = reposicion.balance(cancelada, cola, 215, aviso_h=8)
    assert con_corte["liberados"].min() < base["liberados"].min()
    fin = 5 * 1440 + 720
    dias = reposicion._dias_hasta_recuperar(base, con_corte, fin)
    assert dias > 0


def test_margen_criterio_con_corte_previo_a_pausa_aplica_corte_y_despues_pausa():
    pausa = (2000.0, 10000.0)
    corte = [(1000.0, 500.0)]
    vaciado_h = 0.5
    flujo_s = 100.0
    # Piezas k=15..19 cruzan el inicio de la pausa al sumarse el corte y pasan al bloque posterior.
    fines = []
    for k in range(50):
        t = k * TAKT + (corte[0][1] if k * TAKT >= corte[0][0] else 0.0)
        if t >= pausa[0]:
            t += pausa[1] - pausa[0]
        fines.append(t + flujo_s)
    esperado = reposicion.ajuste.HORAS - (49 * TAKT + corte[0][1] + flujo_s) / 3600.0 - vaciado_h
    assert reposicion.margen_criterio({"culata": fines}, TAKT, pausa, vaciado_h, corte)["culata"] == pytest.approx(esperado)


def test_tareas_cortes_y_resumen_minimos_por_grupo():
    assert reposicion._tareas_trayectorias() == reposicion.plazo.tareas()
    tareas = reposicion._tareas_cortes()
    assert len(tareas) == 24
    assert reposicion.clave_cortes(((30, 36),)) == "_j30_36h"
    assert reposicion.clave_cortes(((30, 12), (90, 12))) == "_j30_12h+j90_12h"
    assert len(reposicion.VARIOS_CORTES) == 1
    assert sum(1 for t in tareas if t[2]) == 6
    assert sum(1 for t in tareas if not t[2]) == 18
    guardadas_sin_bajas = {
        "casos": {
            reposicion.plazo.clave_caso(r, s, False)
            for r in reposicion.ajuste.REPARTOS_MEC
            for s in reposicion.ajuste.SEMILLAS
        },
        "desabastecimiento": {
            f"{reposicion.plazo.clave_caso(r, s, False)}{reposicion.clave_cortes(c)}"
            for r, s, b, c in (*tareas, *reposicion.VARIOS_CORTES)
            if not b
        },
    }
    faltan_tray, faltan_cortes = reposicion._tareas_faltantes(guardadas_sin_bajas)
    assert len(faltan_tray) == 6
    assert len(faltan_cortes) == 6
    assert [(r, s, b) for r, s, b, _ in faltan_tray] == [(r, s, b) for r, s, b, _ in faltan_cortes]
    assert all(b for _, _, b, _ in faltan_tray)
    assert all(c == ((30, 36),) for *_, c in faltan_cortes)

    datos_prueba = {
        "c54.5_cov4_r70_s20261130_bajas_j30_36h": {
            "margen_criterio_h": 15.0,
            "margen_sobre_cierre_h": 19.0,
            "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
        },
        "c54.5_cov4_r100_s20261131_bajas_j140_36h": {
            "margen_criterio_h": 14.0,
            "margen_sobre_cierre_h": 18.0,
            "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
        },
        "c54.5_cov4_r70_s20261130_j30_36h": {
            "margen_criterio_h": 4.0,
            "margen_sobre_cierre_h": 7.0,
            "deficit_liberadas": {"CUL": 1, "TAP": 0, "CIG": 0},
        },
        "c54.5_cov4_r100_s20261131_j140_36h": {
            "margen_criterio_h": 5.0,
            "margen_sobre_cierre_h": 6.0,
            "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 0},
        },
    }
    datos_prueba["c54.5_cov4_r70_s20261130_bajas_j30_18h+j200_18h"] = {
        "cortes": [[30, 18], [200, 18]],
        "margen_criterio_h": -1.0,
        "margen_sobre_cierre_h": -1.0,
        "deficit_liberadas": {"CUL": 0, "TAP": 0, "CIG": 5},
    }
    resumen = reposicion.resumir_cortes(datos_prueba)
    assert list(resumen) == ["36h"]
    assert list(resumen["36h"]) == ["con_bajas", "sin_bajas"]
    assert resumen["36h"]["con_bajas"]["margen_criterio_min_h"] == 14.0
    assert resumen["36h"]["con_bajas"]["caso_margen_criterio_min"] == "c54.5_cov4_r100_s20261131_bajas_j140_36h"
    assert resumen["36h"]["con_bajas"]["todas_liberan_cupos"] is True
    assert resumen["36h"]["sin_bajas"]["caso_margen_criterio_min"] == "c54.5_cov4_r70_s20261130_j30_36h"
    assert resumen["36h"]["sin_bajas"]["caso_margen_sobre_cierre_min"] == "c54.5_cov4_r100_s20261131_j140_36h"
    assert resumen["36h"]["sin_bajas"]["todas_liberan_cupos"] is False
