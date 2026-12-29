"""Los sitios caben en la implantación y los camiones siguen las maniobras del plano de I-12."""

import math

import pytest
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import almacen_datos as datos
import geometria_logistica as geometria
import recorridos_camion as recorridos


@pytest.fixture(scope="module")
def rutas():
    return recorridos.calcular()


def _barrido(filas):
    return unary_union([c for f in filas[::3] for c in recorridos.cuerpos(f)])


def test_huecos_caben_en_su_almacen_sin_pisarse():
    programa = datos.load(geometria.ENCAJE, pointer="/programa_comercial")
    huecos = geometria.huecos()
    ancho, fondo = geometria.BASTIDOR_M
    for nombre, a in geometria.almacenes().items():
        propios = [p for clave, p in huecos.items() if clave.startswith(nombre + "/")]
        assert len(propios) == programa[f"alm_{nombre.lower()}"]["capacidad_bastidores"]
        assert len({p[:3] for p in propios}) == len(propios)
        recinto = box(a["x_m"], a["y_m"], a["x_m"] + a["ancho_m"], a["y_m"] + a["alto_m"])
        planta = [
            box(x - ancho / 2, y - fondo / 2, x + ancho / 2, y + fondo / 2)
            for x, y, z, _ in propios
            if not z
        ]
        assert all(recinto.contains(p) for p in planta)
        assert unary_union(planta).area == pytest.approx(len(planta) * ancho * fondo)
    assert all(h in huecos for grupo in geometria.transferencias().values() for h in grupo)


def test_plazas_de_aparcamiento_no_se_pisan():
    plazas = geometria.aparcamiento()
    trazadas = datos.load(geometria.APARCAMIENTO, pointer="/geometria_en_plano_banda_sur")
    assert len(plazas) == trazadas["plazas_totales_trazadas"]
    cajas = [box(x - w / 2, y - 2.5, x + w / 2, y + 2.5) for x, y, w, _ in plazas]
    assert unary_union(cajas).area == pytest.approx(sum(c.area for c in cajas))


def test_maniobras_reproducen_los_barridos_del_plano(rutas):
    plano = {k: Polygon(v) for k, v in recorridos.patio()["barridos"].items()}
    for nombre in (k for k in plano if k.startswith(("retroceso", "salida"))):
        tipo, puerta = nombre.split("/")
        if tipo == "retroceso":
            filas = [f for f in rutas[f"directo/{puerta}"] if f[5] < 0]
        else:
            metros = sum(m for m, _ in recorridos.MANIOBRAS[f"salida/{puerta[-1]}"])
            filas = rutas[nombre][: round(metros / recorridos.PASO_M) + 1]
        diferencia = _barrido(filas).symmetric_difference(plano[nombre]).area
        assert diferencia < 0.06 * plano[nombre].area, nombre


def test_recorridos_libran_la_nave_y_los_camiones_parados(rutas):
    nave = box(0, 0, *geometria.calcular()["nave_m"])
    ocupado = {
        str(k): unary_union(recorridos.cuerpos(rutas[f"espera/{k}"][-1])) for k in (1, 2, 3, 4)
    }
    media = recorridos.ANCHO / 2
    for puerta, y in geometria.puertas().items():
        ocupado[puerta] = box(-recorridos.LARGO, y - media, 0, y + media)
    for nombre, filas in rutas.items():
        barrido = _barrido(filas)
        assert barrido.intersection(nave).area < 0.05, nombre
        ajenos = [v for k, v in ocupado.items() if k not in nombre.split("/")[1:]]
        assert all(barrido.distance(v) > 1 for v in ajenos), nombre
        assert max(abs(math.degrees(f[2] - f[3])) for f in filas) < 90
