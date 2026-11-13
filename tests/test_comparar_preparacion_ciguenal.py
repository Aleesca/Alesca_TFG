from copy import deepcopy

import almacen_datos as datos
import calcular_recuento_puestos as recuento
from comparar_preparacion_ciguenal import comparar


def test_preparacion_se_suma_una_vez_y_agrupa_por_recurso():
    entradas = {k: datos.load(recuento.ROOT / v) for k, v in recuento.ENTRADAS.items()}
    original = deepcopy(entradas)
    base, escenario = comparar(entradas)
    filas = {f["recurso"]: f for f in escenario["puestos"]}
    assert filas["lavadora_ciguenal"]["residencia_equivalente_s_pieza"] == 202 / 6 + 150
    assert filas["lavadora_ciguenal"]["unidades_nominales"] == 3
    assert filas["torno_extremos"]["residencia_equivalente_s_pieza"] == 1053.739 + 120
    assert filas["recepcion"]["residencia_equivalente_s_pieza"] == 555.6
    assert escenario["R"] == base["R"]
    assert entradas == original
