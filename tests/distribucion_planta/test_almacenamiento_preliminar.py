"""Comprueba redondeos y capacidad de la política de almacenamiento."""

import almacen_datos as datos
from calcular_almacenamiento_preliminar import calcular_politica_entrada, disponer


def test_cero_reserva_no_crea_almacen_ficticio():
    assert disponer(0, 2, 1, 3.8, {})["superficie_m2"] == 0


def test_cobertura_redondea_cargas_y_comparte_pasillos():
    cfg = datos.load(datos.ROOT / "data/emplazamiento/almacenamiento-preliminar.json")
    reserva = datos.load(datos.ROOT / cfg["reserva"])
    cadencia = datos.load(datos.ROOT / cfg["cadencia"])
    filas = [
        r
        for r in calcular_politica_entrada(cfg, reserva, cadencia)["sensibilidades"]
        if r["entregas"] == "ENTREGAS_CONTINUADAS"
    ]
    assert [r["vacios_bastidores_por_familia"] for r in filas] == [101, 201]
    assert [r["preformas_bastidores_por_familia"] for r in filas] == [107, 213]
    dos_niveles = next(
        r for r in filas[1]["disposiciones_entrada_y_vacios"] if r["niveles_incluido_suelo"] == 2
    )
    assert dos_niveles["bloque_con_pasillos_compartidos"]["superficie_m2"] == 2085.72
