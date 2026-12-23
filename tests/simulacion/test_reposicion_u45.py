import numpy as np
import pytest

import comprobar_reposicion_u45 as reposicion

DIAS = 20
TAKT = 100.0
PAUSA = (1e9, 1e9 + 10.0)


def _entregas(familia="culata"):
    citas = [d * 1440 + v.cita for d in range(DIAS) for v in reposicion.muelles.citas_dia()
             if v.flujo == "IN" and v.familia == familia]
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
    con_aviso = reposicion.balance(_entregas(), cola, 215, aviso_h=8, contar_cola=False)
    assert con_aviso["ocupados"].max() == 215
    sin_aviso = reposicion.balance(_entregas(), cola, 215, aviso_h=0, contar_cola=False)
    assert 215 < sin_aviso["ocupados"].max() <= 215 + 26


def test_contar_la_cola_evita_que_una_averia_larga_desborde_el_nivel():
    """Regresión: con 28 bastidores de cola cabía; con una parada de 48 h el pedido seguía al takt."""
    ritmo = reposicion.diseno.CADENCIA
    cola = np.zeros(DIAS * 24)
    cola[100:148] = ritmo * np.arange(48)
    cola[148:348] = np.linspace(48 * ritmo, 0, 200)
    firme = reposicion.balance(_entregas(), cola.astype(int), 216, aviso_h=8, contar_cola=False)
    contando = reposicion.balance(_entregas(), cola.astype(int), 216, aviso_h=8)
    assert firme["ocupados"].max() > 216 + 100
    assert contando["ocupados"].max() <= 216 + 1  # la cola se da por horas enteras
    # Lo pedido de menos es justo lo que espera ante la máquina: no falta material.
    assert contando["liberados"].min() > 0


def test_cancelar_citas_da_lo_mismo_que_el_balance_minuto_a_minuto_con_cola():
    """El barrido rápido y el balance deben reponer con la misma cuenta de consumo."""
    cola = np.zeros(DIAS * 24, dtype=int)
    cola[100:200] = 60 * reposicion.PIEZAS
    entregas = {f: _entregas(f) for f in reposicion.COLAS}
    niveles = dict.fromkeys(reposicion.COLAS, 216)
    bases = {f: reposicion.balance(e, cola, 216, aviso_h=8) for f, e in entregas.items()}
    rapido = reposicion.cancelar(reposicion.preparar_puertas(bases, niveles), [(5 * 1440, 6 * 1440)])
    lento = [
        int(reposicion.balance(reposicion.cancelar_entregas(e, [(5, 24)]), cola, 216, aviso_h=8)["liberados"].min())
        for e in entregas.values()
    ]
    assert rapido["liberados_min"] == lento


def test_la_cola_de_tapa_incluye_lo_que_espera_ante_la_maquina(monkeypatch):
    """Regresión: solo se registraba el tramo de transporte y la tapa salía siempre en un bastidor."""
    piloto = reposicion.ajuste.piloto
    monkeypatch.setattr(piloto, "MotorPiloto", reposicion.MotorConCola)
    entradas = list(piloto._entradas(permitir_ultima_carga_parcial=True))
    entradas[2] /= 2
    resumen, _, _ = piloto._correr(tuple(entradas), 180, piloto.Politica())
    hora = reposicion.MotorConCola.ultimo.cola_hora[reposicion.COLAS["tapa"]]
    ante_maquina = resumen["picos"]["cola_recurso_piezas"]["centro_tapa"]
    assert ante_maquina > resumen["picos"]["cola_transporte_piezas"]["TAP/1/1"]
    assert ante_maquina <= max(hora.values()) <= 180


def _puertas():
    cola = np.zeros(DIAS * 24, dtype=int)
    niveles = {"culata": 229, "tapa": 216, "cigüeñal": 216}
    return reposicion.preparar_puertas(
        {f: reposicion.balance(_entregas(f), cola, niveles[f], aviso_h=8) for f in reposicion.COLAS}, niveles
    )


def test_tras_un_corte_no_hay_mas_visitas_simultaneas_que_puertas():
    """Regresión: un camión retenido cada 3 h por familia no cabía en dos puertas."""
    visitas = [
        (llega, entra, entra + camion[5])
        for llega, entra, camion, *_ in reposicion.visitas_retenidos(_puertas(), [(2 * 1440, 4 * 1440)])
    ]
    assert len(visitas) > 40
    assert all(entra >= llega for llega, entra, _ in visitas)
    for _, entra, _ in visitas:
        assert sum(a <= entra < z for _, a, z in visitas) <= reposicion.PUERTAS_IN


def test_tras_un_corte_los_llenos_caben_en_op_in_al_ritmo_de_la_retractil():
    """Regresión: la cola se descargaba al ritmo de las puertas y saturaba la retráctil de ALM-ENT."""
    visitas = [(t, c[2]) for _, t, c, *_ in reposicion.visitas_retenidos(_puertas(), [(2880, 4320)])]
    suelo, previo = 0.0, visitas[0][0]
    for t, cantidad in visitas:
        suelo = max(0.0, suelo - (t - previo) * reposicion.RITMO_TRAS_CORTE_DIA / 1440) + cantidad
        previo = t
        assert suelo <= reposicion.POSICIONES_LLENOS + 1e-6
    # Los dos primeros entran a la vez: con el suelo vacío no hay que espaciarlos.
    assert visitas[0][0] == visitas[1][0] == 4320


def test_llevarse_todos_los_vacios_listos_descarga_el_suelo_sin_tocar_los_llenos():
    cola = np.zeros(DIAS * 24, dtype=int)
    estricto, adelantado = (
        reposicion.balance(_entregas(), cola, 409, aviso_h=8, adelantar_vacios=a) for a in (False, True)
    )
    assert (estricto["llenos"] == adelantado["llenos"]).all()
    assert (adelantado["vacios"] >= 0).all()
    assert adelantado["vacios"][5 * 1440 :].max() < estricto["vacios"][5 * 1440 :].min() + reposicion.CARGA_MAX


def test_un_corte_resta_como_mucho_lo_que_se_consume_mientras_dura_y_la_espera():
    puertas = _puertas()
    minimos = [min(reposicion.barrer_cortes(puertas, h)["liberados_min"]) for h in (0, 24, 48)]
    assert minimos[0] == min(puertas["minimo"])
    assert minimos[0] > minimos[1] > minimos[2]
    # Además del corte, como mucho 8 h hasta que las puertas reciben a la última familia.
    assert minimos[0] - minimos[2] <= (48 + 8) * reposicion.diseno.CADENCIA / reposicion.PIEZAS


def test_un_segundo_corte_pegado_agota_mas_que_uno_lejano():
    puertas = _puertas()
    solo = reposicion.barrer_cortes(puertas, 24)["liberados_min"]
    pegado = reposicion.barrer_cortes(puertas, 24, tras=(6, 24))["liberados_min"]
    lejano = reposicion.barrer_cortes(puertas, 24, tras=(200, 24))["liberados_min"]
    assert min(pegado) < min(solo)
    assert lejano == solo


def test_cancelar_las_citas_pierde_al_menos_lo_mismo_que_retener_los_camiones():
    puertas = _puertas()
    retenidos = reposicion.barrer_cortes(puertas, 24)
    canceladas = reposicion.barrer_cortes(puertas, 24, reposicion.cancelar)
    assert min(canceladas["liberados_min"]) <= min(retenidos["liberados_min"])


def test_una_carga_mayor_alarga_la_descarga_en_proporcion_al_ritmo_de_s4():
    minutos_s4 = reposicion.muelles.DESCARGA_IN_MIN * reposicion.ESTRES.factor_servicio
    cola = np.zeros(DIAS * 24, dtype=int)
    entregas = _entregas()
    for carga in (22, 26):
        base = reposicion.balance(entregas, cola, 215, aviso_h=8, inicial=0, carga_max=carga)
        assert base["cantidades"][0] == carga
        extra = max(0, carga - reposicion.CARGA_DES) / reposicion.CARGA_DES * minutos_s4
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


def test_los_cortes_adicionales_siguen_a_la_combinacion_con_menos_margen():
    j30 = reposicion._tareas_cortes()
    assert j30 and all(bajas for _, _, bajas, _ in j30)
    margenes = {reposicion.clave_desabastecimiento(t): 15.0 for t in j30}
    peor = j30[-2]
    margenes[reposicion.clave_desabastecimiento(peor)] = 14.0
    extras = reposicion._tareas_peor({k: {"margen_criterio_h": v} for k, v in margenes.items()})
    assert extras and all(extra[:3] == peor[:3] for extra in extras)


def test_el_resumen_toma_el_minimo_de_los_anios_con_un_corte():
    def caso(cortes, margen, deficit=0):
        return {
            "cortes": cortes,
            "margen_criterio_h": margen,
            "margen_sobre_cierre_h": margen + 4,
            "deficit_liberadas": {"CUL": deficit, "TAP": 0, "CIG": 0},
        }

    resumen = reposicion.resumir_cortes({
        "a_j30_36h": caso([[30, 36]], 15.0),
        "b_j30_36h": caso([[30, 36]], 14.0),
        "b_j30_25h+j200_25h": caso([[30, 25], [200, 25]], -1.0, deficit=5),
    })
    assert list(resumen) == ["36h"]
    assert resumen["36h"]["margen_criterio_min_h"] == 14.0
    assert resumen["36h"]["caso_margen_criterio_min"] == "b_j30_36h"
    assert resumen["36h"]["todas_liberan_cupos"] is True


def test_la_comprobacion_continua_rechaza_una_trayectoria_distinta_del_registro(monkeypatch):
    fila = {"margen_h": 10.0, "deficit_liberadas": {"CUL": 0}}
    monkeypatch.setattr(reposicion.datos, "load", lambda *a, **k: {"c": fila})
    reposicion._comprobar_continua({"c": dict(fila)})
    with pytest.raises(ValueError):
        reposicion._comprobar_continua({"c": {**fila, "margen_h": 9.0}})


def test_el_respaldo_solo_deja_perder_el_cambio_y_lo_que_no_cubre():
    cambio = reposicion.CAMBIO_RESPALDO_H
    assert reposicion.horas_perdidas(cambio - 1, 1.0) == cambio - 1
    assert reposicion.horas_perdidas(48, 1.0) == cambio
    assert reposicion.horas_perdidas(48, 0.0) == 48
    # Lavar la tapa en CUL-03 no basta por sí solo, pero reduce la pérdida.
    assert 0 < reposicion.lavado_tapa_en_cul03() < 1
