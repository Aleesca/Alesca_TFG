"""Camino a pie entre los sitios de los operarios."""

import numpy as np
import pytest
import shapely

import almacen_datos as datos
import calcular_recorridos_a_pie as recorridos


def test_el_camino_rodea_el_obstaculo_y_no_pisa_fuera_del_suelo():
    suelo = shapely.box(0, 0, 10, 10) - shapely.box(4, 0, 6, 8)
    metros = recorridos.distancias(suelo, np.array([(0.0, 0.0), (10.0, 0.0), (0.0, 5.0)]))
    assert metros[0, 1] == pytest.approx(2 * np.hypot(4, 8) + 2)
    assert metros[0, 2] == pytest.approx(5)
    with pytest.raises(ValueError, match="fuera del suelo"):
        recorridos.distancias(suelo, np.array([(0.0, 0.0), (5.0, 4.0)]))


def test_cada_unidad_esta_en_su_bloque_y_ningun_viaje_acorta_la_linea_recta():
    guardado = datos.load(recorridos.DESTINO)
    puestos = guardado["puestos"]
    bloques = {
        e["id"]: e["canonical_id"]
        for e in recorridos.distribucion_elegida.cargar()["layout"]["elementos"]
    }
    (op10,) = {bloques[p["bloque"]] for p in puestos if p["recurso"] == "recepcion_ciguenal"}
    assert op10 == "OP-10"
    sitios = np.array([(p["x_m"], p["y_m"]) for p in puestos])
    recta = np.linalg.norm(sitios[:, None] - sitios, axis=2)
    metros = np.array([f.split() for f in guardado["distancias_m"]], dtype=float)
    assert (metros >= recta - 0.01).all()
