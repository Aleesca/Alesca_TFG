"""Muestra fijada y elección de núcleos de rendimiento de la campaña de plazo."""

import pytest

import dimensionar_ajuste_minimo_u45 as ajuste
import ensayar_fiabilidad_plazo_u45 as campana
from ensayar_fiabilidad_plazo_u45 import (
    N_SEMILLAS,
    REPARTO,
    SEMILLAS,
    elegir_nucleos_rendimiento,
    tareas,
)


def test_la_muestra_esta_fijada_y_no_reutiliza_las_semillas_del_contraste():
    assert N_SEMILLAS == 299
    assert SEMILLAS == tuple(range(20263001, 20263300))
    assert set(SEMILLAS).isdisjoint(ajuste.SEMILLAS)
    assert REPARTO == 1.00
    assert tareas() == [(REPARTO, semilla, True, False) for semilla in SEMILLAS]


def test_deja_libres_los_nucleos_de_rendimiento_de_indice_mas_bajo():
    conjuntos = [(i, i, 0) for i in range(16)]
    conjuntos += [(i, i, 1) for i in (0, 1, 10, 11, 12, 13, 22, 23)]
    assert elegir_nucleos_rendimiento(conjuntos, 6) == (10, 11, 12, 13, 22, 23)


def test_un_solo_hilo_por_nucleo_de_rendimiento():
    conjuntos = [(0, 0, 1), (1, 0, 1), (2, 1, 1), (3, 2, 0)]
    assert elegir_nucleos_rendimiento(conjuntos, 2) == (0, 2)


def test_rechaza_si_no_hay_bastantes_nucleos_de_rendimiento():
    with pytest.raises(RuntimeError):
        elegir_nucleos_rendimiento([(0, 0, 1), (1, 1, 0)], 6)


def test_no_sobrescribe_la_campana_historica_con_relevo_continuo():
    casos = {
        campana.plazo.clave_caso(REPARTO, s, True): {"regimen_pausas": "cobertura_continua"}
        for s in SEMILLAS
    }
    with pytest.raises(ValueError, match="oleadas"):
        campana.registrar(casos, 0, ())
