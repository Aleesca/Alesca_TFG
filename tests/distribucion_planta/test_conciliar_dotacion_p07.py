"""Regresión de sustitución de conductores y aforos P07."""

import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "scripts" / "distribucion_planta")
)
import conciliar_dotacion_p07 as conciliacion
import valorar_dotacion_p07 as valoracion


def test_conciliacion_p05_y_limpieza():
    casos = conciliacion.calcular()["casos"]
    assert len(casos) == 4
    assert [v["externa"]["nomina_propia_incluida_oficina"] for v in casos.values()] == [
        501,
        505,
        522,
        523,
    ]
    for caso in casos.values():
        externa, propia = caso["externa"], caso["propia"]
        assert (
            propia["nomina_propia_incluida_oficina"]
            - externa["nomina_propia_incluida_oficina"]
            == 5
        )
        assert propia["aforo_por_turno"] == externa["aforo_por_turno"]
        assert "conductores" not in externa["competencias_p02_sin_conductores"]
        assert (
            externa["sustitucion_conductores"]["nomina_p05"]
            == externa["taquillas"]["manutencion_p05"]
        )


def test_valoracion_unitaria():
    casos = valoracion.calcular(dict.fromkeys(valoracion.ELEMENTOS, 1))
    assert [v["total_eur"] for v in casos.values()] == [112, 116, 135, 136]
