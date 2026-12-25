"""Contrato binario entre el codificador de Python y el motor de eventos."""

import math

import pytest
from ayudas_motor import paso

from simulador import motor


@pytest.fixture
def caso():
    return motor._Caso(
        {"CUL": (paso("m", 1),)},
        {"m": 1},
        [motor.Llegadas("CUL", 1, 0)],
        {},
        motor.Opciones(),
    )


@pytest.mark.parametrize("valor", [-1, 0.5, math.nan, math.inf, 2**31, 2**31 - 1])
def test_rechaza_recuento_de_flujos_antes_de_reservar_memoria(caso, valor):
    caso.datos[10] = valor  # Último campo fijo de la cabecera.
    with pytest.raises(ValueError, match="Entero|Longitud"):
        motor._ejecutar(caso)


def test_rechaza_caso_truncado_en_cualquier_campo_y_datos_sobrantes(caso):
    completo = caso.datos
    for n in range(len(completo)):
        caso.datos = completo[:n]
        with pytest.raises(ValueError):
            motor._ejecutar(caso)
    caso.datos = [*completo, 0]
    with pytest.raises(ValueError, match="Sobran"):
        motor._ejecutar(caso)


def test_rechaza_referencia_a_recurso_inexistente(caso):
    # El orden alfabético precede a la ley de la máquina, su respaldo y el número de fallos.
    caso.datos[-4] = 1
    with pytest.raises(ValueError, match="Índice"):
        motor._ejecutar(caso)


def test_rechaza_versiones_incompatibles_en_ambos_sentidos(caso):
    salida = motor._ejecutar(caso)
    salida[0] += 1
    with pytest.raises(RuntimeError, match="Versión"):
        motor._leer(salida, caso, caso.o)
    caso.datos[0] += 1
    with pytest.raises(ValueError, match="Versión"):
        motor._ejecutar(caso)


@pytest.mark.parametrize("longitud", [-1, 0.5, math.nan, 1])
def test_rechaza_recuento_de_cortes_corrupto_en_el_resultado(caso, longitud):
    salida = motor._ejecutar(caso)
    salida[-1] = longitud
    with pytest.raises(RuntimeError, match="Entero|Longitud"):
        motor._leer(salida, caso, caso.o)
