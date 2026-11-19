"""Comprueba la conciliación del catálogo con las rutas y los lotes físicos."""

import math
from collections import Counter, defaultdict

import pytest

import almacen_datos as datos
from catalogar_fases_atencion import ABS_TOL_S, DESTINO, calcular, validar
from simulacion_determinista.simulacion_determinista import construir_referencia


def test_catalogo_concilia_con_ciclos_y_preparaciones_del_motor():
    catalogo = calcular()
    assert datos.load(DESTINO) == catalogo
    referencia = construir_referencia()
    fases = defaultdict(list)
    operaciones = [op for op in catalogo["operaciones"] if op["escenario"] != "E1"]
    assert Counter(op["familia"] for op in operaciones) == {
        "CUL": 10,
        "TAP": 5,
        "CIG": 14,
    }
    for op in operaciones:
        fases[op["suboperacion_motor"]].extend(op["fases"])
    residuos = {
        op["suboperacion_motor"]: op.get("residuo_redondeo_s", 0) for op in operaciones
    }
    grupos = catalogo["preparaciones"]
    assert Counter(grupo["familia"] for grupo in grupos) == {
        "CUL": 7,
        "TAP": 5,
        "CIG": 12,
    }
    for familia, ruta in referencia["rutas"].items():
        for paso in ruta:
            for sub in paso.suboperaciones:
                total = math.fsum(tramo["duracion_s"] for tramo in fases[sub.id])
                assert math.isclose(
                    total + residuos[sub.id],
                    sub.proceso_s,
                    rel_tol=0,
                    abs_tol=ABS_TOL_S,
                )
        tiempo_catalogo = math.fsum(
            grupo["preparacion_s_lote"] / grupo["piezas_base"]
            for grupo in grupos
            if grupo["familia"] == familia
        )
        tiempo_motor = math.fsum(
            sub.preparacion_s / sub.lote_preparacion
            for paso in ruta
            for sub in paso.suboperaciones
        )
        assert math.isclose(tiempo_catalogo, tiempo_motor, rel_tol=0, abs_tol=ABS_TOL_S)

    for sub in ("CUL-01.2+CUL-01.3+CUL-01.4", "CUL-01.5G+CUL-01.5C"):
        ultima = max(fases[sub], key=lambda tramo: tramo["orden_en_suboperacion"])
        assert ultima["nombre"] == "desamarre_y_descarga"


def test_los_dos_escenarios_tap01_conservan_su_propio_ciclo_y_atencion():
    catalogo = calcular()
    tap01 = {
        op["escenario"]: op
        for op in catalogo["operaciones"]
        if op["operacion"] == "TAP-01"
    }
    assert catalogo["escenario_activo_tap01"] == "E0"
    assert (
        catalogo["escenario_alternativo_tap01"]["estado"] == "condicionado_sin_activar"
    )
    assert set(tap01) == {"E0", "E1"}
    for escenario, ciclo, manual in (
        ("E0", 442.0718052737101, 324),
        ("E1", 310.0718052737101, 144),
    ):
        op = tap01[escenario]
        assert op["ciclo_objetivo_s"] == pytest.approx(ciclo, rel=0, abs=ABS_TOL_S)
        assert op["atencion_publicada_s_pieza"] == manual
        assert op["residuo_redondeo_s"] > ABS_TOL_S
    assert [
        tramo["duracion_s"]
        for tramo in tap01["E1"]["fases"]
        if tramo["nombre"].startswith("ATC_")
    ] == [12] * 4

    tap01["E1"]["fases"][0]["duracion_s"] += 0.01
    with pytest.raises(ValueError, match="no concilian el ciclo"):
        validar(catalogo)
