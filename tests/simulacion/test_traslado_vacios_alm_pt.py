import numpy as np
import pytest

import almacen_datos as datos
import colas_almacen as colas
import comprobar_reposicion as repo
import evaluar_traslado_vacios_alm_pt as traslado

DIAS = 30
NIVELES = {"culata": 229, "tapa": 216, "cigüeñal": 216}
CORTE = traslado.corte(5 * repo.MIN_DIA)


@pytest.fixture(scope="module")
def entregas():
    return {
        f: np.array(
            [
                (d * repo.MIN_DIA + v.cita, 55.0)
                for d in range(DIAS)
                for v in repo.muelles.citas_dia()
                if v.flujo == "IN" and v.familia == f
            ]
        )
        for f in repo.COLAS
    }


@pytest.fixture(scope="module")
def cola():
    serie = np.zeros(DIAS * 24, dtype=int)
    serie[80:130] = 60 * repo.PIEZAS
    return {"culata": np.zeros_like(serie), "tapa": serie, "cigüeñal": np.zeros_like(serie)}


@pytest.fixture(scope="module")
def almacenes():
    return datos.load(traslado.servicio.INTRA, pointer="/desglose_cargas_y_flujos/almacenes_5n")


def _puertas(entregas, cola, adicional=0):
    niveles = traslado.con_adicional(NIVELES, adicional)
    bases = traslado._balances(entregas, cola, niveles)
    return bases, repo.preparar_puertas(bases, niveles)


@pytest.mark.parametrize("modo", traslado.MODOS)
def test_un_adicional_comun_sube_el_saldo_en_lo_mismo(entregas, cola, modo):
    """La búsqueda del mínimo barre una vez y supone este desplazamiento."""
    base, subido = (
        traslado.MODOS[modo](_puertas(entregas, cola, k)[1], [CORTE])["liberados_min"]
        for k in (0, 40)
    )
    assert min(base) < 0
    assert [b + 40 for b in base] == subido


def test_con_envios_firmes_no_se_recupera_antes_que_reponiendo(entregas, cola):
    puertas = _puertas(entregas, cola)[1]
    libre = repo.cancelar(puertas, [CORTE])["liberados_min"]
    firme = repo.cancelar(puertas, [CORTE], firme_h=traslado.FIRME_H)["liberados_min"]
    assert all(b <= a for a, b in zip(libre, firme, strict=True))


def test_la_ocupacion_del_corte_retenido_usa_las_mismas_descargas_que_el_barrido(entregas, cola):
    bases, puertas = _puertas(entregas, cola)
    retenidas = traslado.entregas_retenidas(entregas, bases, puertas, [CORTE])
    balances = traslado._balances(retenidas, cola, NIVELES)
    assert [int(b["liberados"].min()) for b in balances.values()] == repo.retener(puertas, [CORTE])[
        "liberados_min"
    ]


def test_ningun_corte_cruza_el_cierre_de_agosto():
    cierre, dura = traslado.CIERRE_MIN, traslado.CORTE_H * 60
    inicios = traslado.inicios_corte(cierre + 2 * dura)
    assert {cierre - dura, cierre, cierre + dura} <= set(inicios)
    assert not any(i < cierre < i + dura for i in inicios)


def test_bastidores_necesarios_es_el_minimo_de_los_dos_cortes():
    assert traslado.bastidores_necesarios([-10, -4]) == 10
    margen = 3 * traslado.HORAS_BASTIDOR
    k = traslado.bastidores_necesarios([-10, -10], margen)
    # Con 9 quedan 2 bastidores de déficit en total; con 8 quedarían 4 y no caben en el margen de 3.
    assert k == 9


def test_inmovilizado_por_bastidor():
    precios = {"culata": 151.43, "tapa": 44.51, "cigüeñal": 131.63}
    assert traslado.inmovilizado(1, precios)["total_eur"] == pytest.approx(3930.84)
    por_familia = traslado.inmovilizado({"culata": 0, "tapa": 2, "cigüeñal": 1}, precios)
    assert por_familia["total_eur"] == pytest.approx(12 * (2 * 44.51 + 131.63))


def test_solo_se_mueven_los_vacios_del_cliente(almacenes):
    antes, despues = (
        traslado.flujos(almacenes, trasladar=t, vacios_preforma=False) for t in (False, True)
    )
    ciclos = {
        n: {z: sum(f[1] for f in filas) for z, filas in zonas.items()}
        for n, zonas in (("antes", antes), ("despues", despues))
    }
    movidos = almacenes["alm_ent"]["ciclos_retornables_ano"]
    assert ciclos["antes"]["ent"] - ciclos["despues"]["ent"] == movidos
    assert ciclos["despues"]["pt"] - ciclos["antes"]["pt"] == movidos
    assert all(corriente.startswith("preformas") for corriente, *_ in despues["ent"])


def test_sin_traslado_las_entradas_son_las_del_des_de_colas(almacenes):
    base = colas.entradas()
    propias = traslado.entradas_colas(
        base, traslado.flujos(almacenes, trasladar=False, vacios_preforma=False)
    )
    assert propias["viajes"] == base["viajes"]
    for z in colas.ZONAS:
        assert propias["mezcla"][z] == pytest.approx(base["mezcla"][z], abs=0.01)


def test_tras_el_traslado_cumple_1_3_y_no_2_2(almacenes):
    e = traslado.entradas_colas(
        colas.entradas(), traslado.flujos(almacenes, trasladar=True, vacios_preforma=False)
    )
    dos, uno = (traslado.simular_colas(e, "gauss", 1.0, c) for c in ("2+2", "1+3"))
    assert dos["ocupacion_sobre_capacidad_pct"]["pt"] > 100 * e["umbral"]
    assert uno["cumple_umbral"]


def test_trayectorias_incluye_la_semilla_de_mayor_cola_simultanea():
    casos = traslado.trayectorias()
    refs = [
        c
        for c in datos.load(repo.CIERRE, pointer="/casos").values()
        if c["caso"].get("ensayo") == "referencia" and c.get("cola_horaria_piezas")
    ]
    peor_cola = max(refs, key=lambda c: c["espera_alm_ent_simultanea_max"])
    assert str(peor_cola["caso"]["semilla"]) in casos


def test_niveles_y_huecos_usa_los_huecos_netos_vigentes_tras_traslado():
    _, huecos, _ = repo.niveles_y_huecos(repo.continua.DESTINO)
    assert huecos == datos.load(repo.continua.DESTINO, pointer="/alm_ent/huecos_netos")
