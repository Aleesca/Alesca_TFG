from collections import Counter

import pytest

import comprobar_mandos_u45 as mandos
import cubrir_huecos_relevistas_u45 as huecos
import dimensionar_relevistas_u45 as rel


@pytest.fixture(scope="module")
def caso():
    return rel.calcular()


@pytest.fixture
def pocas_replicas(monkeypatch):
    monkeypatch.setattr(rel, "REPLICAS", 10)


def _final(r, n):
    return r["grupos"][n].get("con_cruces", r["grupos"][n]["con_reserva_titulares"])["turnos_con_hueco_pct"]


def test_personas_adicionales_reducen_los_huecos_de_relevista(caso, pocas_replicas):
    base = rel.bajas_relevistas(caso)
    con = rel.bajas_relevistas(caso, extra={"culata_lavado": 6})
    assert _final(con, "culata_lavado") < _final(base, "culata_lavado") / 2


def test_las_habilitaciones_cruzadas_solo_cubren_a_los_grupos_contiguos(caso, pocas_replicas):
    extra = dict.fromkeys(caso["grupos"], 3)
    sin = rel.bajas_relevistas(caso, extra=extra)
    con = rel.bajas_relevistas(caso, extra=extra, cruces=huecos.cruces(8))
    contiguos = {n for par in huecos.PARES for n in par}
    assert sum(_final(con, n) < _final(sin, n) for n in contiguos) >= 3
    assert all(_final(con, n) == _final(sin, n) for n in caso["grupos"] if n not in contiguos)
    assert con["grupos"]["culata_lavado"]["cubiertos_por_cruces_ano_media"] > 0


def test_el_ensayo_conjunto_observa_cada_turno_y_reporta_las_cesiones(caso, pocas_replicas):
    vistos = Counter()
    r = rel.bajas_relevistas(caso, observador=lambda dia, turno, *_: vistos.update([(dia, turno)]))
    assert set(vistos.values()) == {rel.REPLICAS}
    assert len(vistos) == 705
    t = r["totales"]
    assert t["cesion_con_hueco_en_grupo_implicado_pct"] <= t["turnos_con_cesion_pct"]
    assert t["sin_admision_o_hueco_pct"] >= max(t["sin_admision_pct"], t["turnos_con_hueco_algun_grupo_pct"])


def test_las_habilitaciones_efectivas_no_superan_la_nomina_del_grupo_de_origen(caso):
    grupos = caso["grupos"]
    nomina = {n: g["nomina_reserva_ausencias"]["personas_nomina"] for n, g in grupos.items()}
    grande = huecos.habilitaciones_efectivas(10**6, {})
    assert grande == sum(nomina[o] for a, b in huecos.PARES for o in (a, b))
    assert huecos.habilitaciones_efectivas(8, {}) < 2 * len(huecos.PARES) * 8
    assert huecos.habilitaciones_efectivas(0, {}) == 0
    assert huecos.habilitaciones_efectivas(10**6, {"tapa": 2}) == grande + 2


def test_las_habilitaciones_se_cuentan_por_sentido_y_par():
    assert len(huecos.cruces(4)) == 2 * len(huecos.PARES)
    assert set(huecos.cruces(4).values()) == {4}
    assert huecos.cruces(0) == {}


def test_la_reserva_de_mandos_cubre_primero_un_puesto_de_cada_pareja_caida_entera():
    abajo = mandos.parejas_con_baja(["rel_m_0", "rel_m_1", "rel_m_2"], huecos=1)
    assert abajo[0] == 0 and abajo[1] == 1
    # Dos parejas caídas enteras y dos reservas: ninguna pareja queda sin mandos.
    assert mandos.parejas_con_baja([f"rel_m_{i}" for i in range(4)], huecos=2) == {0: 1, 1: 1}
    assert mandos.parejas_con_baja(["rel_m_0", "rel_m_1"], huecos=2) == {0: 2}


@pytest.mark.parametrize("puestos", [6, 10])
def test_los_mandos_cargan_con_todos_los_subordinados_y_con_bajas_nadie_pasa_del_nominal(puestos, caso):
    relevistas = {n: g["relevistas_por_turno"] for n, g in caso["grupos"].items()}
    ceros = dict.fromkeys(relevistas, 0)
    nominal = mandos.a_cargo(puestos, {"bajas_con_polivalencia": {}}, ceros, relevistas)
    assert sum(nominal) == 109
    con_bajas = mandos.a_cargo(
        puestos, {"bajas_con_polivalencia": {"CUL": 3, "TAP": 1}}, {**ceros, "tapa": 1}, relevistas
    )
    assert sum(con_bajas) == 109 - 5 and all(a <= b for a, b in zip(con_bajas, nominal, strict=True))


def test_el_riesgo_directo_del_ensayo_coincide_con_el_cuadrante_de_titulares_que_ancla_el_objetivo():
    guardado = huecos.datos.load(
        huecos.cuad.DESTINO,
        pointer="/absentismo_y_polivalencia/cov4/cuadrante_absentismo_con_reserva/con_matriz_minima_polivalencia/turnos_riesgo_directos_pct",
    )
    assert huecos._riesgo_directo((0, ())) == pytest.approx(guardado, abs=0.01)
    assert 0 < huecos.OBJETIVO_PCT - guardado < 1
