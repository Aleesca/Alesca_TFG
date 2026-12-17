"""Check annual balance, overlapping holidays and aggregate container rounding."""

import pytest

import almacen_datos as _datos_sqlite
import calcular_reserva_cierre as MODULE


def entradas():
    config = _datos_sqlite.load(MODULE.ROOT / "data/emplazamiento/entregas-cliente-2025.json")
    calendario = _datos_sqlite.load(MODULE.ROOT / config["calendario_productivo"])
    return config, calendario


def test_redondeo_conjunto_no_suma_de_dias_ni_de_bloques():
    config, calendario = entradas()
    config["demanda_anual_por_familia"] = 100
    fila = MODULE.calcular(config, calendario)["escenarios"][0]
    assert fila["reserva_cierre"]["bastidores_por_familia"] == 1
    assert (
        fila["proteccion_reposicion"][0]["reserva_mas_proteccion_si_coinciden"][
            "bastidores_por_familia"
        ]
        == 1
    )


def test_cierre_invertido_se_rechaza():
    config, calendario = entradas()
    calendario["cierres"]["BASE"] = ["2025-08-21", "2025-08-01"]
    with pytest.raises(ValueError, match="Cierre inválido"):
        MODULE.calcular(config, calendario)
