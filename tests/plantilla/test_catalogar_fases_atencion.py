"""El catalogo debe detectar ciclos alterados y doble imputacion."""

import pytest

from catalogar_fases_atencion import calcular, validar


def test_rechaza_fase_que_desajusta_el_ciclo():
    catalogo = calcular()
    operacion = next(
        op
        for op in catalogo["operaciones"]
        if op["operacion"] == "TAP-01" and op["escenario"] == "E1"
    )
    operacion["fases"][0]["duracion_s"] += 0.01
    with pytest.raises(ValueError, match="no concilian el ciclo"):
        validar(catalogo)


def test_rechaza_imputacion_duplicada_en_laboratorio():
    catalogo = calcular()
    auditoria = next(
        a
        for a in catalogo["laboratorio_compartido"]["auditorias"]
        if a["carga_equipo_h_anuales"] is not None
    )
    auditoria["estado_imputacion"] = "pendiente_de_reparto"
    with pytest.raises(ValueError, match="duplicaría un ciclo"):
        validar(catalogo)
