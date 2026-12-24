import random
from collections import defaultdict
from itertools import pairwise

import pytest

import dimensionar_relevistas as rel


def test_capacidad_de_cada_esquema_con_el_desfase_de_relevistas():
    assert rel.capacidad(rel.PAUSAS) == 3
    assert rel.capacidad(rel.ALTERNATIVA) == 4
    assert rel.duracion(4, rel.PAUSAS) > rel.libre()


@pytest.mark.parametrize("pausas", [rel.PAUSAS, rel.ALTERNATIVA])
def test_secuencia_sin_solapes_con_pausas_integras_dentro_de_las_franjas(pausas):
    sec = rel.secuencia(43, pausas)
    ocupado = defaultdict(list)
    for fila in sec["titulares"]:
        assert [r["pausa_titular"][1] - r["pausa_titular"][0] for r in fila["rondas"]] == list(pausas)
        for ronda in fila["rondas"]:
            fases = list(ronda.values())
            assert all(a[1] == b[0] for a, b in pairwise(fases))
            ocupado[fila["relevista"]].append((fases[0][0], fases[-1][1]))
            assert rel.FRANJA_SIN_PAUSA <= ronda["pausa_titular"][0]
            assert ronda["pausa_titular"][1] <= rel.TURNO - rel.FRANJA_SIN_PAUSA
    for numero, propias in enumerate(sec["relevistas"], 1):
        assert [p["pausa"][1] - p["pausa"][0] for p in propias] == list(pausas)
        ocupado[numero] += [(p["ida"][0], p["vuelta"][1]) for p in propias]
    assert len(ocupado) == -(-43 // rel.capacidad(pausas))
    for numero, intervalos in ocupado.items():
        intervalos.sort()
        assert all(a[1] <= b[0] for a, b in pairwise(intervalos))
        # Franja propia del relevista (40 min libres de pausa en sus extremos) y reparto de la holgura.
        inicio, fin = rel.ventana(numero - 1)
        assert intervalos[0][0] == inicio
        assert fin - len(pausas) * len(sec["titulares"]) <= intervalos[-1][1] <= fin


def test_el_relevista_con_menos_titulares_reparte_sus_rondas_por_toda_la_franja():
    ultimo = rel.secuencia(43)["titulares"][-1]
    assert rel.intervalos_titular(ultimo)[1] <= 190


def test_separacion_y_polivalencia_conservan_todos_los_puestos():
    a = rel.calcular()
    b = rel.calcular(compartir=True)
    puestos = a["hipotesis"]["puestos_directos"] + a["hipotesis"]["puestos_indirectos_cov4"]
    for caso in (a, b):
        assert sum(g["titulares_por_turno"] for g in caso["grupos"].values()) == puestos
        for g in caso["grupos"].values():
            assert (
                g["cuadrante_adicional"]["reserva_ausencias"]["turnos_incompletos"] == 0
            )
            assert (
                g["cuadrante_adicional"]["reserva_ausencias"]["personas_fuera_limites"]
                == 0
            )


def test_la_reserva_de_titulares_solo_reduce_los_huecos_de_relevista():
    bajas = rel.bajas_relevistas(rel.calcular())["grupos"]
    for g in bajas.values():
        assert (
            g["con_reserva_titulares"]["turnos_con_hueco_pct"]
            <= g["solo_grupo"]["turnos_con_hueco_pct"]
        )
    assert sum(g["cubiertos_por_reserva_titulares_ano_media"] for g in bajas.values()) > 0


def test_el_relevo_de_almacen_se_comparte_con_dos_relevistas_y_no_con_uno():
    r = rel.relevo_almacenes()
    assert not r["relevista_unico_para_cuatro"]["cabe"]
    compartido = r["compartido"]["almacen_ent_pt"]
    assert compartido["recorridos"]["cabe"]
    assert compartido["recorridos"]["recorrido_max_s"] < compartido["recorridos"]["reservado_min_s"]
    assert compartido["relevistas_por_turno"] == sum(
        z["relevistas_por_turno"] for k, z in r["independientes"].items() if k != "nomina_relevistas_total"
    )
    assert r["compartido"]["nomina_relevistas_total"] < r["independientes"]["nomina_relevistas_total"]


def test_varias_reservas_libres_de_titulares_cubren_varias_bajas_de_relevista_el_mismo_dia():
    falta = [1, 1, 0]
    libres = [("rol", "p1", 0, 2), ("rol", "p2", 0, 2), ("otro", "p3", 0, 2)]
    grupo = {"rol": "rol", "requeridas": frozenset()}

    def cubrir(persona, primero, ultimo, huecos):
        posibles = [i for i in range(primero, ultimo + 1) if huecos(i)]
        return max(posibles, key=huecos) if posibles else False

    habilidades = {p: frozenset() for p in ("p1", "p2", "p3")}
    assert rel.cubrir_con_libres(libres, grupo, falta, cubrir, habilidades) == 2
    assert falta == [0, 0, 0] and libres == [("otro", "p3", 0, 2)]


@pytest.mark.parametrize(
    ("bajas", "ausencia", "quedan", "pausas"),
    [
        # Por debajo de la tolerancia nadie deja los relevos.
        ({"CIG_OP70_80": 1}, 0, {"CIG_OP70_80": 1}, {}),
        # Zona vacía: entra su único relevista y nadie le releva en la pausa.
        ({"CIG_OP70_80": 2, "CUL": 3}, 0, {"CIG_OP70_80": 1, "CUL": 3}, {"CIG_OP70_80": 1}),
        # El relevista común atiende antes a la zona que se quedaría sin nadie.
        (
            {"CIG_OP90_100": 1, "CIG_OP30_50": 1},
            0,
            {"CIG_OP90_100": 1},
            {"CIG_OP90_100": 1, "CIG_OP30_50": 1},
        ),
        # El relevista que queda da la pausa a tres de los cuatro presentes.
        ({"CIG_OP20_60_110": 1}, 0, {}, {"CIG_OP20_60_110": 1}),
        ({"CIG_OP70_80": 2}, 1, {"CIG_OP70_80": 2}, {}),
    ],
)
def test_los_relevistas_presentes_ocupan_lo_que_la_zona_no_aguanta(bajas, ausencia, quedan, pausas):
    tolerancia = dict.fromkeys(rel.diseno.ZONAS_CIG, 0) | {"CIG_OP70_80": 1}
    turno = {"bajas_con_polivalencia": bajas}
    (cubierto,) = rel.cubrir_puestos_ciguenal([turno], tolerancia, ausencia, random.Random(1))
    assert cubierto["bajas_con_polivalencia"] == quedan
    assert cubierto["pausas_sin_relevo"] == pausas
