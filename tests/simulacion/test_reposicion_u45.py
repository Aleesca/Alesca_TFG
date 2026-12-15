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
    assert reposicion.margen_criterio(fines, TAKT, PAUSA, 2.0, (0.0, 0.0)) == pytest.approx(esperado)


def test_un_corte_con_liberaciones_desplazadas_resta_sus_horas():
    horas = 24
    sin_corte = reposicion.margen_criterio(_fines(), TAKT, PAUSA, 2.0, (0.0, 0.0))
    con_corte = reposicion.margen_criterio(_fines(horas * 3600.0), TAKT, PAUSA, 2.0, (0.0, horas * 3600.0))
    assert con_corte == pytest.approx(sin_corte - horas)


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
    minimos = [reposicion.liberados_con_corte(_entregas(), base, h) for h in (0, 12, 24)]
    assert minimos[0] == base["liberados"].min()
    assert minimos[0] > minimos[1] > minimos[2]
    consumo = 24 * reposicion.diseno.CADENCIA / reposicion.PIEZAS
    espera = (reposicion.PRIMERA_DESCARGA_MIN / 60 + 6) * reposicion.diseno.CADENCIA / reposicion.PIEZAS
    assert minimos[0] - minimos[2] <= consumo + espera
