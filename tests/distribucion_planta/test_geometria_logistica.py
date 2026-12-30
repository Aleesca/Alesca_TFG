"""Los sitios caben en la implantación y los camiones siguen las maniobras del plano de I-12."""

import itertools
import math

import pytest
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import almacen_datos as datos
import cierre_parcela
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
        quitados = programa[f"alm_{nombre.lower()}"]["capacidad_bastidores"] - len(propios)
        dentro = sum(
            a["x_m"] < x < a["x_m"] + a["ancho_m"] and a["y_m"] < y < a["y_m"] + a["alto_m"]
            for clave, (x, y) in geometria.pilares().items()
            if clave[0].isdigit()
        )
        assert quitados == dentro * a["niveles"]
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


def test_esperas_dentro_de_su_plaza_y_salida_como_en_el_plano(rutas):
    plano = recorridos.patio()
    plazas = sorted(plano["esperas"], key=lambda p: min(y for _, y in p))
    for k, plaza in enumerate(plazas, 1):
        parado = unary_union(recorridos.cuerpos(rutas[f"espera/{k}"][-1]))
        assert parado.difference(Polygon(plaza)).area < 0.05
        metros = sum(m for m, _ in recorridos.MANIOBRAS["fuera/4" if k == 4 else "fuera"])
        filas = rutas[f"espera/{k}/IN-1"][: round(metros / recorridos.PASO_M)]
        dibujado = Polygon(plano["barridos"][f"fuera/{k}"])
        assert _barrido(filas).symmetric_difference(dibujado).area < 0.06 * dibujado.area


def test_los_rumbos_no_dan_vueltas_de_mas(rutas):
    for nombre, filas in rutas.items():
        for a, b in itertools.pairwise(filas):
            assert max(abs(a[i] - b[i]) for i in (2, 3)) < math.radians(5), nombre


def test_giro_de_los_conjuntos_largos_en_out1():
    rutas = recorridos.calcular_especiales()
    for nombre, tipo in (("ems", "b_double"), ("duo", "duo")):
        tractor, cadena, _ = recorridos.motor.make_vehicle(
            {"geometria": tipo}, link_axle_m=6.4, dolly_delta_m=0.0
        )
        filas, n = rutas[f"directo_{nombre}/OUT-1"]
        # La vuelta anterior llevaba el link del EMS a 75° con el segundo remolque.
        for fila in filas:
            assert all(abs(a - b) < math.pi / 4 for a, b in itertools.pairwise(fila[2:n]))
        cuerpos = [
            recorridos.motor.rectangle_for_pose(p)
            for f in filas[::3]
            for p in recorridos.motor.pose_geometry(f[:n], tractor, cadena)
        ]
        barrido = unary_union(cuerpos)
        assert barrido.bounds[2] < 0.01
        for puerta, y in geometria.puertas().items():
            if puerta != "OUT-1":
                assert barrido.distance(box(-recorridos.LARGO, y - 1.3, 0, y + 1.3)) > 1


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


def test_los_dos_carriles_del_vial_admiten_el_cruce_de_conjuntos_largos():
    rutas = recorridos.exportar()
    tramo = box(-80, -118, 75, -14)
    barridos = {
        n: recorridos.barrido(r["poses"]).intersection(tramo)
        for n, r in rutas.items()
        if n.startswith(("acceso", "salida"))
    }
    vial = Polygon(recorridos.patio()["vial"][0])
    for nombre, b in barridos.items():
        assert vial.contains(b.buffer(0.9).intersection(tramo)), nombre
    entradas = unary_union([b for n, b in barridos.items() if n.startswith("acceso")])
    salidas = unary_union([b for n, b in barridos.items() if n.startswith("salida")])
    assert entradas.distance(salidas) > 1.1


def test_la_boca_admite_los_giros_desde_y_hacia_los_dos_sentidos_de_la_calle():
    plano = recorridos.patio()
    frente, _ = cierre_parcela._frente_y_lindero(Polygon(plano["parcela"][0]))
    bandas, eje = cierre_parcela._calle(frente.simplify(0.25))
    calzada = bandas["calzada"]
    firme = [Polygon(plano[k][0]) for k in ("vial", "entronque")]
    firme = unary_union([*firme, calzada]).buffer(0.05)
    zona = box(20, -160, 85, -101)
    isleta = box(*cierre_parcela.ISLETA_M)
    giros = cierre_parcela.giros_calle()
    assert len(giros) == 10
    for nombre, barrido in giros.items():
        # Medio metro hasta los bordillos y hasta la isleta de la portería.
        assert zona.difference(firme).distance(barrido) > 0.5, nombre
        assert barrido.distance(isleta) > 0.5, nombre
        # Los giros a la derecha no pisan el carril contrario.
        if nombre.startswith(("entrada/este", "salida/oeste")):
            assert not barrido.intersects(eje), nombre
