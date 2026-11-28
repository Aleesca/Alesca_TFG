"""Comprueba el margen sobre recursos y la base de producción compartida."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import almacen_datos as datos
import vista_balance_fabricacion as balance


def test_margen_condicionado_y_recepcion_agrupada():
    recuento, ciguenal = [
        datos.load(balance.ROOT / ruta) for ruta in (balance.RECUENTO, balance.CIG)
    ]
    filas = {fila[0]: fila for fila in balance.filas(recuento, ciguenal)}
    assert filas["recepcion"][1:3] == (345.6, 7)
    assert filas["lavadora_culata"][3] == pytest.approx(36.561884, abs=0.001)
    assert filas["torno_pistas_OP20"][4] > filas["turn_mill_OP30_40_50"][4]
    assert (
        ciguenal["resumen_pieza"]["recurso_cuello_de_botella"]
        == max(
            ciguenal["puestos_funcionales"],
            key=lambda p: (
                p["carga_equivalente_s_pieza"] / p["unidades_condicionadas_eta_A"]
            ),
        )["recurso"]
    )


def test_rechaza_calendarios_distintos():
    recuento, ciguenal = [
        datos.load(balance.ROOT / ruta) for ruta in (balance.RECUENTO, balance.CIG)
    ]
    ciguenal["programa"]["horas_nominales_anuales"] += 1
    with pytest.raises(ValueError, match="calendarios"):
        balance.filas(recuento, ciguenal)


def test_sensibilidad_culata_no_escala_preparacion():
    recuento, ciguenal = [
        datos.load(balance.ROOT / ruta) for ruta in (balance.RECUENTO, balance.CIG)
    ]
    escenarios = balance.sensibilidad_centro_culata(recuento, ciguenal)
    assert [fila[2] for fila in escenarios] == [33, 41, 54, 60]
    assert escenarios[0][1] == pytest.approx(2534.874 * 0.8 + 150)
