"""Conservación de bastidores y piezas en la jornada reconstruida, también con averías y pedidos aplazados."""

from collections import Counter

import pytest

import exportar_turno as exportar
import jornada_logistica as logistica
import recorridos_camion as recorridos
from simulador import motor, planta


@pytest.fixture(scope="module")
def dura():
    return {k: r["poses"][-1][0] for k, r in recorridos.exportar().items()}


def reconstruir(dura, fallo=None, **opciones):
    """Segundo día productivo, que empieza con un camión en el recinto."""
    elegida = planta.entradas()
    ventana = exportar.jornada(1, elegida[2])
    res = exportar.simular(fallo, ventana, elegida)
    fin = ventana.fin_s + exportar.MARGEN_S
    entradas = exportar.entradas_logistica(res, elegida[2])
    historia = logistica.Jornada(*entradas, fin, **opciones).correr()
    return ventana, historia, logistica.tablas(historia, ventana.inicio_s, ventana.fin_s, dura)


@pytest.fixture(scope="module")
def normal(dura):
    return reconstruir(dura)


@pytest.fixture(scope="module")
def con_averias(dura):
    fallo = motor.FalloExplicito("centro_tapa", 1, 100_000, 4 * 3600)
    return reconstruir(dura, fallo, escenario=logistica.muelles.ESCENARIOS[2])


def recinto(sitio):
    return sitio.split("/")[0].split("-")[0]


def comprobar(ventana, tablas):
    """Reproduce los cambios y exige un sitio por bastidor, uno por hueco y saldos que cuadran."""
    familias = [(circuito, familia) for _, circuito, familia in tablas["bastidores"]]
    ahora = [tuple(e) for e in tablas["apertura"]]
    huecos = logistica.geometria.huecos() | logistica.geometria.suelo()
    ocupa = {}
    for k, (sitio, *_) in enumerate(ahora):
        if sitio in huecos:
            assert sitio not in ocupa
            ocupa[sitio] = k

    def saldo():
        cuenta = Counter()
        for clave, (sitio, piezas, estado) in zip(familias, ahora, strict=True):
            cuenta[(*clave, recinto(sitio), estado, "bastidores")] += 1
            cuenta[(*clave, recinto(sitio), estado, "piezas")] += piezas
        return cuenta

    apertura, neto = saldo(), Counter()
    antes_s = ventana.inicio_s
    for t, k, sitio, piezas, estado in tablas["cambios"]:
        assert antes_s <= t < ventana.fin_s
        antes_s = t
        assert 0 <= piezas <= logistica.PIEZAS
        previo = ahora[k]
        if previo[0] != sitio:
            if previo[0] in huecos:
                assert ocupa.pop(previo[0]) == k
            if sitio in huecos:
                assert sitio not in ocupa
                ocupa[sitio] = k
        for signo, (donde, n, como) in ((-1, previo), (1, (sitio, piezas, estado))):
            neto[(*familias[k], recinto(donde), como, "bastidores")] += signo
            neto[(*familias[k], recinto(donde), como, "piezas")] += signo * n
        ahora[k] = (sitio, piezas, estado)
    cierre = saldo()
    for clave in apertura.keys() | cierre.keys() | neto.keys():
        assert apertura[clave] + neto[clave] == cierre[clave] >= 0
    return ahora


@pytest.mark.parametrize("caso", ["normal", "con_averias"])
def test_se_conservan_bastidores_y_piezas(caso, request):
    ventana, historia, tablas = request.getfixturevalue(caso)
    comprobar(ventana, tablas)
    # Un bastidor no se toma antes de que lo deje el movimiento anterior, ni una carretilla lleva dos.
    for campo in (0, slice(5, 7)):
        libre = {}
        for m in sorted(historia.movimientos, key=lambda m: m[1]):
            clave = m[campo] if campo == 0 else tuple(m[campo])
            if m[5] in ("mision", "agv") and campo != 0:
                continue
            assert m[1] >= libre.get(clave, 0) - 1e-6
            libre[clave] = m[2]


def test_cada_mision_mueve_un_bastidor_a_su_hora(normal):
    ventana, historia, _ = normal
    dentro = [m for m in historia.movimientos if m[5] == "mision" and m[1] >= ventana.inicio_s]
    assert len({m[8] for m in dentro}) == len(dentro)
    assert {m[8] for m in dentro} <= {str(i) for i in historia.vias}
    # Fuera de los avisos, ninguna misión de la ventana se queda sin bastidor ni sin hueco.
    assert not [a for a in historia.avisos if a[0] > ventana.inicio_s and a[1] != "transferencia"]


def test_la_carga_de_cada_camion_es_la_de_sus_movimientos(con_averias):
    _, historia, tablas = con_averias
    for c in tablas["camiones"]:
        baja = [m for m in historia.movimientos if m[3].startswith(f"CAMION/{c['id']}/")]
        sube = [m for m in historia.movimientos if m[4].startswith(f"CAMION/{c['id']}/")]
        assert (len(baja), len(sube)) == (c["trae"], c["lleva"])
        assert {historia.bastidores[m[0]].familia for m in baja + sube} == {c["familia"]}
        manipula = next(f for f in c["fases"] if f["nombre"] == "manipulacion")
        assert all(
            manipula["inicio_s"] <= m[1] < m[2] <= manipula["fin_s"] + 1e-6 for m in baja + sube
        )


def test_apertura_con_carga_en_transito(normal, dura):
    ventana, historia, tablas = normal
    # La apertura se lleva a mitad de un traslado, sin depender de que uno cruce la medianoche.
    traslado = next(m for m in historia.movimientos if m[1] > ventana.inicio_s)
    inicio_s = (traslado[1] + traslado[2]) / 2
    apertura = logistica.tablas(historia, inicio_s, ventana.fin_s, dura)["apertura"]
    for m in historia.movimientos:
        if m[1] < inicio_s < m[2]:
            assert apertura[m[0]][0] == f"{m[5]}/{m[6]}"
    assert any(c["fases"][0]["inicio_s"] < ventana.inicio_s for c in tablas["camiones"])


def test_sin_terminado_se_aplaza_el_pedido(dura):
    preformas = 150
    vacio = {f: (preformas, 0, 201) for f in logistica.FAMILIAS}
    ventana, historia, tablas = reconstruir(dura, existencias=vacio)
    comprobar(ventana, tablas)
    primero = next(a for a in historia.avisos if a[1] == "aplazado")
    visita = next(v for v in historia.visitas.values() if v.id == primero[3])
    assert visita.camion.flujo == "OUT" and visita.servidos < visita.lleva
    # Lo que se baja tarde vuelve al almacén, y el conductor que espera sigue sacando los vacíos del retorno.
    assert not [m for m in historia.movimientos if m[8] == visita.id and m[1] > primero[0]]
    assert [m for m in historia.movimientos if m[8] == "S-02" and m[1] > primero[0]]


@pytest.mark.parametrize("caso", ["normal", "con_averias"])
def test_sector_de_cada_bastidor(caso, request):
    _, historia, tablas = request.getfixturevalue(caso)
    assert not historia.sin_hueco
    estados = set()
    for k, sitio, _, estado in [
        *((k, *fila) for k, fila in enumerate(tablas["apertura"])),
        *(fila[1:] for fila in tablas["cambios"]),
    ]:
        if sitio not in tablas["sectores"]:
            continue
        sector = tablas["sectores"][sitio]
        _, circuito, familia = tablas["bastidores"][k]
        assert sitio.startswith("ENT/" if circuito == "preforma" else "PT/")
        if estado == "no_apto":
            assert sector == familia + "-Q"
        elif estado == "vacio" and circuito == "terminado":
            assert sector == familia + "-V"
        else:
            assert sector in (familia, "comun")
        estados.add(estado)
    assert {"libre", "vacio", "retenido", "no_apto"} <= estados


def test_cuarentena_saturada_bloquea_y_avisa_una_vez(normal, monkeypatch):
    _, j, _ = normal
    sitio = j.interfaz["PT", "taller"][0]
    b = logistica.Bastidor(-1, "T-CUL-Q", "terminado", "CUL", sitio, logistica.PIEZAS, "no_apto")
    tarea = logistica.Tarea("guardar", j.t, b.familia, b)
    monkeypatch.setitem(j.libres, ("PT", "CUL-Q"), [])
    monkeypatch.setattr(j, "avisos", [])
    monkeypatch.setattr(j, "sin_hueco", set())
    for _ in range(2):
        assert not j._empezar("PT", 1, tarea)
    assert j.avisos == [(j.t, "espacio", b.familia, b.id)]
