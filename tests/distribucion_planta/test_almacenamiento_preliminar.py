"""Comprueba redondeos y capacidad de la política de almacenamiento."""

from pathlib import Path

import almacen_datos as datos
from calcular_almacenamiento_preliminar import calcular_politica_entrada, disponer

ROOT = Path(__file__).resolve().parents[2]


def config():
    return datos.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")[
        "disposicion"
    ]


def test_cero_reserva_no_crea_almacen_ficticio():
    assert disponer(0, 2, 1, 3.8, config())["superficie_m2"] == 0


def test_cobertura_redondea_cargas_y_comparte_pasillos():
    cfg = datos.load(ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    reserva = datos.load(ROOT / cfg["reserva"])
    cadencia = datos.load(ROOT / cfg["cadencia"])
    filas = [
        r for r in calcular_politica_entrada(cfg, reserva, cadencia)["sensibilidades"]
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
    ]
    assert [r["vacios_bastidores_por_familia"] for r in filas] == [101, 201]
    assert [r["preformas_bastidores_por_familia"] for r in filas] == [107, 213]
    dos_niveles = next(r for r in filas[1]["disposiciones_entrada_y_vacios"] if r["niveles_incluido_suelo"] == 2)
    assert dos_niveles["bloque_con_pasillos_compartidos"]["superficie_m2"] == 2085.72
