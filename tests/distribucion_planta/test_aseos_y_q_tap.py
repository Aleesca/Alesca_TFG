"""Rutas a los núcleos de aseos de taller y retirada de bastidores en Q-TAP (U-45)."""

from itertools import pairwise

import pytest

import almacen_datos as datos
import calcular_encaje_comercial as comercial
import calcular_encaje_espacial_iu as iu


@pytest.fixture(scope="module")
def layout_u45():
    base = datos.load(
        comercial.ROOT / comercial.ENCAJE, pointer="/solucion_cul01_dedicado_45"
    )
    return comercial.build_layout_U45_com(base["layouts"]["I-45"])


def _cruza(p, q, bloque) -> bool:
    """Indica si un tramo ortogonal entra en el interior de un bloque."""
    x0, x1 = sorted((p[0], q[0]))
    y0, y1 = sorted((p[1], q[1]))
    return (
        x1 > bloque["x_m"] + 0.01
        and x0 < bloque["x_m"] + bloque["ancho_m"] - 0.01
        and y1 > bloque["y_m"] + 0.01
        and y0 < bloque["y_m"] + bloque["alto_m"] - 0.01
    )


def test_todos_los_puestos_llegan_en_90_s_sin_atravesar_bloques(layout_u45):
    aseos = comercial.evaluar_aseos_taller(layout_u45)
    nucleos = [
        comercial.bloque_aseo_taller(n["id"], n)
        | {"ancho_m": n["ancho_m"], "alto_m": n["alto_m"]}
        for n in aseos["nucleos"]
    ]
    bloques = [
        e for e in [*layout_u45["elementos"], *nucleos] if e["categoria"] != "aisle"
    ]
    for ruta in aseos["rutas"]:
        assert ruta["despues"]["metros"] <= ruta["antes"]["metros"]
        assert ruta["despues"]["ida_s"] <= comercial.OBJETIVO_IDA_ASEO_S, ruta["origen"]
        for camino in (ruta["antes"], ruta["despues"]):
            for p, q in pairwise(camino["trazado_m"]):
                assert not [b["id"] for b in bloques if _cruza(p, q, b)], ruta["origen"]


def test_q_tap_retira_seis_bastidores_y_detecta_un_frente_tapado(layout_u45):
    q_tap = comercial.ubicar_bastidores_q_tap(layout_u45)
    assert q_tap["capacidad_piezas"] >= max(q_tap["picos_piezas"].values())
    obstaculo = iu._block("OBSTACULO", "support", 99.8, 6.0, 0.2, 1.0, "none")
    tapado = dict(layout_u45, elementos=[*layout_u45["elementos"], obstaculo])
    with pytest.raises(ValueError, match="sin retirada libre"):
        comercial.ubicar_bastidores_q_tap(tapado)
