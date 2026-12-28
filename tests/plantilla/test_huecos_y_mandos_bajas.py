import pytest

import comprobar_mandos as mandos
import cubrir_huecos_relevistas as huecos
import dimensionar_relevistas as rel


@pytest.fixture(scope="module")
def caso():
    return rel.calcular()


@pytest.fixture
def pocas_replicas(monkeypatch):
    monkeypatch.setattr(rel, "REPLICAS", 10)


def _final(r, n):
    return r["grupos"][n].get("con_cruces", r["grupos"][n]["con_reserva_titulares"])[
        "turnos_con_hueco_pct"
    ]


def test_las_habilitaciones_cruzadas_solo_cubren_a_los_grupos_contiguos(caso, pocas_replicas):
    extra = dict.fromkeys(caso["grupos"], 3)
    sin = rel.bajas_relevistas(caso, extra=extra)
    con = rel.bajas_relevistas(caso, extra=extra, cruces=huecos.cruces(8))
    contiguos = {n for par in huecos.PARES for n in par}
    assert sum(_final(con, n) < _final(sin, n) for n in contiguos) >= 3
    assert all(_final(con, n) == _final(sin, n) for n in caso["grupos"] if n not in contiguos)


def test_la_reserva_de_mandos_cubre_primero_un_puesto_de_cada_pareja_caida_entera():
    abajo = mandos.parejas_con_baja(["rel_m_0", "rel_m_1", "rel_m_2"], huecos=1)
    assert abajo[0] == 0 and abajo[1] == 1
    # Dos parejas caídas enteras y dos reservas: ninguna pareja queda sin mandos.
    assert mandos.parejas_con_baja([f"rel_m_{i}" for i in range(4)], huecos=2) == {0: 1, 1: 1}
    assert mandos.parejas_con_baja(["rel_m_0", "rel_m_1"], huecos=2) == {0: 2}


@pytest.mark.parametrize("puestos", [6, 10])
def test_los_mandos_cargan_con_todos_los_subordinados_y_con_bajas_nadie_pasa_del_nominal(
    puestos, caso
):
    relevistas = {n: g["relevistas_por_turno"] for n, g in caso["grupos"].items()}
    ceros = dict.fromkeys(relevistas, 0)
    nominal = mandos.a_cargo(puestos, {"bajas_con_polivalencia": {}}, ceros, relevistas)
    assert sum(nominal) == 110
    con_bajas = mandos.a_cargo(
        puestos, {"bajas_con_polivalencia": {"CUL": 3, "TAP": 1}}, {**ceros, "tapa": 1}, relevistas
    )
    assert sum(con_bajas) == 110 - 5 and all(
        a <= b for a, b in zip(con_bajas, nominal, strict=True)
    )
