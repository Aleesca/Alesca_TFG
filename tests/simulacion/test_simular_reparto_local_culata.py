"""Pruebas unitarias e integradas del reparto local determinista en CUL-01."""

from __future__ import annotations

from heapq import heappop

import almacen_datos as ad
import simular_reparto_local_culata as srl
from simulacion_determinista import simulacion_determinista as det


def _crear_simulador_base(piezas=20, cap_soporte_local=2):
    encaje = ad.load(srl.ROOT / srl.ENCAJE_PATH)
    ref = det.construir_referencia()
    geom = srl.extraer_geometria_local("I-45", parque_49=False, encaje=encaje)
    return srl._SimuladorRepartoLocal(
        geom,
        ref,
        srl._cargar_fases_cul01(ref),
        piezas=piezas,
        ventana=(0, piezas),
        cap_soporte_local=cap_soporte_local,
    )


def test_reparto_con_remanente_mide_las_cunas_hasta_la_recogida_y_vacia():
    resultado = _crear_simulador_base(piezas=103, cap_soporte_local=1).correr()
    balance = resultado["balance_vaciado"]
    assert balance["piezas_terminadas"] == 103
    assert balance["limites_plazas_respetados"]
    esperas = resultado["ocupacion_esperas_y_soportes"]["esperas"]
    for nombre in ("ESP-CUL-A-IN", "ESP-CUL-C-IN"):
        destino = esperas[nombre]
        media = destino["media_llenas_fisicas_ventana"]
        assert 0 < media <= destino["pico_llenas_fisicas_ventana"]


def test_parada_cul_a_reanuda_el_trabajo_sin_duplicar_la_fase():
    sim = _crear_simulador_base()
    maquina = sim.cncs[1][0]
    maquina.fases.extend(((120.0, False, srl.PROCESO), (90.0, False, srl.PROCESO)))
    sim._avanzar_fase(maquina)
    sim.ahora = 20.0
    sim._parar_cul_a(maquina, 60.0)
    assert maquina.estado == srl.PARADA

    for instante in (80.0, 120.0):
        sim.ahora, _, evento, argumentos = heappop(sim.eventos)
        assert sim.ahora == instante
        evento(*argumentos)
        assert maquina.estado == srl.PROCESO
        assert maquina.fin_fase_s == 180.0
        assert len(maquina.fases) == 1

    for instante in (180.0, 270.0):
        sim.ahora, _, evento, argumentos = heappop(sim.eventos)
        assert sim.ahora == instante
        evento(*argumentos)

    assert sim.procesadas[1] == 1
    assert maquina.salida == 1
    assert maquina.estado == srl.LIBRE
    assert not sim.eventos


def test_vaciado_parcial_con_cnc_bloqueada_no_encalla():
    """Con todas las piezas admitidas procesadas y una CNC BLOQUEADA, despacha el remanente."""
    sim = _crear_simulador_base(piezas=2, cap_soporte_local=1)
    sim.admitidas = 2
    sim.procesadas[0] = 2
    m0 = sim.cncs[0][0]
    m0.salida = 1
    m0.salida_ts.append(100.0)
    sim._fijar_estado(m0, srl.BLOQUEADA)
    sim.enlaces[0].soporte_salida = sim.enlaces[0].por_recoger = 1
    sim.ahora = 200.0

    sim._despachar_acopio()
    assert sim.enlaces[0].serie["acopio"] == 1
    assert len(sim.eventos) > 0


def test_retorno_independiente_estricto_y_rescate_bloqueo():
    """No hay retorno independiente si orig_vacias > 0, salvo rescate con ESP-IN lleno."""
    sim = _crear_simulador_base()
    lk = sim.enlaces[0]
    lk.orig_vacias = 2
    lk.dest_vacias = 1
    lk.dest_cero = 1
    lk.base_vacias = 4

    sim._despachar_inter()
    assert lk.libres["inter"] == 1
    assert lk.serie["independientes"] == 0

    lk.dest_cunas.extend(((4, 11.0), (4, 12.0)))
    lk.base_vacias = 2
    sim._despachar_inter()
    assert lk.libres["inter"] == 0
    assert lk.serie["independientes"] == 1
