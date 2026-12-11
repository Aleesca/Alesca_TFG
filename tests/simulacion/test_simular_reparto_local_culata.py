"""Pruebas unitarias e integradas del reparto local determinista en CUL-01."""

from __future__ import annotations

from collections import deque
from heapq import heappop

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
