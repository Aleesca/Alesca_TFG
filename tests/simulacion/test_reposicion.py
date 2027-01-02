import numpy as np
import pytest

import comprobar_reposicion as reposicion
from simulador import planta
from simulador.puertas import CANTIDAD, OCUPA

DIAS = 20
PAUSA = (1e9, 1e9 + 10.0)


def _entregas(familia="culata"):
    citas = [
        d * 1440 + v.cita
        for d in range(DIAS)
        for v in reposicion.muelles.citas_dia()
        if v.flujo == "IN" and v.familia == familia
    ]
    return np.array([(c, 55.0) for c in citas])


def test_el_margen_se_mide_por_la_liberacion_real_del_cupo():
    # Una avería a mitad de año retrasa 50 h la pieza 0 (entra en h=100 y sale en h=150),
    # pero las últimas piezas entran en h=5595 y se liberan en h=5600: el margen es 40 h,
    # sin penalizar el cierre con el retraso recuperado a mitad de año.
    piezas = {
        "culata": [
            (0, 100 * 3600.0, 150 * 3600.0),
            (1, 5590 * 3600.0, 5595 * 3600.0),
            (2, 5595 * 3600.0, 5600 * 3600.0),
        ]
    }
    margen = reposicion.margen_criterio(piezas, PAUSA, 2.0)["culata"]
    assert margen == pytest.approx(reposicion.corte_anual.HORAS - 5600.0)


def test_la_reposicion_para_al_recibir_el_cupo_de_preformas():
    cola = np.zeros(DIAS * 24, dtype=int)
    cupo = 100 * reposicion.PIEZAS
    entregas = _entregas()
    año = reposicion.balance(entregas, cola, 215, aviso_h=8, cupo=cupo)
    # Se arranca con el nivel en existencias: lo pedido es justo el cupo y sobra esa existencia.
    assert año["cantidades"].sum() == 100
    assert año["liberados"][-1] == año["llenos"][-1] == 215
    assert año["consumidos"][-1] == 100
    assert reposicion.balance(entregas, cola, 215, aviso_h=8)["cantidades"].sum() > 100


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
    rapido, _ = reposicion.preparar_puertas(bases, niveles).evaluar(
        [[(5 * 1440, 6 * 1440)]], cancelados=True
    )
    lento = [
        int(
            reposicion.balance(reposicion.cancelar_entregas(e, [(5, 24)]), cola, 216, aviso_h=8)[
                "liberados"
            ].min()
        )
        for e in entregas.values()
    ]
    assert rapido.tolist() == [lento]


def test_la_cola_de_alm_ent_crece_con_las_piezas_que_recepcion_no_ha_llamado():
    """Regresión: solo se registraba el tramo de transporte y la tapa salía siempre en un bastidor."""
    piloto = reposicion.corte_anual.piloto
    entradas = planta.entradas(cadencia=3 * reposicion.diseno.CADENCIA, paradas_preventivo=False)
    _, _, resultado = piloto._correr(entradas, 180, piloto.Politica())
    hora = resultado.cola_horaria[reposicion.COLAS["tapa"]]
    assert 12 < max(hora.values()) <= 180


def _puertas():
    cola = np.zeros(DIAS * 24, dtype=int)
    niveles = {"culata": 229, "tapa": 216, "cigüeñal": 216}
    return reposicion.preparar_puertas(
        {
            f: reposicion.balance(_entregas(f), cola, niveles[f], aviso_h=8)
            for f in reposicion.COLAS
        },
        niveles,
    )


def test_tras_un_corte_no_hay_mas_visitas_simultaneas_que_puertas():
    """Regresión: un camión retenido cada 3 h por familia no cabía en dos puertas."""
    visitas = [
        (llega, entra, entra + camion[OCUPA])
        for llega, entra, camion, *_ in _puertas().visitas_retenidos([(2 * 1440, 4 * 1440)])
    ]
    assert len(visitas) > 40
    assert all(entra >= llega for llega, entra, _ in visitas)
    for _, entra, _ in visitas:
        assert sum(a <= entra < z for _, a, z in visitas) <= reposicion.PUERTAS_IN


def test_tras_un_corte_los_llenos_caben_en_op_in_al_ritmo_de_la_retractil():
    """Regresión: la cola se descargaba al ritmo de las puertas y saturaba la retráctil de ALM-ENT."""
    visitas = [(t, c[CANTIDAD]) for _, t, c, *_ in _puertas().visitas_retenidos([(2880, 4320)])]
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
        reposicion.balance(_entregas(), cola, 409, aviso_h=8, adelantar_vacios=a)
        for a in (False, True)
    )
    assert (estricto["llenos"] == adelantado["llenos"]).all()
    assert (adelantado["vacios"] >= 0).all()
    assert (
        adelantado["vacios"][5 * 1440 :].max()
        < estricto["vacios"][5 * 1440 :].min() + reposicion.CARGA_MAX
    )


def test_un_corte_resta_como_mucho_lo_que_se_consume_mientras_dura_y_la_espera():
    puertas = _puertas()
    minimos = [min(reposicion.barrer_cortes(puertas, h)["liberados_min"]) for h in (0, 24, 48)]
    assert minimos[0] == min(puertas.minimo)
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


def test_el_respaldo_solo_deja_perder_el_cambio_y_lo_que_no_cubre():
    cambio = reposicion.CAMBIO_RESPALDO_H
    assert reposicion.horas_perdidas(cambio - 1, 1.0) == cambio - 1
    assert reposicion.horas_perdidas(48, 1.0) == cambio
    assert reposicion.horas_perdidas(48, 0.0) == 48
    # Sin reglaje periódico en CUL-03, el excedente operativo cubre el flujo nominal de tapa;
    # a disponibilidad menor las alternancias con doble cambio de cuna acotan la fracción.
    assert planta.lavado_tapa_en_cul03() == pytest.approx(1.0)
    assert 0 < planta.lavado_tapa_en_cul03(0.95) < 1


@pytest.mark.parametrize("cortes", [[], [(-60, 1440)]])
def test_un_corte_vacio_o_anterior_al_ano_no_llega_al_nucleo(cortes):
    """Regresión: el núcleo leía fuera de sus matrices."""
    with pytest.raises(ValueError, match="corte"):
        _puertas().visitas_retenidos(cortes)


def test_puertas_conserva_ejes_familia_y_minuto_en_matriz_rectangular():
    """Regresión: invertir (familia, minuto) en consumidos alteraría los saldos por familia."""
    from simulador.puertas import Puertas

    # Matriz rectangular (2 familias x 120 minutos) con consumos acumulados distintos.
    minutos = np.arange(120, dtype=np.int64)
    consumidos = np.ascontiguousarray(np.vstack([minutos, 3 * minutos]), dtype=np.int64)
    # Columnas: llegada, fin, cantidad, familia, hasta_fin, ocupa, cita.
    camiones = np.ascontiguousarray(
        [
            [20.0, 25.0, 10.0, 0.0, 5.0, 5.0, 20.0],
            [20.0, 25.0, 30.0, 1.0, 5.0, 5.0, 20.0],
            [80.0, 85.0, 10.0, 0.0, 5.0, 5.0, 80.0],
            [80.0, 85.0, 30.0, 1.0, 5.0, 5.0, 80.0],
        ],
        dtype=np.float64,
    )
    puertas = Puertas(
        camiones=camiones,
        nivel=np.array([200, 500], dtype=np.int64),
        minimo=np.array([200, 500], dtype=np.int64),
        consumidos=consumidos,
        descarga_extra=np.zeros(41, dtype=np.float64),
        liberacion_min=0.0,
        aviso_min=10.0,
        puertas=2,
        carga_max=40,
        posiciones=100,
        por_bastidor_min=0.1,
    )
    # Corte [10, 40]: retiene ambos camiones de t=20 hasta t=40 (fin=45, consumos en min 44: 44 y 132).
    saldos_ret, _ = puertas.evaluar([[(10.0, 40.0)]], cancelados=False)
    assert saldos_ret.tolist() == [[200 - 44, 500 - 132]]
    # Con citas canceladas en [10, 40], en t=80 (aviso=70) se repone hasta carga_max=40:
    # familia 0 cubre su plan (40 >= 20, saldo 200-84=116); familia 1 queda en 40 < 60 y
    # cierra en min 119 con 500 + 40 - 3*119 = 183.
    saldos_can, _ = puertas.evaluar([[(10.0, 40.0)]], cancelados=True)
    assert saldos_can.tolist() == [[200 - 84, 500 + 40 - 3 * 119]]
